/* ============================================================
   主题引导 · 三页共用
   ------------------------------------------------------------
   在 <head> 内联执行：先落 data-theme 再应用样式，首屏不闪。
   三档循环：auto（跟随系统）→ dark → light → auto。
   偏好写 localStorage['kp:theme']，file:// 下不可用时自动降级为
   仅本次会话生效，不报错、不影响页面功能。
   ============================================================ */
(function () {
  var KEY = 'kp:theme';
  var ORDER = ['auto', 'dark', 'light'];
  var LABEL = { auto: '◐ 自动', dark: '● 深色', light: '○ 浅色' };
  var HINT = {
    auto: '主题：跟随系统（点击切到深色）',
    dark: '主题：深色（点击切到浅色）',
    light: '主题：浅色（点击切到跟随系统）'
  };

  function read() {
    try {
      var v = window.localStorage.getItem(KEY);
      return ORDER.indexOf(v) > -1 ? v : 'auto';
    } catch (e) { return 'auto'; }
  }
  function write(v) {
    try { window.localStorage.setItem(KEY, v); } catch (e) { /* 隐私模式下静默降级 */ }
  }

  var mode = read();
  var root = document.documentElement;
  if (mode !== 'auto') root.setAttribute('data-theme', mode);

  function paintButtons() {
    var btns = document.querySelectorAll('[data-theme-toggle]');
    for (var i = 0; i < btns.length; i++) {
      btns[i].textContent = LABEL[mode];
      btns[i].setAttribute('title', HINT[mode]);
      btns[i].setAttribute('aria-label', HINT[mode]);
      btns[i].setAttribute('data-mode', mode);
    }
  }

  function apply(next) {
    mode = next;
    if (mode === 'auto') root.removeAttribute('data-theme');
    else root.setAttribute('data-theme', mode);
    paintButtons();
    /* 画布配色写在 CSS 变量里，切主题后需要重绘，详见 app.js 的可视化模块 */
    try {
      document.dispatchEvent(new CustomEvent('kp:themechange', { detail: { mode: mode } }));
    } catch (e) {
      var ev = document.createEvent('Event');
      ev.initEvent('kp:themechange', true, true);
      document.dispatchEvent(ev);
    }
  }

  /* 按钮在 body 里，head 阶段还不存在：委托监听 + 就绪后补文案 */
  document.addEventListener('click', function (e) {
    var t = e.target;
    while (t && t.nodeType === 1) {
      if (t.hasAttribute('data-theme-toggle')) {
        e.preventDefault();
        apply(ORDER[(ORDER.indexOf(mode) + 1) % ORDER.length]);
        write(mode);
        return;
      }
      t = t.parentNode;
    }
  });

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () { paintButtons(); });
  } else {
    paintButtons();
  }

  /* 多标签页同步：同一浏览器另一页改了主题，这边跟着切 */
  window.addEventListener('storage', function (e) {
    if (e.key === KEY) apply(read());
  });

  window.KPTheme = { get: function () { return mode; }, set: apply };
})();
