// 首页：环节演示切换、搜索框里自己打字的示例、数字跳动、往下滚时各节浮上来
(function () {
  var calm = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // ---------- 按环节切换演示对话（支持左右/上下键）；没人碰的时候自己轮着放 ----------
  var demo = document.getElementById('demo');
  var tabs = [].slice.call(demo.querySelectorAll('[role=tab]'));
  function pick(t, focus) {
    tabs.forEach(function (x) {
      var on = x === t;
      x.setAttribute('aria-selected', on);
      x.tabIndex = on ? 0 : -1;
      document.getElementById(x.getAttribute('aria-controls')).hidden = !on;
    });
    center(t);
    if (focus) t.focus({ preventScroll: true });
  }
  // 手机上标签是横着滑的，把选中的挪到中间
  function center(t) { var b = t.parentNode; b.scrollLeft = t.offsetLeft - b.offsetLeft - (b.clientWidth - t.offsetWidth) / 2; }
  tabs.forEach(function (t, i) {
    t.addEventListener('click', function () { pick(t); });
    t.addEventListener('keydown', function (ev) {
      var d = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[ev.key];
      if (!d) return;
      ev.preventDefault();
      pick(tabs[(i + d + tabs.length) % tabs.length], true);
    });
  });
  tabs.forEach(function (t) { if (t.getAttribute('aria-selected') === 'true') center(t); });
  // 手机上各环节的面板不一样高，自己切会让页面跳，所以只在电脑上轮放
  if (!calm && window.matchMedia('(min-width: 901px)').matches) {
    var turn = setInterval(function () {
      if (document.hidden) return;
      var i = tabs.findIndex(function (t) { return t.getAttribute('aria-selected') === 'true'; });
      pick(tabs[(i + 1) % tabs.length]);
    }, 6500);
    ['pointerdown', 'pointerenter', 'focusin', 'keydown'].forEach(function (ev) {
      demo.addEventListener(ev, function () { clearInterval(turn); });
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
