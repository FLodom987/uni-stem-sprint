# -*- coding: utf-8 -*-
"""3.0 骨架生成器：从 2.1.3 备份精确抽取逻辑层与 DOM 骨架。

用法（在交付根目录运行）：
    python tools/scaffold.py

它只生成/覆盖下面三个派生文件，不碰任何手写文档：
    assets/app.js          逻辑层（从 template.html 主 <script> 抽取，切除角色层）
    assets/skeleton.html   DOM 骨架（占位符化）
    assets/theme.css       功能基线样式（前端可整体替换）

源固定为本交付包内 backup/ 下的 2.1.3 快照，保证可离线复现。
每一步都带断言，源结构一变就报错停止，不静默产出坏文件。
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(os.path.dirname(ROOT), "backup", "uni-stem-study-page-2.1.3-20261207",
                   "assets", "template.html")
OUT = os.path.join(ROOT, "assets")


def need(cond, msg):
    if not cond:
        print("[ABORT] " + msg, file=sys.stderr)
        sys.exit(2)


def cut(text, start_marker, end_marker, label):
    """删除 [start_marker, end_marker) 区间，保留 end_marker。"""
    i = text.find(start_marker)
    need(i >= 0, "找不到起点: " + label)
    j = text.find(end_marker, i)
    need(j >= 0, "找不到终点: " + label)
    return text[:i] + text[j:]


src = open(SRC, "r", encoding="utf-8").read()

# ---------- 1. 抽取主 <script> 逻辑块 ----------
m = re.search(r"<script>\s*\n\(function \(\).*?\n</script>", src, re.S)
need(m is not None, "template.html 主 <script> 块")
js = m.group(0)
js = js[len("<script>"):-len("</script>")].strip("\n")

# 切除角色层（第 2 节整段）
js = cut(js,
         "  /* ========== 2. 陪学角色（内联 SVG，无外部图片） ========== */",
         "  /* ========== 3. 进度存储", "角色层整段")
# 切除页头里的角色立绘分支（end_marker 已含 boot 的收尾 `});`，无需补回）
js = cut(js, "    if (CHAR_ON) {", "  });\n\n  /* ========== 5. 正文区块", "页头角色分支")
# 切除 case 'char'
js = cut(js, "      case 'char':", "      case 'list':", "char 区块分支")
# 切除答题反馈的角色演出
js = js.replace("        ameSay(ok ? 'right' : 'wrong', ok ? LINES.right : LINES.wrong);\n", "")

for banned in ["ameSvg", "ameSay", "portrait(", "CHAR_ON", "CNAME", "DEFAULT_LINES", "LINES."]:
    need(banned not in js, "角色残留未清干净: " + banned)
need("case 'char'" not in js, "char 分支仍在")
need(js.count("boot(") >= 6, "boot 模块隔离数量异常")

# 唯一一处相对 2.1.3 的逻辑改动：曲线默认色改读 CSS 变量。
# s.color 显式给定时行为完全不变，向后兼容旧 JSON。
resolve = """  /* 3.0: 曲线/坐标轴颜色可由 theme.css 的 --viz-* 变量驱动；
     显式写在 JSON 里的 s.color 优先级最高，旧内容行为不变。 */
  var VIZC = (function () {
    function v(n, fb) {
      try {
        var x = getComputedStyle(document.documentElement).getPropertyValue(n).trim();
        return x || fb;
      } catch (e) { return fb; }
    }
    return {
      c1: v('--viz-1', '#4A6FA5'), c2: v('--viz-2', '#3E8E8A'),
      c3: v('--viz-3', '#E8833A'), c4: v('--viz-4', '#5B6B7C'),
      grid: v('--viz-grid', '#EDE9E2'), axis: v('--viz-axis', '#A9B4C2'),
      tick: v('--viz-tick', '#7A8796'), err: v('--viz-error', '#DC2626')
    };
  })();
  function pickColor(explicit, fb) { return explicit || fb || VIZC.c1; }

"""
js = js.replace("  /* ========== 1. 工具 ========== */\n",
                "  /* ========== 1. 工具 ========== */\n" + resolve, 1)
js = js.replace("s.color || '#4A6FA5'", "pickColor(s.color, VIZC.c1)")
js = js.replace("s.color || '#3E8E8A'", "pickColor(s.color, VIZC.c2)")
js = js.replace("sec.color || '#5B6B7C'", "pickColor(sec.color, VIZC.c4)")
js = js.replace("ctx.strokeStyle = '#EDE9E2';", "ctx.strokeStyle = VIZC.grid;")
js = js.replace("ctx.strokeStyle = '#A9B4C2';", "ctx.strokeStyle = VIZC.axis;")
js = js.replace("ctx.fillStyle = '#7A8796';", "ctx.fillStyle = VIZC.tick;")
js = js.replace("ctx.fillStyle = '#DC2626';", "ctx.fillStyle = VIZC.err;")
need("pickColor(s.color" in js, "配色注入未生效")

open(os.path.join(OUT, "app.js"), "w", encoding="utf-8", newline="\n").write(js)
print("app.js        %d chars" % len(js))

# ---------- 2. DOM 骨架 ----------
head_pat = re.compile(r"^.*?<style>.*?</style>", re.S)
hm = head_pat.match(src)
need(hm is not None, "head/style 段")
head = src[:hm.end()]
head = head[:head.find("<style>")] + "<style>\n__STYLE__\n</style>"

body_start = src.find("</head>")
body_end = src.find('<script id="kp-data"')
need(body_start > 0 and body_end > body_start, "body 段边界")
body = src[body_start:body_end]
body = body.replace('      <div class="hero-pe" id="hd-pe"></div>\n', "")
need('hd-pe' not in body, "角色立绘容器仍在 DOM 骨架")
need('__KP_TITLE__' in body, "标题占位符丢失")

tail = ('<script id="kp-data" type="application/json">__KP_JSON__</script>\n'
        '<script src="{{KATEX_BASE}}/katex.min.js"></script>\n'
        '<script src="{{KATEX_BASE}}/contrib/auto-render.min.js"></script>\n'
        '<script>\n__APP_JS__\n</script>\n</body>\n</html>\n')

skel = head + body + tail
need(skel.count("{{KATEX_BASE}}") == 3, "KATEX_BASE 占位符数量异常")
need("__STYLE__" in skel and "__APP_JS__" in skel and "__KP_JSON__" in skel, "注入占位符缺失")
open(os.path.join(OUT, "skeleton.html"), "w", encoding="utf-8", newline="\n").write(skel)
print("skeleton.html %d chars" % len(skel))

# ---------- 3. 功能基线样式 ----------
# 这是「保证组件不散架」的最小基线，不含任何视觉设计主张。
# 前端应整体替换本文件；契约见 references/component-contract.md。
css = """/* 3.0 功能基线样式 — 前端可整体替换本文件
   只保证结构正确、组件不散架、状态可辨认，不含视觉设计。
   必兑现的 DOM 钩子与状态 class 见 references/component-contract.md。
   所有颜色收敛到 :root 变量，改主题只改这一段。 */
:root{
  --bg:#F7F7F5; --surface:#FFFFFF; --surface-2:#F1F1EE;
  --ink:#1F2328; --ink-2:#5A616B; --line:#DDDCD7;
  --brand:#2F5D8C; --brand-soft:#EAF0F7;
  --ok:#0F8A5F; --ok-soft:#E8F5EF;
  --bad:#C0392B; --bad-soft:#FBEEEC;
  --warn:#9A6708; --warn-soft:#FBF3E2;
  --viz-1:#2F5D8C; --viz-2:#2E8C84; --viz-3:#D9742B; --viz-4:#6B7480;
  --viz-grid:#E7E6E1; --viz-axis:#A8AEB6; --viz-tick:#6B7480; --viz-error:#C0392B;
  --radius:12px; --radius-sm:8px;
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
  font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;
  font-size:15px;line-height:1.8;-webkit-font-smoothing:antialiased}
.wrap{max-width:880px;margin:0 auto;padding:0 20px 80px}

/* 顶栏 / 进度 */
.bar{position:sticky;top:0;z-index:30;background:var(--bg);border-bottom:1px solid var(--line)}
.bar-in{max-width:880px;margin:0 auto;padding:10px 20px;display:flex;align-items:center;gap:14px;flex-wrap:wrap}
.bar-title{font-weight:500;font-size:14px;color:var(--ink);text-decoration:none;white-space:nowrap;
  max-width:42%;overflow:hidden;text-overflow:ellipsis}
.bar-track{flex:1;min-width:90px;height:6px;background:var(--line);border-radius:99px;overflow:hidden}
.bar-fill{height:100%;width:0;background:var(--brand);border-radius:99px;transition:width .3s}
.bar-stat{font-size:12.5px;color:var(--ink-2);white-space:nowrap}

/* 页头 */
header.hd{padding:30px 0 6px}
.hero{display:flex;gap:22px;align-items:flex-start}
.hero-txt{flex:1;min-width:0}
.course{display:inline-block;font-size:12.5px;color:var(--brand);background:var(--brand-soft);
  padding:3px 11px;border-radius:99px;margin-bottom:12px;border:1px solid var(--line)}
h1{font-size:27px;line-height:1.35;margin:0 0 10px;font-weight:500;letter-spacing:-.3px;
  border-left:4px solid var(--brand);padding-left:14px}
.one-liner{font-size:16px;color:var(--ink-2);margin:0 0 12px;line-height:1.7}
.prereq{font-size:13px;color:var(--ink-2);border-left:2px solid var(--line);padding-left:12px;margin:0}

/* 卡片与正文 */
section.card{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);
  padding:20px 22px;margin:18px 0}
section.card.plain{background:transparent;border:none;padding:0}
.card h2{font-size:16.5px;margin:0 0 12px;font-weight:500;display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.card h2 .tag,.tag{font-size:11.5px;font-weight:400;color:var(--ink-2);background:var(--surface-2);
  border:1px solid var(--line);padding:2px 9px;border-radius:99px}
p{margin:0 0 11px}p:last-child{margin-bottom:0}
ul,ol{margin:0 0 11px;padding-left:22px}
li{margin:5px 0}
code{font-family:"SFMono-Regular",Consolas,"Liberation Mono",monospace;font-size:13px;
  background:var(--surface-2);border:1px solid var(--line);padding:1px 5px;border-radius:4px}
pre{background:var(--surface-2);border:1px solid var(--line);padding:12px 14px;border-radius:var(--radius-sm);
  overflow-x:auto;margin:0 0 11px}
pre code{background:none;border:none;padding:0}
blockquote{margin:0 0 11px;padding:8px 14px;border-left:3px solid var(--brand);
  color:var(--ink-2);background:var(--brand-soft);border-radius:0 8px 8px 0}

/* 公式 / 符号表 */
.formula{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius-sm);
  padding:18px 14px;text-align:center;overflow-x:auto;overflow-y:hidden}
.formula .katex-display{margin:0}
.fnote{font-size:13.5px;color:var(--ink-2);margin-top:11px;text-align:left}
.tblwrap{overflow-x:auto;margin-top:8px}
table.sym{width:100%;border-collapse:collapse;font-size:14px}
table.sym th{text-align:left;font-size:12.5px;font-weight:500;color:var(--ink-2);
  background:var(--surface-2);padding:8px 12px;border-bottom:1px solid var(--line);white-space:nowrap}
table.sym td{padding:9px 12px;border-bottom:1px solid var(--line);vertical-align:top;line-height:1.7}
table.sym tr:last-child td{border-bottom:none}
table.sym td.s{white-space:nowrap;font-weight:500;color:var(--brand)}
table.sym td.u{color:var(--ink-2);white-space:nowrap;font-size:13px}

/* 类比 / 旁白 / 提示 */
.analogy{border-left:4px solid var(--viz-3);background:var(--surface);
  border-radius:4px var(--radius) var(--radius) 4px;padding:14px 18px;margin:18px 0}
.analogy .ah,.aside .ah{font-weight:500;font-size:13px;color:var(--ink-2);margin-bottom:6px}
.analogy p:last-child{margin-bottom:0}
.aside{border-left:2px dashed var(--line);padding:2px 0 2px 16px;margin:14px 0;
  color:var(--ink-2);font-size:14px;line-height:1.75}
.callout{border-radius:var(--radius-sm);padding:12px 16px;margin:16px 0;font-size:14.5px}
.callout .ct{font-weight:500;font-size:12.5px;margin-bottom:5px;display:block}
.callout p:last-child{margin-bottom:0}
.callout.tip{background:var(--ok-soft);border:1px solid var(--ok)}.callout.tip .ct{color:var(--ok)}
.callout.warn{background:var(--warn-soft);border:1px solid var(--warn)}.callout.warn .ct{color:var(--warn)}
.callout.trap{background:var(--bad-soft);border:1px solid var(--bad)}.callout.trap .ct{color:var(--bad)}

/* 可视化 */
.viz-head{display:flex;justify-content:space-between;align-items:baseline;gap:10px;flex-wrap:wrap;margin-bottom:14px}
.viz-title{font-size:16.5px;font-weight:500;margin:0}
canvas{width:100%;height:auto;display:block;background:var(--surface);border:1px solid var(--line);
  border-radius:var(--radius-sm);touch-action:none}
.ctrls{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin:14px 0 0}
.ctrl{background:var(--surface-2);border:1px solid var(--line);border-radius:var(--radius-sm);padding:10px 12px}
.ctrl-top{display:flex;justify-content:space-between;align-items:baseline;font-size:13px;gap:8px}
.ctrl-val{font-variant-numeric:tabular-nums;font-weight:500;color:var(--brand);font-size:13.5px}
input[type=range]{width:100%;margin:8px 0 0;accent-color:var(--brand)}
.legend{display:flex;gap:14px;flex-wrap:wrap;margin-top:12px;font-size:12.5px;color:var(--ink-2)}
.legend i{display:inline-block;width:16px;height:3px;border-radius:2px;margin-right:5px;vertical-align:middle}
.viz-note{font-size:13.5px;color:var(--ink-2);margin-top:12px}

/* 自测 */
.q{padding:18px 0;border-top:1px solid var(--line)}
.q:first-of-type{border-top:none;padding-top:4px}
.q-text{margin-bottom:11px}
.opts{display:flex;flex-direction:column;gap:8px}
.opt{text-align:left;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius-sm);
  padding:10px 14px;font:inherit;font-size:14.5px;cursor:pointer;transition:border-color .15s,background .15s;
  color:var(--ink);line-height:1.65}
.opt:hover:not(:disabled){border-color:var(--brand);background:var(--brand-soft)}
.opt:disabled{cursor:default}
.opt.right{border-color:var(--ok);background:var(--ok-soft)}
.opt.wrong{border-color:var(--bad);background:var(--bad-soft)}
.opt.dim{opacity:.55}
.fill-row{display:flex;gap:8px;flex-wrap:wrap}
input[type=text]{flex:1;min-width:180px;border:1px solid var(--line);border-radius:var(--radius-sm);
  padding:9px 12px;font:inherit;font-size:14.5px;color:var(--ink);background:var(--surface)}
input[type=text]:focus{outline:none;border-color:var(--brand)}
.btn{background:var(--brand);color:#fff;border:none;border-radius:var(--radius-sm);
  padding:9px 16px;font:inherit;font-size:14px;cursor:pointer}
.btn.ghost{background:var(--surface);color:var(--ink);border:1px solid var(--line)}
.btn.sm{padding:5px 11px;font-size:13px}
.explain{margin-top:11px;padding:11px 15px;border-radius:var(--radius-sm);font-size:14px;line-height:1.75}
.explain.ok{background:var(--ok-soft);border:1px solid var(--ok)}
.explain.bad{background:var(--bad-soft);border:1px solid var(--bad)}
.explain .mine{font-size:13px;color:var(--ink-2)}

/* 闪卡 / 错题本 / 进度管理 */
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px}
.fc{cursor:pointer;min-width:0}
.fc-in{position:relative;display:grid}
.fc-f,.fc-b{grid-area:1/1;min-width:0;min-height:132px;border:1px solid var(--line);border-radius:var(--radius);
  padding:16px;display:flex;align-items:center;justify-content:center;background:var(--surface);
  transition:opacity .24s ease}
.fc-b{background:var(--surface-2);opacity:0;pointer-events:none}
.fc.flip .fc-f{opacity:0;pointer-events:none}
.fc.flip .fc-b{opacity:1;pointer-events:auto}
.fc-c{width:100%;min-width:0;text-align:center;font-size:14.5px;line-height:1.75;overflow-wrap:break-word}
.fc-c .katex{max-width:100%}
.fc-c .katex-display{margin:.3em 0}
.fc-btns{display:flex;gap:8px;margin-top:9px;justify-content:center}
.known-box{border:1px dashed var(--line);border-radius:var(--radius-sm);
  padding:15px;margin-top:4px;font-size:14px;color:var(--ink-2);text-align:center}
.row-btns{display:flex;gap:8px;flex-wrap:wrap;margin-top:14px}
.fail{background:var(--bad-soft);border:1px solid var(--bad);color:var(--bad);border-radius:var(--radius-sm);
  padding:11px 15px;font-size:13.5px;margin:10px 0}
.warn-tip{background:var(--warn-soft);border:1px solid var(--warn);color:var(--warn);border-radius:var(--radius-sm);
  padding:9px 14px;font-size:13px;margin:10px 0}
.badge{display:inline-block;background:var(--ok-soft);color:var(--ok);border:1px solid var(--ok);
  border-radius:99px;padding:2px 10px;font-size:12.5px}
.io{width:100%;min-height:100px;font-family:monospace;font-size:12px;border:1px solid var(--line);
  border-radius:var(--radius-sm);padding:10px;margin-top:10px;color:var(--ink);background:var(--surface)}

footer{margin-top:34px;padding-top:18px;border-top:1px solid var(--line);
  font-size:12.5px;color:var(--ink-2);display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap}

@media (prefers-reduced-motion: no-preference){
  @keyframes kpPop{0%{transform:scale(.94)}60%{transform:scale(1.025)}100%{transform:scale(1)}}
  .pop{animation:kpPop .35s ease-out}
}
@media (max-width:700px){
  .hero{flex-direction:column;gap:14px}
  h1{font-size:23px}
  .wrap{padding:0 15px 60px}
  .bar-in{padding:9px 15px}
  section.card{padding:17px 16px}
}
@media print{.bar{position:static}.btn,.ctrl{display:none}
  body{background:#fff}section.card{break-inside:avoid}}
"""
open(os.path.join(OUT, "theme.css"), "w", encoding="utf-8", newline="\n").write(css)
print("theme.css     %d chars" % len(css))
print("SCAFFOLD_OK")
