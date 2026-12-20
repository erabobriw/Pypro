(function () {
  const FEE_RATE = 0.12;

  function formatKzt(value) {
    const rounded = Math.round(value);
    const sign = rounded < 0 ? "-" : "";
    const grouped = Math.abs(rounded)
      .toString()
      .replace(/\B(?=(\d{3})+(?!\d))/g, "\u00a0");
    return `${sign}${grouped} ₸`;
  }

  function quote(price, people) {
    const pay = price * people;
    const fee = Math.round(pay * FEE_RATE);
    return { pay, fee, payout: pay - fee };
  }

  function updateSplitBar(root, pay, fee) {
    const guideEl = root.querySelector("[data-split-guide]");
    const feeEl = root.querySelector("[data-split-fee]");
    if (!guideEl || !feeEl) return;
    const guidePct = pay > 0 ? (Math.max(pay - fee, 0) / pay) * 100 : 88;
    const feePct = pay > 0 ? (fee / pay) * 100 : 12;
    guideEl.style.width = `${guidePct}%`;
    feeEl.style.width = `${feePct}%`;
  }

  function initSplitCalc(root) {
    const priceInput = root.querySelector('[data-calc-input="price"]');
    const peopleInput = root.querySelector('[data-calc-input="people"]');
    const priceOut = root.querySelector('[data-calc-out="price"]');
    const peopleOut = root.querySelector('[data-calc-out="people"]');
    const payOut = root.querySelector('[data-calc-out="pay"]');
    const feeOut = root.querySelector('[data-calc-out="fee"]');
    const payoutOut = root.querySelector('[data-calc-out="payout"]');

    if (!priceInput || !peopleInput) return;

    function refresh() {
      const price = Number(priceInput.value);
      const people = Number(peopleInput.value);
      const q = quote(price, people);
      priceInput.setAttribute("aria-valuenow", String(price));
      peopleInput.setAttribute("aria-valuenow", String(people));
      if (priceOut) priceOut.textContent = formatKzt(price);
      if (peopleOut) peopleOut.textContent = String(people);
      if (payOut) payOut.textContent = formatKzt(q.pay);
      if (feeOut) feeOut.textContent = formatKzt(q.fee);
      if (payoutOut) payoutOut.textContent = formatKzt(q.payout);
      updateSplitBar(root, q.pay, q.fee);
    }

    priceInput.addEventListener("input", refresh);
    peopleInput.addEventListener("input", refresh);
  }

  function initBookingPanel(panel) {
    const priceKzt = Number(panel.getAttribute("data-price-kzt") || 0);
    const dateField = panel.querySelector('input[name="date"]');
    const peopleField = panel.querySelector('select[name="people"]');
    const submitBtn = panel.querySelector("[data-booking-submit]");
    const payOut = panel.querySelector('[data-booking-out="pay"]');
    const feeOut = panel.querySelector('[data-booking-out="fee"]');
    const payoutOut = panel.querySelector('[data-booking-out="payout"]');
    const fullMsg = panel.querySelector("[data-booking-full]");
    const dateChips = Array.from(panel.querySelectorAll("[data-dep-date]"));

    if (!dateField || !peopleField) return;

    let activeSeats = 0;
    const currentChip = dateChips.find((c) => c.getAttribute("data-dep-date") === dateField.value);
    if (currentChip) {
      activeSeats = Number(currentChip.getAttribute("data-dep-seats") || 0);
    }

    function refresh() {
      const people = Number(peopleField.value || 1);
      const q = quote(priceKzt, people);
      if (payOut) payOut.textContent = formatKzt(q.pay);
      if (feeOut) feeOut.textContent = formatKzt(q.fee);
      if (payoutOut) payoutOut.textContent = formatKzt(q.payout);
      updateSplitBar(panel, q.pay, q.fee);

      const insufficient = activeSeats < people;
      if (submitBtn) submitBtn.disabled = insufficient || !dateField.value;
      if (fullMsg) fullMsg.hidden = !insufficient;
    }

    dateChips.forEach((chip) => {
      chip.addEventListener("click", () => {
        const iso = chip.getAttribute("data-dep-date") || "";
        activeSeats = Number(chip.getAttribute("data-dep-seats") || 0);
        dateField.value = iso;
        dateChips.forEach((c) => c.classList.toggle("is-active", c === chip));
        refresh();
      });
    });

    peopleField.addEventListener("change", refresh);
    refresh();
  }

  function initExploreFilters() {
    const form = document.querySelector("[data-explore-form]");
    if (!form) return;
    form.querySelectorAll("select").forEach((sel) => {
      sel.addEventListener("change", () => {
        form.requestSubmit();
      });
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll("[data-split-calc]").forEach(initSplitCalc);
    document.querySelectorAll("[data-booking-panel]").forEach(initBookingPanel);
    initExploreFilters();
  });
})();
