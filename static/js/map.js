(function () {
  const KZ = [
    [40.8, 46.8],
    [55.2, 87.2],
  ];
  const TRANSPORTS = ["car", "suv", "bus", "horse", "mixed", "hike"];
  const roadMemory = new Map();

  function modeOf(transport) {
    if (transport === "horse") return "trail";
    if (transport === "hike") return "foot";
    if (transport === "suv") return "jeep";
    if (transport === "mixed") return "mixed";
    return "car";
  }

  function cacheKey(mode, points) {
    return `${mode}:${points.map(([a, b]) => `${a.toFixed(3)},${b.toFixed(3)}`).join(";")}`;
  }

  function haversine(a, b) {
    const r = 6371;
    const dLat = ((b[0] - a[0]) * Math.PI) / 180;
    const dLng = ((b[1] - a[1]) * Math.PI) / 180;
    const lat1 = (a[0] * Math.PI) / 180;
    const lat2 = (b[0] * Math.PI) / 180;
    const h = Math.sin(dLat / 2) ** 2 + Math.cos(lat1) * Math.cos(lat2) * Math.sin(dLng / 2) ** 2;
    return 2 * r * Math.asin(Math.min(1, Math.sqrt(h)));
  }

  function routeKm(route) {
    let km = 0;
    for (let i = 1; i < route.length; i += 1) {
      km += haversine(route[i - 1], route[i]);
    }
    return Math.round(km);
  }

  function escapeHtml(text) {
    return String(text)
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;");
  }

  function pinIcon(active) {
    return L.divIcon({
      className: "",
      html: `<i class="gm-pin${active ? " is-on" : ""}"></i>`,
      iconSize: [16, 16],
      iconAnchor: [8, 8],
    });
  }

  function stopIcon(night) {
    return L.divIcon({
      className: "",
      html: `<i class="gm-stop${night ? " is-night" : ""}"></i>`,
      iconSize: night ? [12, 12] : [8, 8],
      iconAnchor: night ? [6, 6] : [4, 4],
    });
  }

  function lineStyle(transport, active, dimmed, live) {
    let base;
    if (transport === "hike" || transport === "horse") {
      base = {
        color: transport === "hike" ? "#8eae86" : "#d4a574",
        dashArray: live ? undefined : "2 7",
      };
    } else if (transport === "mixed" || transport === "suv") {
      base = {
        color: "#d4a574",
        dashArray: live ? undefined : "7 8",
      };
    } else {
      base = {
        color: "#c46a3a",
        dashArray: undefined,
      };
    }
    if (active) return { ...base, weight: 5, opacity: 0.95 };
    if (dimmed) return { ...base, weight: 2, opacity: 0.25 };
    return { ...base, weight: live ? 4 : 3, opacity: live ? 0.85 : 0.55 };
  }

  function getCsrfToken() {
    const meta = document.querySelector('meta[name="csrf-token"]');
    return meta ? meta.getAttribute("content") || "" : "";
  }

  async function runPool(items, size, worker) {
    let idx = 0;
    async function next() {
      while (idx < items.length) {
        const item = items[idx];
        idx += 1;
        if (item) await worker(item);
      }
    }
    await Promise.all(Array.from({ length: Math.min(size, items.length) }, next));
  }

  function initMap(container) {
    const dataEl = container.querySelector('script[type="application/json"]');
    if (!dataEl || typeof L === "undefined") return;

    const cfg = JSON.parse(dataEl.textContent || "{}");
    const canvas = container.querySelector("[data-map-canvas]");
    const chipsBar = container.querySelector("[data-map-chips]");
    const asideEl = container.querySelector("[data-map-aside]");
    const noteEl = container.querySelector("[data-map-note]");
    const loadingEl = container.querySelector("[data-map-loading]");

    if (!canvas) return;
    if (loadingEl) loadingEl.remove();

    const map = L.map(canvas, { scrollWheelZoom: false, zoomControl: false });
    L.control.zoom({ position: "bottomright" }).addTo(map);
    L.tileLayer("https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png", {
      attribution: "&copy; OpenStreetMap &copy; CARTO",
    }).addTo(map);

    if (typeof ResizeObserver !== "undefined") {
      new ResizeObserver(() => map.invalidateSize()).observe(canvas);
    }

    const linesLayer = L.layerGroup().addTo(map);
    const stopsLayer = L.layerGroup().addTo(map);
    const pinsLayer = L.layerGroup().addTo(map);

    let focusId = cfg.focusId || null;
    let localFilter = cfg.transportFilter || "all";

    function visibleTours() {
      if (localFilter === "all") return cfg.tours;
      return cfg.tours.filter((tour) => tour.transport === localFilter);
    }

    function lineFor(tour) {
      const road = roadMemory.get(cacheKey(modeOf(tour.transport), tour.stops.map((s) => s.position)));
      if (road && road.positions && road.positions.length > 1) return road.positions;
      if (tour.stops && tour.stops.length > 1) return tour.stops.map((s) => s.position);
      return tour.route;
    }

    function kmOf(tour) {
      const road = roadMemory.get(cacheKey(modeOf(tour.transport), tour.stops.map((s) => s.position)));
      if (road && road.km > 0) return road.km;
      if (tour.route && tour.route.length > 1) return routeKm(tour.route);
      return 0;
    }

    function profileOf(tour) {
      const road = roadMemory.get(cacheKey(modeOf(tour.transport), tour.stops.map((s) => s.position)));
      const labels = cfg.labels.profiles || {};
      if (!road) return labels.wait || "…";
      if (!road.ok) return labels.sketch || "схема";
      return labels[road.profile] || road.profile;
    }

    function roadOk(tour) {
      const road = roadMemory.get(cacheKey(modeOf(tour.transport), tour.stops.map((s) => s.position)));
      return Boolean(road && road.ok);
    }

    function frameMap(visible) {
      const focused = focusId ? visible.find((t) => t.id === focusId) : null;
      const pts = focused
        ? focused.route.length > 1
          ? focused.route
          : focused.stops.map((s) => s.position)
        : visible.flatMap((t) => (t.route.length ? t.route : [t.position]));
      if (pts.length >= 2) {
        map.fitBounds(pts, { padding: [48, 48], maxZoom: focused ? 11 : 7 });
      } else if (pts.length === 1) {
        map.setView(pts[0], 8);
      } else {
        map.fitBounds(KZ, { padding: [24, 24] });
      }
    }

    function syncUrlFocus(id) {
      if (window.location.pathname.startsWith("/explore")) {
        const url = new URL(window.location.href);
        if (id) url.searchParams.set("focus", id);
        else url.searchParams.delete("focus");
        window.history.replaceState({}, "", url.toString());
        document.querySelectorAll("[data-tour-id]").forEach((card) => {
          card.classList.toggle("is-focused", card.getAttribute("data-tour-id") === id);
        });
      }
    }

    function handleFocus(id) {
      if (cfg.navigateOnFocus) {
        window.location.href = `${cfg.exploreUrl}?focus=${encodeURIComponent(id)}`;
        return;
      }
      focusId = id;
      syncUrlFocus(id);
      render(true);
    }

    function renderChips() {
      if (!chipsBar) return;
      const present = TRANSPORTS.filter((id) => cfg.tours.some((t) => t.transport === id));
      if (!cfg.showChips || present.length <= 1) {
        chipsBar.hidden = true;
        return;
      }
      chipsBar.hidden = false;
      const inner = chipsBar.querySelector(".gm-chips");
      if (!inner) return;
      inner.innerHTML = "";
      const entries = [["all", cfg.labels.all]].concat(
        present.map((id) => [id, (cfg.labels.transports && cfg.labels.transports[id]) || id]),
      );
      entries.forEach(([id, label]) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = `gm-chip${localFilter === id ? " is-active" : ""}`;
        btn.textContent = label;
        btn.addEventListener("click", () => {
          if (window.location.pathname.startsWith("/explore")) {
            const url = new URL(window.location.href);
            url.searchParams.set("transport", id);
            url.searchParams.delete("focus");
            window.location.href = url.toString();
            return;
          }
          localFilter = id;
          if (focusId && !visibleTours().some((t) => t.id === focusId)) {
            focusId = null;
          }
          renderChips();
          render(true);
        });
        inner.appendChild(btn);
      });
    }

    function renderAside(focused) {
      if (!asideEl) return;
      if (!focused) {
        asideEl.hidden = true;
        asideEl.innerHTML = "";
        if (noteEl) noteEl.hidden = false;
        return;
      }
      if (noteEl) noteEl.hidden = true;
      asideEl.hidden = false;
      const km = kmOf(focused);
      const nights = focused.nights > 0 ? ` · ${focused.nights} ${escapeHtml(cfg.labels.nights)}` : "";
      const kmText = km > 0 ? ` · ${km} ${escapeHtml(cfg.labels.km)}` : "";
      const incHtml =
        focused.includes && focused.includes.length > 0
          ? `<p style="margin-top:0.5rem;font-size:0.75rem;line-height:1.5;color:var(--color-muted)"><span class="text-cream">${escapeHtml(cfg.labels.includes)}: </span>${focused.includes.map(escapeHtml).join(" · ")}</p>`
          : "";
      asideEl.innerHTML = `
        <p style="font-family:var(--font-serif);font-size:1.125rem;line-height:1.25;color:var(--color-fg)">${escapeHtml(focused.title)}</p>
        <p style="margin-top:0.25rem;font-size:0.75rem;color:var(--color-cream)">${focused.days} ${escapeHtml(cfg.labels.days)}${kmText}${nights} · ${escapeHtml(profileOf(focused))}</p>
        <p class="tabular-nums" style="margin-top:0.25rem;font-size:0.875rem;color:var(--color-copper)">${escapeHtml(focused.priceLabel)}</p>
        ${incHtml}
        <a href="${escapeHtml(focused.url)}" class="map-aside-btn">${escapeHtml(cfg.labels.book)}</a>
      `;
    }

    function render(shouldFrame) {
      const visible = visibleTours();
      const focused = visible.find((t) => t.id === focusId) || null;

      linesLayer.clearLayers();
      stopsLayer.clearLayers();
      pinsLayer.clearLayers();

      visible.forEach((tour) => {
        const positions = lineFor(tour);
        if (positions.length >= 2) {
          const active = tour.id === focusId;
          const poly = L.polyline(
            positions,
            lineStyle(tour.transport, active, Boolean(focused) && !active, roadOk(tour)),
          );
          poly.on("click", () => handleFocus(tour.id));
          poly.addTo(linesLayer);
        }
      });

      const stopsToShow = focused
        ? focused.stops
        : localFilter !== "all"
          ? visible.flatMap((t) => t.stops)
          : [];
      stopsToShow.forEach((stop) => {
        const photoHtml = stop.photo
          ? `<img src="${escapeHtml(stop.photo)}" alt="" style="margin-bottom:0.5rem;height:6rem;width:100%;border-radius:0.5rem;object-fit:cover">`
          : "";
        const nightSuffix = stop.night ? ` · ${escapeHtml(cfg.labels.night)}` : "";
        const marker = L.marker(stop.position, { icon: stopIcon(Boolean(stop.night)) });
        marker.bindPopup(
          `<span style="display:block;font-size:0.875rem;color:var(--color-fg)">${photoHtml}${escapeHtml(stop.name)}${nightSuffix}</span>`,
          { minWidth: 180 },
        );
        marker.addTo(stopsLayer);
      });

      visible.forEach((tour) => {
        const km = kmOf(tour);
        const kmPart = km > 0 ? ` · ${km} ${escapeHtml(cfg.labels.km)}` : "";
        const nightPart = tour.nights > 0 ? ` · ${escapeHtml(cfg.labels.night)}` : "";
        const marker = L.marker(tour.position, {
          icon: pinIcon(tour.id === focusId),
          zIndexOffset: tour.id === focusId ? 500 : 0,
        });
        marker.on("click", () => handleFocus(tour.id));
        marker.bindPopup(
          `<div style="display:flex;flex-direction:column;gap:0.25rem">
            <p style="font-family:var(--font-serif);font-size:1rem;color:var(--color-fg)">${escapeHtml(tour.title)}</p>
            <p class="tabular-nums" style="font-size:0.875rem;color:var(--color-cream)">${escapeHtml(tour.priceLabel)}${kmPart}</p>
            <p style="font-size:0.75rem;color:var(--color-muted)">${escapeHtml(tour.transportLabel || tour.transport)} · ${escapeHtml(profileOf(tour))}${nightPart}</p>
            <a href="${escapeHtml(tour.url)}" style="font-size:0.875rem;color:var(--color-copper)">${escapeHtml(cfg.labels.open)}</a>
          </div>`,
        );
        marker.addTo(pinsLayer);
      });

      if (shouldFrame) frameMap(visible);
      renderAside(focused);
    }

    container._gmFocus = function (id) {
      focusId = id;
      syncUrlFocus(id);
      render(true);
    };

    renderChips();
    render(true);

    const jobs = cfg.tours.flatMap((tour) => {
      const points = (tour.stops || []).map((s) => s.position);
      if (points.length < 2) return [];
      const mode = modeOf(tour.transport);
      const key = cacheKey(mode, points);
      if (roadMemory.has(key)) return [];
      return [{ mode, points, trail: tour.route, key }];
    });

    if (jobs.length > 0 && cfg.traceUrl) {
      runPool(jobs, 2, async (job) => {
        if (roadMemory.has(job.key)) return;
        try {
          const res = await fetch(cfg.traceUrl, {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
              "X-CSRFToken": getCsrfToken(),
            },
            body: JSON.stringify({ mode: job.mode, points: job.points, trail: job.trail }),
          });
          if (res.ok) {
            const data = await res.json();
            roadMemory.set(job.key, data);
          } else {
            roadMemory.set(job.key, { ok: false, positions: job.points, km: 0, profile: "trail" });
          }
        } catch {
          roadMemory.set(job.key, { ok: false, positions: job.points, km: 0, profile: "trail" });
        }
        render(false);
      });
    }
  }

  document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll("[data-gm-map]").forEach(initMap);

    document.querySelectorAll("[data-focus-tour]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const id = btn.getAttribute("data-focus-tour");
        const mapBox = document.getElementById("tour-map");
        if (mapBox && typeof mapBox._gmFocus === "function" && id) {
          mapBox._gmFocus(id);
          const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
          mapBox.scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "nearest" });
        }
      });
    });
  });
})();
