(function () {
  'use strict';

  /* ========== 0. 载入 KP 数据 ========== */
  var KP;
  try {
    KP = JSON.parse(document.getElementById('kp-data').textContent);
  } catch (e) {
    document.getElementById('app').innerHTML =
      '<div class="fail">知识点数据解析失败：' + String(e) + '</div>';
    return;
  }

  /* ========== 1. 工具 ========== */
  /* 3.0: 曲线/坐标轴颜色可由 theme.css 的 --viz-* 变量驱动；
     显式写在 JSON 里的 s.color 优先级最高，旧内容行为不变。 */
  var VIZC = (function () {
    function v(n, fb) {
      try {
        var x = getComputedStyle(document.documentElement).getPropertyValue(n).trim();
        return x || fb;
      } catch (e) { return fb; }
    }
    var o = {
      c1: v('--viz-1', '#4A6FA5'), c2: v('--viz-2', '#3E8E8A'),
      c3: v('--viz-3', '#E8833A'), c4: v('--viz-4', '#5B6B7C'),
      grid: v('--viz-grid', '#EDE9E2'), axis: v('--viz-axis', '#A9B4C2'),
      tick: v('--viz-tick', '#7A8796'), err: v('--viz-error', '#DC2626')
    };
    /* 切换深浅主题后重读变量；某个变量缺失时回落到默认值，不留旧主题色 */
    o.refresh = function () {
      o.c1 = v('--viz-1', '#4A6FA5'); o.c2 = v('--viz-2', '#3E8E8A');
      o.c3 = v('--viz-3', '#E8833A'); o.c4 = v('--viz-4', '#5B6B7C');
      o.grid = v('--viz-grid', '#EDE9E2'); o.axis = v('--viz-axis', '#A9B4C2');
      o.tick = v('--viz-tick', '#7A8796'); o.err = v('--viz-error', '#DC2626');
      return o;
    };
    return o;
  })();
  function pickColor(explicit, fb) { return explicit || fb || VIZC.c1; }

  var HAS_KATEX = (typeof window.katex !== 'undefined') &&
                  (typeof window.renderMathInElement === 'function');

  function el(tag, cls, html) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (html != null) n.innerHTML = html;
    return n;
  }
  function esc(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }
  function inline(s) {
    return esc(s)
      .replace(/`([^`]+)`/g, '<code>$1</code>')
      .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
  }
  function md(s) {
    var blocks = String(s == null ? '' : s).split(/\n{2,}/), out = [];
    for (var i = 0; i < blocks.length; i++) {
      var raw = blocks[i].trim();
      if (!raw) continue;
      var lines = raw.split('\n').map(function (l) { return l.trim(); })
                     .filter(function (l) { return l.length; });
      if (lines.every(function (l) { return /^[-*]\s+/.test(l); })) {
        out.push('<ul>' + lines.map(function (l) {
          return '<li>' + inline(l.replace(/^[-*]\s+/, '')) + '</li>'; }).join('') + '</ul>');
      } else if (lines.every(function (l) { return /^\d+\.\s+/.test(l); })) {
        out.push('<ol>' + lines.map(function (l) {
          return '<li>' + inline(l.replace(/^\d+\.\s+/, '')) + '</li>'; }).join('') + '</ol>');
      } else if (/^(&gt;|>)\s?/.test(lines[0])) {
        out.push('<blockquote>' + lines.map(function (l) {
          return inline(l.replace(/^(&gt;|>)\s?/, '')); }).join('<br>') + '</blockquote>');
      } else {
        out.push('<p>' + lines.map(inline).join('<br>') + '</p>');
      }
    }
    return out.join('');
  }
  function math(node) {
    if (!HAS_KATEX) return;
    try {
      window.renderMathInElement(node, {
        delimiters: [
          { left: '$$', right: '$$', display: true },
          { left: '$', right: '$', display: false }
        ],
        throwOnError: false
      });
    } catch (e) { /* 单块公式失败不影响其余内容 */ }
  }
  /* 无 KaTeX 时把数学源码降级为等宽文本展示，信息不丢失 */
  function mathFallback(root) {
    if (HAS_KATEX) return;
    var t = root.textContent || '';
    if (t.indexOf('$') > -1) root.innerHTML = '<code>' + esc(t) + '</code>';
  }
  function boot(name, fn) {
    try { fn(); } catch (e) {
      var w = el('div', 'fail', '「' + name + '」模块初始化失败，页面其余部分仍可使用。' +
        '<br><code>' + esc(e && e.message || e) + '</code>');
      document.getElementById('app').appendChild(w);
    }
  }

  /* ========== 3. 进度存储（localStorage 不可用时降级为内存） ========== */
  var Store = (function () {
    var key = 'kp:' + KP.id + ':progress';
    var base = { answered: {}, wrong: [], cards: {}, visits: 0, lastOpen: null };
    var ok = true, data = base;
    try {
      var raw = window.localStorage.getItem(key);
      if (raw) { var p = JSON.parse(raw); for (var k in base) if (k in p) data[k] = p[k]; }
      data.visits = (data.visits || 0) + 1;
      data.lastOpen = new Date().toISOString();
      window.localStorage.setItem(key, JSON.stringify(data));
    } catch (e) { ok = false; }
    function save() { if (!ok) return; try { window.localStorage.setItem(key, JSON.stringify(data)); } catch (e2) {} }
    return {
      data: data,
      available: function () { return ok; },
      save: save,
      reset: function () {
        data = { answered: {}, wrong: [], cards: {}, visits: data.visits, lastOpen: null };
        save();
      },
      exportText: function () { return JSON.stringify({ version: 1, id: KP.id, data: data }); },
      importText: function (txt) {
        var p = JSON.parse(txt);
        if (!p || p.id !== KP.id) throw new Error('数据不属于本页（id=' + KP.id + '）');
        for (var k in base) if (k in p.data) data[k] = p.data[k];
        save();
      }
    };
  })();

  if (!Store.available()) {
    document.getElementById('warn-slot').appendChild(
      el('div', 'warn-tip', '当前环境无法写入本地存储（常见于以文件路径打开的隐私模式），'
        + '本次错题与进度只在当前页面有效。可用页面底部的「导出进度」手动保存。'));
  }

  /* ========== 4. 页头 ========== */
  boot('页头', function () {
    document.getElementById('hd-course').textContent = KP.course || '';
    document.getElementById('hd-title').textContent = KP.title || '';
    document.getElementById('hd-line').innerHTML = inline(KP.oneLiner || '');
    if (KP.prereq && KP.prereq.length) {
      document.getElementById('hd-pre').textContent = '前置知识：' + KP.prereq.join(' · ');
    }
    document.getElementById('ft-info').textContent =
      (KP.course || '') + (KP.id ? ' · ' + KP.id : '');
    document.title = KP.title || document.title;

  });

  /* ========== 5. 正文区块 ========== */
  var app = document.getElementById('app');

  function renderSection(s) {
    var wrap;
    switch (s.type) {

      case 'text':
        wrap = el('section', 'card plain');
        wrap.innerHTML = md(s.md);
        break;

      case 'formula':
        wrap = el('section', 'card');
        wrap.appendChild(el('h2', null, esc(s.title || '核心公式')));
        var box = el('div', 'formula', '$$' + s.latex + '$$');
        wrap.appendChild(box);
        if (s.note) wrap.appendChild(el('div', 'fnote', md(s.note)));
        mathFallback(box);
        break;

      case 'symbols':
        wrap = el('section', 'card');
        wrap.appendChild(el('h2', null, esc(s.title || '符号拆解')));
        if (s.note) wrap.appendChild(el('div', 'fnote', md(s.note)));
        var rows = s.rows || [];
        var hasUnit = rows.some(function (r) { return r.unit; });
        var tw = el('div', 'tblwrap');
        var th = '<tr><th>符号</th><th>含义</th>' + (hasUnit ? '<th>单位 / 备注</th>' : '') + '</tr>';
        var tb = rows.map(function (r) {
          return '<tr><td class="s">' + inline(r.sym) + '</td><td>' + inline(r.meaning) + '</td>' +
                 (hasUnit ? '<td class="u">' + inline(r.unit || '') + '</td>' : '') + '</tr>';
        }).join('');
        tw.innerHTML = '<table class="sym"><thead>' + th + '</thead><tbody>' + tb + '</tbody></table>';
        wrap.appendChild(tw);
        break;

      case 'analogy':
        wrap = el('div', 'analogy');
        wrap.innerHTML = '<div class="ah">' + esc(s.title || '打个比方') + '</div>' + md(s.md);
        break;

      case 'aside':
        wrap = el('div', 'aside');
        wrap.innerHTML = (s.title ? '<span class="ah">' + esc(s.title) + '</span>' : '') + md(s.md);
        break;

      case 'list':
        wrap = el('section', 'card');
        if (s.title) wrap.appendChild(el('h2', null, esc(s.title)));
        var items = (s.items || []).map(function (t) { return '<li>' + inline(t) + '</li>'; }).join('');
        wrap.appendChild(el(s.ordered ? 'ol' : 'ul', null, items));
        break;

      case 'callout':
        var kinds = { tip: '提 示', warn: '提 醒', trap: '易错陷阱' };
        wrap = el('div', 'callout ' + (s.kind || 'tip'));
        wrap.innerHTML = '<span class="ct">' + (s.title || kinds[s.kind] || '提 示') + '</span>' + md(s.md);
        break;

      case 'code':
        wrap = el('section', 'card');
        if (s.title) wrap.appendChild(el('h2', null, esc(s.title)));
        wrap.appendChild(el('pre', null, '<code>' + esc(s.code) + '</code>'));
        if (s.note) wrap.appendChild(el('div', 'fnote', md(s.note)));
        break;

      default:
        wrap = el('section', 'card plain');
        wrap.innerHTML = md(s.md || JSON.stringify(s));
        break;
    }
    return wrap;
  }

  function renderSections() {
    (KP.sections || []).forEach(function (s, i) {
      if (s.type === 'visual') {
        /* 占位：可视化稍后由 drawVisual 填充，保证卡片留在 sections 指定的位置 */
        var slot = el('div', 'viz-slot');
        slot.setAttribute('data-viz', i);
        app.appendChild(slot);
        return;
      }
      var node = renderSection(s);
      if (!node) return;
      app.appendChild(node);
      math(node);
    });
  }
  boot('正文', renderSections);

  /* ========== 6. 可视化：滑块驱动 canvas ========== */
  var HELPERS = {
    fact: function (k) { var r = 1; for (var i = 2; i <= k; i++) r *= i; return r; },
    clamp: function (v, a, b) { return Math.min(b, Math.max(a, v)); },
    gamma: function (z) { // Stirling 近似的常用阶乘延拓（够用于演示）
      if (z < 0.5) return Math.PI / (Math.sin(Math.PI * z) * HELPERS.gamma(1 - z));
      z -= 1; var x = 0.99999999999980993;
      var c = [676.5203681218851, -1259.1392167224028, 771.32342877765313,
               -176.61502916214059, 12.507343278686905, -0.13857109526572012,
               9.9843695780195716e-6, 1.5056327351493116e-7];
      for (var i = 0; i < c.length; i++) x += c[i] / (z + i + 1);
      var t = z + 7.5;
      return Math.sqrt(2 * Math.PI) * Math.pow(t, z + 0.5) * Math.exp(-t) * x;
    }
  };

  function makeSeriesFn(expr, helpersSrc) {
    var body = (helpersSrc || '') +
      '\nreturn function evaluate(x, p, H){ return (' + expr + '); };';
    return new Function('H', body)(HELPERS);
  }

  function setupCanvas(cv) {
    var dpr = window.devicePixelRatio || 1;
    var cssW = cv.clientWidth || 720;
    var cssH = Math.round(cssW * 0.52);
    cv.width = Math.round(cssW * dpr);
    cv.height = Math.round(cssH * dpr);
    cv.style.height = cssH + 'px';
    var ctx = cv.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return { ctx: ctx, W: cssW, H: cssH };
  }
  function trimNum(v) {
    if (Math.abs(v) >= 1000 || (v !== 0 && Math.abs(v) < 0.01)) return v.toExponential(0);
    return (Math.round(v * 100) / 100).toString();
  }

  function drawAxes(ctx, W, H, xr, yr, PAD) {
    var x0 = xr[0], x1 = xr[1], y0 = yr[0], y1 = yr[1];
    function sx(x) { return PAD + (x - x0) / (x1 - x0) * (W - 2 * PAD); }
    function sy(y) { return H - PAD - (y - y0) / (y1 - y0) * (H - 2 * PAD); }
    ctx.clearRect(0, 0, W, H);
    ctx.lineWidth = 1;
    ctx.strokeStyle = VIZC.grid;
    var i, TICK = 8;
    ctx.beginPath();
    for (i = 0; i <= TICK; i++) {
      var xv = x0 + (x1 - x0) * i / TICK, px = sx(xv);
      ctx.moveTo(px, PAD * 0.4); ctx.lineTo(px, H - PAD * 0.4);
      var yv = y0 + (y1 - y0) * i / TICK, py = sy(yv);
      ctx.moveTo(PAD * 0.4, py); ctx.lineTo(W - PAD * 0.4, py);
    }
    ctx.stroke();
    ctx.strokeStyle = VIZC.axis;
    ctx.beginPath();
    if (y0 < 0 && y1 > 0) { ctx.moveTo(PAD * 0.4, sy(0)); ctx.lineTo(W - PAD * 0.4, sy(0)); }
    if (x0 < 0 && x1 > 0) { ctx.moveTo(sx(0), PAD * 0.4); ctx.lineTo(sx(0), H - PAD * 0.4); }
    ctx.stroke();
    ctx.fillStyle = VIZC.tick;
    ctx.font = '11px sans-serif';
    ctx.textAlign = 'center';
    for (i = 0; i <= TICK; i++) {
      var tx = x0 + (x1 - x0) * i / TICK;
      ctx.fillText(trimNum(tx), sx(tx), H - PAD * 0.4 + 14);
    }
    ctx.textAlign = 'right';
    for (i = 0; i <= TICK; i++) {
      var ty = y0 + (y1 - y0) * i / TICK;
      ctx.fillText(trimNum(ty), PAD * 0.4 - 4, sy(ty) + 3);
    }
    return { sx: sx, sy: sy };
  }

  function drawVisual(sec, idx) {
    var card = el('section', 'card');
    var head = el('div', 'viz-head');
    head.appendChild(el('h2', 'viz-title', esc(sec.title || '可视化演示')));
    if (sec.tag) head.appendChild(el('span', 'tag', esc(sec.tag)));
    card.appendChild(head);

    var cv = el('canvas');
    card.appendChild(cv);

    var params = sec.params || [];
    var P = {};
    params.forEach(function (p) { P[p.key] = (p.value != null ? p.value : p.min); });

    function fmtVal(v, p) {
      var step = p.step || 1;
      var dec = (String(step).split('.')[1] || '').length;
      return Number(v).toFixed(dec) + (p.unit ? ' ' + p.unit : '');
    }

    var ctrls = el('div', 'ctrls');
    var labels = {};
    params.forEach(function (p) {
      var box = el('div', 'ctrl');
      box.innerHTML = '<div class="ctrl-top"><span class="ctrl-lab">' + esc(p.label) +
        '</span><span class="ctrl-val"></span></div>';
      var r = document.createElement('input');
      r.type = 'range'; r.min = p.min; r.max = p.max; r.step = (p.step || 1);
      r.value = P[p.key];
      r.setAttribute('aria-label', p.label);
      box.appendChild(r);
      ctrls.appendChild(box);
      var pv = box.querySelector('.ctrl-val');
      labels[p.key] = pv;
      pv.textContent = fmtVal(P[p.key], p);
      r.addEventListener('input', function () {
        P[p.key] = parseFloat(r.value);
        pv.textContent = fmtVal(P[p.key], p);
        paint();
      });
    });
    card.appendChild(ctrls);

    /* 图例色块的颜色在 paint() 里统一赋值，切主题后能跟着换 */
    var lg = null, lgDots = [];
    if (sec.series && sec.series.length) {
      lg = el('div', 'legend');
      sec.series.forEach(function (s) {
        lg.insertAdjacentHTML('beforeend', '<span><i></i>' + esc(s.label || '') + '</span>');
      });
      lgDots = Array.prototype.slice.call(lg.querySelectorAll('i'));
      card.appendChild(lg);
    }
    if (sec.note) {
      var noteEl = el('div', 'viz-note', md(sec.note));
      card.appendChild(noteEl);
      math(noteEl);   // 图注里的行内公式同样要渲染，否则会露出 $...$
    }

    var host = app.querySelector('.viz-slot[data-viz="' + idx + '"]');
    if (host) host.appendChild(card); else app.appendChild(card);
    paint();
    window.addEventListener('resize', function () { try { paint(); } catch (e) {} });
    /* 深浅主题切换：画布与图例按新变量重绘 */
    document.addEventListener('kp:themechange', function () {
      VIZC.refresh();
      try { paint(); } catch (e) {}
    });

    function paint() {
      var g = setupCanvas(cv);
      var ctx = g.ctx, W = g.W, H = g.H, PAD = 40;
      if (lgDots.length) {
        lgDots.forEach(function (node, i) {
          node.style.background = pickColor((sec.series[i] || {}).color, VIZC.c1);
        });
      }
      var viz = sec.viz || 'function-plot';
      if (viz === 'custom') {
        try {
          new Function('ctx', 'p', 'W', 'H', 'helper', sec.code || 'return;')(ctx, P, W, H, HELPERS);
        } catch (e) {
          ctx.fillStyle = VIZC.err;
          ctx.font = '13px sans-serif';
          ctx.fillText('自定义绘图代码错误：' + (e && e.message), 20, 30);
        }
        return;
      }
      var xr = sec.xRange || [-5, 5], yr = sec.yRange || [-2, 2];
      var m = drawAxes(ctx, W, H, xr, yr, PAD);
      var sx = m.sx, sy = m.sy;

      if (viz === 'function-plot') {
        var N = W * 2;
        (sec.series || []).forEach(function (s) {
          var f = makeSeriesFn(s.expr, sec.helpers);
          ctx.beginPath();
          ctx.lineWidth = s.width || 2;
          ctx.strokeStyle = pickColor(s.color, VIZC.c1);
          if (s.dash) ctx.setLineDash(s.dash); else ctx.setLineDash([]);
          var started = false;
          for (var k = 0; k <= N; k++) {
            var x = xr[0] + (xr[1] - xr[0]) * k / N;
            var y;
            try { y = f(x, P, HELPERS); } catch (e2) { y = NaN; }
            if (!isFinite(y)) { started = false; continue; }
            var px = sx(x), py = sy(HELPERS.clamp(y, yr[0], yr[1]));
            if (!started) { ctx.moveTo(px, py); started = true; } else ctx.lineTo(px, py);
          }
          ctx.stroke();
          ctx.setLineDash([]);
        });
      } else if (viz === 'parametric') {
        var tr = sec.tRange || [0, 6.283185307], N2 = 1200;
        (sec.series || []).forEach(function (s) {
          var fx = makeSeriesFn(s.xt, sec.helpers);
          var fy = makeSeriesFn(s.yt, sec.helpers);
          ctx.beginPath();
          ctx.lineWidth = s.width || 2;
          ctx.strokeStyle = pickColor(s.color, VIZC.c2);
          var started = false;
          for (var k = 0; k <= N2; k++) {
            var t = tr[0] + (tr[1] - tr[0]) * k / N2;
            var X, Y;
            try { X = fx(t, P, HELPERS); Y = fy(t, P, HELPERS); } catch (e3) { X = NaN; Y = NaN; }
            if (!isFinite(X) || !isFinite(Y)) { started = false; continue; }
            var px = sx(X), py = sy(Y);
            if (!started) { ctx.moveTo(px, py); started = true; } else ctx.lineTo(px, py);
          }
          ctx.stroke();
        });
      } else if (viz === 'vector-field') {
        var fx2 = makeSeriesFn(sec.fx || '0', sec.helpers);
        var fy2 = makeSeriesFn(sec.fy || '0', sec.helpers);
        var n = sec.density || 18, sc = sec.scale || null;
        var cellW = (W - 2 * PAD) / n, cellH = (H - 2 * PAD) / n;
        ctx.strokeStyle = pickColor(sec.color, VIZC.c4);
        ctx.lineWidth = 1;
        for (var i = 0; i <= n; i++) {
          for (var j = 0; j <= n; j++) {
            var X2 = xr[0] + (xr[1] - xr[0]) * i / n, Y2 = yr[0] + (yr[1] - yr[0]) * j / n;
            var U, V;
            try { U = fx2(X2, P, HELPERS); V = fy2(Y2, P, HELPERS); } catch (e4) { U = NaN; V = NaN; }
            if (!isFinite(U) || !isFinite(V)) continue;
            var mag = Math.sqrt(U * U + V * V);
            if (mag < 1e-9) continue;
            var L = sc ? mag * sc : Math.min(cellW, cellH) * 0.8 * (mag / (1 + mag));
            var ux = U / mag, uy = V / mag;
            var cx = sx(X2), cy = sy(Y2);
            var ex2 = cx + ux * L, ey2 = cy - uy * L;
            ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(ex2, ey2); ctx.stroke();
            var ah = Math.min(4, L * 0.35);
            ctx.beginPath();
            ctx.moveTo(ex2, ey2);
            ctx.lineTo(ex2 - ah * (ux * 0.9 - uy * 0.4), ey2 + ah * (uy * 0.9 + ux * 0.4));
            ctx.moveTo(ex2, ey2);
            ctx.lineTo(ex2 - ah * (ux * 0.9 + uy * 0.4), ey2 + ah * (uy * 0.9 - ux * 0.4));
            ctx.stroke();
          }
        }
      }
      ctx.setLineDash([]);
    }
  }

  boot('可视化', function () {
    (KP.sections || []).forEach(function (s, i) {
      if (s.type === 'visual') drawVisual(s, i);
    });
  });

  /* ========== 7. 自测题 ========== */
  function statOf() {
    var qs = KP.quiz || [], answered = Store.data.answered, cards = Store.data.cards;
    var n = qs.length, done = 0, right = 0;
    qs.forEach(function (q, i) {
      var a = answered[i];
      if (a) { done++; if (a.ok) right++; }
    });
    var cardsTotal = (KP.flashcards || []).length, cardsKnown = 0;
    (KP.flashcards || []).forEach(function (c, i) { if (cards[i]) cardsKnown++; });
    return { total: n, done: done, right: right, cardsTotal: cardsTotal, cardsKnown: cardsKnown };
  }

  function paintProgress() {
    var s = statOf();
    var totalUnits = s.total + s.cardsTotal;
    var doneUnits = s.right + s.cardsKnown;
    var pct = totalUnits ? Math.round(doneUnits / totalUnits * 100) : 0;
    document.getElementById('pg-fill').style.width = pct + '%';
    var parts = [];
    if (s.total) parts.push('题 ' + s.right + '/' + s.total + ' 掌握');
    if (s.cardsTotal) parts.push('卡 ' + s.cardsKnown + '/' + s.cardsTotal);
    document.getElementById('pg-stat').textContent = (parts.join(' · ') || '无练习项') + ' · ' + pct + '%';
  }

  function renderWrong(listNode, quizRoot) {
    listNode.innerHTML = '';
    var wrong = Store.data.wrong || [];
    if (!wrong.length) {
      listNode.appendChild(el('div', 'known-box', '还没有错题。做错的题会自动收进这里。'));
      return;
    }
    wrong.forEach(function (idx) {
      var q = (KP.quiz || [])[idx];
      if (!q) return;
      var box = el('div', 'q');
      box.appendChild(el('div', 'q-text', '<strong>' + (idx + 1) + '.</strong> ' + inline(q.q)));
      var mine = (Store.data.answered[idx] || {}).ans;
      var mineTxt = '';
      if (mine !== null && mine !== undefined) {
        if (q.type === 'fill') mineTxt = String(mine);
        else if (typeof mine === 'number' && q.options && q.options[mine]) {
          mineTxt = 'ABCD'.charAt(mine) + '. ' + q.options[mine];
        }
      }
      var mineHtml = mineTxt ? '<br><span class="mine">你上次选的是 <strong>' + inline(mineTxt) + '</strong></span>' : '';
      if (q.type === 'fill') {
        var ans = [].concat(q.answer || []).map(function (a) { return String(a); });
        box.appendChild(el('div', 'explain ok', '参考答案：<code>' + esc(ans.join(' / ')) + '</code>' +
          mineHtml + (q.explain ? '<br>' + md(q.explain) : '')));
      } else {
        var correct = q.options[q.answer];
        box.appendChild(el('div', 'explain ok', '正确答案：<strong>' + inline(correct) + '</strong>' +
          mineHtml + (q.explain ? '<br>' + md(q.explain) : '')));
      }
      var row = el('div', 'row-btns');
      var redo = el('button', 'btn sm ghost', '重做');
      redo.addEventListener('click', function () {
        delete Store.data.answered[idx];
        Store.data.wrong = (Store.data.wrong || []).filter(function (v) { return v !== idx; });
        Store.save(); paintProgress(); renderWrong(listNode, quizRoot);
        var target = quizRoot.querySelector('[data-qi="' + idx + '"]');
        if (target) {
          target.scrollIntoView({ behavior: 'smooth', block: 'center' });
          Array.prototype.forEach.call(target.querySelectorAll('.opt'), function (b) {
            b.classList.remove('right', 'wrong', 'dim'); b.disabled = false;
          });
          var ex = target.querySelector('.explain'); if (ex) ex.remove();
        }
      });
      var del = el('button', 'btn sm ghost', '移出错题本');
      del.addEventListener('click', function () {
        Store.data.wrong = (Store.data.wrong || []).filter(function (v) { return v !== idx; });
        Store.save(); renderWrong(listNode, quizRoot);
      });
      row.appendChild(redo); row.appendChild(del);
      box.appendChild(row);
      listNode.appendChild(box);
      math(box);
    });
  }

  function renderQuiz() {
    var qs = KP.quiz || [];
    if (!qs.length) return;
    var card = el('section', 'card');
    var h = el('h2', null, '自测');
    h.insertAdjacentHTML('beforeend', '<span class="tag">点选项即时判定</span>');
    card.appendChild(h);

    qs.forEach(function (q, i) {
      var node = el('div', 'q');
      node.setAttribute('data-qi', i);
      node.appendChild(el('div', 'q-text', '<strong>' + (i + 1) + '.</strong> ' + inline(q.q)));
      var fb = el('div');
      node.appendChild(fb);

      var saved = Store.data.answered[i];

      function finish(ok, ans) {
        var prevA = Store.data.answered[i] || {};
        Store.data.answered[i] = {
          ok: ok,
          ans: (ans === undefined || ans === null) ? null : ans,
          at: Date.now(),
          tries: (prevA.tries || 0) + 1
        };
        if (ok) {
          Store.data.wrong = (Store.data.wrong || []).filter(function (v) { return v !== i; });
        } else if ((Store.data.wrong || []).indexOf(i) === -1) {
          Store.data.wrong = (Store.data.wrong || []).concat([i]);
        }
        Store.save();
        paintProgress();
        if (wrongList) renderWrong(wrongList, card);
      }
      function explainBox(ok) {
        var b = el('div', 'explain ' + (ok ? 'ok' : 'bad'),
          (ok ? '正确。' : '不对。') + (q.explain ? ' ' + md(q.explain) : ''));
        b.classList.add('pop');
        return b;
      }

      if ((q.type || 'mc') === 'fill') {
        var row = el('div', 'fill-row');
        var inp = document.createElement('input');
        inp.type = 'text';
        inp.placeholder = '输入答案后回车';
        inp.setAttribute('aria-label', '第' + (i + 1) + '题答案');
        var go = el('button', 'btn', '提交');
        row.appendChild(inp); row.appendChild(go);
        fb.appendChild(row);
        function judgeFill() {
          var v = String(inp.value || '').trim().toLowerCase().replace(/\s+/g, '');
          if (!v) return;
          var okList = [].concat(q.answer || []).map(function (a) {
            return String(a).trim().toLowerCase().replace(/\s+/g, '');
          });
          var ok = okList.indexOf(v) > -1;
          inp.disabled = true; go.disabled = true;
          fb.appendChild(explainBox(ok));
          math(fb);
          finish(ok, String(inp.value || '').trim());
        }
        go.addEventListener('click', judgeFill);
        inp.addEventListener('keydown', function (e) { if (e.key === 'Enter') judgeFill(); });
        if (saved) { inp.disabled = true; go.disabled = true; }
      } else {
        var opts = el('div', 'opts');
        (q.options || []).forEach(function (optText, oi) {
          var b = el('button', 'opt', '<strong>' + 'ABCD'.charAt(oi) + '.</strong> ' + inline(optText));
          b.addEventListener('click', function () {
            if (b.disabled) return;
            var ok = (oi === q.answer);
            b.classList.add(ok ? 'right' : 'wrong');
            Array.prototype.forEach.call(opts.querySelectorAll('.opt'), function (x, xi) {
              x.disabled = true;
              if (xi === q.answer) x.classList.add('right');
              else x.classList.add('dim');
            });
            var fb2 = explainBox(ok);
            fb.appendChild(fb2);
            math(fb);
            finish(ok, oi);
          });
          opts.appendChild(b);
        });
        fb.appendChild(opts);
        if (saved) {
          Array.prototype.forEach.call(opts.querySelectorAll('.opt'), function (x, xi) {
            x.disabled = true;
            if (xi === q.answer) x.classList.add('right');
            else x.classList.add('dim');
          });
        }
      }
      card.appendChild(node);
      math(node);
    });

    app.appendChild(card);

    /* 错题本 */
    var wb = el('section', 'card');
    var wh = el('h2', null, '错题本');
    wh.insertAdjacentHTML('beforeend', '<span class="tag">自动收录做错的题</span>');
    wb.appendChild(wh);
    var wrongList = el('div');
    wb.appendChild(wrongList);
    app.appendChild(wb);
    renderWrong(wrongList, card);
  }
  boot('自测题', renderQuiz);

  /* ========== 8. 闪卡 ========== */
  function renderCards() {
    var fs = KP.flashcards || [];
    if (!fs.length) return;
    var card = el('section', 'card');
    var h = el('h2', null, '闪卡');
    h.insertAdjacentHTML('beforeend', '<span class="tag">点击卡片翻面</span>');
    card.appendChild(h);
    var grid = el('div', 'grid');
    fs.forEach(function (f, i) {
      var wrap = el('div');
      var fc = el('div', 'fc');
      var inner = el('div', 'fc-in');
      inner.innerHTML = '<div class="fc-f"><div class="fc-c">' + inline(f.front) +
        '</div></div><div class="fc-b"><div class="fc-c">' + inline(f.back) + '</div></div>';
      fc.appendChild(inner);
      fc.setAttribute('tabindex', '0');
      function flip() { fc.classList.toggle('flip'); }
      fc.addEventListener('click', flip);
      fc.addEventListener('keydown', function (e) {
        if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); flip(); }
      });
      wrap.appendChild(fc);
      var row = el('div', 'fc-btns');
      var bk = el('button', 'btn sm ghost', '认识');
      var bu = el('button', 'btn sm ghost', '不认识');
      function mark(v) {
        Store.data.cards[i] = v;
        Store.save(); paintProgress();
        bk.style.borderColor = v ? 'var(--ok)' : 'var(--line)';
        bu.style.borderColor = (!v) ? 'var(--bad)' : 'var(--line)';
      }
      bk.addEventListener('click', function (e) { e.stopPropagation(); mark(true); });
      bu.addEventListener('click', function (e) { e.stopPropagation(); mark(false); });
      if (Store.data.cards[i]) mark(Store.data.cards[i]);
      row.appendChild(bk); row.appendChild(bu);
      wrap.appendChild(row);
      grid.appendChild(wrap);
      var front = inner.querySelector('.fc-f'), back = inner.querySelector('.fc-b');
      mathFallback(front); mathFallback(back);
      math(front); math(back);
    });
    card.appendChild(grid);
    app.appendChild(card);
  }
  boot('闪卡', renderCards);

  /* ========== 9. 进度导出 / 导入 / 重置 ========== */
  function renderIO() {
    var card = el('section', 'card');
    card.appendChild(el('h2', null, '进度管理'));
    var ta = document.createElement('textarea');
    ta.className = 'io';
    ta.placeholder = '点「导出进度」把本机学习记录填到这里，复制保存；换设备或换浏览器时粘贴回来点「导入进度」。';
    card.appendChild(ta);
    var row = el('div', 'row-btns');
    var be = el('button', 'btn sm', '导出进度');
    be.addEventListener('click', function () { ta.value = Store.exportText(); ta.select(); });
    var bi = el('button', 'btn sm', '导入进度');
    bi.addEventListener('click', function () {
      try { Store.importText(ta.value); ta.value = '导入成功，正在刷新…'; location.reload(); }
      catch (e5) { ta.value = '导入失败：' + (e5 && e5.message || e5); }
    });
    var br = el('button', 'btn sm ghost', '重置本页进度');
    br.addEventListener('click', function () {
      if (window.confirm('确定清空本页的答题记录、错题本和闪卡标记？')) { Store.reset(); location.reload(); }
    });
    row.appendChild(be); row.appendChild(bi); row.appendChild(br);
    card.appendChild(row);
    app.appendChild(card);
  }
  boot('进度管理', renderIO);

  paintProgress();

})();