// Small helpers for euroecars.com: search + sort on the home page, sortable compare table.
(function () {
  var list = document.getElementById("car-list");
  if (list) {
    var sections = Array.prototype.slice.call(list.querySelectorAll(".cat-section"));
    var grids = sections.map(function (s) { return s.querySelector(".car-grid"); });
    var original = grids.map(function (g) { return Array.prototype.slice.call(g.children); });
    var search = document.getElementById("search");
    var sort = document.getElementById("sort");
    var none = document.getElementById("no-results");
    var chips = Array.prototype.slice.call(document.querySelectorAll(".chips .chip"));
    var cat = "";
    var update = function () {
      var q = search.value.trim().toLowerCase();
      var key = sort.value;
      var shown = 0;
      sections.forEach(function (sec, i) {
        var cards = original[i].slice();
        if (key) {
          var asc = key === "cheap" || key === "accel";
          var field = key === "cheap" ? "price" : key;
          cards.sort(function (a, b) {
            var x = parseFloat(a.dataset[field]), y = parseFloat(b.dataset[field]);
            if (field === "price" && (x < 0 || y < 0)) return y - x;   // no price: always last
            return asc ? x - y : y - x;
          });
        }
        var inSec = 0;
        cards.forEach(function (c) {
          var match = (!q || c.dataset.name.indexOf(q) !== -1);
          c.hidden = !match;
          if (match) inSec++;
          grids[i].appendChild(c);
        });
        sec.hidden = inSec === 0 || (cat && sec.dataset.cat !== cat);
        if (!sec.hidden) shown += inSec;
      });
      none.hidden = shown > 0;
    };
    chips.forEach(function (ch) {
      ch.addEventListener("click", function () {
        cat = ch.dataset.cat;
        chips.forEach(function (x) { x.classList.toggle("on", x === ch); x.setAttribute("aria-pressed", x === ch); });
        update();
      });
    });
    if (location.hash) {
      var h = location.hash.slice(1);
      chips.forEach(function (ch) { if (ch.dataset.cat === h) ch.click(); });
    }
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
    var n = imgs.length, cur = 0, startX = null, startI = 0, STEP = 50;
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
    t.addEventListener("keydown", function (ev) {
      if (ev.key === "ArrowLeft") { used(); show(cur - 1); ev.preventDefault(); }
      if (ev.key === "ArrowRight") { used(); show(cur + 1); ev.preventDefault(); }
    });
  });
})();

// Currency menu: shows every price in the chosen currency and remembers the choice
(function () {
  var menu = document.querySelector(".dd.cur");
  if (!menu) return;
  var b = document.body, rates = JSON.parse(b.dataset.rates || "{}");
  var locale = b.dataset.locale || "en-GB", mfmt = b.dataset.mfmt || "€{m} million";
  var SYM = { EUR: "€", USD: "$", PHP: "₱", AED: locale.indexOf("ar") === 0 ? "د.إ" : "AED" };
  var ICON = { EUR: "€", USD: "$", PHP: "₱", AED: "د.إ" };
  var cur = "EUR";
  try { var saved = localStorage.getItem("currency"); if (saved && rates[saved]) cur = saved; } catch (err) {}
  function show(c) {
    cur = c;
    var r = rates[c] || 1;
    document.querySelectorAll(".money").forEach(function (el) {
      var v = parseFloat(el.dataset.eur) * r, txt;
      if (v >= 1e6) {
        var m = new Intl.NumberFormat(locale, { maximumFractionDigits: v >= 1e8 ? 0 : 1 }).format(v / 1e6);
        txt = mfmt.replace("{m}", m).replace("€", SYM[c]);
      } else {
        v = c === "EUR" ? v : Math.round(v / 1000) * 1000;
        txt = new Intl.NumberFormat(locale, { style: "currency", currency: c, maximumFractionDigits: 0 }).format(v);
      }
      el.textContent = txt;
    });
    document.getElementById("cur-sym").textContent = ICON[c];
    document.getElementById("cur-code").textContent = c;
    menu.querySelectorAll("button[data-cur]").forEach(function (btn) {
      if (btn.dataset.cur === c) btn.setAttribute("aria-current", "true"); else btn.removeAttribute("aria-current");
    });
  }
  menu.querySelectorAll("button[data-cur]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      try { localStorage.setItem("currency", btn.dataset.cur); } catch (err) {}
      show(btn.dataset.cur);
      menu.open = false;
    });
  });
  show(cur);
})();

// Close an open menu when clicking elsewhere, or opening the other one
document.addEventListener("click", function (ev) {
  document.querySelectorAll("details.dd[open]").forEach(function (d) { if (!d.contains(ev.target)) d.open = false; });
});
