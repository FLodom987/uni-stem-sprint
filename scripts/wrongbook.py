#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
wrongbook.py —— 用已有的知识点 JSON 生成一个「错题本」汇总页。

错题存在各页面自己的 localStorage（键名 kp:<id>:progress）里，
所以这一页本身不含进度，只做两件事：
  1. 把全部题目连同解析、来源、知识点标签内嵌进来（离线可读）；
  2. 打开时扫一遍本浏览器的 kp:*:progress，把 wrong 里的题捞出来渲染。

用法：
  python scripts/wrongbook.py --topics topics/ --out study-pages/ --title "错题本"
  python scripts/wrongbook.py --topics topics/ --out study-pages/ --kps tools/kps.json

参数：
  --topics  知识点 JSON 目录（与 build.py 同一份）
  --out     输出目录（通常就是 build.py 的输出目录）
  --kps     知识点词表 JSON：{"<topic id>": ["词 1", "词 2", ...]}，用于给每题打标签
  --katex   auto|cdn|local
  --file    输出文件名，默认 wrongbook.html
"""
import argparse
import json
import os
import re
import sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
TEMPLATE = os.path.join(SKILL, "assets", "wrongbook-template.html")
THEME_JS = os.path.join(SKILL, "assets", "theme-boot.js")
VENDOR = os.path.join(SKILL, "assets", "vendor", "katex")
KATEX_CDN = "https://cdn.jsdelivr.net/npm/katex@0.16.9/dist"


def json_script(obj):
    txt = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    return txt.replace("<", "\\u003c").replace("&", "\\u0026")


def norm(s):
    """把下标数字、LaTeX 记号、全角字符归一，便于中文词匹配。
    $t_{2g}$ → t2g，10Dq 保持原样。"""
    s = str(s or "")
    s = (s.replace("$", "").replace("\\", "").replace("{", "")
          .replace("}", "").replace("_", "").replace("^", ""))
    table = str.maketrans("₀₁₂₃₄₅₆₇₈₉⁰¹²³⁴⁵⁶⁷⁸⁹", "01234567890123456789")
    return s.translate(table).lower()


def pick_tags(q, terms):
    hay = norm(" ".join([q.get("q", "")] + list(q.get("options") or []) + [q.get("explain", "")]))
    hit = []
    for t in terms:
        if norm(t) and norm(t) in hay:
            hit.append(t)
        if len(hit) >= 4:
            break
    return hit


def main():
    ap = argparse.ArgumentParser(description="生成错题本汇总页")
    ap.add_argument("--topics", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--kps", default="", help="知识点词表 JSON")
    ap.add_argument("--katex", default="auto", choices=["auto", "cdn", "local"])
    ap.add_argument("--file", default="wrongbook.html")
    ap.add_argument("--title", default="错题本")
    args = ap.parse_args()

    if not os.path.isdir(args.topics):
        print("[错误] 知识点目录不存在：%s" % args.topics, file=sys.stderr)
        sys.exit(2)

    kps = {}
    if args.kps:
        try:
            with open(args.kps, "r", encoding="utf-8") as f:
                kps = json.load(f)
        except Exception as e:
            print("[错误] 词表无法读取：%s" % e, file=sys.stderr)
            sys.exit(2)

    vendor_ready = os.path.isfile(os.path.join(VENDOR, "katex.min.js"))
    if args.katex == "local":
        if not vendor_ready:
            print("[错误] 本地 KaTeX 不存在，先跑 scripts/fetch_katex.py", file=sys.stderr)
            sys.exit(2)
        katex_base = "vendor/katex"
    elif args.katex == "cdn":
        katex_base = KATEX_CDN
    else:
        katex_base = "vendor/katex" if vendor_ready else KATEX_CDN

    pages = []
    for name in sorted(f for f in os.listdir(args.topics) if f.lower().endswith(".json")):
        with open(os.path.join(args.topics, name), "r", encoding="utf-8") as f:
            kp = json.load(f)
        terms = kps.get(kp.get("id", ""), [])
        quiz = []
        for q in kp.get("quiz", []) or []:
            item = {
                "type": q.get("type", "mc"),
                "q": q.get("q", ""),
                "answer": q.get("answer"),
                "explain": q.get("explain", ""),
                "tags": pick_tags(q, terms) or [kp.get("title", "")],
            }
            if q.get("options"):
                item["options"] = q["options"]
            quiz.append(item)
        pages.append({
            "id": kp["id"],
            "title": kp.get("title", kp["id"]),
            "course": kp.get("course", ""),
            "oneLiner": kp.get("oneLiner", ""),
            "file": kp["id"] + ".html",
            "quiz": quiz,
        })

    data = {
        "generatedAt": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "pages": pages,
    }

    with open(TEMPLATE, "r", encoding="utf-8") as f:
        html = f.read()
    with open(THEME_JS, "r", encoding="utf-8") as f:
        themejs = f.read()
    html = (html.replace("__WB_TITLE__", args.title)
                .replace("__THEME_JS__", themejs)
                .replace("__WB_JSON__", json_script(data))
                .replace("{{KATEX_BASE}}", katex_base))

    os.makedirs(args.out, exist_ok=True)
    target = os.path.join(args.out, args.file)
    with open(target, "w", encoding="utf-8") as f:
        f.write(html)

    nq = sum(len(p["quiz"]) for p in pages)
    print("已生成 %s（%d 个页面 · %d 题 · %.1f KB）"
          % (target, len(pages), nq, os.path.getsize(target) / 1024.0))


if __name__ == "__main__":
    main()
