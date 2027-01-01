#!/usr/bin/env python3
"""
pick_path.py — VPS<-><HOST> 自适应选路（按实测读数选，不凭印象）

用法:
  /usr/bin/python3.10 verify/pick_path.py --direction VPS-><HOST> --size-mb 474
  /usr/bin/python3.10 verify/pick_path.py --direction <HOST>->VPS --size-mb 12 --json
  /usr/bin/python3.10 verify/pick_path.py --list

规则:
  · 只读 evidence/path_bench.json 里的实测中位数（mbps_median）。
  · 未实测 / 不可用的路径一律标「未实测(不可用)」+ 原因，绝不参与推荐，也不填速率。
  · 预估耗时 = overhead_s + size_mb / mbps_median。
  · 体积远超实测样本(12 MiB)时打「外推」警告；吞吐可能随体积变化(限速/并发/秒传)。

退出码: 0 = 有推荐；1 = 无可用路径；2 = 参数错。
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.join(os.path.dirname(HERE), "evidence", "path_bench.json")
PATHS = ("fast<HOST>", "tailscale", "netdisk")


def load_bench(path=BENCH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def fmt_sec(s):
    if s is None:
        return "—"
    if s < 60:
        return "%.1f 秒" % s
    if s < 3600:
        return "%.1f 分 (%.0f 秒)" % (s / 60.0, s)
    return "%.2f 小时" % (s / 3600.0)


def evaluate(bench, direction, size_mb):
    return _eval(bench, direction, size_mb)


DIR_ALIASES = {
    "vps-><HOST>": "VPS-><HOST>", "vps→<HOST>": "VPS-><HOST>", "vps-<HOST>": "VPS-><HOST>",
    "vps:<HOST>": "VPS-><HOST>", "vps2gpu": "VPS-><HOST>", "vps_to_<HOST>": "VPS-><HOST>", "up": "VPS-><HOST>",
    "<HOST>->vps": "<HOST>->VPS", "<HOST>→vps": "<HOST>->VPS", "<HOST>-vps": "<HOST>->VPS",
    "<HOST>:vps": "<HOST>->VPS", "gpu2vps": "<HOST>->VPS", "<HOST>_to_vps": "<HOST>->VPS", "down": "<HOST>->VPS",
}


def norm_direction(s):
    if s is None:
        return None
    return DIR_ALIASES.get(s.strip().lower())


def _eval(bench, direction, size_mb):
    rows = []
    for key in PATHS:
        p = bench["paths"][key]
        d = p["directions"].get(direction)
        if not d or d.get("available") is False:
            reason = (d or {}).get("reason") or "该方向未实测"
            rows.append({"path": key, "label": p["label"], "status": "未实测(不可用)",
                         "mbps": None, "eta_s": None, "basis": reason, "n": 0, "overhead_s": None})
            continue
        mbps = d["mbps_median"]
        overhead = float(p.get("overhead_s", 0.0))
        eta = overhead + size_mb / mbps
        # 小件下限：握手/启动主导，别报出 0.1 秒这种假精确
        eta = max(eta, 2.0 if overhead <= 1.5 else 4.0)
        rows.append({
            "path": key, "label": p["label"], "status": "可用",
            "mbps": mbps, "eta_s": round(eta, 2), "n": d.get("n", 0),
            "overhead_s": overhead,
            "basis": "evidence/path_bench.json → paths.%s.directions.%s.mbps_median=%s MB/s (n=%s, 样本 %s 字节, 时间 %s)"
                     % (key, direction, mbps, d.get("n", 0), d.get("sample_bytes"), bench.get("generated_at")),
            "range_mbps": [d.get("mbps_min"), d.get("mbps_max")],
        })
    avail = [r for r in rows if r["status"] == "可用" and r["eta_s"] is not None]
    avail.sort(key=lambda r: r["eta_s"])
    rec = avail[0] if avail else None
    return rows, rec


def main():
    ap = argparse.ArgumentParser(description="VPS<-><HOST> 自适应选路（依据实测 path_bench.json）")
    ap.add_argument("--direction", help="方向: 'VPS-><HOST>' 或 '<HOST>->VPS'（shell 记得加引号；"
                                        "也接受 VPS-<HOST> / vps2gpu / up 与 <HOST>-VPS / gpu2vps / down）")
    ap.add_argument("--size-mb", type=float, help="文件体积(MiB)")
    ap.add_argument("--size-gb", type=float, help="文件体积(GiB)，与 --size-mb 二选一")
    ap.add_argument("--bench", default=BENCH)
    ap.add_argument("--json", action="store_true", help="机器可读输出")
    ap.add_argument("--list", action="store_true", help="打印全部实测中位数")
    a = ap.parse_args()

    if not os.path.exists(a.bench):
        print("找不到实测表: %s" % a.bench, file=sys.stderr)
        return 2
    bench = load_bench(a.bench)

    if a.list:
        print("实测表: %s (生成 %s, 测试件 %s 字节, 上限 %ss)"
              % (a.bench, bench.get("generated_at"), bench["test_file"]["bytes"], bench.get("cap_s")))
        for key in PATHS:
            p = bench["paths"][key]
            print("\n[%s] %s" % (key, p["label"]))
            for d in ("VPS-><HOST>", "<HOST>->VPS"):
                e = p["directions"].get(d) or {}
                if e.get("available") is False:
                    print("  %-10s 未实测(不可用) — %s" % (d, e.get("reason", "")))
                else:
                    print("  %-10s %6.3f MB/s (n=%d, min %s / max %s)"
                          % (d, e["mbps_median"], e["n"], e.get("mbps_min"), e.get("mbps_max")))
        return 0

    if not (a.direction and (a.size_mb is not None or a.size_gb is not None)):
        ap.print_help()
        return 2

    size_mb = a.size_mb if a.size_mb is not None else a.size_gb * 1024.0
    direction = norm_direction(a.direction)
    if direction is None:
        print("方向无法识别: %r（可用: VPS-><HOST> / <HOST>->VPS，或别名 vps2gpu / up / gpu2vps / down）" % a.direction,
              file=sys.stderr)
        return 2
    rows, rec = evaluate(bench, direction, size_mb)

    out = {"direction": direction, "size_mb": round(size_mb, 3), "bench": os.path.relpath(a.bench, os.path.dirname(HERE)),
           "paths": rows, "recommended": rec["path"] if rec else None,
           "eta_s": rec["eta_s"] if rec else None,
           "basis": rec["basis"] if rec else None}

    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print("方向: %s   体积: %.1f MiB" % (direction, size_mb))
        print("-" * 78)
        for r in rows:
            if r["status"] == "可用":
                print("%-10s %-6s %8.3f MB/s  预估 %-22s 依据: %s"
                      % (r["path"], r["status"], r["mbps"], fmt_sec(r["eta_s"]), r["basis"]))
            else:
                print("%-10s %-12s %s" % (r["path"], r["status"], r["basis"]))
        print("-" * 78)
        if rec:
            print("推荐: %s   预估 %s" % (rec["path"], fmt_sec(rec["eta_s"])))
            print("依据: %s" % rec["basis"])
        else:
            print("无可用路径")
        if size_mb > 64:
            print("⚠ 外推警告: 实测样本仅 %d MiB，%.0f MiB 为外推值；大件遇限速/并发会偏离。"
                  % (bench["test_file"]["bytes"] // 1048576, size_mb))
    return 0 if rec else 1


if __name__ == "__main__":
    sys.exit(main())
