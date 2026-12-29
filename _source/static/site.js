// Topic filter on /blog
(function () {
  var chips = document.querySelectorAll('.chip');
  if (!chips.length) return;
  function apply(f) {
    chips.forEach(function (c) { c.classList.toggle('is-on', c.dataset.filter === f); });
    document.querySelectorAll('.archive .row').forEach(function (r) {
      r.classList.toggle('is-hidden', f !== 'all' && (' ' + r.dataset.cats + ' ').indexOf(' ' + f + ' ') < 0);
    });
    document.querySelectorAll('.archive .year').forEach(function (y) {
      y.classList.toggle('is-hidden', !y.querySelector('.row:not(.is-hidden)'));
    });
  }
  chips.forEach(function (c) {
    c.addEventListener('click', function () {
      apply(c.dataset.filter);
      history.replaceState(null, '', c.dataset.filter === 'all' ? location.pathname : '#' + c.dataset.filter);
    });
  });
  var h = location.hash.slice(1);
  if (h && document.querySelector('.chip[data-filter="' + h + '"]')) apply(h);
})();

// Lightbox for galleries
(function () {
  var items = document.querySelectorAll('.g-item');
  if (!items.length) return;
  var lb = document.createElement('div');
  lb.className = 'lb';
  lb.innerHTML = '<img alt="">';
  document.body.appendChild(lb);
  var img = lb.querySelector('img');
  items.forEach(function (a) {
    a.addEventListener('click', function (e) {
      e.preventDefault();
      img.src = a.href;
      lb.classList.add('is-open');
    });
  });
  lb.addEventListener('click', function () { lb.classList.remove('is-open'); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') lb.classList.remove('is-open'); });
})();
