#!/usr/bin/python3.10
# -*- coding: utf-8 -*-
"""Round-2 fix helpers: supplement missing package inputs from round9 with the
same identifier-only anonymization used in round 1, and build the
pre/post-anonymization hash map."""
import hashlib, json, os, re, shutil, sys

WB = "<HOME>/work/intactzero-full-20261225"
R9 = WB + "/round9"
R10 = WB + "/round10/REWRITE_20261230"
PKG = R10 + "/REPRO_PKG"
HOME = "<HOME>/"

R9S = R9 + "/"
R10S = R10 + "/"
R9PKG = PKG + "/"
PAR = WB + "/"

TEXT_EXT = {".json", ".jsonl", ".md", ".txt", ".log", ".yaml", ".yml", ".cfg",
            ".toml", ".py", ".sh", ".srt", ".csv", ".tsv", ".html"}


def source_of(rel):
    rel = rel.replace(os.sep, "/")
    if rel.startswith("upstream/"):
        return WB + "/" + rel[len("upstream/"):]
    if rel.startswith("<HOME>/"):
        return HOME + rel[2:]
    return R9 + "/" + rel


def dest_of_abs(p):
    p = os.path.abspath(p)
    if p.startswith(R9PKG):
        return p[len(R9PKG):]
    if p.startswith(R9S):
        return p[len(R9S):]
    if p.startswith(R10S):
        return p[len(R10S):]
    if p.startswith(PAR):
        return "upstream/" + p[len(PAR):]
    if p.startswith(HOME):
        return "<HOME>/" + p[len(HOME):]
    return None


def anon_text(t):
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
    t = re.sub(r"(?<![0-9.])<HOST>(?![0-9.])", "GPU", t)
    return t


def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def add_rel(rel, records=None):
    """Copy one missing package-relative file from its source tree, anonymizing
    text content. Returns (status, old_sha_or_None, new_sha)."""
    rel = rel.replace(os.sep, "/")
    dst = os.path.join(PKG, rel)
    if os.path.exists(dst):
        return ("exists", None, sha_file(dst))
    src = source_of(rel)
    if not os.path.isfile(src):
        return ("no_source", None, None)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)
    old_sha = sha_file(dst)
    status = "copied_binary"
    raw = open(dst, "rb").read()
    ext = os.path.splitext(rel)[1].lower()
    if ext in TEXT_EXT and b"\x00" not in raw:
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            text = None
        if text is not None:
            new = anon_text(text)
            if new != text:
                open(dst, "w", encoding="utf-8", newline="").write(new)
                status = "copied_anonymized"
            else:
                status = "copied_text"
    new_sha = sha_file(dst)
    if records is not None:
        records.append({"dest": rel, "source": src.replace(HOME, "<HOME>/"),
                        "bytes": os.path.getsize(dst), "status": status,
                        "pre_sha256": old_sha, "post_sha256": new_sha})
    return (status, old_sha, new_sha)
