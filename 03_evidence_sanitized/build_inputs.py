#!/usr/bin/python3.10
# -*- coding: utf-8 -*-
"""把盘点清单里 406 个未在包内的输入补进 REPRO_PKG（保持相对结构）+ 标识字段匿名化。

映射（与既有匿名化改写口径一致）：
  round9/**                -> <pkg>/**
  workdir(roundN, REPORT)  -> <pkg>/upstream/**
  <HOME>/**           -> <pkg>/<HOME>/**   （脚本字面量用 "<HOME>/..."，按字面目录解析）

只改标识字段：主机名/路径/用户名/设备名。数值/布尔/数组结构不动。
输出:
  evidence/inputs_anonymize_check.json
"""
from __future__ import annotations
import hashlib, json, os, re, shutil, sys
from pathlib import Path

WB = Path("<HOME>/work/intactzero-full-20261225")
R9 = WB / "round9"
PAR = str(WB)
R10 = WB / "round10/REWRITE_20261230"
HOME = "<HOME>/"
PKG = R10 / "REPRO_PKG"
INV = R10 / "evidence/repro_inputs_inventory.json"
OUT = R10 / "evidence/inputs_anonymize_check.json"

R9S = str(R9) + "/"
R10S = str(R10) + "/"
R9PKG = str(R10 / "REPRO_PKG") + "/"


def dest_of(p: str):
    if p.startswith(R9PKG):
        return p[len(R9PKG):]
    if p.startswith(R9S):
        return p[len(R9S):]
    if p.startswith(R10S):
        return p[len(R10S):]
    if p.startswith(PAR + "/"):
        return "upstream/" + p[len(PAR) + 1:]
    if p.startswith(HOME):
        return "<HOME>/" + p[len(HOME):]
    return None


def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# ---------------------------------------------------------------- anonymize
def anon_text(t: str) -> str:
    t = t.replace(R9S, "").replace(R10S, "")
    t = t.replace(PAR + "/", "upstream/").replace(PAR, "upstream")
    t = t.replace(HOME, "<HOME>/").replace("<HOME>", "~")
    t = t.replace("<HOME>/", "<HOME>/")
    t = t.replace("<WINHOME>", "<WINHOME>\\\\\\\\user")
    t = t.replace("<WINHOME>", "<WINHOME>\\\\user")
    t = t.replace("<WINHOME>", "<WINHOME>\\user")
    t = t.replace("<DEVICE>", "WINBOX-A")
    t = t.replace("NVIDIA GeForce RTX <HOST>", "NVIDIA GeForce RTX GPU")
    t = t.replace("RTX <HOST>", "RTX GPU").replace("RTX<HOST>", "RTXGPU")
    t = t.replace("<HOST>_vram_free_mib", "gpu_vram_free_mib")
    t = t.replace("win<HOST>", "wingpu").replace("hermes-<HOST>", "hermes-gpu")
    t = t.replace("<OWNER>", "<redacted>").replace("<OWNER>", "<redacted>")
    t = t.replace("<WINUSER>", "user")
    # 主机名 <HOST> 词边界（避免浮点/长数字/十六进制位串）
    t = re.sub(r"(?<![0-9.])<HOST>(?![0-9.])", "GPU", t)
    return t


ID_PAT = re.compile(
    r"(?:<HOME>/[^\s\"'`,)\]|]+|<HOME>/[^\s\"'`,)\]|]+|"
    r"C:\\\\+Users\\\\+(?:<WINUSER>|user)|"
    r"<WINHOME>\\(?:<WINUSER>|user)|"
    r"BF-\d+|<OWNER>|<OWNER>|<redacted>|WINBOX-A|"
    r"<WINUSER>|user|win<HOST>|wingpu|hermes-gpu|gpu-required|<HOST>-required|"
    r"NVIDIA GeForce RTX (?:<HOST>|GPU)|RTX ?(?:<HOST>|GPU)|GPU|"
    r"<HOST>_vram_free_mib|gpu_vram_free_mib|(?<![0-9.])<HOST>(?![0-9.]))"
)


def skeleton(line: str) -> str:
    return ID_PAT.sub("<ID>", line)


SENS = {
    "home": re.compile("<HOME>/"),
    "baozong": re.compile("<OWNER>"),
    "yuzengbao": re.compile("<OWNER>"),
    "host<HOST>": re.compile(r"(?<![0-9.])<HOST>(?![0-9.])"),
    "bf": re.compile("<DEVICE>"),
    "winadmin": re.compile(r"C:\\\\?Users\\\\?<WINUSER>"),
}


def scan(t: str):
    return {k: len(rx.findall(t)) for k, rx in SENS.items() if rx.search(t)}


def numeq(a, b):
    """JSON 结构相等：键、数组长度、数值/布尔/None 全等；字符串只要求存在。"""
    if isinstance(a, dict) and isinstance(b, dict):
        ka, kb = list(a.keys()), list(b.keys())
        if len(ka) != len(kb):
            return False
        # 键可能被匿名化改名；按键值对位置比
        return all(numeq(va, vb) for va, vb in zip(a.values(), b.values()))
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(numeq(x, y) for x, y in zip(a, b))
    if isinstance(a, str) and isinstance(b, str):
        return True
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b
    if a is None or b is None:
        return a is b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        if isinstance(a, float) and isinstance(b, float) and a != a and b != b:
            return True
        return a == b
    return a == b


def json_struct_numeq(ja, jb):
    return numeq(ja, jb)


def main():
    inv = json.load(open(INV, encoding="utf-8"))
    uniq = {k: v for k, v in inv["unique_inputs"].items() if not v["in_pkg"]}
    records = []
    stats = {"copied": 0, "kept_existing": 0, "skipped_broken_symlink": 0,
             "anonymized_files": 0, "binary_files": 0, "bytes_copied": 0}
    for src, meta in sorted(uniq.items()):
        dest = dest_of(src)
        rec = {"source": src.replace("<HOME>", "~"), "dest": dest,
               "bytes": meta.get("bytes"), "sensitive_before": {},
               "status": None, "sensitive_after": {}, "check": None}
        if dest is None:
            rec["status"] = "no_dest_mapping"
            records.append(rec)
            continue
        dp = PKG / dest
        if dp.exists():
            rec["status"] = "kept_existing_pkg_file"
            rec["sha256_pkg"] = sha_file(dp)
            stats["kept_existing"] += 1
            # numeric-equality of existing pkg version vs upstream source
            try:
                if dp.suffix == ".json":
                    rec["check"] = {"kind": "existing_pkg_json_numeric_equal",
                                    "passed": json_struct_numeq(
                                        json.load(open(src, encoding="utf-8")),
                                        json.load(open(dp, encoding="utf-8")))}
                else:
                    rec["check"] = {"kind": "existing_pkg_binary_identical",
                                    "passed": sha_file(src) == sha_file(dp)}
            except Exception as e:  # noqa: BLE001
                rec["check"] = {"kind": "existing_pkg_check_error", "passed": False, "error": str(e)}
            records.append(rec)
            continue
        if os.path.islink(src) and not os.path.exists(src):
            rec["status"] = "skipped_broken_symlink"
            rec["link_target"] = os.readlink(src)
            stats["skipped_broken_symlink"] += 1
            records.append(rec)
            continue
        dp.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dp)
        stats["copied"] += 1
        stats["bytes_copied"] += dp.stat().st_size
        raw = open(dp, "rb").read()
        is_text = (b"\x00" not in raw) and (dp.suffix.lower() in
                   {".json", ".jsonl", ".md", ".txt", ".log", ".yaml", ".yml",
                    ".cfg", ".toml", ".py", ".sh", ".srt", ".csv", ".tsv", ".html"})
        if not is_text:
            rec["status"] = "copied_binary"
            stats["binary_files"] += 1
            rec["check"] = {"kind": "binary_not_applicable",
                            "note": "二进制权重/数组/图像，不做文本匿名化"}
            records.append(rec)
            continue
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            rec["status"] = "copied_binary"
            stats["binary_files"] += 1
            rec["check"] = {"kind": "non_utf8_not_applicable"}
            records.append(rec)
            continue
        before = scan(text)
        rec["sensitive_before"] = before
        new = anon_text(text)
        if new != text:
            open(dp, "w", encoding="utf-8", newline="").write(new)
            stats["anonymized_files"] += 1
            rec["status"] = "copied_anonymized"
        else:
            rec["status"] = "copied_text_no_sensitive"
        after = scan(new)
        rec["sensitive_after"] = after
        # ---- equality check (only identifier fields changed)
        if dp.suffix == ".json":
            try:
                ja = json.loads(text)
                jb = json.loads(new)
                ok_num = json_struct_numeq(ja, jb)
                # transformed from tree: strings exactly expected
                rec["check"] = {"kind": "json", "parse_ok": True,
                                "numeric_bool_array_struct_equal": ok_num,
                                "lines_before": text.count("\n"), "lines_after": new.count("\n")}
            except Exception as e:  # noqa: BLE001
                rec["check"] = {"kind": "json", "parse_ok": False, "error": str(e)}
        else:
            la, lb = text.splitlines(), new.splitlines()
            mism = [i + 1 for i, (x, y) in enumerate(zip(la, lb)) if skeleton(x) != skeleton(y)]
            rec["check"] = {"kind": "text_lines",
                            "lines_before": len(la), "lines_after": len(lb),
                            "skeleton_equal": (len(la) == len(lb) and not mism),
                            "skeleton_mismatch_lines": mism[:20]}
        records.append(rec)

    report = {
        "generated_at": __import__("datetime").datetime.now().astimezone().isoformat(timespec="seconds"),
        "inventory": "evidence/repro_inputs_inventory.json",
        "stats": stats,
        "records": records,
    }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(stats, ensure_ascii=False, indent=1))
    bad = [r for r in records if r["status"] in ("copied_anonymized", "copied_text_no_sensitive")
           and r.get("check", {}).get("skeleton_equal") is False]
    badj = [r for r in records if r["status"] == "copied_anonymized"
            and r["check"].get("kind") == "json" and not r["check"].get("numeric_bool_array_struct_equal")]
    print("skeleton_fail", len(bad), "json_numeric_fail", len(badj))
    print("remaining_sensitive", [r["dest"] for r in records if r["sensitive_after"]])


if __name__ == "__main__":
    main()
