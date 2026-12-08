#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
fetch_katex.py —— 把 KaTeX 运行时抓到本地，供「完全离线」模式使用。

下载内容：
  katex.min.css / katex.min.js / contrib/auto-render.min.js
  + CSS 中引用的全部 .woff2 字体（其他格式不下载，浏览器会自动走 woff2）

用法：
  python scripts/fetch_katex.py
  python scripts/fetch_katex.py --version 0.16.9
"""
import argparse
import os
import re
import sys
import urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
ROOT = "https://cdn.jsdelivr.net/npm/katex@{v}/dist/"
CORE = ["katex.min.css", "katex.min.js", "contrib/auto-render.min.js"]


def here(*parts):
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), *parts)


def dest_root():
    skill = os.path.dirname(here())
    return os.path.join(skill, "assets", "vendor", "katex")


def download(url, path, label=""):
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
    except Exception as e:
        print("  [失败] %s -> %s" % (label or url, e))
        return None
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)
    print("  %-42s %6.1f KB" % (label or os.path.basename(path), len(data) / 1024.0))
    return data


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", default="0.16.9")
    args = ap.parse_args()

    base = ROOT.format(v=args.version)
    out = dest_root()
    os.makedirs(out, exist_ok=True)
    print("下载 KaTeX %s -> %s" % (args.version, out))

    css_bytes = None
    for rel in CORE:
        target = os.path.join(out, rel.replace("/", os.sep))
        data = download(base + rel, target, rel)
        if rel == "katex.min.css":
            css_bytes = data
    if css_bytes is None:
        print("\n核心文件下载失败，请检查网络后重试。")
        sys.exit(1)

    css_text = css_bytes.decode("utf-8", "ignore")
    urls = sorted(set(re.findall(r"url\(([^)]+)\)", css_text)))
    fonts = [u.strip("\"'") for u in urls if u.strip("\"'").lower().endswith(".woff2")]
    print("发现 %d 个 woff2 字体，开始下载…" % len(fonts))
    ok = 0
    for u in fonts:
        rel = u.lstrip("./")
        target = os.path.join(out, rel.replace("/", os.sep))
        if os.path.isfile(target):
            print("  %-42s 已存在" % rel)
            ok += 1
            continue
        if download(base + rel, target, rel):
            ok += 1

    print("\n完成：%d/%d 个字体就位。" % (ok, len(fonts)))
    if ok < len(fonts):
        print("少量字体缺失时页面仍能渲染公式（浏览器退回系统字体），但如果大面积缺失请重新运行本脚本。")
    print("之后用 --katex local 构建即可得到彻底断网可用的页面。")


if __name__ == "__main__":
    main()
