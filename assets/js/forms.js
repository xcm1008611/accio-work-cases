// 需求市场和合作页的表单：把内容发给后端（form 上的 data-api），在按钮旁边告诉用户结果
(function () {
  [].forEach.call(document.querySelectorAll('form[data-api]'), function (form) {
    var msg = form.querySelector('.post-msg'), btn = form.querySelector('button[type=submit]');
    function say(text, bad) { msg.textContent = text; msg.classList.toggle('bad', !!bad); }
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      if (btn.disabled) return;
      var data = {};
      [].forEach.call(form.elements, function (el) { if (el.name) data[el.name] = el.value; });
      btn.disabled = true;
      say('正在提交…');
      fetch(form.dataset.api, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) })
        .then(function (r) {
          // 只放了页面、没接后端的地方（比如 GitHub 上的展示版）：接口不存在，直接说明白
          if (r.status === 404 || r.status === 405) return { error: '这里是展示版，暂时还不能在线提交' };
          return r.json().catch(function () { return {}; });
        })
        .then(function (d) {
          if (d.ok) { form.reset(); say(form.dataset.ok); } else say(d.error || '没提交上，过一会儿再试', true);
        }, function () { say('没提交上，请检查网络后再试', true); })
        .then(function () { btn.disabled = false; });
    });
  });
  // 合作方式卡片上的“登记意向”：跳到表单并选好对应的合作方式
  document.addEventListener('click', function (ev) {
    var a = ev.target.closest('a[data-kind]'), sel = document.querySelector('#apply-form select[name=kind]');
    if (a && sel) sel.value = a.dataset.kind;
  });
})();
