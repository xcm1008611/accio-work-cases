// 案例库：没有任何条件时显示「精选」（每个环节一排，页面里已经写好）；
// 选了环节、筛选、搜索或点「全部」后显示列表。条件写进网址，方便转发。
(function () {
  var ALL = window.ALL_CASES, NAMES = window.STAGE_NAMES;
  var $ = function (id) { return document.getElementById(id); };
  if (!ALL) return;
  var PER = 24, PRE = 'https://www.accio.com/wow/usecase-';
  var FILTERS = ['stage', 'industry', 'plat', 'role', 'q', 'zh'];
  var state = {}, found = ALL;
  var params = new URLSearchParams(location.search);
  FILTERS.concat('p', 'all').forEach(function (k) { state[k] = params.get(k) || ''; });
  function browsing() { return !!state.all || FILTERS.some(function (k) { return state[k]; }); }

  // ---------- 搜索：中文全文的索引有 1.8 MB，第一次要搜时才加载 ----------
  var textReady = null;
  function loadText() {
    if (textReady) return textReady;
    textReady = new Promise(function (done) {
      var s = document.createElement('script');
      s.src = '../assets/search.js';
      s.onload = s.onerror = done;
      document.head.appendChild(s);
    });
    return textReady;
  }
  function words(d) {
    var full = d.f && window.CASE_TEXT && window.CASE_TEXT[d.s];
    if (full) return full;
    if (!d.k) d.k = [d.t, d.d, d.e, d.ind, (d.pl || []).join(' ')].join(' ').toLowerCase();
    return d.k;
  }
  function match(q) {
    return function (d) {
      return (!state.stage || d.st === state.stage) && (!state.industry || d.ind === state.industry) &&
        (!state.plat || (d.pl || []).indexOf(state.plat) > -1) && (!state.role || d.r === state.role) &&
        (!state.zh || d.f) && (!q || words(d).indexOf(q) > -1);
    };
  }

  // ---------- 画列表 ----------
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function img(d) {
    if (!d.img) return '';
    var src = !d.f && /^https:\/\/sc0\d\.alicdn\.com\/kf\/[^?]+\.(png|jpg)$/.test(d.img) ? d.img + '_240x240q80.jpg_.webp' : d.img;
    return '<img src="' + esc(src) + '" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()">';
  }
  // 和 sitegen/ui.py 里的 card() 是同一个样子，改一处要改两处
  function card(d) {
    var v = d.m[0], cls = v.length >= 6 ? ' class="s"' : v.length >= 4 ? ' class="m"' : '';
    var art = d.img ? img(d) : '<ul class="sheet">' + (d.ms || []).map(function (m) { return '<li><span><b>' + esc(m[0]) + '</b>' + esc(m[1]) + '</span></li>'; }).join('') + '</ul>';
    return '<a class="card" href="' + esc(d.s) + '.html"><div class="cover t-' + d.st + '"><p><b' + cls + '>' + esc(v) + '</b>' + esc(d.m[1]) + '</p>' + art +
      '</div><div class="txt"><h3>' + esc(d.t) + '</h3><small>' + esc(NAMES[d.st]) + ' · ' + esc(d.ind) + '</small></div></a>';
  }
  var EXT = '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 5h5v5M19 5l-8 8M11 6H7a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h9a2 2 0 0 0 2-2v-4"/></svg>';
  function row(d) {
    return '<a class="row" href="' + esc(d.h || PRE + d.s + '.html') + '" target="_blank" rel="noopener"><div class="pic t-' + d.st + '"><span>' +
      esc(NAMES[d.st]) + '</span>' + img(d) + '</div><div><h3>' + esc(d.t) + '</h3>' + (d.e ? '<p lang="en">' + esc(d.e) + '</p>' : '') +
      '</div>' + EXT + '</a>';
  }
  function pageCount() { return Math.max(1, Math.ceil(found.length / PER)); }
  function page() { return Math.min(pageCount(), Math.max(1, parseInt(state.p, 10) || 1)); }
  function pager(p, n) {
    if (n < 2) return '';
    var h = '<button type="button" data-p="' + (p - 1) + '"' + (p === 1 ? ' disabled' : '') + '>上一页</button>', last = 0;
    for (var i = 1; i <= n; i++) {
      if (i !== 1 && i !== n && Math.abs(i - p) > 1) continue;
      if (last && i - last > 1) h += '<span>…</span>';
      h += '<button type="button" data-p="' + i + '"' + (i === p ? ' aria-current="page"' : '') + '>' + i + '</button>';
      last = i;
    }
    return h + '<button type="button" data-p="' + (p + 1) + '"' + (p === n ? ' disabled' : '') + '>下一页</button>';
  }
  function draw() {
    var p = page(), items = found.slice((p - 1) * PER, p * PER);
    var zh = items.filter(function (d) { return d.f; }), en = items.filter(function (d) { return !d.f; });
    $('grid').innerHTML = zh.map(card).join(''); $('grid').hidden = !zh.length;
    $('rows').innerHTML = en.map(row).join(''); $('rows').hidden = $('en-h').hidden = !en.length;
    $('pager').innerHTML = pager(p, pageCount());
  }

  // ---------- 状态 → 页面、网址 ----------
  function paint() {
    $('stages').querySelectorAll('button').forEach(function (b) {
      var on = b.dataset.v === (browsing() ? state.stage : 'pick');
      b.setAttribute('aria-pressed', on);
      if (on) { var s = $('stages'); s.scrollLeft = b.offsetLeft - s.offsetLeft - (s.clientWidth - b.offsetWidth) / 2; }
    });
    $('filters').querySelectorAll('select').forEach(function (el) { el.value = state[el.dataset.f]; el.classList.toggle('on', !!state[el.dataset.f]); });
    if ($('q') !== document.activeElement) $('q').value = state.q;
    $('onlyzh').setAttribute('aria-checked', !!state.zh);
    $('reset').hidden = !FILTERS.some(function (k) { return state[k]; });
    $('shelf').hidden = browsing(); $('browse').hidden = !browsing();
  }
  function sync() {
    var q = new URLSearchParams();
    FILTERS.forEach(function (k) { if (state[k]) q.set(k, state[k]); });
    if (state.all && !q.toString()) q.set('all', '1');
    if (browsing() && page() > 1) q.set('p', page());
    var s = q.toString();
    history.replaceState(null, '', location.pathname + (s ? '?' + s : ''));
  }
  function apply(save) {
    var q = state.q.trim().toLowerCase();
    found = ALL.filter(match(q));
    $('count').textContent = found.length.toLocaleString('en-US');
    $('empty').hidden = found.length > 0;
    paint(); draw();
    if (save) sync();
    if (q && !window.CASE_TEXT) loadText().then(function () { if (window.CASE_TEXT) apply(save); });
  }
  function set(k, v) { state[k] = v; state.p = ''; apply(true); }

  function clear() { FILTERS.forEach(function (k) { state[k] = ''; }); $('q').value = ''; }
  $('stages').addEventListener('click', function (ev) {
    var b = ev.target.closest('button');
    if (!b) return;
    if (b.dataset.v === 'pick') { clear(); set('all', ''); }
    else if (!b.dataset.v) { state.all = '1'; set('stage', ''); }
    else set('stage', b.dataset.v);
  });
  $('shelf').addEventListener('click', function (ev) {
    var a = ev.target.closest('[data-stage]');
    if (!a && ev.target.id !== 'show-all') return;
    ev.preventDefault();
    if (a) set('stage', a.dataset.stage); else set('all', '1');
    $('stages').scrollIntoView({ behavior: 'instant' });
  });
  $('filters').addEventListener('change', function (ev) { if (ev.target.dataset.f) set(ev.target.dataset.f, ev.target.value); });
  $('onlyzh').addEventListener('click', function () { set('zh', state.zh ? '' : '1'); });
  $('reset').addEventListener('click', function () { clear(); set('all', '1'); });
  var timer;
  $('q').addEventListener('focus', loadText);
  $('q').addEventListener('input', function () {
    clearTimeout(timer);
    timer = setTimeout(function () { set('q', $('q').value); }, 150);
  });
  $('pager').addEventListener('click', function (ev) {
    var b = ev.target.closest('button');
    if (!b || b.disabled) return;
    state.p = b.dataset.p; draw(); sync();
    $('lib').scrollIntoView({ behavior: 'instant' });
  });
  apply(false);
})();
