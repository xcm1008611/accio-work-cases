// 每页都用：复制提示词、正文目录高亮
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

  var links = [].slice.call(document.querySelectorAll('.toc a'));
  if (!links.length) return;
  var marks = links.map(function (a) { return { a: a, el: document.getElementById(a.hash.slice(1)) }; });
  var waiting = false;
  function spot() {
    waiting = false;
    var now = marks[0];
    marks.forEach(function (m) { if (m.el && m.el.getBoundingClientRect().top < 140) now = m; });
    if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 4) now = marks[marks.length - 1];
    links.forEach(function (a) { a.classList.toggle('on', a === now.a); });
  }
  window.addEventListener('scroll', function () { if (!waiting) { waiting = true; requestAnimationFrame(spot); } }, { passive: true });
  spot();
})();
