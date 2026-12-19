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

// Compare page: pick two cars side by side, filter and sort the table
(function () {
  var data = document.getElementById("cars-data");
  if (!data) return;
  var cars = JSON.parse(data.textContent), by = {};
  cars.forEach(function (c) { by[c.slug] = c; });
  var selA = document.getElementById("selA"), selB = document.getElementById("selB"), body = document.getElementById("h2h-body");
  var ROWS = [
    { k: "price", label: "Price / value", show: function (c) { return c.price ? '<span class="money" data-eur="' + c.price + '"></span>' : "—"; }, num: "price" },
    { k: "hp", label: "Power", show: function (c) { return c.hp ? c.hp.toLocaleString("en-GB") + " hp" : "—"; }, num: "hp", best: "max" },
    { k: "accel", label: "0–100 km/h", show: function (c) { return c.accel ? c.accel_text + " s" : "—"; }, num: "accel", best: "min" },
    { k: "top", label: "Top speed", show: function (c) { return c.top ? c.top.toLocaleString("en-GB") + " km/h" : "—"; }, num: "top", best: "max" },
    { k: "engine", label: "Engine", show: function (c) { return c.engine; } },
    { k: "units", label: "How many made", show: function (c) { return c.units; } },
    { k: "country", label: "Country", show: function (c) { return c.country; } },
    { k: "years", label: "Years", show: function (c) { return c.years; } }
  ];
  function pct(r, c, a, b) {
    var x = c[r.num], m = Math.max(a[r.num] || 0, b[r.num] || 0);
    if (!x || !m) return 0;
    if (r.best === "min") { var mn = Math.min(a[r.num] || 99, b[r.num] || 99); return Math.round(mn / x * 100); }
    if (r.num === "price") return Math.round(Math.log(x) / Math.log(m) * 100);
    return Math.round(x / m * 100);
  }
  function side(c, wins) {
    return '<div class="h2h-car"><a href="cars/' + c.slug + '.html"><span class="h2h-photo">' +
      (c.photo ? '<img class="ph-bg" src="' + c.photo + '" alt="" aria-hidden="true"><img class="ph-main" src="' + c.photo + '" alt="' + c.name + '">' : "") +
      '</span><span class="h2h-make">' + c.make + '</span><span class="h2h-name">' + c.model + '</span></a>' +
      '<span class="h2h-wins">' + wins + (wins === 1 ? " win" : " wins") + '</span></div>';
  }
  function render() {
    var a = by[selA.value], b = by[selB.value], wa = 0, wb = 0, rows = "";
    ROWS.forEach(function (r) {
      var cls = ["", ""];
      if (r.best && a[r.num] && b[r.num] && a[r.num] !== b[r.num]) {
        var aw = r.best === "max" ? a[r.num] > b[r.num] : a[r.num] < b[r.num];
        cls[aw ? 0 : 1] = " win"; if (aw) wa++; else wb++;
      }
      var bar = function (c, i) {
        return r.num ? '<span class="h2h-bar"><i style="width:' + pct(r, c, a, b) + '%"></i></span>' : "";
      };
      rows += '<div class="h2h-row"><div class="h2h-v' + cls[0] + '">' + r.show(a) + bar(a) + '</div><div class="h2h-l">' + r.label +
        '</div><div class="h2h-v' + cls[1] + '">' + r.show(b) + bar(b) + '</div></div>';
    });
    body.innerHTML = '<div class="h2h-top">' + side(a, wa) + '<div class="h2h-vs">VS</div>' + side(b, wb) + '</div>' + rows;
    if (window.refreshMoney) window.refreshMoney();
  }
  var opts = cars.map(function (c) { return '<option value="' + c.slug + '">' + c.name + '</option>'; }).join("");
  selA.innerHTML = opts; selB.innerHTML = opts;
  var qs = new URLSearchParams(location.search);
  selA.value = by[qs.get("a")] ? qs.get("a") : "rimac-nevera";
  selB.value = by[qs.get("b")] ? qs.get("b") : "ferrari-f80";
  selA.addEventListener("change", render); selB.addEventListener("change", render);
  render();

  // "Compare" buttons in the table fill slot A, then B, and scroll up
  var next = 1;
  document.querySelectorAll(".cmp-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      (next ? selB : selA).value = btn.dataset.slug; next = next ? 0 : 1;
      render(); document.getElementById("h2h").scrollIntoView({ behavior: "smooth", block: "start" });
    });
  });

  // filter chips for the table
  var chips = document.querySelectorAll(".cmp-chips .chip");
  chips.forEach(function (ch) {
    ch.addEventListener("click", function () {
      chips.forEach(function (x) { x.classList.toggle("on", x === ch); });
      document.querySelectorAll("#compare tbody tr").forEach(function (tr) { tr.hidden = !!ch.dataset.cat && tr.dataset.cat !== ch.dataset.cat; });
    });
  });
})();

// Currency menu: shows every price in the chosen currency and remembers the choice
(function () {
  var menu = document.querySelector(".dd.cur");
  if (!menu) return;
  var b = document.body, rates = JSON.parse(b.dataset.rates || "{}");
  var locale = b.dataset.locale || "en-GB", mfmt = b.dataset.mfmt || "€{m} million";
  var SYM = { EUR: "€", USD: "$", PHP: "₱", AED: "AED " };
  var ICON = { EUR: "€", USD: "$", PHP: "₱", AED: "AED" };
  var cur = b.dataset.cur || "USD";
  try { var saved = localStorage.getItem("currency"); if (saved && rates[saved]) cur = saved; } catch (err) {}
  function refresh() {
    var c = cur, r = rates[c] || 1;
    document.querySelectorAll(".money").forEach(function (el) {
      var v = parseFloat(el.dataset.eur) * r, txt;
      if (v >= 1e6) {
        var m = new Intl.NumberFormat(locale, { maximumFractionDigits: v >= 1e8 ? 0 : 1 }).format(v / 1e6);
        txt = mfmt.replace("{m}", m).replace("€", SYM[c]);
      } else {
        v = c === "EUR" ? v : Math.round(v / 1000) * 1000;
        txt = SYM[c] + new Intl.NumberFormat(locale, { maximumFractionDigits: 0 }).format(v);
      }
      el.textContent = txt;
    });
  }
  window.refreshMoney = refresh;   // other scripts call this after adding prices to the page
  function show(c) {
    cur = c;
    refresh();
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
