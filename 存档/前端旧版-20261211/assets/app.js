(function () {
  // 复制提示词
  document.addEventListener('click', function (ev) {
    var b = ev.target.closest('.copy');
    if (!b) return;
    var text = b.getAttribute('data-copy') || '';
    var done = function () {
      var s = b.querySelector('span');
      b.classList.add('ok'); s.textContent = '已复制';
      setTimeout(function () { b.classList.remove('ok'); s.textContent = '复制'; }, 1600);
    };
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(done, fallback);
    } else { fallback(); }
    function fallback() {
      var t = document.createElement('textarea');
      t.value = text; t.style.position = 'fixed'; t.style.opacity = '0';
      document.body.appendChild(t); t.select();
      try { document.execCommand('copy'); done(); } catch (e) {}
      document.body.removeChild(t);
    }
  });

  // 详情页目录高亮
  var toc = document.querySelectorAll('.toc a');
  if (toc.length && 'IntersectionObserver' in window) {
    var map = {};
    toc.forEach(function (a) { map[a.getAttribute('href').slice(1)] = a; });
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (x) {
        if (x.isIntersecting) {
          toc.forEach(function (a) { a.classList.remove('on'); });
          if (map[x.target.id]) map[x.target.id].classList.add('on');
        }
      });
    }, { rootMargin: '-80px 0px -65% 0px' });
    Object.keys(map).forEach(function (id) { var el = document.getElementById(id); if (el) io.observe(el); });
  }

  // 案例库：全部案例在 all-cases.js 里，这里筛选、分页、画卡片；条件写进网址，方便转发
  var grid = document.getElementById('grid');
  var box = document.getElementById('filters');
  var ALL = window.ALL_CASES;
  if (!grid || !box || !ALL) return;
  var META = window.STAGE_META || {}, TEXT = window.CASE_TEXT || {};
  var PER = 24, PRE = 'https://www.accio.com/wow/usecase-';
  var rows = document.getElementById('rows');
  var EXT = '<svg class="row-go" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 5h5v5M19 5l-8 8M11 6H7a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h9a2 2 0 0 0 2-2v-4"/></svg>';
  var pager = document.getElementById('pager'), onlyzh = document.getElementById('onlyzh');
  var state = { stage: '', role: '', industry: '', plat: '', q: '', zh: '', p: '' };
  var sp = new URLSearchParams(location.search);
  Object.keys(state).forEach(function (k) { if (sp.get(k)) state[k] = sp.get(k); });
  var found = ALL;

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function kw(d) {
    if (d.k === undefined) {
      d.k = d.f ? (TEXT[d.s] || (d.t + ' ' + d.d).toLowerCase())
        : (d.t + ' ' + (d.e || '') + ' ' + (d.ind || '') + ' ' + (d.pl || []).join(' ')).toLowerCase();
    }
    return d.k;
  }
  function card(d) {
    var m = META[d.st] || { n: '', i: '' };
    var tile = '<div class="tile tile-' + d.st + '">' + m.i +
      (d.f ? '<b>' + esc(d.m[0]) + '</b><span>' + esc(d.m[1]) + '</span>' : '<span>' + esc(m.n) + '</span>') + '</div>';
    // 阿里图床的大图加后缀取小图，列表页不用下整张
    var src = d.img && /^https:\/\/sc0\d\.alicdn\.com\/kf\/[^?]+\.(png|jpg)$/.test(d.img) && !d.f ? d.img + '_480x480q80.jpg' : d.img;
    var img = d.img ? '<img src="' + esc(src) + '" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()">' : '';
    var tags = '<span class="tag tag-st">' + esc(m.n) + '</span>' +
      (d.f ? '<span class="tag tag-zh">中文全文</span>' : '') +
      (d.ind ? '<span class="tag">' + esc(d.ind) + '</span>' : '') +
      (d.f && d.r ? '<span class="tag">' + esc(d.r) + '</span>' : '');
    if (d.f) {
      return '<a class="card" href="' + esc(d.s) + '.html"><div class="thumb">' + tile + img + '</div><div class="card-b"><div class="tags">' + tags + '</div>' +
        '<h3>' + esc(d.t) + '</h3><p>' + esc(d.d) + '</p></div></a>';
    }
    // 英文原文的案例用紧凑的一行：小图、标签、中文标题、英文原题
    return '<a class="row" href="' + esc(d.h || PRE + d.s + '.html') + '" target="_blank" rel="noopener" title="打开英文原文">' +
      '<div class="row-t tile-' + d.st + '">' + m.i + img + '</div><div class="row-b"><div class="tags">' + tags + '</div>' +
      '<h3>' + esc(d.t) + '</h3>' + (d.e ? '<p lang="en">' + esc(d.e) + '</p>' : '') + '</div>' + EXT + '</a>';
  }
  function paint() {
    box.querySelectorAll('.chip').forEach(function (c) {
      c.classList.toggle('on', state[c.dataset.f] === c.dataset.v);
    });
    box.querySelectorAll('select,input').forEach(function (el) { el.value = state[el.dataset.f] || ''; });
    onlyzh.classList.toggle('on', !!state.zh);
    onlyzh.setAttribute('aria-pressed', state.zh ? 'true' : 'false');
  }
  function pages() { return Math.max(1, Math.ceil(found.length / PER)); }
  function cur() { return Math.min(pages(), Math.max(1, parseInt(state.p, 10) || 1)); }
  function draw() {
    var p = cur(), n = pages();
    var items = found.slice((p - 1) * PER, p * PER);
    grid.innerHTML = items.filter(function (d) { return d.f; }).map(card).join('');
    rows.innerHTML = items.filter(function (d) { return !d.f; }).map(card).join('');
    grid.hidden = !grid.innerHTML; rows.hidden = !rows.innerHTML;
    var h = '';
    if (n > 1) {
      h += '<button type="button" data-p="' + (p - 1) + '"' + (p === 1 ? ' disabled' : '') + '>上一页</button>';
      var last = 0;
      for (var i = 1; i <= n; i++) {
        if (i === 1 || i === n || Math.abs(i - p) <= 2) {
          if (last && i - last > 1) h += '<span>…</span>';
          h += '<button type="button" data-p="' + i + '"' + (i === p ? ' class="on" aria-current="page"' : '') + '>' + i + '</button>';
          last = i;
        }
      }
      h += '<button type="button" data-p="' + (p + 1) + '"' + (p === n ? ' disabled' : '') + '>下一页</button>';
    }
    pager.innerHTML = h;
  }
  function sync() {
    var q = new URLSearchParams();
    Object.keys(state).forEach(function (k) { if (state[k] && !(k === 'p' && cur() === 1)) q.set(k, k === 'p' ? cur() : state[k]); });
    var s = q.toString();
    history.replaceState(null, '', location.pathname + (s ? '?' + s : ''));
  }
  function apply(push) {
    var q = state.q.trim().toLowerCase();
    found = ALL.filter(function (d) {
      return (!state.stage || d.st === state.stage) && (!state.zh || d.f) && (!state.role || d.r === state.role) &&
        (!state.industry || d.ind === state.industry) &&
        (!state.plat || (d.pl || []).indexOf(state.plat) > -1) &&
        (!q || kw(d).indexOf(q) > -1);
    });
    document.getElementById('count').textContent = found.length.toLocaleString('en-US');
    document.getElementById('empty').hidden = found.length > 0;
    document.getElementById('reset').hidden = !['stage', 'role', 'industry', 'plat', 'q', 'zh'].some(function (k) { return state[k]; });
    draw();
    if (push) sync();
  }
  function set(k, v) { state[k] = v; state.p = ''; paint(); apply(true); }
  function clear() { Object.keys(state).forEach(function (k) { state[k] = ''; }); paint(); apply(true); }
  box.addEventListener('click', function (ev) {
    var c = ev.target.closest('.chip'); if (c) set(c.dataset.f, c.dataset.v);
  });
  box.addEventListener('change', function (ev) {
    var el = ev.target; if (el.dataset.f) set(el.dataset.f, el.value);
  });
  var timer;
  box.addEventListener('input', function (ev) {
    var el = ev.target; if (el.dataset.f !== 'q') return;
    clearTimeout(timer);
    timer = setTimeout(function () { state.q = el.value; state.p = ''; apply(true); }, 150);
  });
  onlyzh.addEventListener('click', function () { set('zh', state.zh ? '' : '1'); });
  document.getElementById('reset').addEventListener('click', clear);
  document.getElementById('reset2').addEventListener('click', clear);
  pager.addEventListener('click', function (ev) {
    var b = ev.target.closest('button'); if (!b || b.disabled) return;
    state.p = b.dataset.p; draw(); sync();
    var top = document.getElementById('filters').getBoundingClientRect().top + window.pageYOffset - 76;
    window.scrollTo(0, top);
  });
  paint(); apply(false);
})();
