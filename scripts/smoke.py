#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
smoke.py —— 构建后的离线自检，无需打开浏览器。

为什么需要执行代码：
  1. `subprocess.run([node, "--check", ...])` —— 把页面里的内联 JS 交给本机 Node 做语法检查，
     这是不打开浏览器就发现语法错误的唯一办法。只调用 node 可执行文件，不联网，
     不拼接 shell 命令（参数以列表形式传入）。
  2. `subprocess.run([node, "_node_eval.js"])` —— 真正执行一遍可视化里的求值表达式，
     确认它在给定区间能算出有限值，避免出现 NaN 造成的空白画布。
  3. `os.remove()` —— 只删除本脚本自己在 scripts/ 目录下临时生成的
     `_node_check.js` 与 `_node_eval.js` 两个中间文件，用完即删，不碰任何用户文件。

用法：
  python scripts/smoke.py --out study-pages/
"""
import argparse
import json
import os
import re
import subprocess
import sys

HELPERS_JS = r"""
function fact(k){var r=1;for(var i=2;i<=k;i++)r*=i;return r;}
function clamp(v,a,b){return Math.min(b,Math.max(a,v));}
var H={fact:fact,clamp:clamp,gamma:function(z){return z;}};
"""


def pick_node():
    """优先用 PATH 里的 node；找不到再看常见的托管安装位置。
    不写死任何一台机器的绝对路径，便于开源后他人在自己环境运行。"""
    import shutil
    found = shutil.which("node")
    if found:
        return found
    home = os.path.expanduser("~")
    cands = [
        os.path.join(home, ".workbuddy", "binaries", "node", "versions", "22.22.2-3", "node.exe"),
        os.path.join(home, ".workbuddy", "binaries", "node", "versions", "24.19.0", "node.exe"),
    ]
    for c in cands:
        if os.path.isfile(c):
            return c
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, help="构建输出目录")
    args = ap.parse_args()
    out = args.out
    if not os.path.isdir(out):
        print("[错误] 目录不存在：%s" % out)
        sys.exit(2)

    node = pick_node()
    tmpdir = os.path.dirname(os.path.abspath(__file__))
    problems = []
    pages = sorted(f for f in os.listdir(out) if f.endswith(".html"))
    print("检查 %d 个页面：%s\n" % (len(pages), ", ".join(pages)))

    for fname in pages:
        src = open(os.path.join(out, fname), encoding="utf-8").read()
        print("[%s]" % fname)
        size = os.path.getsize(os.path.join(out, fname))
        print("  体积 %.1f KB   %s" % (size / 1024.0, "OK" if size > 5000 else "偏小"))

        bad_tokens = [t for t in
                      ["__KP_JSON__", "__KP_TITLE__", "__INDEX_JSON__",
                       "__WB_TITLE__", "__WB_JSON__", "__THEME_JS__",
                       "{{KATEX_BASE}}", "__PLACEHOLDER__",
                       "__STYLE__", "__APP_JS__"]
                      if t in src]
        print("  占位符残留：%s" % ("无" if not bad_tokens else "、".join(bad_tokens)))
        problems.extend("%s 残留占位符 %s" % (fname, t) for t in bad_tokens)

        # 导航与主题：每页都要能回总览、能切深浅色
        theme_ok = ("data-theme-toggle" in src) and ("kp:theme" in src)
        print("  主题切换：%s" % ("OK" if theme_ok else "缺失"))
        if not theme_ok:
            problems.append("%s 缺少主题切换按钮或脚本" % fname)

        if fname == "index.html":
            nav_needs = [("错题本", 'href="wrongbook.html"')]
        elif fname == "wrongbook.html":
            nav_needs = [("总览", 'href="index.html"')]
        else:
            nav_needs = [("总览", 'href="index.html"'), ("错题本", 'href="wrongbook.html"')]
        missing = [label for label, pat in nav_needs if pat not in src]
        print("  导航入口：%s" % ("OK" if not missing else "缺 " + "、".join(missing)))
        if missing:
            problems.append("%s 缺少导航入口：%s" % (fname, "、".join(missing)))

        if fname == "index.html":
            data_id = "index-data"
        elif fname == "wrongbook.html":
            data_id = "wb-data"
        else:
            data_id = "kp-data"
        m = re.search(r'<script id="%s" type="application/json">(.*?)</script>' % data_id, src, re.S)
        if not m:
            problems.append("%s 找不到 %s 块" % (fname, data_id))
            print("  数据块：缺失")
            continue
        data = json.loads(m.group(1))
        if fname == "index.html":
            print("  索引页数据：OK（%d 个知识点）" % len(data.get("pages", [])))
        elif fname == "wrongbook.html":
            nq = sum(len(p.get("quiz", [])) for p in data.get("pages", []))
            print("  错题本数据：OK（%d 个页面 / %d 题）" % (len(data.get("pages", [])), nq))
        else:
            print("   KP JSON：OK（id=%s，%d 区块 / %d 题 / %d 卡）"
                  % (data["id"], len(data["sections"]),
                     len(data.get("quiz", [])), len(data.get("flashcards", []))))

        if fname == "wrongbook.html":
            guard = ("window.katex" in src) and ("renderMathInElement" in src)
            print("  KaTeX 容错：%s" % ("OK" if guard else "缺失"))
            if not guard:
                problems.append("%s 缺少 KaTeX 容错" % fname)
        elif fname != "index.html":
            guard = ("typeof window.katex" in src) and ("boot(" in src)
            print("  KaTeX 检测与模块隔离：%s" % ("OK" if guard else "缺失"))
            if not guard:
                problems.append("%s 缺少容错保护" % fname)

        if node:
            scripts = re.findall(r"<script>(.*?)</script>", src, re.S)
            chk = os.path.join(tmpdir, "_node_check.js")
            if scripts:
                open(chk, "w", encoding="utf-8").write(scripts[-1])
                r = subprocess.run([node, "--check", chk], capture_output=True, text=True)
                print("  内联 JS 语法：%s" % ("OK" if r.returncode == 0 else "失败"))
                if r.returncode != 0:
                    problems.append("%s JS 语法错误：%s" % (fname, r.stderr[:300]))
                    continue
            os.path.exists(chk) and os.remove(chk)

            # 真正执行一遍可视化表达式
            for sec in data.get("sections", []):
                if sec.get("type") != "visual":
                    continue
                viz = sec.get("viz", "function-plot")
                params = sec.get("params", [])
                P = json.dumps({p["key"]: (p.get("value") if p.get("value") is not None else p["min"])
                                for p in params})
                if viz == "custom":
                    print("  可视化：custom（跳过求值检查）")
                    continue
                if viz == "parametric":
                    xr = sec.get("tRange", [0, 6.283185307])
                    cases = [(s.get("xt", "0"), s.get("yt", "0")) for s in sec.get("series", [])]
                    cases = [(a, b) for a, b in cases]
                else:
                    xr = sec.get("xRange", [-5, 5])
                    cases = [(s.get("expr", "0"), None) for s in sec.get("series", [])]

                x0, span = float(xr[0]), float(xr[1]) - float(xr[0])
                varname = "t" if viz == "parametric" else "x"
                runner = os.path.join(tmpdir, "_node_eval.js")
                for expr, second in cases:
                    for e in [expr, second]:
                        if e is None:
                            continue
                        body = HELPERS_JS + "\n" + (sec.get("helpers") or "") + "\n"
                        body += "var P=%s;\nvar samples=[];\n" % P
                        body += ("for(var i=0;i<=40;i++){var %s=(%r)+(%r)*i/40;var p=P;"
                                 "try{samples.push((%s));}catch(err){console.log('THROW '+err.message);process.exit(3);}}\n"
                                 % (varname, x0, span, e))
                        body += ("var fin=samples.filter(function(v){return typeof v==='number'&&isFinite(v);});"
                                 "console.log('N='+samples.length+' BAD='+(samples.length-fin.length)"
                                 "+' RANGE='+Math.min.apply(null,fin).toFixed(3)+'~'+Math.max.apply(null,fin).toFixed(3));\n")
                        open(runner, "w", encoding="utf-8").write(body)
                        r = subprocess.run([node, runner], capture_output=True, text=True)
                        line = (r.stdout or r.stderr).strip().splitlines()
                        line = line[0] if line else "无输出"
                        okflag = "BAD=0" in line
                        print("  表达式 %-30s -> %s %s" % (e[:30], line, "OK" if okflag else "需关注"))
                        if not okflag:
                            problems.append("%s 表达式 %s 求值异常：%s" % (fname, e, line))
                os.path.exists(runner) and os.remove(runner)

            if fname == "wrongbook.html":
                checked = 0
                for p in data.get("pages", []):
                    for i, q in enumerate(p.get("quiz", [])):
                        checked += 1
                        if q.get("type") == "fill":
                            if not q.get("answer"):
                                problems.append("%s %s 第 %d 题填空题缺答案" % (fname, p.get("id"), i + 1))
                        else:
                            a = q.get("answer")
                            if not isinstance(a, int) or a < 0 or a >= len(q.get("options", [])):
                                problems.append("%s %s 第 %d 题答案下标越界" % (fname, p.get("id"), i + 1))
                print("  题目答案下标：OK（%d 题）\n" % checked)
            else:
                for i, q in enumerate(data.get("quiz", [])):
                    if q.get("type") == "fill":
                        if not q.get("answer"):
                            problems.append("%s 第 %d 题填空题缺答案" % (fname, i + 1))
                    else:
                        a = q.get("answer")
                        if not isinstance(a, int) or a < 0 or a >= len(q.get("options", [])):
                            problems.append("%s 第 %d 题答案下标越界" % (fname, i + 1))
                print("  题目答案下标：OK\n")
        else:
            print("  跳过 Node 检查（未找到 node.exe）\n")

    print("=" * 56)
    if problems:
        print("发现 %d 个问题：" % len(problems))
        for p in problems:
            print("  -", p)
        sys.exit(1)
    print("全部检查通过")


if __name__ == "__main__":
    main()
