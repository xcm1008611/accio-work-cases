// 需求市场：按环节筛选示例需求。发布表单的提交在 forms.js
(function () {
  var tabs = document.getElementById('need-tabs'), needs = [].slice.call(document.querySelectorAll('#needs .need'));
  tabs.addEventListener('click', function (ev) {
    var b = ev.target.closest('button');
    if (!b) return;
    tabs.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b); });
    needs.forEach(function (n) { n.hidden = !!b.dataset.v && n.dataset.st !== b.dataset.v; });
  });
})();
