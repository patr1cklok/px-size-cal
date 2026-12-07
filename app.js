/* ==========================================================================
   PX Cal — Position Size Calculator
   Vanilla JS · no dependencies · state persisted locally
   ========================================================================== */
(() => {
  "use strict";

  const STORE_KEY = "pxcal.v1";
  const DASH = "—";

  const els = {
    risk: document.getElementById("risk"),
    dollarSl: document.getElementById("dollarSl"),
    pctSl: document.getElementById("pctSl"),
    shares: document.getElementById("sharesValue"),
    position: document.getElementById("positionValue"),
    tierList: document.getElementById("tierList"),
    dollarCard: document.querySelector('[data-sl="dollar"]'),
    pctCard: document.querySelector('[data-sl="pct"]'),
    reset: document.getElementById("resetBtn"),
    resetLabel: document.querySelector("#resetBtn .btn-reset__label"),
    installTip: document.getElementById("installTip"),
    installTipClose: document.getElementById("installTipClose"),
  };

  const fmtUnits = new Intl.NumberFormat(undefined, {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
  const fmtMoney = new Intl.NumberFormat(undefined, {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
  const fmtWhole = new Intl.NumberFormat(undefined, { maximumFractionDigits: 0 });

  const tierRows = Array.from(els.tierList.querySelectorAll(".tier-row")).map(
    (row, i) => ({ pct: i + 1, value: row.querySelector(".tier-val") })
  );

  /* ---------- Parsing & formatting ---------- */

  // Returns { n, empty, invalid }. Accepts "1,000", " 12.5 ", "$40", "2%".
  function readNumber(input) {
    const raw = input.value.trim();
    if (!raw) return { n: null, empty: true, invalid: false };

    const cleaned = raw.replace(/[,\s]/g, "").replace(/[$%]/g, "");
    if (cleaned === "" || cleaned === "." || !/^\d*\.?\d*$/.test(cleaned)) {
      return { n: null, empty: false, invalid: true };
    }

    const n = Number(cleaned);
    return Number.isFinite(n)
      ? { n, empty: false, invalid: false }
      : { n: null, empty: false, invalid: true };
  }

  const hintDefaults = new Map();

  function rememberHints() {
    for (const input of [els.risk, els.dollarSl, els.pctSl]) {
      const hint = document.getElementById(input.getAttribute("aria-describedby"));
      if (hint) hintDefaults.set(hint, hint.textContent);
    }
  }

  function setFieldState(input, invalid) {
    const field = input.closest(".field");
    if (field) field.classList.toggle("is-invalid", invalid);

    if (invalid) input.setAttribute("aria-invalid", "true");
    else input.removeAttribute("aria-invalid");

    const hint = document.getElementById(input.getAttribute("aria-describedby"));
    if (!hint) return;
    if (invalid) {
      hint.textContent = input.dataset.error || "Enter a valid number";
      hint.classList.add("is-error");
    } else {
      hint.textContent = hintDefaults.get(hint) || hint.textContent;
      hint.classList.remove("is-error");
    }
  }

  function setResult(el, text) {
    const empty = text === DASH;
    el.textContent = text;
    el.classList.toggle("is-empty", empty);

    let size = "lg";
    if (!empty && text.length > 13) size = "sm";
    else if (!empty && text.length > 10) size = "md";
    el.dataset.size = size;
  }

  /* ---------- Core calculation ---------- */

  function render() {
    const risk = readNumber(els.risk);
    const dollar = readNumber(els.dollarSl);
    const pct = readNumber(els.pctSl);

    setFieldState(els.risk, risk.invalid);
    setFieldState(els.dollarSl, dollar.invalid);
    setFieldState(els.pctSl, pct.invalid);

    const riskValue = risk.n !== null && risk.n > 0 ? risk.n : null;
    const dollarValue = dollar.n !== null && dollar.n > 0 ? dollar.n : null;
    const pctValue = pct.n !== null && pct.n > 0 ? pct.n : null;

    // Visual indicator of which stop-loss mode is in use
    els.dollarCard.classList.toggle("is-active", dollarValue !== null);
    els.pctCard.classList.toggle("is-active", pctValue !== null);

    // Shares = risk / per-unit stop
    const units =
      riskValue !== null && dollarValue !== null ? riskValue / dollarValue : null;
    setResult(els.shares, units !== null ? fmtUnits.format(units) : DASH);

    // Position size = risk / stop %
    const position =
      riskValue !== null && pctValue !== null ? riskValue / (pctValue / 100) : null;
    setResult(
      els.position,
      position !== null ? "$" + fmtMoney.format(position) : DASH
    );

    // Risk tiers 1% – 5%
    for (const tier of tierRows) {
      const size = riskValue !== null ? riskValue / (tier.pct / 100) : null;
      tier.value.textContent =
        size !== null ? "$" + fmtWhole.format(Math.floor(size)) : DASH;
      tier.value.classList.toggle("is-empty", size === null);
    }

    // Reset button only meaningful when a stop loss exists
    els.reset.disabled = dollarValue === null && pctValue === null;
  }

  /* ---------- Stop-loss mutual exclusion ---------- */

  function onDollarInput() {
    if (els.dollarSl.value.trim() && els.pctSl.value.trim()) {
      els.pctSl.value = "";
    }
    render();
    persist();
  }

  function onPctInput() {
    if (els.pctSl.value.trim() && els.dollarSl.value.trim()) {
      els.dollarSl.value = "";
    }
    render();
    persist();
  }

  /* ---------- Persistence ---------- */

  function persist() {
    try {
      localStorage.setItem(
        STORE_KEY,
        JSON.stringify({
          risk: els.risk.value,
          dollarSl: els.dollarSl.value,
          pctSl: els.pctSl.value,
        })
      );
    } catch (_) {
      /* storage unavailable (private mode) — app still works */
    }
  }

  function restore() {
    let saved = null;
    try {
      saved = JSON.parse(localStorage.getItem(STORE_KEY) || "null");
    } catch (_) {
      saved = null;
    }
    if (!saved || typeof saved !== "object") return;

    if (typeof saved.risk === "string") els.risk.value = saved.risk;
    if (typeof saved.dollarSl === "string") els.dollarSl.value = saved.dollarSl;
    if (typeof saved.pctSl === "string") els.pctSl.value = saved.pctSl;

    // Never restore a contradictory pair
    if (els.dollarSl.value.trim() && els.pctSl.value.trim()) {
      els.pctSl.value = "";
    }
  }

  /* ---------- Reset ---------- */

  let resetTimer = null;

  function resetStopLoss() {
    els.dollarSl.value = "";
    els.pctSl.value = "";
    render();
    persist();

    if (els.resetLabel) {
      els.resetLabel.textContent = "Stop loss cleared";
      clearTimeout(resetTimer);
      resetTimer = setTimeout(() => {
        els.resetLabel.textContent = "Clear stop loss";
      }, 1500);
    }
  }

  /* ---------- Enter key moves through fields ---------- */

  function focusNext(current) {
    const order = [els.risk, els.dollarSl, els.pctSl];
    const i = order.indexOf(current);
    if (i > -1 && i < order.length - 1) order[i + 1].focus();
    else current.blur();
  }

  /* ---------- Install tip (iOS Safari, not installed) ---------- */

  function setupInstallTip() {
    const tip = els.installTip;
    if (!tip) return;

    const standalone =
      window.matchMedia("(display-mode: standalone)").matches ||
      window.navigator.standalone === true;

    const ua = window.navigator.userAgent;
    const isIOS =
      /iPad|iPhone|iPod/.test(ua) ||
      (window.navigator.platform === "MacIntel" &&
        window.navigator.maxTouchPoints > 1);

    let dismissed = false;
    try {
      dismissed = localStorage.getItem("pxcal.installTipDismissed") === "1";
    } catch (_) {}

    if (isIOS && !standalone && !dismissed) tip.hidden = false;

    if (els.installTipClose) {
      els.installTipClose.addEventListener("click", () => {
        tip.hidden = true;
        try {
          localStorage.setItem("pxcal.installTipDismissed", "1");
        } catch (_) {}
      });
    }

    const mq = window.matchMedia("(display-mode: standalone)");
    const onChange = () => {
      if (mq.matches) tip.hidden = true;
    };
    if (typeof mq.addEventListener === "function") {
      mq.addEventListener("change", onChange);
    }
  }

  /* ---------- Wiring ---------- */

  rememberHints();

  els.risk.addEventListener("input", () => {
    render();
    persist();
  });
  els.dollarSl.addEventListener("input", onDollarInput);
  els.pctSl.addEventListener("input", onPctInput);
  els.reset.addEventListener("click", resetStopLoss);

  for (const input of [els.risk, els.dollarSl, els.pctSl]) {
    input.addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        e.preventDefault();
        focusNext(input);
      }
    });
    // Select-all on focus makes overwriting quick on mobile
    input.addEventListener("focus", () => {
      input.select();
    });
  }

  restore();
  render();
  setupInstallTip();

  /* ---------- Service worker (offline support) ---------- */

  if ("serviceWorker" in navigator) {
    window.addEventListener("load", () => {
      navigator.serviceWorker.register("./sw.js").catch(() => {
        /* offline support is a bonus, never a blocker */
      });
    });
  }
})();
