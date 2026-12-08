# -*- coding: utf-8 -*-
"""生成「物理量速查表」单页（符号 / 单位 / 物理含义），可搜索、可打印。

用法：
    python scripts/symbols.py --data symbols.json --out study-pages/symbols.html

数据格式（JSON）：
    {
      "title":     "物理量的符号、单位与物理含义",
      "pageTitle": "磁性物理 · 物理量速查表",
      "course":    "磁性物理 · 第一章 + 第二章",
      "lead":      "引言，可用 __TOTAL__ / __NGROUP__ 占位",
      "footnote":  "页脚提醒，可含 $...$",
      "groups": [
        {"title": "一、…", "note": "一句话说明", "tail": "可选，表格下方的 $$$$ 公式",
         "rows": [["$\\mathbf{H}$", "磁场强度", "A/m", "含义，可含 $...$"], …]}
      ]
    }

输出依赖同目录下的 vendor/katex/（由 build.py 一并复制）。
"""
import argparse
import io
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DATA = os.path.join(os.path.dirname(HERE), "examples", "symbols-demo.json")


def build(data):
    secs = []
    total = 0
    for g in data["groups"]:
        body = []
        for sym, name, unit, meaning in g["rows"]:
            body.append(
                '<tr><td class="s">%s</td><td class="n">%s</td>'
                '<td class="u">%s</td><td class="m">%s</td></tr>'
                % (sym, name, unit, meaning)
            )
            total += 1
        sec = (
            '<section class="grp">\n<h2>%s</h2>\n<p class="gnote">%s</p>\n'
            '<div class="tw"><table><thead><tr><th>符号</th><th>名称</th>'
            '<th>单位</th><th>物理含义</th></tr></thead><tbody>\n%s\n</tbody></table></div>\n</section>'
            % (g["title"], g.get("note", ""), "\n".join(body))
        )
        if g.get("tail"):
            sec = sec.replace("</section>",
                              '<p class="gform">%s</p>\n</section>' % g["tail"])
        secs.append(sec)

    html = (TEMPLATE
            .replace("__BODY__", "\n".join(secs))
            .replace("__LEAD__", data.get("lead", ""))
            .replace("__TOTAL__", str(total))
            .replace("__NGROUP__", str(len(data["groups"])))
            .replace("__PAGE_TITLE__", data.get("pageTitle") or data["title"])
            .replace("__COURSE__", data.get("course", ""))
            .replace("__H1__", data["title"])
            .replace("__FOOTNOTE__", data.get("footnote", "")))
    return html, total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=DEFAULT_DATA, help="JSON 数据文件")
    ap.add_argument("--out", default="symbols.html", help="输出 HTML 路径")
    args = ap.parse_args()

    data = json.load(io.open(args.data, encoding="utf-8"))
    html, total = build(data)

    d = os.path.dirname(os.path.abspath(args.out))
    if d and not os.path.isdir(d):
        os.makedirs(d)
    io.open(args.out, "w", encoding="utf-8").write(html)
    print("wrote %s (%d 条 / %d 组 / %.1f KB)"
          % (args.out, total, len(data["groups"]), len(html.encode("utf-8")) / 1024))


TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>__PAGE_TITLE__</title>
<link rel="stylesheet" href="vendor/katex/katex.min.css">
<style>
:root{--rain:#4A6FA5;--rain-soft:#ECF1F8;--cream:#F8F6F1;--card:#fff;--surface:#FDFCF9;
--ink:#22303F;--ink-soft:#5B6B7C;--line:#E4E0D8;--glow:#E8833A;--glow-soft:#FDF2E7;
--radius:16px}
*{box-sizing:border-box}
body{margin:0;background:var(--cream);color:var(--ink);font-size:15px;line-height:1.8;
  font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif}
.wrap{max-width:920px;margin:0 auto;padding:0 20px 90px}

.bar{position:sticky;top:0;z-index:40;background:rgba(248,246,241,.96);backdrop-filter:blur(10px);
  border-bottom:1px solid var(--line)}
.bar-in{max-width:920px;margin:0 auto;padding:9px 20px;display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.back{font-weight:600;font-size:14px;color:var(--ink);text-decoration:none;white-space:nowrap}
.back:hover{color:var(--rain)}
#q{flex:1;min-width:150px;font:inherit;font-size:13.5px;padding:6px 12px;border-radius:9px;
  border:1px solid var(--line);background:var(--card);color:var(--ink);outline:none}
#q:focus{border-color:#B9CBE3;box-shadow:0 0 0 3px rgba(74,111,165,.08)}
.btn{font:inherit;font-size:13px;padding:5px 12px;border-radius:8px;border:1px solid var(--line);
  background:var(--card);color:var(--ink);cursor:pointer;white-space:nowrap}
.btn:hover{border-color:#C9D6E6;background:#F7FAFD}
.hit{font-size:12.5px;color:var(--ink-soft);white-space:nowrap;min-width:56px;text-align:right}
.hit b{color:var(--rain)}

header.hd{padding:34px 0 6px}
.course{display:inline-block;font-size:12.5px;color:var(--rain);background:var(--rain-soft);
  border:1px solid #D7E3F1;padding:3px 11px;border-radius:99px;margin-bottom:12px}
h1{font-size:28px;line-height:1.35;margin:0 0 10px;font-weight:600;letter-spacing:-.3px;
  border-left:4px solid var(--rain);padding-left:14px}
.lead{font-size:15.5px;color:var(--ink-soft);margin:0 0 18px}
.lead b{color:var(--ink);font-weight:600}

.grp{margin:34px 0 0}
.grp h2{font-size:17px;margin:0 0 4px;font-weight:600;padding-bottom:7px;
  border-bottom:2px solid var(--rain);display:inline-block;padding-right:4px}
.gnote{font-size:13.5px;color:var(--ink-soft);margin:8px 0 12px}
.gform{margin:12px 0 0;padding:11px 18px;background:var(--card);border:1px solid var(--line);
  border-left:3px solid var(--rain);border-radius:10px;font-size:14px;color:var(--ink-soft);overflow-x:auto}
.tw{overflow-x:auto;-webkit-overflow-scrolling:touch;border:1px solid var(--line);
  border-radius:var(--radius);background:var(--card);box-shadow:0 1px 3px rgba(34,48,63,.04)}
table{width:100%;border-collapse:collapse;font-size:13.8px}
thead th{text-align:left;font-size:12px;font-weight:600;color:var(--ink-soft);letter-spacing:.06em;
  background:var(--surface);padding:9px 13px;border-bottom:1px solid var(--line);white-space:nowrap}
tbody td{padding:10px 13px;border-bottom:1px solid #EFECE5;vertical-align:top}
tbody tr:last-child td{border-bottom:none}
tbody tr:hover{background:#FBFAF7}
td.s{width:120px;font-size:15px;color:var(--rain);font-weight:600;white-space:nowrap}
td.s .katex{font-size:1.02em}
td.n{width:136px;font-weight:600;color:var(--ink)}
td.u{width:126px;color:var(--ink-soft);font-size:13px;white-space:nowrap}
td.m{color:var(--ink-soft);line-height:1.75}
td.m .katex{font-size:.98em}
.katex-display{margin:.4em 0}

.empty{padding:40px 0;text-align:center;color:var(--ink-soft);font-size:14px;display:none}
footer.ft{margin-top:44px;padding-top:18px;border-top:1px solid var(--line);
  font-size:12.5px;color:var(--ink-soft);line-height:1.9}
footer.ft a{color:var(--rain)}
mark{background:#FDF2E7;color:#8A4B12;padding:0 1px;border-radius:2px}

@media (max-width:700px){
  .wrap{padding:0 13px 70px}
  h1{font-size:22px}
  td.s{width:86px}
  td.n{width:104px}
  td.u{width:96px;font-size:12.3px}
  table{font-size:13px}
  .hit{display:none}
}
@media print{
  body{background:#fff;font-size:11.5pt}
  .bar{display:none}
  .wrap{max-width:none;padding:0 8mm}
  header.hd{padding:0 0 4px}
  h1{font-size:18pt}
  .grp{margin:14px 0 0;break-inside:auto}
  .grp h2{font-size:12.5pt;border-bottom:1px solid #666}
  .tw{border:1px solid #ccc;box-shadow:none}
  tbody tr{break-inside:avoid}
  thead th{background:#f2f2f2}
  tbody td{padding:4px 7px}
  footer.ft{font-size:9.5pt}
  a{color:#000;text-decoration:none}
}
</style>
</head>
<body>
<div class="bar"><div class="bar-in">
  <a class="back" href="index.html">← 总览</a>
  <input id="q" type="search" placeholder="搜符号 / 名称 / 含义，如 退磁、磁导率、矫顽力" autocomplete="off">
  <span class="hit" id="hit"><b>__TOTAL__</b> 条</span>
  <button class="btn" id="btnPrint">打印</button>
</div></div>

<div class="wrap">
<header class="hd">
  <span class="course">__COURSE__</span>
  <h1>__H1__</h1>
  <p class="lead">__LEAD__</p>
</header>

__BODY__

<div class="empty" id="empty">没有匹配的条目，换个关键词试试。</div>

<footer class="ft">
  <p>__FOOTNOTE__</p>
  <p>想按知识点细看，回 <a href="index.html">总览页</a>；想练手，做 <a href="exam.html">押题卷 A</a>。</p>
</footer>
</div>

<script src="vendor/katex/katex.min.js"></script>
<script src="vendor/katex/contrib/auto-render.min.js"></script>
<script>
(function(){
  'use strict';
  var DELIMS=[{left:'$$',right:'$$',display:true},{left:'$',right:'$',display:false}];
  function math(node){
    if(typeof window.katex!=='undefined' && typeof window.renderMathInElement==='function'){
      try{ window.renderMathInElement(node,{delimiters:DELIMS,throwOnError:false}); }catch(e){}
    }
  }
  var rows=[].slice.call(document.querySelectorAll('tbody tr'));
  var secs=[].slice.call(document.querySelectorAll('section.grp'));
  // 渲染后再取文本会混入 KaTeX 的 <annotation>，所以用 data 句柄留一份纯文本
  rows.forEach(function(r){
    r.__k=r.textContent.toLowerCase().replace(/\s+/g,' ');
  });
  math(document.body);

  var q=document.getElementById('q'), hit=document.getElementById('hit'),
      empty=document.getElementById('empty'), total=rows.length;

  function filt(){
    var kw=q.value.trim().toLowerCase();
    if(!kw){
      rows.forEach(function(r){ r.style.display=''; });
      secs.forEach(function(s){ s.style.display=''; });
      empty.style.display='none';
      hit.innerHTML='<b>'+total+'</b> 条';
      return;
    }
    var n=0;
    rows.forEach(function(r){
      var ok=r.__k.indexOf(kw)>=0;
      r.style.display=ok?'':'none';
      if(ok) n++;
    });
    secs.forEach(function(s){
      var vis=s.querySelectorAll('tbody tr:not([style*="none"])').length;
      s.style.display=vis?'':'none';
    });
    empty.style.display=n?'none':'block';
    hit.innerHTML='<b>'+n+'</b> 条';
  }
  q.addEventListener('input',filt);
  q.addEventListener('keydown',function(e){ if(e.key==='Escape'){ q.value=''; filt(); } });
  document.getElementById('btnPrint').addEventListener('click',function(){ window.print(); });

  // 支持 #q=退磁 直接带筛选打开（file:// 下 location.search 不可靠，故优先用 hash）
  var m=(location.hash||'').match(/q=([^&]*)/) || (location.search||'').match(/[?&]q=([^&]*)/);
  if(m){ q.value=decodeURIComponent(m[1].replace(/\+/g,' ')); filt(); }

  // / 键聚焦搜索
  document.addEventListener('keydown',function(e){
    if(e.key==='/' && document.activeElement!==q){ e.preventDefault(); q.focus(); }
  });
})();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
