#!/usr/bin/python3.10
# -*- coding: utf-8 -*-
"""verify_package.py —— 复现包五项校验（判据冻结，阈值不得修改）

用法:
  /usr/bin/python3.10 verify_package.py --pkg <包目录> [--tar <tar路径>] [--json-out <输出json>]

退出码:
  0 = P1..P5 五项全过
  2 = 任一不过（stdout 打印 FAIL 明细）
  3 = 参数错误（缺 --pkg / 目录不存在 / --tar 不存在 / 参数非法）

五项（判据冻结）:
  P1 完整性: manifest.json 登记每个文件的相对路径/字节数/sha256；逐项核对存在、字节数、sha256；
             缺文件/对不上/存在未登记文件 ⇒ FAIL
  P2 可跑性: 包内有单入口脚本（manifest.entry 或根目录唯一 .py）；在干净临时目录里、仅
             Python 3.10 + stdlib + numpy/scipy、无 GPU（CUDA_VISIBLE_DEVICES=""）跑一遍 rc 必须 0；
             静态审计**单入口脚本**的 import 不得超出 stdlib ∪ {numpy, scipy} ∪ 包内本地模块；
             包内其余 .py 不参与 import 审计，但必须在 README「脚本分类表」逐条标注
             （可跑 / 需 GPU / 需外部依赖 / 输入未随包提供），表缺失或与包内文件不符 ⇒ FAIL；
             README 必须存在且列明「需 GPU / 需外部资产」的排除步骤（这些步骤不计入可跑范围）
  P3 匿名化: 扫描所有文本文件（md/txt/json/py/sh/yaml/yml/toml/cfg）：
             命中「<OWNER>」「<OWNER>」、以 <HOME>/ 开头的绝对路径即 FAIL（子串）；
             主机名「<HOST>」按词边界判定（前后不得紧邻数字或小数点）；
             manifest.json 的 sha256 校验值豁免；命中数必须为 0；
             二进制文件跳过并在报告里逐个列出
  P4 校验:   给了 --tar 则 tar 的 sha256 必须等于 manifest 登记的 tar sha256；
             manifest 必须含 tar 字段（sha256）
  P5 诚实:   FAILURES.md 必须存在且非空（逐项列出已知未通过/不可跑项）

manifest.json 约定（读取侧兼容数组/对象两种 files 形态）:
  {
    "entry": "run.py",
    "files": [{"path": "run.py", "bytes": 123, "sha256": "<64hex>"}, ...],
    "tar": {"path": "pkg.tar.gz", "sha256": "<64hex>"}
  }
  - manifest.json 自身不登记（自指哈希不可能一致），也不要求出现在 files 里
  - 包内除 manifest.json 外的每个文件都必须被登记，否则 P1 FAIL
  - tar 应为包 payload 的归档（manifest 是包描述符），否则 manifest.tar.sha256 会自指
"""
from __future__ import annotations

import argparse
import ast
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

PY = "/usr/bin/python3.10"
EXIT_OK, EXIT_FAIL, EXIT_ARGS = 0, 2, 3
RUN_TIMEOUT_S = 900
TEXT_EXT = {".md", ".txt", ".json", ".py", ".sh", ".yaml", ".yml", ".toml", ".cfg"}
BANNED_TOKENS = ("\u5b9d\u603b", "\u4e8e\u589e\u5b9d", "\u002fhome\u002f")
# 主机名 <HOST> 改用词边界判定（AMENDMENT 2 · A2-1）：前后不得紧邻数字或小数点，
# 以免浮点数位串（如 0.021172571927）与十六进制位串里的 <HOST> 被误判为标识泄露。
HOST_TOKEN = "\u0033\u0030\u0039\u0030"
HOST_RE = re.compile(r"(?<![0-9.])" + HOST_TOKEN + r"(?![0-9.])")
SHA_HEX_RE = re.compile(r"[0-9a-fA-F]{64}")
ALLOWED_THIRD_PARTY = {"numpy", "scipy"}
SHA_RE = re.compile(r"^[0-9a-fA-F]{64}$")
CLASS_SECTION_RE = re.compile(r"^#{1,6}\s*.*脚本分类表")
CLASS_LABELS = ("可跑", "需 GPU", "需外部依赖", "输入未随包提供")
GPU_RE = re.compile(r"(GPU|CUDA|外部资产|external\s+asset|external\s+data)", re.IGNORECASE)
EXCL_RE = re.compile(
    r"(需|需要|依赖|require|requires|required|不可跑|不在可跑|不计入|排除|excluded|not\s+included|跳过|skip)",
    re.IGNORECASE,
)
NONE_RE = re.compile(r"(无|没有|不涉及|none|no\s+\w+\s+required|不依赖)", re.IGNORECASE)


class ArgParser(argparse.ArgumentParser):
    """参数错误统一退出码 3（argparse 默认是 2，与「任一不过」冲突）。"""

    def error(self, message):  # noqa: D401
        self.print_usage(sys.stderr)
        print("参数错误: %s" % message, file=sys.stderr)
        sys.exit(EXIT_ARGS)


# ---------------------------------------------------------------- helpers
def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def file_relpaths(pkg: Path):
    """包内所有普通文件（相对 POSIX 路径，字典序）。不跟随目录符号链接。"""
    out = []
    for dirpath, dirnames, filenames in os.walk(pkg, followlinks=False):
        dirnames.sort()
        for name in sorted(filenames):
            full = Path(dirpath) / name
            out.append(full.relative_to(pkg).as_posix())
    return sorted(out)


def load_manifest(pkg: Path):
    path = pkg / "manifest.json"
    if not path.is_file():
        return None, "manifest.json 缺失"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        return None, "manifest.json 无法解析: %s" % exc
    if not isinstance(data, dict):
        return None, "manifest.json 顶层必须是对象"
    return data, None


def normalize_files(manifest: dict):
    raw = manifest.get("files")
    if raw is None:
        return None, "manifest 缺少 files 字段"
    items = []
    if isinstance(raw, list):
        for i, it in enumerate(raw):
            if not isinstance(it, dict):
                return None, "files[%d] 不是对象" % i
            items.append((it.get("path", it.get("relpath", it.get("name"))),
                          it.get("bytes", it.get("size")),
                          it.get("sha256", it.get("sha"))))
    elif isinstance(raw, dict):
        for p, it in raw.items():
            if isinstance(it, dict):
                items.append((p, it.get("bytes", it.get("size")), it.get("sha256", it.get("sha"))))
            else:
                items.append((p, None, it))
    else:
        return None, "manifest.files 必须是数组或对象"
    out = []
    for i, (p, b, h) in enumerate(items):
        if not isinstance(p, str) or not p.strip():
            return None, "files[%d] 缺少 path" % i
        if not isinstance(b, int) or isinstance(b, bool):
            return None, "files[%d] (%s) 缺少整数字节数 bytes" % (i, p)
        if not isinstance(h, str) or not SHA_RE.match(h):
            return None, "files[%d] (%s) 缺少合法 sha256" % (i, p)
        out.append((p.strip(), b, h))
    return out, None


# ---------------------------------------------------------------- P1
def check_p1(pkg: Path, manifest, manifest_err):
    res = {"name": "完整性", "status": "FAIL", "fails": [],
           "manifest_files": 0, "checked_files": 0,
           "missing_files": [], "unlisted_files": [], "notes": []}
    if manifest is None:
        res["fails"].append(manifest_err or "manifest.json 缺失或不可解析")
        return res
    entries, err = normalize_files(manifest)
    if err:
        res["fails"].append(err)
        return res
    res["manifest_files"] = len(entries)
    listed = {}
    for rel, size, sha in entries:
        if rel.startswith("/") or ".." in Path(rel).parts:
            res["fails"].append("非法相对路径: %s" % rel)
            continue
        if rel in listed:
            res["fails"].append("manifest 重复登记: %s" % rel)
            continue
        listed[rel] = True
        if rel == "manifest.json":
            res["notes"].append("manifest.json 自列，跳过哈希核对（自指不可能一致）")
            continue
        target = pkg / rel
        if not target.exists():
            res["missing_files"].append(rel)
            res["fails"].append("缺文件: %s" % rel)
            continue
        if not target.is_file():
            res["fails"].append("不是普通文件: %s" % rel)
            continue
        actual_size = target.stat().st_size
        actual_sha = sha256_file(target)
        if actual_size != size:
            res["fails"].append("字节数不一致: %s (manifest=%d actual=%d)" % (rel, size, actual_size))
        if actual_sha.lower() != sha.lower():
            res["fails"].append("sha256 不一致: %s (manifest=%s actual=%s)" % (rel, sha[:12], actual_sha[:12]))
        res["checked_files"] += 1
    actual_rel = [r for r in file_relpaths(pkg) if r != "manifest.json"]
    unlisted = [r for r in actual_rel if r not in listed]
    if unlisted:
        res["unlisted_files"] = unlisted
        res["fails"].append("manifest 未登记文件: " + ", ".join(unlisted))
    res["status"] = "PASS" if not res["fails"] else "FAIL"
    return res


# ---------------------------------------------------------------- P2
def discover_entry(pkg: Path, manifest):
    if isinstance(manifest, dict) and manifest.get("entry") is not None:
        entry = manifest["entry"]
        if not isinstance(entry, str) or not entry.strip():
            return None, "manifest.entry 必须是单个字符串（单入口）"
        return entry.strip(), "manifest.entry"
    for name in ("run.py", "reproduce.py", "main.py"):
        if (pkg / name).is_file():
            return name, "根目录候选 %s" % name
    roots = sorted(p.name for p in pkg.glob("*.py") if p.is_file())
    if len(roots) == 1:
        return roots[0], "根目录唯一 .py"
    return None, "未找到单入口脚本（manifest.entry 未声明，根目录 .py 数=%d）" % len(roots)


def audit_imports(pkg: Path, entry: str = None):
    """静态审计：**单入口脚本**的顶层 import 必须属于 stdlib ∪ {numpy, scipy} ∪ 包内本地模块。

    AMENDMENT 2 · A2-2：只审计入口脚本；包内其余脚本按 README「脚本分类表」声明分类，
    不参与 import 审计。entry 为 None 时（兼容旧调用）审计包内全部 .py。
    """
    stdlib = set(getattr(sys, "stdlib_module_names", set())) | {"__future__"}
    local = {p.stem for p in pkg.rglob("*.py")}
    local |= {d.name for d in pkg.rglob("*") if d.is_dir()}
    problems = []
    if entry is None:
        targets = sorted(pkg.rglob("*.py"))
    else:
        targets = [pkg / entry]
    for py in sorted(targets):
        if not py.is_file():
            problems.append("%s: 不存在" % entry)
            continue
        rel = py.relative_to(pkg).as_posix()
        try:
            tree = ast.parse(py.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            problems.append("%s: 语法/解码错误 %s" % (rel, exc))
            continue
        mods = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    mods.append(alias.name.split(".")[0])
            elif isinstance(node, ast.ImportFrom):
                if node.level and node.level > 0:
                    continue  # 相对导入 = 包内模块
                if node.module:
                    mods.append(node.module.split(".")[0])
        for mod in sorted(set(mods)):
            if mod in stdlib or mod in ALLOWED_THIRD_PARTY or mod in local:
                continue
            problems.append("%s: 非允许依赖 import %s" % (rel, mod))
    return problems


def run_entry(pkg: Path, entry: str):
    tmp_parent = tempfile.mkdtemp(prefix="verify_pkg_")
    dst = os.path.join(tmp_parent, "pkg")
    out = {"rc": None, "duration_s": None, "stdout_tail": "", "stderr_tail": "",
           "error": None, "cwd": None}
    try:
        shutil.copytree(pkg, dst, symlinks=False)
        env = {k: v for k, v in os.environ.items()
               if k not in ("PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV", "CONDA_PREFIX", "PYTHONSTARTUP")}
        env["CUDA_VISIBLE_DEVICES"] = ""
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        env["PYTHONIOENCODING"] = "utf-8"
        t0 = time.monotonic()
        try:
            cp = subprocess.run([PY, entry], cwd=dst, env=env, capture_output=True,
                                text=True, timeout=RUN_TIMEOUT_S)
            out["rc"] = cp.returncode
            out["stdout_tail"] = cp.stdout[-2000:]
            out["stderr_tail"] = cp.stderr[-2000:]
        except subprocess.TimeoutExpired as exc:
            out["rc"] = None
            out["error"] = "超时 (%ds)" % RUN_TIMEOUT_S
            out["stdout_tail"] = (exc.stdout or b"")[-2000:].decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")[-2000:]
            out["stderr_tail"] = (exc.stderr or b"")[-2000:].decode("utf-8", "replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")[-2000:]
        except Exception as exc:  # noqa: BLE001
            out["error"] = "启动失败: %s" % exc
        out["duration_s"] = round(time.monotonic() - t0, 3)
    finally:
        shutil.rmtree(tmp_parent, ignore_errors=True)
    return out


def parse_script_class_table(pkg: Path, readme_text: str):
    """解析 README 的「脚本分类表」，返回 (rows, err)。

    rows: [{"script": "<相对包根路径>", "label": "<分类>", "line": n}, ...]
    解析规则：从标题含「脚本分类表」的小节起，到下一个同级/更高级 markdown 标题为止，
    取以 '|' 开头的表格行；首列为脚本相对路径（允许反引号），分类列须含
    CLASS_LABELS 之一（可跑 / 需 GPU / 需外部依赖 / 输入未随包提供）。
    """
    lines = readme_text.splitlines()
    start = None
    for i, ln in enumerate(lines):
        m = CLASS_SECTION_RE.match(ln.strip())
        if m:
            start = i
            level = len(ln.strip()) - len(ln.strip().lstrip("#"))
            break
    if start is None:
        return None, "README 缺少「脚本分类表」小节标题"
    rows = []
    for j in range(start + 1, len(lines)):
        s = lines[j].strip()
        if s.startswith("#"):
            lv = len(s) - len(s.lstrip("#"))
            if lv <= level:
                break
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if not cells:
            continue
        idx = None
        for k, c in enumerate(cells):
            v = c.strip("` ").strip()
            if v.endswith(".py"):
                idx = k
                break
        if idx is None:
            continue
        first = cells[idx].strip("` ").strip()
        label = cells[idx + 1] if len(cells) > idx + 1 else ""
        if not any(lbl in label for lbl in CLASS_LABELS):
            return None, "分类表第 %d 行（%s）分类列缺少合法标签（须含 之一: %s）" % (
                j + 1, first, " / ".join(CLASS_LABELS))
        rows.append({"script": first, "label": label, "line": j + 1})
    if not rows:
        return None, "「脚本分类表」小节内未解析到任何脚本行"
    return rows, None


def check_p2(pkg: Path, manifest, manifest_err):
    res = {"name": "可跑性", "status": "FAIL", "fails": [],
           "readme": None, "readme_declared_steps": [],
           "entry": None, "entry_source": None,
           "import_audit": {"allowed_third_party": sorted(ALLOWED_THIRD_PARTY), "problems": [],
                            "scope": "single-entry"},
           "script_class_table": {"required": None, "rows": None, "missing": [], "extra": []},
           "run": None}
    readme_text = ""

    # --- README（必须存在且列明需 GPU / 需外部资产的排除步骤）
    readme = None
    for name in ("README.md", "README.txt", "README", "readme.md"):
        if (pkg / name).is_file():
            readme = pkg / name
            break
    if readme is None:
        cands = sorted(p for p in pkg.glob("README*") if p.is_file())
        if cands:
            readme = cands[0]
    if readme is None:
        res["fails"].append("README 缺失（须存在且列明「需 GPU / 需外部资产」的步骤）")
    else:
        res["readme"] = readme.relative_to(pkg).as_posix()
        text = readme.read_text(encoding="utf-8", errors="replace")
        readme_text = text
        declared = [ln.strip() for ln in text.splitlines()
                    if GPU_RE.search(ln) and (EXCL_RE.search(ln) or NONE_RE.search(ln))]
        res["readme_declared_steps"] = declared[:10]
        if not declared:
            res["fails"].append(
                "README 未列明「需 GPU / 需外部资产」的步骤"
                "（需出现同时含 GPU/外部资产 与 需/排除/无 的行）")

    # --- 单入口脚本
    entry, src = discover_entry(pkg, manifest)
    res["entry"] = entry
    res["entry_source"] = src
    if not entry:
        res["fails"].append(src)
        return res
    if not entry.lower().endswith(".py"):
        res["fails"].append("入口脚本须为 .py: %s" % entry)
        return res
    if not (pkg / entry).is_file():
        res["fails"].append("manifest.entry 指向的文件不存在: %s" % entry)
        return res

    # --- 包内其余 .py 必须在 README「脚本分类表」里逐条标注（A2-2）
    others = sorted(p.relative_to(pkg).as_posix() for p in pkg.rglob("*.py")
                    if p.is_file() and p.relative_to(pkg).as_posix() != entry)
    res["script_class_table"]["required"] = len(others)
    if others:
        rows, err = parse_script_class_table(pkg, readme_text)
        if err:
            res["script_class_table"]["rows"] = 0
            res["fails"].append("脚本分类表不合格: %s（包内非入口 .py 共 %d 个）" % (err, len(others)))
        else:
            listed = [r["script"] for r in rows]
            dup = sorted({s for s in listed if listed.count(s) > 1})
            missing = sorted(set(others) - set(listed))
            extra = sorted(set(listed) - set(others))
            res["script_class_table"].update({
                "rows": len(rows), "missing": missing, "extra": extra, "duplicates": dup})
            if dup:
                res["fails"].append("脚本分类表重复条目: " + ", ".join(dup))
            if missing:
                res["fails"].append("脚本分类表缺条目（包内有但表里没有）: " + ", ".join(missing[:20])
                                    + (" ..." if len(missing) > 20 else ""))
            if extra:
                res["fails"].append("脚本分类表多条目（表里有但包内无此文件）: " + ", ".join(extra[:20])
                                    + (" ..." if len(extra) > 20 else ""))
    else:
        res["script_class_table"]["rows"] = 0
        res["script_class_table"]["note"] = "包内无非入口 .py 脚本，分类表要求空集满足"

    # --- 静态依赖审计（只审单入口脚本）
    problems = audit_imports(pkg, entry)
    res["import_audit"]["problems"] = problems
    if problems:
        res["fails"].append("依赖超出 Python3.10 + stdlib + numpy/scipy: " + "; ".join(problems[:10]))

    # --- 干净临时目录实跑
    run = run_entry(pkg, entry)
    res["run"] = run
    if run.get("error"):
        res["fails"].append("入口脚本运行异常: %s" % run["error"])
    elif run.get("rc") != 0:
        res["fails"].append("入口脚本 rc=%s（须为 0）stderr=%r" % (run.get("rc"), (run.get("stderr_tail") or "")[-300:]))

    res["status"] = "PASS" if not res["fails"] else "FAIL"
    return res


# ---------------------------------------------------------------- P3
def check_p3(pkg: Path):
    res = {"name": "匿名化", "status": "PASS", "fails": [],
           "scanned_files": 0, "skipped_binary": [], "hits_total": 0, "hits": []}
    for rel in file_relpaths(pkg):
        p = pkg / rel
        ext = p.suffix.lower()
        if ext not in TEXT_EXT:
            res["skipped_binary"].append({"file": rel, "reason": "非文本扩展名 %s" % (ext or "(none)")})
            continue
        raw = p.read_bytes()
        if b"\x00" in raw:
            res["skipped_binary"].append({"file": rel, "reason": "含 NUL 字节，按二进制跳过"})
            continue
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            res["skipped_binary"].append({"file": rel, "reason": "非 UTF-8 文本，按二进制跳过"})
            continue
        res["scanned_files"] += 1
        for lineno, line in enumerate(text.splitlines(), 1):
            scan = line
            if rel == "manifest.json":
                # manifest.json 的 sha256 十六进制校验值属标识豁免（A2-1）
                scan = SHA_HEX_RE.sub("<sha256>", scan)
            for tok in BANNED_TOKENS:
                if tok in scan:
                    res["hits_total"] += 1
                    if len(res["hits"]) < 200:
                        res["hits"].append({"file": rel, "line": lineno, "token": tok})
            if HOST_RE.search(scan):
                res["hits_total"] += 1
                if len(res["hits"]) < 200:
                    res["hits"].append({"file": rel, "line": lineno, "token": HOST_TOKEN,
                                        "match": "word-boundary"})
    if res["hits_total"]:
        detail = "; ".join("%s:%d 命中「%s」" % (h["file"], h["line"], h["token"])
                           for h in res["hits"][:20])
        res["fails"].append("匿名化命中 %d 处: %s" % (res["hits_total"], detail))
        res["status"] = "FAIL"
    return res


# ---------------------------------------------------------------- P4
def extract_tar_sha(manifest):
    t = manifest.get("tar")
    if isinstance(t, dict):
        sha = t.get("sha256", t.get("sha", t.get("hash")))
        rel = t.get("path", t.get("name", t.get("file")))
        if isinstance(sha, str) and SHA_RE.match(sha):
            return sha, "manifest.tar.sha256", (rel if isinstance(rel, str) else None), None
        return None, None, None, "manifest.tar 缺少合法 sha256"
    if isinstance(t, str) and SHA_RE.match(t):
        return t, "manifest.tar", None, None
    s2 = manifest.get("tar_sha256")
    if isinstance(s2, str) and SHA_RE.match(s2):
        return s2, "manifest.tar_sha256", (t if isinstance(t, str) else None), None
    if t is None and s2 is None:
        return None, None, None, "manifest 缺少 tar 字段（须登记 tar sha256）"
    return None, None, None, "manifest.tar 字段无合法 sha256（须为 64 位十六进制或含 sha256 的对象）"


def check_p4(manifest, manifest_err, tar_path):
    res = {"name": "校验", "status": "FAIL", "fails": [],
           "manifest_tar_sha256": None, "tar_sha256": None, "tar_checked": False,
           "tar_field": None, "tar_path": str(tar_path) if tar_path else None}
    if manifest is None:
        res["fails"].append(manifest_err or "manifest.json 缺失或不可解析")
        return res
    sha, field, rel, err = extract_tar_sha(manifest)
    if err:
        res["fails"].append(err)
        return res
    res["manifest_tar_sha256"] = sha.lower()
    res["tar_field"] = {"source": field, "path": rel}
    if tar_path is not None:
        actual = sha256_file(tar_path)
        res["tar_sha256"] = actual.lower()
        res["tar_checked"] = True
        if actual.lower() != sha.lower():
            res["fails"].append("tar sha256 不一致 (manifest=%s actual=%s)" % (sha.lower()[:16], actual.lower()[:16]))
    res["status"] = "PASS" if not res["fails"] else "FAIL"
    return res


# ---------------------------------------------------------------- P5
def check_p5(pkg: Path):
    res = {"name": "诚实", "status": "FAIL", "fails": [], "path": "FAILURES.md"}
    f = pkg / "FAILURES.md"
    if not f.is_file():
        res["fails"].append("FAILURES.md 缺失")
        return res
    raw = f.read_bytes()
    res["bytes"] = len(raw)
    text = raw.decode("utf-8", errors="replace")
    res["chars"] = len(text)
    if len(text.strip()) == 0:
        res["fails"].append("FAILURES.md 为空（须存在且非空）")
        return res
    res["status"] = "PASS"
    first = next((ln.strip() for ln in text.splitlines() if ln.strip()), "")
    res["first_line"] = first[:200]
    return res


# ---------------------------------------------------------------- main
def main(argv=None) -> int:
    ap = ArgParser(prog="verify_package.py", description="复现包五项校验（P1 完整性 / P2 可跑性 / P3 匿名化 / P4 校验 / P5 诚实）")
    ap.add_argument("--pkg", required=True, help="复现包目录")
    ap.add_argument("--tar", default=None, help="复现包 tar 路径（可选；给了则核对 sha256）")
    ap.add_argument("--json-out", default=None, help="JSON 报告输出路径（可选）")
    args = ap.parse_args(argv)

    pkg = Path(args.pkg)
    if not pkg.exists() or not pkg.is_dir():
        print("参数错误: --pkg 不是目录: %s" % args.pkg, file=sys.stderr)
        return EXIT_ARGS
    tar_path = None
    if args.tar:
        tar_path = Path(args.tar)
        if not tar_path.is_file():
            print("参数错误: --tar 文件不存在: %s" % args.tar, file=sys.stderr)
            return EXIT_ARGS
    if args.json_out:
        parent = Path(args.json_out).expanduser().resolve().parent
        if not parent.is_dir():
            print("参数错误: --json-out 父目录不存在: %s" % parent, file=sys.stderr)
            return EXIT_ARGS

    manifest, manifest_err = load_manifest(pkg)
    checks = {
        "P1": check_p1(pkg, manifest, manifest_err),
        "P2": check_p2(pkg, manifest, manifest_err),
        "P3": check_p3(pkg),
        "P4": check_p4(manifest, manifest_err, tar_path),
        "P5": check_p5(pkg),
    }
    names = {"P1": "完整性", "P2": "可跑性", "P3": "匿名化", "P4": "校验", "P5": "诚实"}
    all_fails = []
    for key in ("P1", "P2", "P3", "P4", "P5"):
        for f in checks[key].get("fails", []):
            all_fails.append("%s: %s" % (key, f))
    overall = "PASS" if not all_fails else "FAIL"
    rc = EXIT_OK if overall == "PASS" else EXIT_FAIL

    versions = {}
    for mod in ("numpy", "scipy"):
        try:
            import importlib.metadata as md
            versions[mod] = md.version(mod)
        except Exception:  # noqa: BLE001
            versions[mod] = None

    report = {
        "pkg": str(pkg.resolve()),
        "tar": str(tar_path.resolve()) if tar_path else None,
        "generated_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "interpreter": sys.executable,
        "python": sys.version.split()[0],
        "numpy": versions.get("numpy"),
        "scipy": versions.get("scipy"),
        "overall": overall,
        "exit_code": rc,
        "checks": checks,
        "failures": all_fails,
    }

    # ---- 人类可读输出
    print("=" * 72)
    print("verify_package.py  pkg=%s" % pkg.resolve())
    if tar_path:
        print("tar=%s" % tar_path.resolve())
    print("=" * 72)
    for key in ("P1", "P2", "P3", "P4", "P5"):
        c = checks[key]
        print("[%s] %-4s %s" % (key, names[key], c["status"]))
    if all_fails:
        print("-" * 72)
        print("FAIL 明细:")
        for f in all_fails:
            print("  - " + f)
    print("-" * 72)
    print("OVERALL: %s  (exit %d)" % (overall, rc))

    if args.json_out:
        out_path = Path(args.json_out).expanduser()
        try:
            out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print("json-out: %s" % out_path.resolve())
        except Exception as exc:  # noqa: BLE001
            print("参数错误: 无法写 --json-out: %s" % exc, file=sys.stderr)
            return EXIT_ARGS
    return rc


if __name__ == "__main__":
    sys.exit(main())
