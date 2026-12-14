// 每页都用：复制提示词
(function () {
  function legacyCopy(text) {
    var t = document.createElement('textarea');
    t.value = text; t.style.position = 'fixed'; t.style.opacity = '0';
    document.body.appendChild(t); t.select();
    var ok = false;
    try { ok = document.execCommand('copy'); } catch (e) {}
    t.remove();
    return ok ? Promise.resolve() : Promise.reject();
  }
  function copy(text) {
    if (!navigator.clipboard || !window.isSecureContext) return legacyCopy(text);
    return navigator.clipboard.writeText(text).catch(function () { return legacyCopy(text); });
  }
  document.addEventListener('click', function (ev) {
    var b = ev.target.closest('.copy');
    if (!b) return;
    var s = b.querySelector('span');
    function say(t, ok) {
      s.textContent = t; b.classList.toggle('ok', ok);
      clearTimeout(b.timer);
      b.timer = setTimeout(function () { s.textContent = '复制'; b.classList.remove('ok'); }, 1600);
    }
    copy(b.dataset.copy).then(function () { say('已复制', true); }, function () { say('没复制上，请手动选中', false); });
  });
})();

// 手机上栏目横着滑：打开页面时把当前栏目滑到看得见的位置
(function () {
  var cur = document.querySelector('.nav [aria-current]');
  if (cur) cur.parentNode.scrollLeft = cur.offsetLeft - cur.parentNode.offsetLeft - 20;
})();

// 案例正文页右边的目录：滚到哪一节，哪一项变亮
(function () {
  var links = [].slice.call(document.querySelectorAll('.toc a'));
  if (!links.length || !window.IntersectionObserver) return;
  var seen = {};
  var io = new IntersectionObserver(function (items) {
    items.forEach(function (it) { seen[it.target.id] = it.isIntersecting; });
    var on = links.filter(function (a) { return seen[a.hash.slice(1)]; })[0];
    if (on) links.forEach(function (a) { a === on ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'); });
  }, { rootMargin: '-15% 0px -55% 0px' });
  links.forEach(function (a) { var s = document.getElementById(a.hash.slice(1)); if (s) io.observe(s); });
})();
