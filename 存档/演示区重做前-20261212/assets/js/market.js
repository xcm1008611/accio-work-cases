// 需求市场：按环节筛选示例需求；发布表单只是演示，不会把内容发到任何地方
(function () {
  var tabs = document.getElementById('need-tabs'), needs = [].slice.call(document.querySelectorAll('#needs .need'));
  tabs.addEventListener('click', function (ev) {
    var b = ev.target.closest('button');
    if (!b) return;
    tabs.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b); });
    needs.forEach(function (n) { n.hidden = !!b.dataset.v && n.dataset.st !== b.dataset.v; });
  });
  document.getElementById('post-form').addEventListener('submit', function (ev) {
    ev.preventDefault();
    document.getElementById('post-msg').textContent = '演示原型，暂时不接收提交，内容没有发出去。';
  });
})();
