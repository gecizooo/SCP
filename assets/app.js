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

  /* ------------------------------------------------------------------------
     Jegyzék: keresés és sorozatszűrés
     ------------------------------------------------------------------------ */

  const grid = $("[data-card-grid]");

  if (grid) {
    const cards = $$("[data-card]", grid);
    const searchInput = $("[data-search]");
    const filterButtons = $$("[data-filter]");
    const resultCount = $("[data-result-count]");
    const emptyState = $("[data-empty]");
    const resetButtons = $$("[data-reset]");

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
          activeFilter === "all" || card.dataset.series === activeFilter;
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
        const isActive = button.dataset.filter === activeFilter;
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
      query = query.replace(/\bscp[\s-]+(\d{1,4})\b/g, (_match, digits) => {
        return `scp-${digits.padStart(3, "0")}`;
      });
      applyFilters();
    };

    searchInput?.addEventListener("input", (event) => {
      updateQuery(event.target.value);
    });

    /* A type="search" beépített törlőgombja nem minden böngészőben küld input eseményt. */
    searchInput?.addEventListener("search", (event) => {
      updateQuery(event.target.value);
    });

    filterButtons.forEach((button) => {
      button.addEventListener("click", () => {
        activeFilter = button.dataset.filter || "all";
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

      if (event.key === "/" && !isTyping && !event.metaKey && !event.ctrlKey && !event.altKey) {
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
  }

  /* ------------------------------------------------------------------------
     Dokumentumoldal: link másolása
     ------------------------------------------------------------------------ */

  const copyButton = $("[data-copy-link]");

  const legacyCopy = (text) => {
    const helper = document.createElement("textarea");
    helper.value = text;
    helper.setAttribute("readonly", "");
    helper.style.position = "fixed";
    helper.style.top = "-200px";
    helper.style.opacity = "0";
    document.body.appendChild(helper);
    helper.select();

    let copied = false;
    try {
      copied = document.execCommand("copy");
    } catch (_error) {
      copied = false;
    }

    helper.remove();
    return copied;
  };

  if (copyButton) {
    const copyLabel = $("[data-copy-label]", copyButton);
    let resetTimer;

    copyButton.addEventListener("click", async () => {
      const url = window.location.href.split("#")[0];
      let copied = false;

      if (navigator.clipboard && window.isSecureContext) {
        try {
          await navigator.clipboard.writeText(url);
          copied = true;
        } catch (_error) {
          copied = legacyCopy(url);
        }
      } else {
        copied = legacyCopy(url);
      }

      if (!copied) {
        window.prompt(
          "A böngésző nem engedte automatikusan a vágólapra másolni. Másold ki innen a linket:",
          url
        );
      }

      if (copyLabel) {
        copyLabel.textContent = copied ? "Link másolva" : "Nem sikerült";
      }
      copyButton.classList.toggle("is-copied", copied);

      window.clearTimeout(resetTimer);
      resetTimer = window.setTimeout(() => {
        if (copyLabel) {
          copyLabel.textContent = "Link másolása";
        }
        copyButton.classList.remove("is-copied");
      }, 2400);
    });
  }

  /* ------------------------------------------------------------------------
     Dokumentumoldal: nyomtatás
     ------------------------------------------------------------------------ */

  $$("[data-print]").forEach((button) => {
    button.addEventListener("click", () => {
      window.print();
    });
  });

  /* ------------------------------------------------------------------------
     Dokumentumoldal: olvasási folyamatjelző
     ------------------------------------------------------------------------ */

  const progressBar = $("[data-reading-progress]");

  if (progressBar) {
    let ticking = false;

    const updateProgress = () => {
      const scrollable =
        document.documentElement.scrollHeight - window.innerHeight;
      const ratio =
        scrollable > 0 ? Math.min(1, Math.max(0, window.scrollY / scrollable)) : 0;
      progressBar.style.width = `${(ratio * 100).toFixed(2)}%`;
      ticking = false;
    };

    const requestUpdate = () => {
      if (!ticking) {
        window.requestAnimationFrame(updateProgress);
        ticking = true;
      }
    };

    updateProgress();
    window.addEventListener("scroll", requestUpdate, { passive: true });
    window.addEventListener("resize", requestUpdate);
  }

  /* ------------------------------------------------------------------------
     Fejléc: SCP-szekciók legördülő menü
     ------------------------------------------------------------------------ */

  const navDropdowns = $$("[data-nav-dropdown]");

  navDropdowns.forEach((dropdown) => {
    dropdown.addEventListener("toggle", () => {
      if (!dropdown.open) return;
      navDropdowns.forEach((other) => {
        if (other !== dropdown) other.open = false;
      });
    });
    dropdown.querySelectorAll("a").forEach((link) => {
      link.addEventListener("click", () => {
        dropdown.open = false;
      });
    });
  });

  document.addEventListener("click", (event) => {
    navDropdowns.forEach((dropdown) => {
      if (
        dropdown.open &&
        event.target instanceof Node &&
        !dropdown.contains(event.target)
      ) {
        dropdown.open = false;
      }
    });
  });

  document.addEventListener("keydown", (event) => {
    if (event.key !== "Escape") return;
    navDropdowns.forEach((dropdown) => {
      if (!dropdown.open) return;
      dropdown.open = false;
      dropdown.querySelector("summary")?.focus();
    });
  });
})();
