(function () {
  "use strict";
  var CFG = window.DH_CONFIG;
  var T = window.DH_TEXT;
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- Header: solid on scroll, mobile menu ---------- */
  var header = document.querySelector(".site-header");
  var nav = document.getElementById("site-nav");
  var toggle = document.querySelector(".menu-toggle");
  function onScroll() { header.classList.toggle("is-solid", window.scrollY > 40 || header.classList.contains("menu-open")); }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  function setMenu(open) {
    nav.classList.toggle("is-open", open);
    header.classList.toggle("menu-open", open);
    toggle.setAttribute("aria-expanded", String(open));
    toggle.setAttribute("aria-label", open ? T.close : T.menu);
    toggle.innerHTML = open ? ICON_CLOSE : ICON_MENU;
    onScroll();
  }
  var ICON_MENU = toggle.innerHTML;
  var ICON_CLOSE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>';
  toggle.addEventListener("click", function () { setMenu(!nav.classList.contains("is-open")); });
  nav.addEventListener("click", function (e) { if (e.target.closest("a")) setMenu(false); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && nav.classList.contains("is-open")) { setMenu(false); toggle.focus(); } });

  /* ---------- Hero slider ---------- */
  var hero = document.querySelector(".hero");
  var bgs = Array.prototype.slice.call(hero.querySelectorAll(".slide-bg"));
  var copies = Array.prototype.slice.call(hero.querySelectorAll(".slide-copy"));
  var dots = Array.prototype.slice.call(hero.querySelectorAll(".hero__dot"));
  var countEl = hero.querySelector(".hero__count b");
  var captionEl = hero.querySelector(".hero__caption");
  var pauseBtn = hero.querySelector("[data-action='pause']");
  var DURATION = 7000;
  var current = 0, timer = null, paused = reduceMotion, hoverPause = false;
  hero.style.setProperty("--dur", DURATION + "ms");

  function imgUrl(id) {
    var w = Math.min(2560, Math.ceil((window.innerWidth * (window.devicePixelRatio || 1)) / 320) * 320);
    return "https://images.unsplash.com/" + id + "?auto=format&fit=crop&w=" + w + "&q=72";
  }
  function loadBg(i) {
    var el = bgs[i].querySelector(".slide-bg__img");
    if (el.dataset.loaded) return;
    el.dataset.loaded = "1";
    var url = imgUrl(el.dataset.photo);
    var probe = new Image();
    probe.onload = function () { el.style.setProperty("--img", "url('" + url + "')"); };
    probe.src = url;
  }

  function show(i, user) {
    i = (i + bgs.length) % bgs.length;
    loadBg(i); loadBg((i + 1) % bgs.length);
    bgs.forEach(function (b, k) { b.classList.toggle("is-active", k === i); });
    copies.forEach(function (c, k) {
      var on = k === i;
      c.classList.toggle("is-active", on);
      c.setAttribute("aria-hidden", String(!on));
    });
    dots.forEach(function (d, k) {
      d.classList.remove("is-active");
      d.classList.toggle("is-done", k < i);
      d.setAttribute("aria-current", k === i ? "true" : "false");
    });
    // restart progress animation
    void dots[i].offsetWidth;
    dots[i].classList.add("is-active");
    countEl.textContent = String(i + 1).padStart(2, "0");
    captionEl.textContent = copies[i].dataset.caption;
    current = i;
    schedule();
    copyBox.setAttribute("aria-live", user ? "polite" : "off");
  }
  function schedule() {
    clearTimeout(timer);
    if (paused || hoverPause) return;
    timer = setTimeout(function () { show(current + 1); }, DURATION);
  }
  function setPaused(p) {
    paused = p;
    hero.classList.toggle("is-paused", p || hoverPause);
    pauseBtn.setAttribute("aria-label", p ? T.play : T.pause);
    pauseBtn.innerHTML = p ? ICON_PLAY : ICON_PAUSE;
    if (!p) show(current); else clearTimeout(timer);
  }
  var ICON_PAUSE = pauseBtn.innerHTML;
  var ICON_PLAY = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5.5v13l11-6.5z"/></svg>';

  hero.querySelector("[data-action='prev']").addEventListener("click", function () { show(current - 1, true); });
  hero.querySelector("[data-action='next']").addEventListener("click", function () { show(current + 1, true); });
  pauseBtn.addEventListener("click", function () { setPaused(!paused); });
  dots.forEach(function (d, k) { d.addEventListener("click", function () { show(k, true); }); });

  var copyBox = hero.querySelector(".hero__copy");
  copyBox.addEventListener("mouseenter", function () { hoverPause = true; hero.classList.add("is-paused"); clearTimeout(timer); });
  copyBox.addEventListener("mouseleave", function () { hoverPause = false; hero.classList.toggle("is-paused", paused); schedule(); });
  hero.addEventListener("keydown", function (e) {
    if (e.target.closest("input, textarea")) return;
    if (e.key === "ArrowRight") show(current + 1, true);
    if (e.key === "ArrowLeft") show(current - 1, true);
  });
  // swipe
  var sx = null, sy = null;
  hero.addEventListener("touchstart", function (e) { sx = e.touches[0].clientX; sy = e.touches[0].clientY; }, { passive: true });
  hero.addEventListener("touchend", function (e) {
    if (sx === null) return;
    var dx = e.changedTouches[0].clientX - sx, dy = e.changedTouches[0].clientY - sy;
    if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.4) show(current + (dx < 0 ? 1 : -1), true);
    sx = null;
  });
  document.addEventListener("visibilitychange", function () { if (document.hidden) clearTimeout(timer); else schedule(); });

  if (reduceMotion) { pauseBtn.setAttribute("aria-label", T.play); pauseBtn.innerHTML = ICON_PLAY; hero.classList.add("is-paused"); }
  show(0);

  /* ---------- Lazy photos (non-hero) ---------- */
  var lazy = document.querySelectorAll("[data-photo-bg]");
  function loadLazy(el) {
    var w = el.dataset.w || 1600;
    var url = "https://images.unsplash.com/" + el.dataset.photoBg + "?auto=format&fit=crop&w=" + w + "&q=72";
    var probe = new Image();
    probe.onload = function () { el.style.setProperty("--img", "url('" + url + "')"); };
    probe.src = url;
  }
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { loadLazy(en.target); io.unobserve(en.target); } });
    }, { rootMargin: "400px 0px" });
    lazy.forEach(function (el) { io.observe(el); });
  } else { lazy.forEach(loadLazy); }

  /* ---------- Credit tabs ---------- */
  var tabs = Array.prototype.slice.call(document.querySelectorAll(".tab"));
  function selectTab(tab, focus) {
    tabs.forEach(function (t) {
      var on = t === tab;
      t.setAttribute("aria-selected", String(on));
      t.tabIndex = on ? 0 : -1;
      document.getElementById(t.getAttribute("aria-controls")).hidden = !on;
    });
    if (focus) tab.focus();
  }
  tabs.forEach(function (t, i) {
    t.addEventListener("click", function () { selectTab(t); });
    t.addEventListener("keydown", function (e) {
      if (e.key === "ArrowRight") selectTab(tabs[(i + 1) % tabs.length], true);
      if (e.key === "ArrowLeft") selectTab(tabs[(i - 1 + tabs.length) % tabs.length], true);
    });
  });

  // "Ask for available lots" preselects the standard in the form
  document.querySelectorAll("[data-prefill-standard]").forEach(function (a) {
    a.addEventListener("click", function () {
      var box = document.querySelector("input[name='credit_types'][value='" + a.dataset.prefillStandard + "']");
      if (box) box.checked = true;
      var buy = document.querySelector("input[name='inquiry_type'][value='buy']");
      if (buy) buy.checked = true;
    });
  });

  /* ---------- Privacy dialog ---------- */
  var dialog = document.getElementById("privacy");
  document.querySelectorAll("[data-open-privacy]").forEach(function (b) {
    b.addEventListener("click", function () {
      if (typeof dialog.showModal === "function") dialog.showModal(); else dialog.setAttribute("open", "");
    });
  });
  dialog.querySelector("[data-close]").addEventListener("click", function () { dialog.close ? dialog.close() : dialog.removeAttribute("open"); });
  dialog.addEventListener("click", function (e) { if (e.target === dialog) dialog.close(); });

  /* ---------- Contact form → Supabase ---------- */
  var form = document.getElementById("quote-form");
  var status = form.querySelector(".form__status");
  var submit = form.querySelector("button[type='submit']");
  var loadedAt = Date.now();
  var EMAIL_RE = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;

  function val(name) { var el = form.elements[name]; return el ? String(el.value || "").trim() : ""; }
  function orNull(s) { return s === "" ? null : s; }
  function setError(name, on) {
    var el = form.elements[name];
    var wrap = el && (el.closest(".field") || el.closest(".consent"));
    if (wrap) wrap.classList.toggle("has-error", on);
    if (el && el.setAttribute) el.setAttribute("aria-invalid", String(on));
  }
  ["full_name", "email"].forEach(function (n) {
    form.elements[n].addEventListener("input", function () { setError(n, false); });
  });
  form.elements.consent.addEventListener("change", function () { setError("consent", false); });

  function showStatus(kind, html) {
    status.className = "form__status is-" + kind;
    status.innerHTML = html;
    status.focus();
  }

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    status.className = "form__status";
    var name = val("full_name"), email = val("email"), consent = form.elements.consent.checked;
    var bad = [];
    if (name.length < 2) bad.push("full_name");
    if (!EMAIL_RE.test(email) || email.length > 200) bad.push("email");
    if (!consent) bad.push("consent");
    setError("full_name", bad.indexOf("full_name") > -1);
    setError("email", bad.indexOf("email") > -1);
    setError("consent", bad.indexOf("consent") > -1);
    if (bad.length) { form.elements[bad[0]].focus(); return; }
    if (val("website")) { showStatus("success", T.success + " <strong>" + escapeHtml(email) + "</strong>."); form.reset(); return; } // honeypot
    if (Date.now() - loadedAt < 3000) { showStatus("error", T.errTooFast); return; }

    var types = Array.prototype.slice.call(form.querySelectorAll("input[name='credit_types']:checked")).map(function (c) { return c.value; });
    var intent = form.querySelector("input[name='inquiry_type']:checked");
    var payload = {
      full_name: name.slice(0, 120),
      company: orNull(val("company").slice(0, 160)),
      email: email,
      phone: orNull(val("phone").slice(0, 40)),
      country: orNull(val("country").slice(0, 80)),
      inquiry_type: intent ? intent.value : "buy",
      credit_types: types,
      project_type: orNull(val("project_type")),
      volume_tco2e: orNull(val("volume_tco2e").slice(0, 60)),
      vintage: orNull(val("vintage").slice(0, 60)),
      message: orNull(val("message").slice(0, 4000)),
      language: CFG.lang,
      consent: true,
      source_page: (location.pathname || "/").slice(0, 300)
    };

    if (CFG.preview) { showStatus("success", "Anteprima: richiesta valida. Sul sito pubblicato verrebbe salvata e il cliente vedrebbe la conferma."); return; }
    submit.disabled = true;
    var label = submit.textContent;
    submit.textContent = T.sending;

    fetch(CFG.supabaseUrl + "/rest/v1/contact_requests", {
      method: "POST",
      headers: { "Content-Type": "application/json", "apikey": CFG.supabaseKey, "Prefer": "return=minimal" },
      body: JSON.stringify(payload)
    }).then(function (res) {
      if (!res.ok) throw new Error("HTTP " + res.status);
      showStatus("success", T.success + " <strong>" + escapeHtml(email) + "</strong>.");
      form.reset();
      loadedAt = Date.now();
    }).catch(function () {
      showStatus("error", T.error + ' <a href="mailto:' + CFG.email + '">' + CFG.email + "</a>.");
    }).then(function () {
      submit.disabled = false;
      submit.textContent = label;
    });
  });

  function escapeHtml(s) { return s.replace(/[&<>"']/g, function (c) { return ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]; }); }

  var y = document.getElementById("year");
  if (y) y.textContent = new Date().getFullYear();
})();
