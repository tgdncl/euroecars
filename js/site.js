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
