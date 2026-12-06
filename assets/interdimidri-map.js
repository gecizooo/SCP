(() => {
  "use strict";

  const dataEl = document.getElementById("interdimidri-map-data");
  const canvas = document.getElementById("interdimidri-canvas");
  if (!dataEl || !canvas) return;

  let data;
  try {
    data = JSON.parse(dataEl.textContent);
  } catch (error) {
    return;
  }

  const ctx = canvas.getContext("2d");
  if (!ctx) return;

  const nodes = data.nodes || [];
  const edges = data.edges || [];
  const wrap = canvas.parentElement;
  const pauseBtn = document.getElementById("map-pause");
  const clearBtn = document.getElementById("map-clear");
  const counter = document.getElementById("map-random-count");
  const status = document.getElementById("map-status");

  const COLORS = { Safe: "#6fbf8b", Euclid: "#d7b46a", Keter: "#d77a7a" };
  const CLASSES = ["Safe", "Euclid", "Keter"];
  const GLYPHS = "-_>;*<:!?~^=+|/\\";
  const MAX_POINTS = 60;
  const LIFETIME = 12000;
  const INTERVAL = 850;

  const index = new Map(nodes.map((node, i) => [node.id, i]));
  let positions = [];
  let points = [];
  let total = 0;
  let width = 0;
  let height = 0;
  let lastSpawn = 0;
  let running = !window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function resize() {
    const rect = wrap.getBoundingClientRect();
    const dpr = window.devicePixelRatio || 1;
    width = Math.max(320, Math.floor(rect.width));
    height = Math.max(320, Math.floor(Math.min(560, rect.width * 0.62)));
    canvas.width = width * dpr;
    canvas.height = height * dpr;
    canvas.style.width = width + "px";
    canvas.style.height = height + "px";
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    const pad = 36;
    const cols = (data.meta && data.meta.width) || 10;
    const rows = (data.meta && data.meta.height) || 10;
    positions = nodes.map((node) => ({
      x: pad + (node.x / Math.max(1, cols - 1)) * (width - 2 * pad),
      y: pad + (node.y / Math.max(1, rows - 1)) * (height - 2 * pad),
      node: node,
    }));
  }

  function randomGlyph(length) {
    let value = "";
    for (let i = 0; i < length; i += 1) {
      value += GLYPHS[Math.floor(Math.random() * GLYPHS.length)];
    }
    return value;
  }

  function spawn() {
    const x = 24 + Math.random() * (width - 48);
    const y = 24 + Math.random() * (height - 48);
    let best = 0;
    let bestDistance = Infinity;
    positions.forEach((point, i) => {
      const distance = (point.x - x) ** 2 + (point.y - y) ** 2;
      if (distance < bestDistance) {
        bestDistance = distance;
        best = i;
      }
    });
    const dangerClass = CLASSES[Math.floor(Math.random() * CLASSES.length)];
    points.push({
      x: x,
      y: y,
      born: performance.now(),
      glyph: randomGlyph(3 + Math.floor(Math.random() * 4)),
      color: COLORS[dangerClass],
      link: best,
    });
    total += 1;
    if (points.length > MAX_POINTS) points.shift();
    if (counter) counter.textContent = String(total);
  }

  function draw(now) {
    ctx.clearRect(0, 0, width, height);

    ctx.strokeStyle = "rgba(255,255,255,0.05)";
    ctx.lineWidth = 1;
    for (let gx = 0; gx <= 10; gx += 1) {
      const x = 36 + (gx * (width - 72)) / 10;
      ctx.beginPath();
      ctx.moveTo(x, 36);
      ctx.lineTo(x, height - 36);
      ctx.stroke();
    }
    for (let gy = 0; gy <= 10; gy += 1) {
      const y = 36 + (gy * (height - 72)) / 10;
      ctx.beginPath();
      ctx.moveTo(36, y);
      ctx.lineTo(width - 36, y);
      ctx.stroke();
    }

    ctx.strokeStyle = "rgba(215,180,106,0.18)";
    edges.forEach((edge) => {
      const a = index.get(edge.from);
      const b = index.get(edge.to);
      if (a === undefined || b === undefined || !positions[a] || !positions[b]) return;
      ctx.beginPath();
      ctx.moveTo(positions[a].x, positions[a].y);
      ctx.lineTo(positions[b].x, positions[b].y);
      ctx.stroke();
    });

    positions.forEach((point) => {
      ctx.beginPath();
      ctx.arc(point.x, point.y, 4, 0, Math.PI * 2);
      ctx.fillStyle = COLORS[point.node.danger_class] || "#d7b46a";
      ctx.fill();
      ctx.font = "9px ui-monospace, SFMono-Regular, Menlo, monospace";
      ctx.fillStyle = "rgba(255,255,255,0.55)";
      ctx.fillText(point.node.id.replace("SCP-INTERDIMIDRI-", ""), point.x + 6, point.y - 5);
    });

    points = points.filter((point) => now - point.born < LIFETIME);
    points.forEach((point) => {
      const age = (now - point.born) / LIFETIME;
      const alpha = Math.max(0, 1 - age);
      const target = positions[point.link];
      if (target) {
        ctx.strokeStyle = "rgba(215,180,106," + (0.25 * alpha).toFixed(3) + ")";
        ctx.beginPath();
        ctx.moveTo(point.x, point.y);
        ctx.lineTo(target.x, target.y);
        ctx.stroke();
      }
      ctx.beginPath();
      ctx.arc(point.x, point.y, 3 + 4 * alpha, 0, Math.PI * 2);
      ctx.fillStyle = point.color;
      ctx.globalAlpha = alpha;
      ctx.fill();
      ctx.globalAlpha = 1;
      ctx.font = "10px ui-monospace, SFMono-Regular, Menlo, monospace";
      ctx.fillStyle = "rgba(255,255,255," + (0.8 * alpha).toFixed(3) + ")";
      ctx.fillText(point.glyph, point.x + 7, point.y + 4);
    });

    if (running && now - lastSpawn > INTERVAL) {
      spawn();
      lastSpawn = now;
    }
    requestAnimationFrame(draw);
  }

  function syncControls() {
    if (pauseBtn) pauseBtn.textContent = running ? "Szünet" : "Folytatás";
    if (status) {
      status.textContent = running
        ? "Az új random pontok folyamatosan jelennek meg."
        : "Az animáció szünetel.";
    }
  }

  if (pauseBtn) {
    pauseBtn.addEventListener("click", () => {
      running = !running;
      syncControls();
    });
  }
  if (clearBtn) {
    clearBtn.addEventListener("click", () => {
      points = [];
      total = 0;
      if (counter) counter.textContent = "0";
    });
  }

  window.addEventListener("resize", resize);
  resize();
  syncControls();
  requestAnimationFrame(draw);
})();
