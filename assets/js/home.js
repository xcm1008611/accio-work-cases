// 首页：环节演示（切换、打字出图的动效、自己轮放）、搜索框里自己打字的示例、数字跳动、往下滚时各节浮上来
(function () {
  var calm = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // ---------- 按环节切换演示对话（支持左右/上下键）；没人碰的时候自己轮着放 ----------
  var demo = document.getElementById('demo');
  var tabs = [].slice.call(demo.querySelectorAll('[role=tab]'));
  function panelOf(t) { return document.getElementById(t.getAttribute('aria-controls')); }
  function pick(t, focus) {
    tabs.forEach(function (x) {
      var on = x === t;
      x.setAttribute('aria-selected', on);
      x.tabIndex = on ? 0 : -1;
      panelOf(x).hidden = !on;
    });
    center(t);
    play(panelOf(t));
    if (focus) t.focus({ preventScroll: true });
  }
  // 手机上标签是横着滑的，把选中的挪到中间
  function center(t) { var b = t.parentNode; b.scrollLeft = t.offsetLeft - b.offsetLeft - (b.clientWidth - t.offsetWidth) / 2; }

  // ---------- 放一遍：你说的话一个字一个字打出来，然后回复、数字、图依次出现（先后顺序在 pages.css 的 .play） ----------
  var run = 0, timers = [];
  function play(panel) {
    if (calm) return;
    var me = ++run, ty = panel.querySelector('.ty');
    var full = ty.dataset.t || (ty.dataset.t = ty.textContent);
    var T = Math.min(1700, Math.max(600, full.length * 30));
    timers.forEach(clearTimeout); timers = [];
    demo.querySelectorAll('.play').forEach(function (p) { if (p !== panel) { p.classList.remove('play'); settle(p); } });
    panel.style.setProperty('--t', T / 1000 + 's');
    panel.classList.remove('play');
    void panel.offsetWidth;   // 让动画从头再来
    panel.classList.add('play');
    // 没打出来的字先占着位置不显示，气泡大小不会跟着变
    ty.innerHTML = '<span class="now"></span><span class="rest"></span>';
    var now = ty.firstChild, rest = ty.lastChild, t0 = performance.now();
    rest.textContent = full;
    ty.classList.add('typing');
    (function step(t) {
      if (me !== run) return;
      var n = Math.min(full.length, Math.ceil((t - t0) / T * full.length));
      now.textContent = full.slice(0, n); rest.textContent = full.slice(n);
      if (n < full.length) requestAnimationFrame(step); else ty.classList.remove('typing');
    })(t0);
    timers.push(setTimeout(function () { if (me === run) settle(panel); }, T + 400));   // 页面在后台时兜底
    // 数字从 0 跳到位（只跳“12”“55+”“62%”这种开头是整数的）
    [].forEach.call(panel.querySelectorAll('.facts b'), function (b, i) {
      var v = b.dataset.v || (b.dataset.v = b.textContent), m = /^(\d{1,6})(\+|%|L)?$/.exec(v);
      if (!m) return;
      b.textContent = '0' + (m[2] || '');
      timers.push(setTimeout(function () {
        var s0 = performance.now();
        (function up(t) {
          if (me !== run) return;
          var p = Math.min(1, (t - s0) / 800);
          b.textContent = Math.round(m[1] * (1 - Math.pow(1 - p, 3))) + (m[2] || '');
          if (p < 1) requestAnimationFrame(up);
        })(s0);
      }, T + 1300 + i * 120));
      timers.push(setTimeout(function () { if (me === run) b.textContent = v; }, T + 2600));
    });
  }
  // 把字和数字放回完整的样子
  function settle(panel) {
    var ty = panel.querySelector('.ty');
    if (ty.dataset.t) { ty.textContent = ty.dataset.t; ty.classList.remove('typing'); }
    [].forEach.call(panel.querySelectorAll('.facts b'), function (b) { if (b.dataset.v) b.textContent = b.dataset.v; });
  }

  // ---------- 自己轮放：选中的环节底下走一条进度，走完换下一个。鼠标停在上面暂停，点过或用键盘操作过就不再自己换 ----------
  // 手机上各环节的面板不一样高，自己切会让页面跳，所以只在电脑上轮放
  var auto = !calm && window.matchMedia('(min-width: 901px)').matches;
  function halt() { auto = false; demo.classList.remove('auto'); }
  tabs.forEach(function (t, i) {
    t.addEventListener('click', function () { halt(); pick(t); });
    t.addEventListener('keydown', function (ev) {
      var d = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[ev.key];
      if (!d) return;
      ev.preventDefault();
      halt();
      pick(tabs[(i + d + tabs.length) % tabs.length], true);
    });
    t.querySelector('i').addEventListener('animationend', function () {
      if (auto) pick(tabs[(i + 1) % tabs.length]);
    });
  });
  if (auto) {
    demo.classList.add('auto');
    ['pointerdown', 'focusin'].forEach(function (ev) { demo.querySelector('.stage').addEventListener(ev, halt); });
  }
  tabs.forEach(function (t) { if (t.getAttribute('aria-selected') === 'true') { center(t); play(panelOf(t)); } });

  // ---------- 鼠标在演示区上移动：一小片亮光跟着走，右边的图跟着微微倾斜 ----------
  if (!calm && window.matchMedia('(hover: hover) and (min-width: 901px)').matches) {
    [].forEach.call(demo.querySelectorAll('.app'), function (app) {
      var tilt = app.querySelector('.tilt');
      app.addEventListener('pointermove', function (ev) {
        var r = app.getBoundingClientRect(), x = (ev.clientX - r.left) / r.width, y = (ev.clientY - r.top) / r.height;
        app.style.setProperty('--mx', x * 100 + '%');
        app.style.setProperty('--my', y * 100 + '%');
        tilt.style.setProperty('--ry', (x - .5) * 9 + 'deg');
        tilt.style.setProperty('--rx', (.5 - y) * 7 + 'deg');
      });
      app.addEventListener('pointerleave', function () {
        tilt.style.setProperty('--ry', '0deg'); tilt.style.setProperty('--rx', '0deg');
      });
    });
  }

  // ---------- 搜索框：轮流打出几个示例问法，点进去就停 ----------
  var ask = document.getElementById('ask');
  if (ask && !calm) {
    var asks = ask.dataset.asks.split('|'), k = 0, n = 0, back = false, stop = false;
    ask.addEventListener('focus', function () { stop = true; ask.placeholder = '你想做什么？'; });
    (function type() {
      if (stop) return;
      var s = asks[k];
      n += back ? -1 : 1;
      ask.placeholder = s.slice(0, n) + '▏';
      var wait = back ? 35 : 95;
      if (!back && n === s.length) { back = true; wait = 1800; }
      else if (back && n === 0) { back = false; k = (k + 1) % asks.length; wait = 350; }
      setTimeout(type, wait);
    })();
  }

  // ---------- 数字跳动、各节浮上来 ----------
  if (calm || !window.IntersectionObserver) return;
  function count(el) {
    var to = +el.dataset.n, t0 = performance.now();
    (function step(now) {
      var p = Math.min(1, (now - t0) / 1100), v = Math.round(to * (1 - Math.pow(1 - p, 3)));
      el.textContent = v.toLocaleString('en-US');
      if (p < 1) requestAnimationFrame(step);
    })(t0);
  }
  var seen = new IntersectionObserver(function (items) {
    items.forEach(function (it) {
      if (!it.isIntersecting) return;
      seen.unobserve(it.target);
      if (it.target.dataset.n) count(it.target); else it.target.classList.remove('wait');
    });
  }, { rootMargin: '0px 0px -8% 0px' });
  document.querySelectorAll('[data-n]').forEach(function (el) { seen.observe(el); });
  document.querySelectorAll('.rv').forEach(function (el) {
    if (el.getBoundingClientRect().top > innerHeight) { el.classList.add('wait'); seen.observe(el); }
  });
})();
