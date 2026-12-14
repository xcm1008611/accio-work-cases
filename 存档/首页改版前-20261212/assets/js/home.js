// 首页：按环节切换演示对话（支持左右/上下键）
(function () {
  var tabs = [].slice.call(document.querySelectorAll('#demo [role=tab]'));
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
})();
