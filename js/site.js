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

// 360° car viewer on car pages.
// The photos run front -> side -> back with the hood on the left; the script adds mirrored
// copies for the way back round (hood on the right), so dragging spins the car all the way.
// While dragging it blends smoothly between neighbouring photos, and glides on after you let go.
(function () {
  Array.prototype.forEach.call(document.querySelectorAll(".turntable"), function (t) {
    var stage = t.querySelector(".tt-stage");
    var base = Array.prototype.slice.call(stage.querySelectorAll("img"));
    var frames = base.slice();
    for (var i = base.length - 1; i >= 0; i--) {
      if (base[i].hasAttribute("data-straight")) continue;   // a straight-on view looks the same mirrored
      var m = base[i].cloneNode();
      m.classList.toggle("flip"); m.classList.remove("on"); m.alt = "";
      stage.appendChild(m); frames.push(m);
    }
    var N = frames.length, pos = 0, vel = 0, raf = null, drag = null;
    frames.forEach(function (f) { if (f.decode) f.decode().catch(function () {}); });  // ready before the first drag

    function render() {
      var p = ((pos % N) + N) % N, a = Math.floor(p), b = (a + 1) % N, k = p - a;
      // quick dissolve in the middle of each step, so you mostly see one clean photo
      k = Math.min(1, Math.max(0, (k - 0.3) / 0.4)); k = k * k * (3 - 2 * k);
      for (var i = 0; i < N; i++) {
        var f = frames[i], o = i === a ? 1 : i === b ? k : 0;
        f.style.opacity = o; f.style.zIndex = i === b ? 2 : i === a ? 1 : 0;
      }
      t.setAttribute("aria-valuenow", Math.round(p) % N + 1);
    }
    function stepPx() { return Math.max(28, t.clientWidth / N * 0.9); }  // about one full turn per drag across
    function glide() {
      raf = null;
      if (drag) return;
      if (Math.abs(vel) > 0.004) { pos += vel; vel *= 0.92; }
      else {                                          // settle on the nearest photo
        var target = Math.round(pos), dpos = target - pos;
        if (Math.abs(dpos) < 0.003) { pos = target; render(); return; }
        pos += dpos * 0.18;
      }
      render(); raf = requestAnimationFrame(glide);
    }
    function kick() { if (!raf) raf = requestAnimationFrame(glide); }

    t.addEventListener("pointerdown", function (ev) {
      drag = { x: ev.clientX, pos: pos, lastX: ev.clientX, lastT: performance.now() };
      vel = 0; t.classList.add("dragging");
      t.setPointerCapture && t.setPointerCapture(ev.pointerId);
    });
    t.addEventListener("pointermove", function (ev) {
      if (!drag) return;
      var now = performance.now(), dx = ev.clientX - drag.x;
      if (Math.abs(dx) > 3) t.classList.add("used");
      pos = drag.pos - dx / stepPx();
      var dt = Math.max(now - drag.lastT, 1);
      vel = 0.8 * vel + 0.2 * (-(ev.clientX - drag.lastX) / stepPx()) * (16 / dt);
      drag.lastX = ev.clientX; drag.lastT = now;
      render();
    });
    function end() {
      if (!drag) return;
      if (performance.now() - drag.lastT > 80) vel = 0;   // held still before letting go: no glide
      drag = null; t.classList.remove("dragging"); kick();
    }
    t.addEventListener("pointerup", end); t.addEventListener("pointercancel", end);
    t.addEventListener("keydown", function (ev) {
      if (ev.key === "ArrowLeft" || ev.key === "ArrowRight") {
        t.classList.add("used"); vel = 0;
        pos = Math.round(pos) + (ev.key === "ArrowRight" ? 1 : -1); kick(); ev.preventDefault();
      }
    });
    render();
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

// Car pages: switch between the 360° 3D model and the real photos
(function () {
  Array.prototype.forEach.call(document.querySelectorAll(".viewer"), function (v) {
    var tabs = v.querySelectorAll(".view-tabs button");
    Array.prototype.forEach.call(tabs, function (b) {
      b.addEventListener("click", function () {
        Array.prototype.forEach.call(tabs, function (x) { x.setAttribute("aria-selected", x === b ? "true" : "false"); });
        Array.prototype.forEach.call(v.querySelectorAll(".view"), function (p) { p.hidden = !p.classList.contains(b.dataset.view); });
      });
    });
    var mv = v.querySelector("model-viewer"), fig = v.querySelector(".v3d");
    if (mv) mv.addEventListener("camera-change", function (ev) {
      if (ev.detail && ev.detail.source === "user-interaction") fig.classList.add("used");
    });
  });
})();
