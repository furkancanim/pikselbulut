const form = document.getElementById("uploadForm");
const fileInput = document.getElementById("fileInput");
const fileLabel = document.getElementById("fileLabel");
const dropzone = document.getElementById("dropzone");
const qualityInput = document.getElementById("quality");
const qualityVal = document.getElementById("qualityVal");
const submitBtn = document.getElementById("submitBtn");
const sampleBtn = document.getElementById("sampleBtn");
const errorBox = document.getElementById("errorBox");

let selectedFile = null;

function formatBytes(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

function showError(msg) {
  errorBox.textContent = msg;
  errorBox.hidden = !msg;
}

qualityInput.addEventListener("input", () => {
  qualityVal.textContent = qualityInput.value;
});

fileInput.addEventListener("change", () => {
  if (fileInput.files && fileInput.files[0]) {
    selectedFile = fileInput.files[0];
    fileLabel.textContent = `${selectedFile.name} (${formatBytes(selectedFile.size)})`;
    showError("");
  }
});

dropzone.addEventListener("dragover", (e) => {
  e.preventDefault();
  dropzone.classList.add("dragover");
});

dropzone.addEventListener("dragleave", () => {
  dropzone.classList.remove("dragover");
});

dropzone.addEventListener("drop", (e) => {
  e.preventDefault();
  dropzone.classList.remove("dragover");
  if (e.dataTransfer.files && e.dataTransfer.files[0]) {
    selectedFile = e.dataTransfer.files[0];
    fileLabel.textContent = `${selectedFile.name} (${formatBytes(selectedFile.size)})`;
    showError("");
  }
});

sampleBtn.addEventListener("click", () => {
  const canvas = document.createElement("canvas");
  canvas.width = 1280;
  canvas.height = 720;
  const ctx = canvas.getContext("2d");

  const grad = ctx.createLinearGradient(0, 0, 1280, 720);
  grad.addColorStop(0, "#0f172a");
  grad.addColorStop(0.5, "#1d4ed8");
  grad.addColorStop(1, "#0ea5e9");
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 1280, 720);

  const circles = [
    { x: 260, y: 220, r: 150, c: "rgba(249, 115, 22, 0.78)" },
    { x: 960, y: 500, r: 180, c: "rgba(34, 197, 94, 0.72)" },
    { x: 760, y: 190, r: 120, c: "rgba(250, 204, 21, 0.8)" },
  ];
  for (const item of circles) {
    ctx.beginPath();
    ctx.arc(item.x, item.y, item.r, 0, Math.PI * 2);
    ctx.fillStyle = item.c;
    ctx.fill();
  }

  ctx.fillStyle = "#ffffff";
  ctx.font = "bold 54px sans-serif";
  ctx.fillText("PikselBulut Test Görseli", 110, 380);
  ctx.font = "28px sans-serif";
  ctx.fillStyle = "rgba(255,255,255,0.85)";
  ctx.fillText("YMH437 Bulut Bilişim • IaaS & PaaS Canlı Demo (1280x720 PNG)", 110, 435);

  canvas.toBlob((blob) => {
    selectedFile = new File([blob], "ornek_demo_gorsel.png", { type: "image/png" });
    fileLabel.textContent = `${selectedFile.name} (${formatBytes(selectedFile.size)})`;
    showError("");
  }, "image/png");
});

async function refreshHealth() {
  try {
    const res = await fetch("/api/health");
    const data = await res.json();
    document.getElementById("envText").textContent = `${data.deploy_mode} • ${data.cloud_provider}`;
    document.getElementById("statMode").textContent = data.deploy_mode;
    document.getElementById("statProvider").textContent = data.cloud_provider;
    document.getElementById("statCount").textContent = data.stats.total_images;
    document.getElementById("statSaved").textContent = `${formatBytes(data.stats.total_saved_bytes)} (%${data.stats.overall_savings_percent})`;
    document.getElementById("statDisk").textContent = `${(data.storage.free_mb / 1024).toFixed(1)} GB`;
    document.getElementById("footerRuntime").textContent = `Python ${data.runtime.python_version} • ${data.runtime.os} • Host: ${data.runtime.hostname}`;
  } catch (err) {
    console.error("Health alınamadı", err);
  }
}

function renderResult(item) {
  document.getElementById("resultEmpty").hidden = true;
  document.getElementById("resultPanel").hidden = false;

  const dl = document.getElementById("downloadLink");
  dl.href = item.download_url;
  dl.hidden = false;

  document.getElementById("resOrigSize").textContent = formatBytes(item.original_size_bytes);
  document.getElementById("resProcSize").textContent = formatBytes(item.processed_size_bytes);
  document.getElementById("resSavings").textContent = `%${item.savings_percent}`;
  document.getElementById("resTime").textContent = `${item.processing_time_ms} ms`;

  document.getElementById("resOrigDim").textContent = `${item.original_dimensions.width}×${item.original_dimensions.height}`;
  document.getElementById("resProcDim").textContent = `${item.processed_dimensions.width}×${item.processed_dimensions.height} • ${item.output_format}`;

  document.getElementById("origPreview").src = item.original_url;
  document.getElementById("procPreview").src = item.processed_url;

  const palette = document.getElementById("colorPalette");
  palette.innerHTML = "";
  for (const hex of item.dominant_colors) {
    const el = document.createElement("span");
    el.className = "swatch";
    el.innerHTML = `<span class="swatch-box" style="background:${hex}"></span>${hex}`;
    palette.appendChild(el);
  }

  document.getElementById("jsonOutput").textContent = JSON.stringify(item, null, 2);
}

async function refreshGallery() {
  const grid = document.getElementById("galleryGrid");
  try {
    const res = await fetch("/api/images");
    const data = await res.json();
    if (!data.items.length) {
      grid.innerHTML = '<p class="muted">Henüz işlenmiş görsel yok.</p>';
      return;
    }

    grid.innerHTML = "";
    for (const item of data.items) {
      const card = document.createElement("div");
      card.className = "gallery-card";
      card.innerHTML = `
        <img src="${item.processed_url}" alt="${item.original_filename}" loading="lazy" />
        <div class="gallery-body">
          <div class="gallery-title" title="${item.original_filename}">${item.original_filename}</div>
          <div class="muted">${formatBytes(item.original_size_bytes)} → <strong>${formatBytes(item.processed_size_bytes)}</strong> (%${item.savings_percent})</div>
          <div class="muted">${item.output_format} • ${item.processing_time_ms} ms • ${item.deploy_mode}</div>
          <div class="gallery-actions">
            <a href="${item.download_url}" class="btn-secondary btn-sm">İndir</a>
            <button type="button" class="btn-secondary btn-sm inspect-btn">İncele</button>
            <button type="button" class="btn-danger btn-sm delete-btn">Sil</button>
          </div>
        </div>
      `;
      card.querySelector(".inspect-btn").addEventListener("click", () => renderResult(item));
      card.querySelector(".delete-btn").addEventListener("click", async () => {
        await fetch(`/api/images/${item.id}`, { method: "DELETE" });
        await Promise.all([refreshGallery(), refreshHealth()]);
      });
      grid.appendChild(card);
    }
  } catch (err) {
    grid.innerHTML = '<p class="muted">Galeri yüklenemedi.</p>';
  }
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  showError("");

  if (!selectedFile) {
    showError("Lütfen bir görsel seçin veya 'Örnek Görsel Üret' butonuna tıklayın.");
    return;
  }

  const body = new FormData();
  body.append("file", selectedFile);
  body.append("output_format", document.getElementById("outputFormat").value);
  body.append("quality", qualityInput.value);
  const maxWidth = document.getElementById("maxWidth").value.trim();
  if (maxWidth) body.append("max_width", maxWidth);
  body.append("watermark_text", document.getElementById("watermarkText").value);
  body.append("watermark_position", document.getElementById("watermarkPosition").value);
  body.append("grayscale", document.getElementById("grayscale").checked ? "true" : "false");

  submitBtn.disabled = true;
  submitBtn.textContent = "İşleniyor...";

  try {
    const res = await fetch("/api/images", { method: "POST", body });
    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.detail || "Görsel işlenirken bir hata oluştu.");
    }
    renderResult(data);
    await Promise.all([refreshGallery(), refreshHealth()]);
  } catch (err) {
    showError(err.message);
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = "Görseli İşle ve Depola";
  }
});

refreshHealth();
refreshGallery();
