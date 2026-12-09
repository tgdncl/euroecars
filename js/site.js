// Small helpers for euroecars.com: search + sort on the home page, sortable compare table.
(function () {
  var grid = document.getElementById("car-grid");
  if (grid) {
    var cards = Array.prototype.slice.call(grid.children);
    var search = document.getElementById("search");
    var sort = document.getElementById("sort");
    var none = document.getElementById("no-results");
    var update = function () {
      var q = search.value.trim().toLowerCase();
      var key = sort.value;
      var list = cards.slice();
      if (key) {
        var asc = key === "cheap" || key === "accel";
        var field = key === "cheap" ? "price" : key;
        list.sort(function (a, b) {
          var x = parseFloat(a.dataset[field]), y = parseFloat(b.dataset[field]);
          return asc ? x - y : y - x;
        });
      }
      var shown = 0;
      list.forEach(function (c) {
        var match = !q || c.dataset.name.indexOf(q) !== -1;
        c.hidden = !match;
        if (match) shown++;
        grid.appendChild(c);
      });
      none.hidden = shown > 0;
    };
    search.addEventListener("input", update);
    sort.addEventListener("change", update);
  }

  var table = document.getElementById("compare");
  if (table) {
    var tbody = table.tBodies[0];
    table.querySelectorAll("th[data-sort]").forEach(function (th) {
      th.addEventListener("click", function () {
        var col = th.cellIndex;
        var asc = th.hasAttribute("data-asc");
        var rows = Array.prototype.slice.call(tbody.rows);
        rows.sort(function (a, b) {
          var x = parseFloat(a.cells[col].dataset.v), y = parseFloat(b.cells[col].dataset.v);
          return asc ? x - y : y - x;
        });
        rows.forEach(function (r) { tbody.appendChild(r); });
        table.querySelectorAll("th").forEach(function (h) { h.classList.remove("sorted"); });
        th.classList.add("sorted");
      });
    });
  }
})();

// Drag-to-turn car viewer on car pages
(function () {
  var tables = document.querySelectorAll(".turntable");
  Array.prototype.forEach.call(tables, function (t) {
    var imgs = t.querySelectorAll(".tt-stage img"), dots = t.querySelectorAll(".tt-dots span");
    var n = imgs.length, cur = 0, startX = null, startI = 0, STEP = 70;
    function show(i) {
      i = ((i % n) + n) % n;
      if (i === cur) return;
      imgs[cur].classList.remove("on"); dots[cur] && dots[cur].classList.remove("on");
      cur = i;
      imgs[cur].classList.add("on"); dots[cur] && dots[cur].classList.add("on");
      t.setAttribute("aria-valuenow", cur + 1);
    }
    function used() { t.classList.add("used"); }
    t.addEventListener("pointerdown", function (ev) {
      if (ev.target.closest(".tt-btn")) return;
      startX = ev.clientX; startI = cur; t.classList.add("dragging");
      t.setPointerCapture && t.setPointerCapture(ev.pointerId);
    });
    t.addEventListener("pointermove", function (ev) {
      if (startX === null) return;
      var d = ev.clientX - startX;
      if (Math.abs(d) > 4) used();
      show(startI - Math.round(d / STEP));
    });
    function end() { startX = null; t.classList.remove("dragging"); }
    t.addEventListener("pointerup", end); t.addEventListener("pointercancel", end);
    t.querySelector(".tt-prev").addEventListener("click", function () { used(); show(cur - 1); });
    t.querySelector(".tt-next").addEventListener("click", function () { used(); show(cur + 1); });
    t.addEventListener("keydown", function (ev) {
      if (ev.key === "ArrowLeft") { used(); show(cur - 1); ev.preventDefault(); }
      if (ev.key === "ArrowRight") { used(); show(cur + 1); ev.preventDefault(); }
    });
  });
})();
