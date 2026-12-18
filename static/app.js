const form = document.getElementById("uploadForm");
const fileInput = document.getElementById("fileInput");
const dropzone = document.getElementById("dropzone");
const browseBtn = document.getElementById("browseBtn");
const pickAnotherBtn = document.getElementById("pickAnotherBtn");
const selectedFileBadge = document.getElementById("selectedFileBadge");
const submitBtn = document.getElementById("submitBtn");
const errorBox = document.getElementById("errorBox");

const outputFormatInput = document.getElementById("outputFormat");
const qualityBlock = document.getElementById("qualityBlock");
const qualityInput = document.getElementById("quality");
const qualityVal = document.getElementById("qualityVal");
const maxWidthInput = document.getElementById("maxWidth");
const watermarkTextInput = document.getElementById("watermarkText");
const watermarkPositionInput = document.getElementById("watermarkPosition");
const grayscaleInput = document.getElementById("grayscale");

const scanOverlay = document.getElementById("scanOverlay");
const emptyStage = document.getElementById("emptyStage");
const localPreviewStage = document.getElementById("localPreviewStage");
const liveCanvasWrap = document.getElementById("liveCanvasWrap");
const localPreviewImg = document.getElementById("localPreviewImg");
const liveWmLayer = document.getElementById("liveWmLayer");
const localFileMeta = document.getElementById("localFileMeta");

const compareStage = document.getElementById("compareStage");
const compareOriginalImg = document.getElementById("compareOriginalImg");
const compareProcessedImg = document.getElementById("compareProcessedImg");
const compareDivider = document.getElementById("compareDivider");
const singleResultStage = document.getElementById("singleResultStage");
const singleResultImg = document.getElementById("singleResultImg");
const singleBadge = document.getElementById("singleBadge");
const jsonStage = document.getElementById("jsonStage");
const stageFooter = document.getElementById("stageFooter");
const stageDownloadBtn = document.getElementById("stageDownloadBtn");
const modeTabs = document.querySelectorAll(".mode-tab");

const envTrigger = document.getElementById("envTrigger");
const telemetryDrawer = document.getElementById("telemetryDrawer");
const drawerBackdrop = document.getElementById("drawerBackdrop");
const closeDrawerBtn = document.getElementById("closeDrawerBtn");
const toastEl = document.getElementById("toast");

let selectedFile = null;
let localPreviewUrl = null;
let activeResult = null;
let splitPercent = 50;
let toastTimer = null;

function formatBytes(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

function showToast(msg) {
  toastEl.textContent = msg;
  toastEl.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    toastEl.hidden = true;
  }, 2400);
}

function showError(msg) {
  errorBox.textContent = msg;
  errorBox.hidden = !msg;
}

function updateSliderFill() {
  const min = Number(qualityInput.min);
  const max = Number(qualityInput.max);
  const val = Number(qualityInput.value);
  const pct = ((val - min) / (max - min)) * 100;
  qualityInput.style.setProperty("--pct", `${pct}%`);
}

// ===== LIVE WATERMARK & GRAYSCALE PREVIEW (BEFORE SERVER SUBMIT) =====
function renderLivePreviewOverlays() {
  liveCanvasWrap.classList.toggle("is-gray", grayscaleInput.checked);

  const text = watermarkTextInput.value.trim();
  const pos = watermarkPositionInput.value;
  liveWmLayer.className = `live-wm-layer pos-${pos}`;
  liveWmLayer.innerHTML = "";

  if (!text) return;

  if (pos === "tiled") {
    for (let i = 0; i < 9; i++) {
      const span = document.createElement("span");
      span.className = "live-wm-tile";
      span.textContent = text;
      liveWmLayer.appendChild(span);
    }
  } else {
    const badge = document.createElement("span");
    badge.className = "live-wm-badge";
    badge.textContent = text;
    liveWmLayer.appendChild(badge);
  }
}

// ===== INTERACTIVE COMPARE CURTAIN =====
function setSplit(pct) {
  splitPercent = Math.max(2, Math.min(98, pct));
  compareOriginalImg.style.clipPath = `inset(0 ${100 - splitPercent}% 0 0)`;
  compareDivider.style.left = `${splitPercent}%`;
}

let isDragging = false;
function updateSplitFromPointer(e) {
  const rect = compareStage.getBoundingClientRect();
  const pct = ((e.clientX - rect.left) / rect.width) * 100;
  setSplit(pct);
}

compareStage.addEventListener("pointerdown", (e) => {
  isDragging = true;
  compareStage.setPointerCapture(e.pointerId);
  updateSplitFromPointer(e);
});

compareStage.addEventListener("pointermove", (e) => {
  if (!isDragging) return;
  updateSplitFromPointer(e);
});

compareStage.addEventListener("pointerup", () => {
  isDragging = false;
});

compareStage.addEventListener("dblclick", () => setSplit(50));

// ===== VIEW MODE SWITCHER =====
function setStageView(view) {
  if (!activeResult) return;

  modeTabs.forEach((tab) => {
    tab.classList.toggle("active", tab.dataset.view === view);
  });

  emptyStage.hidden = true;
  localPreviewStage.hidden = true;
  compareStage.hidden = view !== "compare";
  singleResultStage.hidden = view !== "processed" && view !== "original";
  jsonStage.hidden = view !== "json";

  if (view === "processed") {
    singleResultImg.src = activeResult.processed_url;
    singleBadge.textContent = `İŞLENMİŞ · ${activeResult.output_format} · ${formatBytes(activeResult.processed_size_bytes)}`;
  } else if (view === "original") {
    singleResultImg.src = activeResult.original_url;
    singleBadge.textContent = `ORİJİNAL · ${formatBytes(activeResult.original_size_bytes)}`;
  }
}

modeTabs.forEach((tab) => {
  tab.addEventListener("click", () => {
    if (!tab.disabled) setStageView(tab.dataset.view);
  });
});

// ===== ACCEPT FILE =====
function acceptFile(file) {
  selectedFile = file;
  activeResult = null;
  showError("");

  if (localPreviewUrl) URL.revokeObjectURL(localPreviewUrl);
  localPreviewUrl = URL.createObjectURL(file);

  selectedFileBadge.textContent = file.name;
  localPreviewImg.src = localPreviewUrl;
  localFileMeta.textContent = `${file.name} · ${formatBytes(file.size)}`;
  renderLivePreviewOverlays();

  emptyStage.hidden = true;
  compareStage.hidden = true;
  singleResultStage.hidden = true;
  jsonStage.hidden = true;
  localPreviewStage.hidden = false;
  stageFooter.hidden = true;
  stageDownloadBtn.hidden = true;
  pickAnotherBtn.hidden = false;

  modeTabs.forEach((t) => {
    t.disabled = true;
    t.classList.remove("active");
  });
}

browseBtn.addEventListener("click", () => fileInput.click());
pickAnotherBtn.addEventListener("click", () => fileInput.click());

fileInput.addEventListener("change", () => {
  if (fileInput.files && fileInput.files[0]) {
    acceptFile(fileInput.files[0]);
  }
});

["dragover", "dragenter"].forEach((evt) => {
  dropzone.addEventListener(evt, (e) => {
    e.preventDefault();
    dropzone.classList.add("dragover");
  });
});

["dragleave", "drop"].forEach((evt) => {
  dropzone.addEventListener(evt, (e) => {
    e.preventDefault();
    dropzone.classList.remove("dragover");
  });
});

dropzone.addEventListener("drop", (e) => {
  if (e.dataTransfer.files && e.dataTransfer.files[0]) {
    acceptFile(e.dataTransfer.files[0]);
  }
});

document.getElementById("stageViewport").addEventListener("dragover", (e) => e.preventDefault());
document.getElementById("stageViewport").addEventListener("drop", (e) => {
  e.preventDefault();
  if (e.dataTransfer.files && e.dataTransfer.files[0]) {
    acceptFile(e.dataTransfer.files[0]);
  }
});

// ===== 3 CURATED PROCEDURAL STUDIO SAMPLES (HIGH-RES ARTWORKS) =====
function addFilmGrain(ctx, w, h, amount = 10) {
  const imgData = ctx.getImageData(0, 0, w, h);
  const d = imgData.data;
  let seed = 1337;
  for (let i = 0; i < d.length; i += 4) {
    seed = (seed * 1664525 + 1013904223) & 0xffffffff;
    const n = (((seed >>> 24) / 255) - 0.5) * amount * 2;
    d[i] = Math.min(255, Math.max(0, d[i] + n));
    d[i + 1] = Math.min(255, Math.max(0, d[i + 1] + n));
    d[i + 2] = Math.min(255, Math.max(0, d[i + 2] + n));
  }
  ctx.putImageData(imgData, 0, 0);
}

const SAMPLE_PRESETS = [
  {
    id: "mimari",
    title: "Alacakaranlık Cephe",
    meta: "1440×900 PNG",
    filename: "alacakaranlik_mimari.png",
    draw(ctx, w, h) {
      const sky = ctx.createLinearGradient(0, 0, 0, h);
      sky.addColorStop(0, "#0B1021");
      sky.addColorStop(0.52, "#1E294A");
      sky.addColorStop(0.82, "#B4533C");
      sky.addColorStop(1, "#F4A261");
      ctx.fillStyle = sky;
      ctx.fillRect(0, 0, w, h);

      // Sun glow
      const sun = ctx.createRadialGradient(w * 0.72, h * 0.68, 10, w * 0.72, h * 0.68, w * 0.36);
      sun.addColorStop(0, "rgba(255, 224, 178, 0.92)");
      sun.addColorStop(0.4, "rgba(255, 118, 66, 0.35)");
      sun.addColorStop(1, "rgba(255, 118, 66, 0)");
      ctx.fillStyle = sun;
      ctx.fillRect(0, 0, w, h);

      // Brutalist towers
      const buildings = [
        { x: 0.06, y: 0.24, bw: 0.22, bh: 0.76, c: "#111420" },
        { x: 0.26, y: 0.14, bw: 0.2, bh: 0.86, c: "#181C2C" },
        { x: 0.49, y: 0.34, bw: 0.17, bh: 0.66, c: "#0E111B" },
        { x: 0.78, y: 0.22, bw: 0.19, bh: 0.78, c: "#131724" },
      ];
      for (const b of buildings) {
        const bx = b.x * w, by = b.y * h, bw = b.bw * w, bh = b.bh * h;
        ctx.fillStyle = b.c;
        ctx.fillRect(bx, by, bw, bh);
        // Warm lit windows
        const cols = 5, rows = 11;
        for (let r = 0; r < rows; r++) {
          for (let c = 0; c < cols; c++) {
            const lit = ((r * 7 + c * 13 + Math.round(b.x * 100)) % 5) === 0;
            ctx.fillStyle = lit ? "rgba(255, 214, 150, 0.82)" : "rgba(255, 255, 255, 0.04)";
            ctx.fillRect(bx + 18 + c * ((bw - 36) / cols), by + 24 + r * ((bh - 60) / rows), (bw - 56) / cols, 12);
          }
        }
      }
      addFilmGrain(ctx, w, h, 8);
    },
  },
  {
    id: "topografi",
    title: "Topografik Işık",
    meta: "1440×900 PNG",
    filename: "topografik_isik.png",
    draw(ctx, w, h) {
      const bg = ctx.createLinearGradient(0, 0, w, h);
      bg.addColorStop(0, "#121318");
      bg.addColorStop(0.5, "#1E222D");
      bg.addColorStop(1, "#2A1B17");
      ctx.fillStyle = bg;
      ctx.fillRect(0, 0, w, h);

      const glow = ctx.createRadialGradient(w * 0.35, h * 0.4, 20, w * 0.35, h * 0.4, w * 0.55);
      glow.addColorStop(0, "rgba(255, 77, 45, 0.55)");
      glow.addColorStop(0.5, "rgba(245, 158, 11, 0.16)");
      glow.addColorStop(1, "transparent");
      ctx.fillStyle = glow;
      ctx.fillRect(0, 0, w, h);

      // Sculptural wave bands
      for (let k = 0; k < 22; k++) {
        ctx.beginPath();
        const baseY = (k / 21) * h;
        for (let x = 0; x <= w; x += 18) {
          const y = baseY + Math.sin(x * 0.0045 + k * 0.45) * 58 + Math.cos(x * 0.009 - k * 0.25) * 24;
          if (x === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        }
        ctx.strokeStyle = k % 3 === 0 ? "rgba(255, 115, 75, 0.45)" : "rgba(244, 244, 246, 0.16)";
        ctx.lineWidth = k % 3 === 0 ? 2.2 : 1.1;
        ctx.stroke();
      }
      addFilmGrain(ctx, w, h, 9);
    },
  },
  {
    id: "bauhaus",
    title: "Stüdyo Kompozisyon",
    meta: "1440×900 PNG",
    filename: "studyo_kompozisyon.png",
    draw(ctx, w, h) {
      ctx.fillStyle = "#F2EDE3";
      ctx.fillRect(0, 0, w, h);

      ctx.fillStyle = "#141416";
      ctx.fillRect(w * 0.07, h * 0.1, w * 0.86, h * 0.8);

      ctx.beginPath();
      ctx.arc(w * 0.67, h * 0.43, h * 0.25, 0, Math.PI * 2);
      ctx.fillStyle = "#FF4D2D";
      ctx.fill();

      ctx.beginPath();
      ctx.arc(w * 0.55, h * 0.63, h * 0.19, 0, Math.PI * 2);
      ctx.fillStyle = "#EAE3D5";
      ctx.fill();

      ctx.fillStyle = "#2563EB";
      ctx.fillRect(w * 0.14, h * 0.55, w * 0.23, h * 0.25);

      ctx.fillStyle = "#F4F4F6";
      ctx.font = "600 54px sans-serif";
      ctx.fillText("SERİ 03", w * 0.14, h * 0.31);
      ctx.fillStyle = "rgba(244,244,246,0.58)";
      ctx.font = "400 20px monospace";
      ctx.fillText("OPTİK REFERANS · 1440×900", w * 0.14, h * 0.37);

      addFilmGrain(ctx, w, h, 7);
    },
  },
];

function buildSampleGallery() {
  const container = document.getElementById("sampleCards");
  container.innerHTML = "";

  for (const preset of SAMPLE_PRESETS) {
    const thumbCanvas = document.createElement("canvas");
    thumbCanvas.width = 360;
    thumbCanvas.height = 225;
    preset.draw(thumbCanvas.getContext("2d"), 360, 225);

    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "sample-card";
    btn.innerHTML = `
      <img src="${thumbCanvas.toDataURL("image/jpeg", 0.86)}" alt="${preset.title}" />
      <span>${preset.title}</span>
      <small>${preset.meta}</small>
    `;

    btn.addEventListener("click", () => {
      const fullCanvas = document.createElement("canvas");
      fullCanvas.width = 1440;
      fullCanvas.height = 900;
      preset.draw(fullCanvas.getContext("2d"), 1440, 900);
      fullCanvas.toBlob((blob) => {
        const file = new File([blob], preset.filename, { type: "image/png" });
        acceptFile(file);
        showToast(`${preset.title} yüklendi`);
      }, "image/png");
    });

    container.appendChild(btn);
  }
}

// ===== INSPECTOR INTERACTIONS =====
document.querySelectorAll("#formatSegment .seg-item").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll("#formatSegment .seg-item").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    const fmt = btn.dataset.value;
    outputFormatInput.value = fmt;
    qualityBlock.classList.toggle("is-disabled", fmt === "PNG");
  });
});

function syncQualityChips(val) {
  document.querySelectorAll("[data-quality]").forEach((c) => {
    c.classList.toggle("active", c.dataset.quality === String(val));
  });
}

qualityInput.addEventListener("input", () => {
  qualityVal.textContent = qualityInput.value;
  updateSliderFill();
  syncQualityChips(qualityInput.value);
});

document.querySelectorAll("[data-quality]").forEach((chip) => {
  chip.addEventListener("click", () => {
    qualityInput.value = chip.dataset.quality;
    qualityVal.textContent = chip.dataset.quality;
    updateSliderFill();
    syncQualityChips(chip.dataset.quality);
  });
});

document.querySelectorAll("[data-width]").forEach((chip) => {
  chip.addEventListener("click", () => {
    document.querySelectorAll("[data-width]").forEach((c) => c.classList.remove("active"));
    chip.classList.add("active");
    maxWidthInput.value = chip.dataset.width;
  });
});

maxWidthInput.addEventListener("input", () => {
  const val = maxWidthInput.value.trim();
  document.querySelectorAll("[data-width]").forEach((c) => {
    c.classList.toggle("active", c.dataset.width === val);
  });
});

document.querySelectorAll("#positionGrid .pos-cell").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll("#positionGrid .pos-cell").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    watermarkPositionInput.value = btn.dataset.pos;
    renderLivePreviewOverlays();
  });
});

watermarkTextInput.addEventListener("input", renderLivePreviewOverlays);
grayscaleInput.addEventListener("change", renderLivePreviewOverlays);

// ===== TELEMETRY DRAWER =====
function openDrawer() {
  drawerBackdrop.hidden = false;
  requestAnimationFrame(() => {
    telemetryDrawer.classList.add("open");
    telemetryDrawer.setAttribute("aria-hidden", "false");
  });
}

function closeDrawer() {
  telemetryDrawer.classList.remove("open");
  telemetryDrawer.setAttribute("aria-hidden", "true");
  setTimeout(() => {
    drawerBackdrop.hidden = true;
  }, 240);
}

envTrigger.addEventListener("click", openDrawer);
closeDrawerBtn.addEventListener("click", closeDrawer);
drawerBackdrop.addEventListener("click", closeDrawer);
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape" && telemetryDrawer.classList.contains("open")) {
    closeDrawer();
  }
});

document.getElementById("copyCurlBtn").addEventListener("click", async () => {
  const text = document.getElementById("curlSnippet").textContent;
  try {
    await navigator.clipboard.writeText(text);
    showToast("cURL komutu kopyalandı");
  } catch {
    showToast("Kopyalanamadı");
  }
});

// ===== RENDER PROCESSED RESULT =====
function renderResult(item) {
  activeResult = item;
  selectedFileBadge.textContent = item.original_filename;

  compareOriginalImg.src = item.original_url;
  compareProcessedImg.src = item.processed_url;
  setSplit(50);

  const sign = item.savings_percent >= 0 ? "-" : "+";
  document.getElementById("badgeOrig").textContent = `ORİJİNAL · ${formatBytes(item.original_size_bytes)}`;
  document.getElementById("badgeProc").textContent = `İŞLENMİŞ (${item.output_format}) · ${formatBytes(item.processed_size_bytes)}`;

  document.getElementById("resOrigSize").textContent = formatBytes(item.original_size_bytes);
  document.getElementById("resProcSize").textContent = formatBytes(item.processed_size_bytes);
  document.getElementById("resSavings").textContent = `${sign}%${Math.abs(item.savings_percent)}`;
  document.getElementById("resDim").textContent = `${item.processed_dimensions.width}×${item.processed_dimensions.height}`;
  document.getElementById("resTime").textContent = `${item.processing_time_ms} ms`;

  const palette = document.getElementById("colorPalette");
  palette.innerHTML = "";
  for (const hex of item.dominant_colors) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "swatch-btn";
    btn.title = `${hex} kopyala`;
    btn.innerHTML = `<span class="swatch-dot" style="background:${hex}"></span>${hex}`;
    btn.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(hex);
        showToast(`${hex} kopyalandı`);
      } catch {
        showToast(hex);
      }
    });
    palette.appendChild(btn);
  }

  document.getElementById("jsonOutput").textContent = JSON.stringify(item, null, 2);

  stageDownloadBtn.href = item.download_url;
  stageDownloadBtn.hidden = false;
  pickAnotherBtn.hidden = false;
  stageFooter.hidden = false;

  modeTabs.forEach((t) => {
    t.disabled = false;
  });

  setStageView("compare");
}

document.getElementById("copyJsonBtn").addEventListener("click", async () => {
  if (!activeResult) return;
  try {
    await navigator.clipboard.writeText(JSON.stringify(activeResult, null, 2));
    showToast("JSON yanıtı kopyalandı");
  } catch {
    showToast("Kopyalanamadı");
  }
});

// ===== HEALTH & GALLERY =====
async function refreshHealth() {
  try {
    const res = await fetch("/api/health");
    const data = await res.json();

    document.getElementById("envModeShort").textContent = data.deploy_mode.toUpperCase();
    document.getElementById("envProviderShort").textContent = data.cloud_provider;

    document.getElementById("kpiCount").textContent = data.stats.total_images;
    document.getElementById("kpiSaved").textContent = formatBytes(data.stats.total_saved_bytes);
    document.getElementById("kpiAvgTime").textContent = data.stats.total_images > 0 ? `${data.stats.avg_processing_ms} ms` : "—";
    document.getElementById("navArchiveCount").textContent = data.stats.total_images;

    const freeGb = (data.storage.free_mb / 1024).toFixed(1);
    const totalGb = (data.storage.total_mb / 1024).toFixed(1);
    const usedPct = data.storage.total_mb > 0
      ? Math.min(100, Math.round((data.storage.used_mb / data.storage.total_mb) * 100))
      : 0;

    document.getElementById("archiveStorageLine").textContent = `${data.storage.path} · ${freeGb} GB boş / ${totalGb} GB`;
    document.getElementById("footerRuntime").textContent = `${data.deploy_mode} · Python ${data.runtime.python_version} · ${data.runtime.hostname}`;

    document.getElementById("teleMode").textContent = data.deploy_mode;
    document.getElementById("teleProvider").textContent = data.cloud_provider;
    document.getElementById("teleHost").textContent = data.runtime.hostname;
    document.getElementById("teleOs").textContent = data.runtime.os;
    document.getElementById("telePython").textContent = `Python ${data.runtime.python_version}`;
    document.getElementById("teleStoragePath").textContent = data.storage.path;
    document.getElementById("teleDiskPercent").textContent = `%${usedPct} dolu`;
    document.getElementById("teleDiskFill").style.width = `${Math.max(usedPct, 2)}%`;
    document.getElementById("teleDiskUsed").textContent = `${data.storage.used_mb} MB kullanıldı`;
    document.getElementById("teleDiskFree").textContent = `${freeGb} GB boş`;
    document.getElementById("curlSnippet").textContent = `curl -s ${window.location.origin}/api/health | jq`;
  } catch (err) {
    console.error("Health alınamadı", err);
  }
}

async function refreshGallery() {
  const grid = document.getElementById("galleryGrid");
  try {
    const res = await fetch("/api/images");
    const data = await res.json();

    if (!data.items.length) {
      grid.innerHTML = `<div class="archive-empty"><p>Henüz depolanmış görsel yok. Yukarıdan bir örnek seçin veya fotoğraf yükleyip işleyin — tüm kayıtlar canlı bulut diskine yazılır.</p></div>`;
      return;
    }

    grid.innerHTML = "";
    for (const item of data.items) {
      const card = document.createElement("article");
      card.className = "sheet-card";
      const sign = item.savings_percent >= 0 ? "-" : "+";
      card.innerHTML = `
        <div class="sheet-thumb" title="Stüdyoda karşılaştır">
          <img src="${item.processed_url}" alt="${item.original_filename}" loading="lazy" />
          <span class="sheet-tag">${sign}%${Math.abs(item.savings_percent)}</span>
        </div>
        <div class="sheet-body">
          <div class="sheet-title" title="${item.original_filename}">${item.original_filename}</div>
          <div class="sheet-meta">
            <span>${formatBytes(item.original_size_bytes)} → ${formatBytes(item.processed_size_bytes)}</span>
            <span>${item.output_format} · ${item.processing_time_ms}ms</span>
          </div>
          <div class="sheet-actions">
            <button type="button" class="sheet-btn inspect-btn">Karşılaştır</button>
            <a href="${item.download_url}" class="sheet-btn">İndir</a>
            <button type="button" class="sheet-btn danger delete-btn">Sil</button>
          </div>
        </div>
      `;

      const openInStudio = () => {
        renderResult(item);
        window.scrollTo({ top: 0, behavior: "smooth" });
      };

      card.querySelector(".sheet-thumb").addEventListener("click", openInStudio);
      card.querySelector(".inspect-btn").addEventListener("click", openInStudio);
      card.querySelector(".delete-btn").addEventListener("click", async () => {
        await fetch(`/api/images/${item.id}`, { method: "DELETE" });
        if (activeResult && activeResult.id === item.id) {
          activeResult = null;
          selectedFile = null;
          selectedFileBadge.textContent = "Görsel bekleniyor";
          compareStage.hidden = true;
          singleResultStage.hidden = true;
          jsonStage.hidden = true;
          localPreviewStage.hidden = true;
          stageFooter.hidden = true;
          stageDownloadBtn.hidden = true;
          pickAnotherBtn.hidden = true;
          emptyStage.hidden = false;
          modeTabs.forEach((t) => {
            t.disabled = true;
            t.classList.remove("active");
          });
        }
        showToast("Görsel arşivden silindi");
        await Promise.all([refreshGallery(), refreshHealth()]);
      });
      grid.appendChild(card);
    }
  } catch {
    grid.innerHTML = `<div class="archive-empty"><p>Arşiv yüklenirken bir hata oluştu.</p></div>`;
  }
}

// ===== SUBMIT =====
form.addEventListener("submit", async (e) => {
  e.preventDefault();
  showError("");

  if (!selectedFile) {
    showError("Önce bir görsel seçin veya stüdyo örneklerinden birine tıklayın.");
    return;
  }

  const body = new FormData();
  body.append("file", selectedFile);
  body.append("output_format", outputFormatInput.value);
  body.append("quality", qualityInput.value);
  const maxWidth = maxWidthInput.value.trim();
  if (maxWidth) body.append("max_width", maxWidth);
  body.append("watermark_text", watermarkTextInput.value);
  body.append("watermark_position", watermarkPositionInput.value);
  body.append("grayscale", grayscaleInput.checked ? "true" : "false");

  submitBtn.disabled = true;
  submitBtn.querySelector(".cta-text").textContent = "Sunucuda işleniyor…";
  scanOverlay.hidden = false;

  try {
    const res = await fetch("/api/images", { method: "POST", body });
    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.detail || "Görsel işlenirken bir hata oluştu.");
    }
    renderResult(data);
    showToast(`İşlendi · ${data.processing_time_ms} ms · ${data.output_format}`);
    await Promise.all([refreshGallery(), refreshHealth()]);
  } catch (err) {
    showError(err.message);
  } finally {
    scanOverlay.hidden = true;
    submitBtn.disabled = false;
    submitBtn.querySelector(".cta-text").textContent = "Bulutta İşle ve Depola";
  }
});

updateSliderFill();
buildSampleGallery();
refreshHealth();
refreshGallery();
