setInterval(function () {
  var m = document.getElementById('route-meters');
  var mn = document.getElementById('route-minutes');
  var mp = document.getElementById('route-meters-pill');
  var mnp = document.getElementById('route-minutes-pill');
  if (m && mp) mp.textContent = m.textContent;
  if (mn && mnp) mnp.textContent = mn.textContent;
}, 500);
