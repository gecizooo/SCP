(() => {
  "use strict";

  const $ = (selector, context = document) => context.querySelector(selector);
  const $$ = (selector, context = document) => [...context.querySelectorAll(selector)];

  const normalize = (value) =>
    value
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .toLowerCase()
      .trim();

  const grid = $("[data-interdimidri-grid]");

  if (!grid) {
    return;
  }

  const cards = $$("[data-interdimidri-card]", grid);
  const searchInput = $("[data-interdimidri-search]");
  const filterButtons = $$("[data-interdimidri-filter]");
  const resultCount = $("[data-interdimidri-count]");
  const emptyState = $("[data-interdimidri-empty]");
  const resetButtons = $$("[data-interdimidri-reset]");

  let activeFilter = "all";
  let query = "";

  cards.forEach((card) => {
    const source = card.getAttribute("data-search") || card.textContent || "";
    card.dataset.haystack = normalize(source);
  });

  const applyFilters = () => {
    let visible = 0;

    cards.forEach((card) => {
      const matchesFilter =
        activeFilter === "all" || card.dataset.class === activeFilter;
      const matchesQuery = !query || card.dataset.haystack.includes(query);
      const show = matchesFilter && matchesQuery;

      card.hidden = !show;
      if (show) visible += 1;
    });

    if (resultCount) {
      resultCount.textContent = String(visible);
    }

    if (emptyState) {
      emptyState.hidden = visible !== 0;
    }

    filterButtons.forEach((button) => {
      const isActive = button.dataset.interdimidriFilter === activeFilter;
      button.classList.toggle("is-active", isActive);
      button.setAttribute("aria-pressed", String(isActive));
    });

    const hasActiveState = activeFilter !== "all" || query.length > 0;
    resetButtons.forEach((button) => {
      button.hidden = !hasActiveState;
    });
  };

  const updateQuery = (rawValue) => {
    query = normalize(rawValue);
    applyFilters();
  };

  searchInput?.addEventListener("input", (event) => {
    updateQuery(event.target.value);
  });

  searchInput?.addEventListener("search", (event) => {
    updateQuery(event.target.value);
  });

  filterButtons.forEach((button) => {
    button.addEventListener("click", () => {
      activeFilter = button.dataset.interdimidriFilter || "all";
      applyFilters();
    });
  });

  resetButtons.forEach((button) => {
    button.addEventListener("click", () => {
      activeFilter = "all";
      query = "";
      if (searchInput) {
        searchInput.value = "";
      }
      applyFilters();
      if (searchInput) {
        searchInput.focus();
      }
    });
  });

  document.addEventListener("keydown", (event) => {
    const target = event.target;
    const isTyping =
      target instanceof HTMLElement &&
      (target.matches("input, textarea, select") || target.isContentEditable);

    if (
      event.key === "/" &&
      !isTyping &&
      !event.metaKey &&
      !event.ctrlKey &&
      !event.altKey
    ) {
      event.preventDefault();
      searchInput?.focus();
    }

    if (event.key === "Escape" && document.activeElement === searchInput) {
      if (searchInput.value) {
        searchInput.value = "";
        updateQuery("");
      } else {
        searchInput.blur();
      }
    }
  });

  applyFilters();
})();
