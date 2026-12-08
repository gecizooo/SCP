(() => {
  "use strict";

  const canvas = document.querySelector("[data-map-seed]");
  if (!canvas || !window.L) return;

  const seed = canvas.getAttribute("data-map-seed") || "";
  const width = Number(canvas.getAttribute("data-map-width") || 2400);
  const height = Number(canvas.getAttribute("data-map-height") || 1600);
  const countEl = document.querySelector("[data-map-count]");
  const statusEl = document.querySelector("[data-map-status]");
  const searchInput = document.querySelector("[data-map-search]");
  const filterBox = document.querySelector("[data-map-filters]");
  const resetButton = document.querySelector("[data-map-reset]");
  const fitButton = document.querySelector("[data-map-fit]");
  const fullscreenButton = document.querySelector("[data-map-fullscreen]");

  const normalize = (value) =>
    String(value || "")
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .toLowerCase()
      .trim();

  const escapeHtml = (value) =>
    String(value || "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#039;");

  const map = L.map(canvas, {
    crs: L.CRS.Simple,
    minZoom: -2,
    maxZoom: 3,
    zoomSnap: 0.25,
    zoomDelta: 0.5,
    maxBoundsViscosity: 0.8,
    attributionControl: false,
  });

  const bounds = L.latLngBounds([0, 0], [height, width]);
  L.imageOverlay("map.svg", bounds).addTo(map);
  map.fitBounds(bounds);
  map.setMaxBounds(bounds.pad(0.06));
  L.control.zoom({ position: "bottomright" }).addTo(map);
  L.control
    .attribution({ position: "bottomleft", prefix: false })
    .addTo(map)
    .addAttribution("Leaflet · seed-alapú képzeletbeli térkép");

  const labelPane = map.createPane("worldMapLabels");
  labelPane.style.zIndex = "650";
  labelPane.style.pointerEvents = "none";

  const addRegionLabels = (regions) => {
    (regions || []).forEach((region) => {
      L.marker([height - region.y, region.x], {
        pane: "worldMapLabels",
        interactive: false,
        keyboard: false,
        icon: L.divIcon({
          className: "worldmap-region-label",
          html: `<strong style="color:${escapeHtml(region.color)}">${escapeHtml(
            region.label
          )}</strong><small>${escapeHtml(region.count)} marker</small>`,
          iconSize: [220, 38],
          iconAnchor: [110, 19],
        }),
      }).addTo(map);
    });
  };

  const clusterGroup = L.markerClusterGroup({
    maxClusterRadius: 46,
    showCoverageOnHover: false,
    spiderfyOnMaxZoom: true,
    removeOutsideVisibleBounds: true,
    chunkedLoading: true,
    iconCreateFunction: (cluster) => {
      const count = cluster.getChildCount();
      const size = count >= 1000 ? 62 : count >= 200 ? 52 : count >= 20 ? 44 : 36;
      const label = count >= 1000 ? `${Math.round(count / 1000)}k` : String(count);
      return L.divIcon({
        html: `<span>${label}</span>`,
        className: "worldmap-cluster",
        iconSize: L.point(size, size),
      });
    },
  });
  map.addLayer(clusterGroup);

  let payload = null;
  let markers = [];
  let activeSections = new Set();
  let query = "";
  let searchTimer = 0;

  const sectionColors = () => {
    const colors = new Map();
    (payload?.sections || []).forEach((section) => {
      colors.set(section.key, section.color);
    });
    return colors;
  };

  const popupHtml = (marker) => {
    const meta = [marker.section_label, marker.category, marker.danger_class]
      .filter(Boolean)
      .map((part) => `<span>${escapeHtml(part)}</span>`)
      .join("");
    return `
      <div class="worldmap-popup">
        <span class="worldmap-popup__id">${escapeHtml(marker.code)}</span>
        <h3>${escapeHtml(marker.name)}</h3>
        ${meta ? `<div class="worldmap-popup__meta">${meta}</div>` : ""}
        ${marker.summary ? `<p>${escapeHtml(marker.summary)}</p>` : ""}
        <a href="${escapeHtml(marker.url)}">Dosszié megnyitása →</a>
      </div>`;
  };

  const makeIcon = (color) =>
    L.divIcon({
      className: "worldmap-marker",
      html: `<span style="--marker-color:${color}"></span>`,
      iconSize: [12, 12],
      iconAnchor: [6, 6],
      popupAnchor: [0, -8],
    });

  const syncFilterButtons = () => {
    if (!filterBox) return;
    filterBox.querySelectorAll("[data-map-filter]").forEach((button) => {
      const key = button.getAttribute("data-map-filter");
      const isAll = key === "all";
      const active = isAll ? activeSections.size === 0 : activeSections.has(key);
      button.classList.toggle("is-active", active);
      button.setAttribute("aria-pressed", String(active));
    });
  };

  const updateCounts = (visible, total) => {
    if (countEl) countEl.textContent = String(visible);
    if (statusEl) {
      const suffix = visible === total ? " · seed alapján generálva" : ` / ${total} marker`;
      statusEl.textContent = `${visible} marker${suffix}`;
    }
  };

  const renderMarkers = () => {
    if (!payload) return;
    const normalizedQuery = normalize(query);
    const filtered = markers.filter(({ data }) => {
      const sectionMatch =
        activeSections.size === 0 || activeSections.has(data.section);
      if (!sectionMatch) return false;
      if (!normalizedQuery) return true;
      return data.haystack.includes(normalizedQuery);
    });
    clusterGroup.clearLayers();
    clusterGroup.addLayers(filtered.map(({ marker }) => marker));
    updateCounts(filtered.length, markers.length);
  };

  const setActiveSection = (key) => {
    if (key === "all") {
      activeSections.clear();
    } else if (activeSections.has(key)) {
      activeSections.delete(key);
    } else {
      activeSections.add(key);
    }
    syncFilterButtons();
    renderMarkers();
  };

  const resetView = () => {
    activeSections.clear();
    query = "";
    if (searchInput) searchInput.value = "";
    syncFilterButtons();
    renderMarkers();
    map.fitBounds(bounds);
  };

  filterBox?.addEventListener("click", (event) => {
    const button = event.target.closest("[data-map-filter]");
    if (!button) return;
    setActiveSection(button.getAttribute("data-map-filter") || "all");
  });

  searchInput?.addEventListener("input", () => {
    window.clearTimeout(searchTimer);
    searchTimer = window.setTimeout(() => {
      query = searchInput.value;
      renderMarkers();
    }, 120);
  });

  resetButton?.addEventListener("click", resetView);
  fitButton?.addEventListener("click", () => map.fitBounds(bounds));

  fullscreenButton?.addEventListener("click", () => {
    const stage = document.querySelector(".worldmap-stage");
    if (!stage) return;
    if (!document.fullscreenElement) {
      stage.requestFullscreen?.();
    } else {
      document.exitFullscreen?.();
    }
  });

  document.addEventListener("fullscreenchange", () => {
    window.setTimeout(() => map.invalidateSize(), 80);
  });
  window.addEventListener("resize", () => map.invalidateSize());

  fetch("markers.json", { cache: "no-store" })
    .then((response) => {
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      return response.json();
    })
    .then((data) => {
      payload = data;
      addRegionLabels(data.regions);
      const colors = sectionColors();
      markers = (data.markers || []).map((item) => {
        const marker = L.marker([height - item.y, item.x], {
          icon: makeIcon(colors.get(item.section) || "#e2473c"),
          title: `${item.code} – ${item.name}`,
        });
        marker.bindPopup(popupHtml(item), { maxWidth: 320 });
        const haystack = normalize(
          [
            item.code,
            item.name,
            item.section_label,
            item.category,
            item.danger_class,
            item.summary,
          ].join(" ")
        );
        return { marker, data: { ...item, haystack } };
      });
      syncFilterButtons();
      renderMarkers();
    })
    .catch((error) => {
      canvas.innerHTML = `<div class="worldmap-error">A térkép adatai nem tölthetők be.<br><small>${escapeHtml(
        error.message
      )}</small></div>`;
      if (statusEl) statusEl.textContent = "Térképbetöltési hiba";
    });

  if (statusEl && seed) {
    statusEl.textContent = `${seed} · betöltés…`;
  }
})();
