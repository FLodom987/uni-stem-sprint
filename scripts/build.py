#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build.py —— 把知识点 JSON 批量组装成单文件复习网页（3.0 骨架版）。

视图层 theme.css 与逻辑层 app.js 分文件维护，构建时内联注入 DOM 骨架
skeleton.html，产物仍是可以直接拷走的单文件 HTML。

用法：
  python scripts/build.py --topics topics/ --out out/
  python scripts/build.py --topics topics/ --out out/ --katex local
  python scripts/build.py --topics topics/ --out out/ --katex cdn

参数：
  --topics   知识点 JSON 所在目录（读取其中的 *.json）
  --out      输出目录（不存在会创建）
  --katex    auto|cdn|local   auto=有本地 vendor 就用本地，否则走 CDN；cdn=强制单文件；local=强制离线
  --title    总览页标题
  --no-index 不生成总览页 index.html
"""
import argparse
import json
import os
import re
import shutil
import sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
SKELETON = os.path.join(SKILL, "assets", "skeleton.html")
THEME = os.path.join(SKILL, "assets", "theme.css")
APP_JS = os.path.join(SKILL, "assets", "app.js")
THEME_JS = os.path.join(SKILL, "assets", "theme-boot.js")
INDEX_TEMPLATE = os.path.join(SKILL, "assets", "index-template.html")
VENDOR = os.path.join(SKILL, "assets", "vendor", "katex")
KATEX_CDN = "https://cdn.jsdelivr.net/npm/katex@0.16.9/dist"
BS = chr(92)  # 反斜杠，用于生成错误提示文案

REQUIRED = ["id", "title", "sections"]
VIZ_TYPES = {"function-plot", "parametric", "vector-field", "custom"}


def fail(msg):
    print("[错误] " + msg, file=sys.stderr)


def warn(msg):
    print("[提示] " + msg)


def load_topics(topics_dir):
    topics = []
    files = sorted(f for f in os.listdir(topics_dir) if f.lower().endswith(".json"))
    for name in files:
        path = os.path.join(topics_dir, name)
        try:
            with open(path, "r", encoding="utf-8") as f:
                raw = f.read()
            obj = json.loads(raw)
        except json.JSONDecodeError as e:
            fail("%s 不是合法 JSON —— %s" % (name, e))
            fail('  最常见原因：LaTeX 的反斜杠在 JSON 里必须写成双份')
            fail('  例：' + BS + BS + 'frac  而非  ' + BS + 'frac（单份会被 JSON 判为非法转义）')
            sys.exit(2)
        topics.append((name, obj))
    return topics


def validate(name, kp):
    ok = True
    for key in REQUIRED:
        if key not in kp:
            fail("%s 缺少必填字段 %r" % (name, key))
            ok = False
    if not isinstance(kp.get("sections"), list) or not kp["sections"]:
        fail("%s 的 sections 必须是非空数组" % name)
        return False
    if not re.match(r"^[A-Za-z0-9_-]+$", str(kp.get("id", ""))):
        fail("%s 的 id 只能包含字母、数字、下划线和连字符（实际：%s）" % (name, kp.get("id")))
        ok = False

    types = set()
    has_symbols = False
    for sec in kp["sections"]:
        t = sec.get("type")
        types.add(t)
        if t == "symbols":
            if not sec.get("rows"):
                fail("%s 有 symbols 区块但没有 rows" % name)
                ok = False
            else:
                has_symbols = True
        elif t == "analogy":
            if not sec.get("md"):
                fail("%s 有 analogy 区块但没有 md" % name)
                ok = False
        if t == "visual":
            viz = sec.get("viz", "function-plot")
            if viz not in VIZ_TYPES:
                fail("%s 使用了未知的 viz 类型 %r（可用：%s）"
                     % (name, viz, " / ".join(sorted(VIZ_TYPES))))
                ok = False
            if viz == "function-plot":
                for s in sec.get("series", []):
                    if "expr" not in s:
                        fail("%s 的 function-plot 中 series 缺少 expr" % name)
                        ok = False
            if viz == "parametric":
                for s in sec.get("series", []):
                    if "xt" not in s or "yt" not in s:
                        fail("%s 的 parametric 中 series 必须同时给 xt 和 yt" % name)
                        ok = False
            if viz == "custom" and "code" not in sec:
                fail("%s 的 custom 可视化缺少 code 字段" % name)
                ok = False
        if t == "formula" and "latex" not in sec:
            fail("%s 有 formula 区块但缺 latex 字段" % name)
            ok = False

    if "visual" not in types:
        warn("%s 没有可视化区块 —— 理工科知识点建议配一个滑块演示" % name)
    if not kp.get("quiz"):
        warn("%s 没有自测题 —— 少了即时反馈，复习效果会打折" % name)
    if not kp.get("flashcards"):
        warn("%s 没有闪卡 —— 建议至少 3 张用于快速回忆" % name)

    # 结构完整性提醒（不阻断构建）。
    # 3.0 是突击复习定位，正文长短由复习节奏模型决定，此处不再设 900–1500 字的下限；
    # 慢学的 analogy 强提醒与角色发言计数一并移除。
    if "trap" not in [s.get("kind") for s in kp["sections"] if s.get("type") == "callout"]:
        warn("%s 没有易错陷阱（callout trap）—— 考前最值得看的一栏缺失" % name)
    if "formula" in types and not has_symbols:
        warn("%s 有公式却没有 symbols 符号拆解表 —— 读者不知道符号什么意思" % name)
    return ok


def json_script(obj):
    """转成可安全嵌入 <script type=application/json> 的文本"""
    txt = json.dumps(obj, ensure_ascii=False, indent=None)
    return txt.replace("<", "\\u003c").replace("&", "\\u0026")


def render(kp, skeleton, css, appjs, themejs, katex_base):
    """把视图层/逻辑层内联注入 DOM 骨架，产物仍是单文件 HTML。"""
    out = skeleton
    out = out.replace("__KP_TITLE__", kp.get("title", "复习页"))
    out = out.replace("__KP_JSON__", json_script(kp))
    out = out.replace("__STYLE__", css)
    out = out.replace("__APP_JS__", appjs)
    out = out.replace("__THEME_JS__", themejs)
    out = out.replace("{{KATEX_BASE}}", katex_base)
    return out


def main():
    ap = argparse.ArgumentParser(description="批量生成单知识点学习网页")
    ap.add_argument("--topics", required=True, help="知识点 JSON 目录")
    ap.add_argument("--out", required=True, help="输出目录")
    ap.add_argument("--katex", default="auto", choices=["auto", "cdn", "local"])
    ap.add_argument("--title", default="知识点学习页", help="总览页标题")
    ap.add_argument("--no-index", action="store_true")
    args = ap.parse_args()

    if not os.path.isdir(args.topics):
        fail("知识点目录不存在：%s" % args.topics)
        sys.exit(2)

    vendor_ready = os.path.isfile(os.path.join(VENDOR, "katex.min.js"))
    if args.katex == "local":
        if not vendor_ready:
            fail("未找到本地 KaTeX，请先运行：python scripts/fetch_katex.py")
            sys.exit(2)
        katex_base, mode = "vendor/katex", "local"
    elif args.katex == "cdn":
        katex_base, mode = KATEX_CDN, "cdn"
    else:
        if vendor_ready:
            katex_base, mode = "vendor/katex", "local"
        else:
            katex_base, mode = KATEX_CDN, "cdn"
    print("KaTeX 模式：%s（%s）" % (mode, katex_base))

    # 三层分文件维护，构建时内联；改动 theme.css 后重跑本脚本即可看到新样式。
    with open(SKELETON, "r", encoding="utf-8") as f:
        skeleton = f.read()
    with open(THEME, "r", encoding="utf-8") as f:
        css = f.read()
    with open(APP_JS, "r", encoding="utf-8") as f:
        appjs = f.read()
    with open(THEME_JS, "r", encoding="utf-8") as f:
        themejs = f.read()

    topics = load_topics(args.topics)
    if not topics:
        fail("目录里没有任何 .json 知识点文件：%s" % args.topics)
        sys.exit(2)

    ok_all = True
    for name, kp in topics:
        if not validate(name, kp):
            ok_all = False
    if not ok_all:
        fail("存在致命问题，已中止。请修正后再运行。")
        sys.exit(2)

    os.makedirs(args.out, exist_ok=True)
    manifest = []

    for name, kp in topics:
        html = render(kp, skeleton, css, appjs, themejs, katex_base)
        target = os.path.join(args.out, kp["id"] + ".html")
        with open(target, "w", encoding="utf-8") as f:
            f.write(html)
        size = os.path.getsize(target)
        nq = len(kp.get("quiz", []))
        nc = len(kp.get("flashcards", []))
        nv = sum(1 for s in kp["sections"] if s.get("type") == "visual")
        manifest.append({
            "id": kp["id"],
            "title": kp.get("title", kp["id"]),
            "course": kp.get("course", ""),
            "oneLiner": kp.get("oneLiner", ""),
            "file": kp["id"] + ".html",
            "quizCount": nq,
            "cardCount": nc,
            "vizCount": nv,
        })
        print("  已生成 %-28s %6.1f KB   可视化 %d · 题 %d · 卡 %d"
              % (kp["id"] + ".html", size / 1024.0, nv, nq, nc))

    if mode == "local":
        # 清理目标被限制在「本次输出目录下的 vendor/katex」这一条路径上。
        # 下面的守卫确保任何情况下都不会删到输出目录之外的地方。
        out_root = os.path.realpath(os.path.abspath(args.out))
        dst = os.path.realpath(os.path.join(out_root, "vendor", "katex"))
        if dst != out_root and not dst.startswith(out_root + os.sep):
            fail("拒绝清理：目标不在本次输出目录内 —— %s" % dst)
            sys.exit(2)
        if dst == out_root:
            fail("拒绝清理：目标就是输出目录本身，已中止")
            sys.exit(2)
        if os.path.isdir(dst):
            shutil.rmtree(dst)          # 仅删除上面这一个已被校验过的子目录
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copytree(VENDOR, dst)
        print("  已随页面携带本地 KaTeX：%s" % dst)

    if not args.no_index:
        with open(INDEX_TEMPLATE, "r", encoding="utf-8") as f:
            itpl = f.read()
        idx = {
            "generatedAt": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "pages": manifest,
        }
        out_html = (itpl
                    .replace("__INDEX_TITLE__", args.title)
                    .replace("__THEME_JS__", themejs)
                    .replace("__INDEX_JSON__", json_script(idx)))
        target = os.path.join(args.out, "index.html")
        with open(target, "w", encoding="utf-8") as f:
            f.write(out_html)
        print("  总览页 index.html（%d 个知识点）" % len(manifest))

    with open(os.path.join(args.out, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(idx if not args.no_index else {"pages": manifest}, f,
                  ensure_ascii=False, indent=2)

    print("\n完成：%d 个页面输出到 %s" % (len(manifest), os.path.abspath(args.out)))


if __name__ == "__main__":
    main()
