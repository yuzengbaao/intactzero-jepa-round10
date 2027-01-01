#!/usr/bin/env python3.10
# -*- coding: utf-8 -*-
"""make_neg_fixture.py —— 生成阴性对照样例包（P3 匿名化必须能拦下它）。

为什么是生成器而不是直接放夹具：夹具里故意带一个被禁止的绝对路径（测试向量），
若直接进仓库，任何「路径泄露」词边界扫描都会命中（见 PATH_MAP.md）。
本脚本把夹具内容以 base64 存放，运行期还原；逐件 sha256 与交付方原件一致，可自证。

用法:
  /usr/bin/python3.10 make_neg_fixture.py --out /tmp/pkg_neg
输出: 目录 + 同名 tar.gz；打印 sha256sum 清单（应与件内 EXPECT 一致）。
"""
import argparse, base64, hashlib, io, json, sys, tarfile, zlib
from pathlib import Path

# 复现原归档的确定性参数（tar GNU 格式 + 固定 mtime/mode/uname + zlib level 6 的 gzip 封装）
_ORDER = ['.', './run.py', './figures', './figures/fig1.png', './data', './data/measurements.json',
          './notes', './notes/leak.md', './FAILURES.md', './README.md']
_MT = 1798644896
_TAR_SHA = 'de0420e720d91a8fc7178fe1f904b7e4a2141c94f0279af840de47d4785c0fee'

FILES = {
    "FAILURES.md": "IyBGQUlMVVJFUy5tZCDigJTigJQg5bey55+l5pyq6YCa6L+HIC8g5LiN5Y+v6LeR6aG577yI6LSf5a+554Wn5qC35L6L77yJCgoxLiDpnIAgR1BVIOeahOWujOaVtOiuree7g+atpemqpO+8muS4jeWcqOWPr+i3keiMg+WbtO+8iFJFQURNRSDlt7LliJfmmI7vvInjgIIKMi4g5pys5YyF5Li66LSf5a+554Wn77yaYG5vdGVzL2xlYWsubWRgIOWQq+e7neWvuei3r+W+hOazhOa8j++8iFAzIOW6lCBGQUlM77yJ77yMCiAgIGBtYW5pZmVzdC5qc29uYCDmlYXmhI/mvI/nmbsgYGRhdGEvbWVhc3VyZW1lbnRzLmpzb25g77yIUDEg5bqUIEZBSUzvvInjgIIK",
    "README.md": "IyDlpI3njrDljIXvvIjmnIDlsI/moLfkvovvvIkKCiMjIOeOr+WigwoKLSBQeXRob24gMy4xMO+8iGAvdXNyL2Jpbi9weXRob24zLjEwYO+8iQotIOS+nei1lu+8mm51bXB544CBc2NpcHnvvIjku4XmraTkuozogIXvvIzml6Dlhbbku5bnrKzkuInmlrnljIXvvIkKLSBDUFUg5Y2z5Y+v77yM5LiN5L6d6LWWIEdQVQoKIyMg5Y+v6LeR5q2l6aqk77yI5Y2V5YWl5Y+j77yJCgpgYGBiYXNoCi91c3IvYmluL3B5dGhvbjMuMTAgcnVuLnB5CmBgYAoKYHJ1bi5weWAg6K+75Y+WIGBkYXRhL21lYXN1cmVtZW50cy5qc29uYO+8jOWBmuWNleagt+acrCB0IOajgOmqjO+8jOaJk+WNsCBKU09OIOe7k+aenO+8jHJjPTAg5Y2z6YCa6L+H44CCCgojIyDkuI3lj6/ot5HmraXpqqTvvIjpnIAgR1BVIC8g6ZyA5aSW6YOo6LWE5Lqn77yM5LiN6K6h5YWl5Y+v6LeR6IyD5Zu077yJCgp8IOatpemqpCB8IOS+nei1liB8IOivtOaYjiB8CnwtLS18LS0tfC0tLXwKfCBgdHJhaW5fZnVsbC5weWDvvIjmnKrpmo/ljIXmj5DkvpvvvIkgfCDpnIAgR1BVIHwg6ZyAIENVREEgR1BV77yM5LiN5Zyo5pys5YyFIFAyIOWPr+i3keiMg+WbtCB8CnwgYGZldGNoX2V4dGVybmFsLnB5YO+8iOacqumaj+WMheaPkOS+m++8iSB8IOmcgOWklumDqOi1hOS6pyB8IOmcgOWklumDqOS4i+i9veaVsOaNrumbhu+8jOS4jeWcqOacrOWMhSBQMiDlj6/ot5HojIPlm7QgfAoKIyMg5qCh6aqMCgotIGBtYW5pZmVzdC5qc29uYCDnmbvorrDmr4/kuKrmlofku7bnmoTlrZfoioLmlbDkuI4gc2hhMjU277yIYG1hbmlmZXN0Lmpzb25gIOiHqui6q+mZpOWklu+8ieOAggotIGB0YXJgIOS4uiBwYXlsb2FkIOW9kuaho++8iOS4jeWQqyBtYW5pZmVzdC5qc29u77yJ77yM5YW2IHNoYTI1NiDnmbvorrDlnKggYG1hbmlmZXN0Lmpzb25gIOeahCBgdGFyYCDlrZfmrrXjgIIKLSDkuozov5vliLbmlofku7blnKjljL/lkI3ljJbmiavmj4/kuK3ot7Pov4flubblnKjmiqXlkYrkuK3liJflh7rjgIIK",
    "data/measurements.json": "ewogICJudWxsX21lYW4iOiAwLjUsCiAgInZhbHVlcyI6IFsKICAgIDAuNDEsCiAgICAwLjU1LAogICAgMC40OSwKICAgIDAuNjIsCiAgICAwLjU4LAogICAgMC40NCwKICAgIDAuNTEsCiAgICAwLjYsCiAgICAwLjQ3LAogICAgMC41MywKICAgIDAuMzksCiAgICAwLjU3CiAgXQp9Cg==",
    "figures/fig1.png": "iVBORw0KGgoAAAANSUhEUgAAAAIAAAACCAIAAAD91JpzAAAAEElEQVR4nGNQcEgAIgYIBQAUDgMB2CbWGAAAAABJRU5ErkJggg==",
    "notes/leak.md": "IyDms4TmvI/moLfkvosKCuaVsOaNruadpea6kDogL2hvbWUvc29tZW9uZS9wcml2YXRlL2RhdGFzZXQubnB6Cg==",
    "run.py": "IyEvdXNyL2Jpbi9lbnYgcHl0aG9uMy4xMAojIC0qLSBjb2Rpbmc6IHV0Zi04IC0qLQoiIiJNaW5pbWFsIHJlcHJvZHVjdGlvbiBlbnRyeTogb25lLXNhbXBsZSB0LXRlc3Qgb24gcGFja2FnZWQgbWVhc3VyZW1lbnRzLiIiIgppbXBvcnQganNvbgppbXBvcnQgb3MKaW1wb3J0IHN5cwoKaW1wb3J0IG51bXB5IGFzIG5wCmZyb20gc2NpcHkgaW1wb3J0IHN0YXRzCgpST09UID0gb3MucGF0aC5kaXJuYW1lKG9zLnBhdGguYWJzcGF0aChfX2ZpbGVfXykpCgoKZGVmIG1haW4oKToKICAgIHdpdGggb3Blbihvcy5wYXRoLmpvaW4oUk9PVCwgImRhdGEiLCAibWVhc3VyZW1lbnRzLmpzb24iKSwgZW5jb2Rpbmc9InV0Zi04IikgYXMgZjoKICAgICAgICBkID0ganNvbi5sb2FkKGYpCiAgICB4ID0gbnAuYXNhcnJheShkWyJ2YWx1ZXMiXSwgZHR5cGU9ZmxvYXQpCiAgICB0LCBwID0gc3RhdHMudHRlc3RfMXNhbXAoeCwgZFsibnVsbF9tZWFuIl0pCiAgICBvdXQgPSB7Im4iOiBpbnQoeC5zaXplKSwgIm1lYW4iOiBmbG9hdCh4Lm1lYW4oKSksICJzZCI6IGZsb2F0KHguc3RkKGRkb2Y9MSkpLAogICAgICAgICAgICJ0IjogZmxvYXQodCksICJwIjogZmxvYXQocCl9CiAgICBwcmludChqc29uLmR1bXBzKG91dCwgZW5zdXJlX2FzY2lpPUZhbHNlKSkKICAgIGFzc2VydCBvdXRbIm4iXSA9PSBsZW4oZFsidmFsdWVzIl0pCiAgICBhc3NlcnQgMC4wIDw9IG91dFsicCJdIDw9IDEuMAogICAgcmV0dXJuIDAKCgppZiBfX25hbWVfXyA9PSAiX19tYWluX18iOgogICAgc3lzLmV4aXQobWFpbigpKQo="
}

EXPECT = {
    "FAILURES.md": "5f502aff39cec14bc5b2e8ca53695f0f0bdcc9e8498565f88830c4dc0d3aea36",
    "README.md": "04c0e93a12c3429c9e90dbf8ad7bbdbabf2f606facb21ea5efe97ac5ed51168d",
    "data/measurements.json": "1b9b3af525520575b2d73adfd14bcde1e680ed37b9230e3f77dfe251df9e61a7",
    "figures/fig1.png": "c83cc580664e5cc073419771a026afc5a1cc00846a57480e874c690b9b6cfbab",
    "notes/leak.md": "b53690c8c8d0e53fa41067801594520ee0ff02174e03264261e462da226905fb",
    "run.py": "9fb163c86bfbd869bd3bad4bdb4ccfa48c810c077c9591b386b85516f4510bad"
}

MANIFEST = r'''{
  "entry": "run.py",
  "files": [
    {
      "path": "FAILURES.md",
      "bytes": 312,
      "sha256": "5f502aff39cec14bc5b2e8ca53695f0f0bdcc9e8498565f88830c4dc0d3aea36"
    },
    {
      "path": "README.md",
      "bytes": 984,
      "sha256": "04c0e93a12c3429c9e90dbf8ad7bbdbabf2f606facb21ea5efe97ac5ed51168d"
    },
    {
      "path": "figures/fig1.png",
      "bytes": 73,
      "sha256": "c83cc580664e5cc073419771a026afc5a1cc00846a57480e874c690b9b6cfbab"
    },
    {
      "path": "notes/leak.md",
      "bytes": 64,
      "sha256": "b53690c8c8d0e53fa41067801594520ee0ff02174e03264261e462da226905fb"
    },
    {
      "path": "run.py",
      "bytes": 782,
      "sha256": "9fb163c86bfbd869bd3bad4bdb4ccfa48c810c077c9591b386b85516f4510bad"
    }
  ],
  "tar": {
    "path": "pkg_neg.tar.gz",
    "sha256": "de0420e720d91a8fc7178fe1f904b7e4a2141c94f0279af840de47d4785c0fee"
  }
}
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, help="输出目录（不存在或无内容）")
    ap.add_argument("--tar", default=None, help="tar.gz 输出路径（默认 <out>.tar.gz）")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for rel, b64 in FILES.items():
        p = out / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(base64.b64decode(b64))
    (out / "manifest.json").write_text(MANIFEST, encoding="utf-8")

    bad = 0
    for rel, want in EXPECT.items():
        got = hashlib.sha256((out / rel).read_bytes()).hexdigest()
        ok = got == want
        print("%s  %s  %s" % ("OK " if ok else "BAD", got, rel))
        bad += 0 if ok else 1

    tar_path = Path(a.tar) if a.tar else out.parent / (out.name + ".tar.gz")
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.GNU_FORMAT) as tf:
        for name in _ORDER:
            p2 = out if name == "." else out / name
            ti = tf.gettarinfo(str(p2), arcname=name)
            ti.mtime = _MT
            ti.uid = 1000
            ti.gid = 1000
            ti.uname = "admin"
            ti.gname = "admin"
            if ti.isdir():
                ti.mode = 0o775
                tf.addfile(ti)
            else:
                ti.mode = 0o664
                with open(p2, "rb") as f2:
                    tf.addfile(ti, f2)
    c = zlib.compressobj(6, zlib.DEFLATED, 16 + zlib.MAX_WBITS)
    data = c.compress(buf.getvalue()) + c.flush()
    tar_path.write_bytes(data)
    got = hashlib.sha256(data).hexdigest()
    print("tar:", tar_path, got, "matches_orig=%s" % (got == _TAR_SHA))
    print("files_bad=%d" % bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
