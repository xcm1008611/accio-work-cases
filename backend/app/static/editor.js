// 后台的内容编辑器：把一条内容（JSON）变成能填的表单，保存时再拼回去。
// 不认识的字段也照样能改；“改原文”可以直接改 JSON。没开脚本时页面上就是那个原文框。
(function () {
  var box = document.getElementById('editor'), ta = document.getElementById('doc-data'), toggle = document.getElementById('raw-toggle');
  if (!box || !ta) return;
  var cfg = JSON.parse(document.getElementById('editor-config').value), doc, raw = false, dirty = false, redraw = {};
  try { doc = JSON.parse(ta.value); } catch (e) { return; }      // 原文坏了（上次没存成）：留着原文框让人改
  if (!doc || typeof doc !== 'object' || Array.isArray(doc)) return;

  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function btn(text, fn, cls) {
    var b = el('button', 'mini' + (cls ? ' ' + cls : ''), text);
    b.type = 'button';
    b.addEventListener('click', fn);
    return b;
  }
  function label(k) {
    if (cfg.labels[k]) return cfg.labels[k];
    var st = (cfg.enums.stage || []).filter(function (o) { return o[0] === k; })[0];      // 按环节分的设置：显示环节的名字
    return st ? st[1] : k;
  }
  function clone(v) { return JSON.parse(JSON.stringify(v)); }
  function blank(v) {
    if (Array.isArray(v)) return [];
    if (v && typeof v === 'object') { var o = {}; Object.keys(v).forEach(function (k) { o[k] = blank(v[k]); }); return o; }
    return typeof v === 'number' ? 0 : typeof v === 'boolean' ? false : v === null ? null : '';
  }
  function fresh(arr, key) { return cfg.templates[key] !== undefined ? clone(cfg.templates[key]) : arr.length ? blank(arr[0]) : ''; }
  function isTable(v) { return v && typeof v === 'object' && Array.isArray(v.head) && Array.isArray(v.rows); }
  function fit(t) { if (t.offsetParent) { t.style.height = 'auto'; t.style.height = (t.scrollHeight + 2) + 'px'; } }
  function fitAll(root) { [].forEach.call(root.querySelectorAll('textarea'), fit); }
  function changed() { dirty = true; }

  // ---------- 一个格子 ----------
  function text(parent, key) {
    var t = el('textarea');
    t.rows = 1;
    t.value = parent[key];
    t.addEventListener('input', function () { parent[key] = t.value; changed(); fit(t); });
    return t;
  }
  function input(parent, key, name) {
    var v = parent[key], e, opts = typeof key === 'string' && cfg.enums[key];
    if (typeof v === 'boolean') {
      e = el('input'); e.type = 'checkbox'; e.checked = v;
      e.addEventListener('change', function () { parent[key] = e.checked; changed(); });
    } else if (typeof v === 'number') {
      e = el('input'); e.type = 'number'; e.value = v;
      e.addEventListener('input', function () { parent[key] = e.value === '' ? 0 : Number(e.value); changed(); });
    } else if (opts) {
      e = el('select');
      if (!opts.some(function (o) { return o[0] === v; })) e.appendChild(new Option(v || '请选择', v));
      opts.forEach(function (o) { e.appendChild(new Option(o[1], o[0])); });
      e.value = v;
      e.addEventListener('change', function () { parent[key] = e.value; changed(); });
    } else e = text(parent, key);
    if (cfg.readonly.indexOf(key) >= 0) e.disabled = true;
    return e;
  }

  // ---------- 表格 ----------
  function table(parent, key) {
    var wrap = el('div', 'tbl');
    function draw() {
      var t = parent[key];
      wrap.textContent = '';
      if (!t) {
        wrap.appendChild(btn('＋ 加表格', function () { parent[key] = { head: ['', ''], rows: [['', '']] }; changed(); draw(); }, 'add'));
        return;
      }
      t.rows.forEach(function (r) { while (r.length < t.head.length) r.push(''); r.length = t.head.length; });
      var tb = el('table'), tr = el('tr');
      t.head.forEach(function (h, ci) {
        var th = el('th');
        th.appendChild(text(t.head, ci));
        if (t.head.length > 1) th.appendChild(btn('×', function () { t.head.splice(ci, 1); t.rows.forEach(function (r) { r.splice(ci, 1); }); changed(); draw(); }, 'x'));
        tr.appendChild(th);
      });
      tr.appendChild(el('th'));
      tb.appendChild(tr);
      t.rows.forEach(function (r, ri) {
        var row = el('tr');
        r.forEach(function (c, ci) { var td = el('td'); td.appendChild(text(r, ci)); row.appendChild(td); });
        var td = el('td');
        td.appendChild(btn('×', function () { t.rows.splice(ri, 1); changed(); draw(); }, 'x'));
        row.appendChild(td);
        tb.appendChild(row);
      });
      wrap.appendChild(tb);
      var tools = el('p', 'tools');
      tools.appendChild(btn('＋ 加一行', function () { t.rows.push(t.head.map(function () { return ''; })); changed(); draw(); }, 'add'));
      tools.appendChild(btn('＋ 加一列', function () { t.head.push(''); changed(); draw(); }, 'add'));
      tools.appendChild(btn('去掉表格', function () { parent[key] = null; changed(); draw(); }));
      wrap.appendChild(tools);
      fitAll(wrap);
    }
    draw();
    return wrap;
  }

  // ---------- 一组内容：能加、能删、能调顺序 ----------
  function list(parent, key, top, onCount) {
    var wrap = el('div', 'list'), unit = key === 'steps' ? '步' : '条';
    function draw() {
      var arr = parent[key];
      wrap.textContent = '';
      arr.forEach(function (item, i) {
        var big = item && typeof item === 'object', it = el('div', big ? 'item big' : 'item'), tools = el('span', 'tools');
        function move(to) { var x = arr.splice(i, 1)[0]; arr.splice(to, 0, x); changed(); draw(); }
        if (i > 0) tools.appendChild(btn('↑', function () { move(i - 1); }));
        if (i < arr.length - 1) tools.appendChild(btn('↓', function () { move(i + 1); }));
        if (top && (key === 'images' || key === 'images_hidden')) {
          tools.appendChild(btn(key === 'images' ? '隐藏' : '显示', function () {
            var other = key === 'images' ? 'images_hidden' : 'images', x = arr.splice(i, 1)[0];
            if (key === 'images') x.reason = x.reason || '运营手动隐藏'; else delete x.reason;
            (doc[other] = doc[other] || []).push(x);
            changed();
            draw();
            if (redraw[other]) redraw[other](); else render();
          }));
        }
        tools.appendChild(btn('删', function () { arr.splice(i, 1); changed(); draw(); }));
        if (big) {
          var head = el('div', 'ihead');
          head.appendChild(el('b', '', '第 ' + (i + 1) + ' ' + unit));
          head.appendChild(tools);
          it.appendChild(head);
          it.appendChild(field(arr, i, false));
        } else {
          it.appendChild(field(arr, i, false));
          it.appendChild(tools);
        }
        wrap.appendChild(it);
      });
      wrap.appendChild(btn('＋ 加一' + unit, function () { arr.push(fresh(arr, key)); changed(); draw(); }, 'add'));
      if (onCount) onCount(arr.length);
      fitAll(wrap);
    }
    if (top) redraw[key] = draw;
    draw();
    return wrap;
  }

  // ---------- 一块内容：每个字段一行 ----------
  function object(o, top) {
    var wrap = el('div', 'obj');
    if (typeof o.src === 'string' && /^https:\/\//.test(o.src)) {
      var img = el('img', 'thumb');
      img.src = o.src; img.alt = ''; img.loading = 'lazy'; img.referrerPolicy = 'no-referrer';
      wrap.appendChild(img);
    }
    var keys = Object.keys(o);
    if (top) keys = (cfg.order || []).filter(function (k) { return k in o; }).concat(keys.filter(function (k) { return (cfg.order || []).indexOf(k) < 0; }));
    keys.forEach(function (k) {
      var v = o[k], big = (v && typeof v === 'object') || k === 'table';
      if (top && big) {                                    // 最外层的大块收成一节，点开再改
        var sec = el('details', 'sec'), sum = el('summary'), n = el('i');
        sec.open = !!cfg.open;
        sum.appendChild(document.createTextNode(label(k)));
        sum.appendChild(n);
        sec.appendChild(sum);
        sec.appendChild(field(o, k, true, function (c) { n.textContent = c; }));
        sec.addEventListener('toggle', function () { fitAll(sec); });
        wrap.appendChild(sec);
      } else {
        var row = el(big ? 'div' : 'label', big ? 'row big' : 'row');
        row.appendChild(el('span', 'k', label(k)));
        row.appendChild(field(o, k, false));
        wrap.appendChild(row);
      }
    });
    return wrap;
  }

  function field(parent, key, top, onCount) {
    var v = parent[key];
    if (key === 'table' || isTable(v)) return table(parent, key);
    if (v === null || v === undefined) return el('span', 'nil', '（空）');
    if (Array.isArray(v)) return list(parent, key, top, onCount);
    if (typeof v === 'object') return object(v, false);
    return input(parent, key);
  }

  function render() {
    redraw = {};
    box.textContent = '';
    box.appendChild(object(doc, true));
    fitAll(box);
  }

  // ---------- 表单和原文之间切换 ----------
  toggle.hidden = false;
  ta.hidden = true;
  render();
  toggle.addEventListener('click', function () {
    if (!raw) {
      ta.value = JSON.stringify(doc, null, 2);
    } else {
      try { doc = JSON.parse(ta.value); } catch (e) { alert('原文的格式不对，改好了才能切回表单。\n' + e.message); return; }
      render();
    }
    raw = !raw;
    ta.hidden = !raw;
    box.hidden = raw;
    toggle.textContent = raw ? '回到表单' : '改原文';
  });
  ta.addEventListener('input', changed);
  ta.form.addEventListener('submit', function (ev) {
    if (raw) {
      try { JSON.parse(ta.value); } catch (e) { ev.preventDefault(); alert('原文的格式不对，没法保存。\n' + e.message); return; }
    } else ta.value = JSON.stringify(doc);
    dirty = false;
  });
  window.addEventListener('beforeunload', function (ev) { if (dirty) { ev.preventDefault(); ev.returnValue = ''; } });
  window.addEventListener('resize', function () { fitAll(box); });
})();
