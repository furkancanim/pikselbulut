// ==================== 24 TOOLS CATALOG (BY SOURCE TYPE) ====================
const ICONS = {
  merge: `<svg viewBox="0 0 24 24" fill="none"><rect x="3" y="4" width="8" height="10" rx="2" stroke="currentColor" stroke-width="1.7"/><rect x="13" y="10" width="8" height="10" rx="2" stroke="currentColor" stroke-width="1.7"/><path d="M11 9H15V10M13 15H9V14" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>`,
  split: `<svg viewBox="0 0 24 24" fill="none"><path d="M4 7H9L12 12L9 17H4M20 7H15L12 12L15 17H20" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>`,
  compress: `<svg viewBox="0 0 24 24" fill="none"><path d="M12 3V9M12 9L9 6M12 9L15 6M12 21V15M12 15L9 18M12 15L15 18" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/><rect x="4" y="10.5" width="16" height="3" rx="1.5" stroke="currentColor" stroke-width="1.5"/></svg>`,
  word: `<svg viewBox="0 0 24 24" fill="none"><path d="M6 3H14L19 8V19C19 20.1 18.1 21 17 21H6C4.9 21 4 20.1 4 19V5C4 3.9 4.9 3 6 3Z" stroke="currentColor" stroke-width="1.7"/><path d="M8 11L9.5 16L11.5 11.5L13.5 16L15 11" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>`,
  pptx: `<svg viewBox="0 0 24 24" fill="none"><rect x="3" y="4" width="18" height="13" rx="2.5" stroke="currentColor" stroke-width="1.7"/><path d="M12 17V21M8 21H16M8 9H13M8 12.5H16" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>`,
  image: `<svg viewBox="0 0 24 24" fill="none"><rect x="3" y="4" width="18" height="16" rx="3" stroke="currentColor" stroke-width="1.7"/><circle cx="9" cy="10" r="1.8" fill="currentColor"/><path d="M4 17L9.5 12L14 16L17 13.5L20 17" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>`,
  text: `<svg viewBox="0 0 24 24" fill="none"><path d="M6 3H14L19 8V19C19 20.1 18.1 21 17 21H6C4.9 21 4 20.1 4 19V5C4 3.9 4.9 3 6 3Z" stroke="currentColor" stroke-width="1.7"/><path d="M8 11H15M8 14.5H15M8 18H12" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>`,
  rotate: `<svg viewBox="0 0 24 24" fill="none"><path d="M20 12A8 8 0 1 1 17.6 6.3M20 4V9H15" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>`,
  reverse: `<svg viewBox="0 0 24 24" fill="none"><path d="M7 7H17M17 7L14 4M17 7L14 10M17 17H7M7 17L10 14M7 17L10 20" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>`,
  trash: `<svg viewBox="0 0 24 24" fill="none"><path d="M4 7H20M9 7V5C9 4.4 9.4 4 10 4H14C14.6 4 15 4.4 15 5V7M6 7L7 19C7 20.1 7.9 21 9 21H15C16.1 21 17 20.1 17 19L18 7" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>`,
  hash: `<svg viewBox="0 0 24 24" fill="none"><path d="M10 4L8 20M16 4L14 20M4 9H20M4 15H20" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg>`,
  lock: `<svg viewBox="0 0 24 24" fill="none"><rect x="5" y="11" width="14" height="10" rx="2.5" stroke="currentColor" stroke-width="1.7"/><path d="M8 11V7A4 4 0 0 1 16 7V11" stroke="currentColor" stroke-width="1.7"/></svg>`,
  unlock: `<svg viewBox="0 0 24 24" fill="none"><rect x="5" y="11" width="14" height="10" rx="2.5" stroke="currentColor" stroke-width="1.7"/><path d="M8 11V7A4 4 0 0 1 15.5 5.2" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg>`,
  stamp: `<svg viewBox="0 0 24 24" fill="none"><path d="M5 20H19M7 16H17L15 11H9L7 16Z" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/><circle cx="12" cy="7" r="2.5" stroke="currentColor" stroke-width="1.7"/></svg>`,
  gray: `<svg viewBox="0 0 24 24" fill="none"><circle cx="12" cy="12" r="8" stroke="currentColor" stroke-width="1.7"/><path d="M12 4A8 8 0 0 1 12 20V4Z" fill="currentColor"/></svg>`,
  code: `<svg viewBox="0 0 24 24" fill="none"><path d="M8 8L4 12L8 16M16 8L20 12L16 16M13 6L11 18" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>`,
  table: `<svg viewBox="0 0 24 24" fill="none"><rect x="3" y="4" width="18" height="16" rx="2.5" stroke="currentColor" stroke-width="1.7"/><path d="M3 9H21M3 14.5H21M9 9V20" stroke="currentColor" stroke-width="1.6"/></svg>`,
  tag: `<svg viewBox="0 0 24 24" fill="none"><path d="M4 12V5C4 4.4 4.4 4 5 4H12L20 12L12 20L4 12Z" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/><circle cx="8.5" cy="8.5" r="1.3" fill="currentColor"/></svg>`,
};

const TOOLS = [
  // PDF (17)
  { id: "pdf-merge", name: "PDF Birleştir", short: "Birden fazla PDF belgesini dilediğiniz sırada tek dosyada birleştirin.", source: "pdf", tint: "tint-rose", badge: "popular", accept: ".pdf", multiple: true, cta: "PDF'leri Birleştir", sample: "pdf-pair", icon: ICONS.merge },
  { id: "pdf-compress", name: "PDF Sıkıştır", short: "Kaliteyi koruyarak PDF dosya boyutunu belirgin biçimde küçültün.", source: "pdf", tint: "tint-emerald", badge: "popular", accept: ".pdf", multiple: false, cta: "PDF'i Sıkıştır", sample: "pdf", icon: ICONS.compress },
  { id: "pdf-to-docx", name: "PDF → Word", short: "PDF içeriğini düzenlenebilir Word (.docx) belgesine aktarın.", source: "pdf", tint: "tint-blue", badge: "popular", accept: ".pdf", multiple: false, cta: "Word'e Çevir", sample: "pdf", icon: ICONS.word },
  { id: "pdf-to-pptx", name: "PDF → PowerPoint", short: "PDF sayfalarını yüksek çözünürlüklü slaytlar ve notlarla PPTX yapın.", source: "pdf", tint: "tint-amber", badge: "popular", accept: ".pdf", multiple: false, cta: "PowerPoint'e Çevir", sample: "pdf", icon: ICONS.pptx },
  { id: "pdf-to-images", name: "PDF → Görsel", short: "PDF sayfalarını PNG, JPEG veya WEBP görsellerine dönüştürün.", source: "pdf", tint: "tint-violet", badge: "popular", accept: ".pdf", multiple: false, cta: "Görsele Çevir", sample: "pdf", icon: ICONS.image },
  { id: "pdf-split", name: "PDF Böl / Sayfa Ayır", short: "İstediğiniz sayfa aralığını çıkarın veya tüm sayfaları ayrı PDF yapın.", source: "pdf", tint: "tint-rose", badge: "popular", accept: ".pdf", multiple: false, cta: "PDF'i Böl", sample: "pdf", icon: ICONS.split },
  { id: "pdf-to-text", name: "PDF → Metin / MD / JSON", short: "PDF metnini TXT, Markdown veya JSON olarak çıkarın + kelime sayacı.", source: "pdf", tint: "tint-slate", badge: "new", accept: ".pdf", multiple: false, cta: "Metin Çıkar", sample: "pdf", icon: ICONS.text },
  { id: "pdf-encrypt", name: "PDF Şifrele", short: "PDF belgenize AES-256 parola koruması ekleyin.", source: "pdf", tint: "tint-blue", badge: "popular", accept: ".pdf", multiple: false, cta: "PDF'i Şifrele", sample: "pdf", icon: ICONS.lock },
  { id: "pdf-unlock", name: "PDF Kilidi Aç", short: "Parolalı PDF belgesinin şifre korumasını kaldırın.", source: "pdf", tint: "tint-emerald", badge: "", accept: ".pdf", multiple: false, cta: "Kilidi Aç", sample: "pdf-locked", icon: ICONS.unlock },
  { id: "pdf-delete-pages", name: "PDF Sayfa Sil", short: "Belgedeki istemediğiniz sayfaları (örn. 2, 4-5) çıkarın.", source: "pdf", tint: "tint-rose", badge: "", accept: ".pdf", multiple: false, cta: "Sayfaları Sil", sample: "pdf", icon: ICONS.trash },
  { id: "pdf-rotate", name: "PDF Döndür", short: "Yan veya ters sayfaları 90°, 180° ya da 270° çevirin.", source: "pdf", tint: "tint-slate", badge: "", accept: ".pdf", multiple: false, cta: "Sayfaları Döndür", sample: "pdf", icon: ICONS.rotate },
  { id: "pdf-reverse", name: "Sayfaları Ters Çevir", short: "PDF sayfa sırasını sondan başa tek tıkla tersine çevirin.", source: "pdf", tint: "tint-slate", badge: "", accept: ".pdf", multiple: false, cta: "Ters Çevir", sample: "pdf", icon: ICONS.reverse },
  { id: "pdf-page-numbers", name: "Sayfa Numarası Ekle", short: "Tüm sayfalara otomatik sayfa numarası (1 / N) ekleyin.", source: "pdf", tint: "tint-blue", badge: "new", accept: ".pdf", multiple: false, cta: "Numara Ekle", sample: "pdf", icon: ICONS.hash },
  { id: "pdf-grayscale", name: "PDF Siyah-Beyaz", short: "Yazıcı dostu ve hafif gri tonlamalı PDF oluşturun.", source: "pdf", tint: "tint-slate", badge: "", accept: ".pdf", multiple: false, cta: "Siyah-Beyaz Yap", sample: "pdf", icon: ICONS.gray },
  { id: "pdf-extract-images", name: "PDF Görsellerini Çıkar", short: "PDF içine gömülü tüm fotoğrafları orijinal kalitede çıkarın.", source: "pdf", tint: "tint-violet", badge: "new", accept: ".pdf", multiple: false, cta: "Görselleri Çıkar", sample: "pdf", icon: ICONS.image },
  { id: "pdf-metadata", name: "PDF Bilgi & Metadata", short: "Başlık/yazar düzenleyin; sayfa, kelime, görsel ve bağlantı sayısını görün.", source: "pdf", tint: "tint-slate", badge: "new", accept: ".pdf", multiple: false, cta: "Bilgi & Kaydet", sample: "pdf", icon: ICONS.tag },
  { id: "pdf-watermark", name: "PDF Filigran", short: "İsteğe bağlı olarak belgenize çapraz veya alt bilgi damgası ekleyin.", source: "pdf", tint: "tint-slate", badge: "", accept: ".pdf", multiple: false, cta: "Filigran Uygula", sample: "pdf", icon: ICONS.stamp },

  // Word (1)
  { id: "docx-to-pdf", name: "Word → PDF", short: "DOCX belgelerini başlık, tablo ve Türkçe karakterlerle A4 PDF yapın.", source: "word", tint: "tint-blue", badge: "popular", accept: ".docx", multiple: false, cta: "PDF'e Dönüştür", sample: "docx", icon: ICONS.word },

  // PowerPoint (1)
  { id: "pptx-to-pdf", name: "PowerPoint → PDF", short: "PPTX sunumlarını başlık, tablo ve görsellerle PDF'e çevirin.", source: "powerpoint", tint: "tint-amber", badge: "popular", accept: ".pptx", multiple: false, cta: "PDF'e Dönüştür", sample: "pptx", icon: ICONS.pptx },

  // Görsel (2)
  { id: "image-optimize", name: "Görsel Sıkıştır & Dönüştür", short: "WEBP/JPEG/PNG boyut küçültme, ölçekleme, karşılaştırma ve isteğe bağlı filigran.", source: "image", tint: "tint-emerald", badge: "popular", accept: ".png,.jpg,.jpeg,.webp,.bmp", multiple: false, cta: "Optimize Et", sample: "image", icon: ICONS.image },
  { id: "images-to-pdf", name: "Görseller → PDF", short: "PNG, JPG veya WEBP görsellerini sıralayıp tek PDF belgesi oluşturun.", source: "image", tint: "tint-violet", badge: "popular", accept: ".png,.jpg,.jpeg,.webp,.bmp", multiple: true, cta: "PDF Oluştur", sample: "images", icon: ICONS.merge },

  // Metin & Veri (3)
  { id: "markdown-to-pdf", name: "Markdown → PDF", short: ".md dosyalarını başlık, liste ve kod bloklarıyla temiz PDF yapın.", source: "data", tint: "tint-blue", badge: "new", accept: ".md,.markdown", multiple: false, cta: "PDF'e Dönüştür", sample: "md", icon: ICONS.code },
  { id: "data-to-pdf", name: "CSV / JSON → PDF Tablo", short: "CSV veya JSON verilerini otomatik biçimlendirilmiş tablo PDF'ine çevirin.", source: "data", tint: "tint-emerald", badge: "new", accept: ".csv,.json", multiple: false, cta: "Tablo PDF Üret", sample: "csv", icon: ICONS.table },
  { id: "text-to-pdf", name: "HTML / Metin → PDF", short: "Düz metin (.txt) veya HTML dosyalarını düzenli A4 PDF'e dönüştürün.", source: "data", tint: "tint-slate", badge: "", accept: ".txt,.html,.htm", multiple: false, cta: "PDF'e Dönüştür", sample: "txt", icon: ICONS.text },
];

const TOOL_MAP = Object.fromEntries(TOOLS.map((t) => [t.id, t]));
const SOURCE_LABELS = {
  pdf: "PDF",
  word: "Word (.docx)",
  powerpoint: "PowerPoint (.pptx)",
  image: "Görsel",
  data: "Metin / Veri",
};

// ==================== STATE ====================
const hubView = document.getElementById("hubView");
const docWorkspace = document.getElementById("docWorkspace");
const imageWorkspace = document.getElementById("imageWorkspace");
const navToolsBtn = document.getElementById("navToolsBtn");
const brandHomeLink = document.getElementById("brandHomeLink");
const toastEl = document.getElementById("toast");

let activeSource = "all";
let searchQuery = "";
let stagedFiles = [];
let stagedSource = null;

let activeDocTool = null;
let docFiles = [];
let activeDocResult = null;
let docOptionsState = {};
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
  toastTimer = setTimeout(() => { toastEl.hidden = true; }, 2400);
}

function detectFileSource(filename) {
  const ext = (filename.split(".").pop() || "").toLowerCase();
  if (ext === "pdf") return "pdf";
  if (ext === "docx") return "word";
  if (ext === "pptx") return "powerpoint";
  if (["png", "jpg", "jpeg", "webp", "bmp"].includes(ext)) return "image";
  if (["md", "markdown", "csv", "json", "txt", "html", "htm"].includes(ext)) return "data";
  return null;
}

// ==================== SMART HUB ("ELİNDE NE VAR?") ====================
function setSourceFilter(source) {
  activeSource = source;
  document.querySelectorAll("#sourceTabs .source-pill").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.source === source);
  });
  renderToolGrid();
}

function renderToolGrid() {
  const grid = document.getElementById("toolGrid");
  const q = searchQuery.trim().toLowerCase();

  const filtered = TOOLS.filter((t) => {
    const matchSource = activeSource === "all" || t.source === activeSource;
    const matchQuery = !q || t.name.toLowerCase().includes(q) || t.short.toLowerCase().includes(q) || t.id.includes(q);
    return matchSource && matchQuery;
  });

  document.getElementById("toolCountLabel").textContent = `${filtered.length} / ${TOOLS.length} araç`;
  grid.innerHTML = "";

  if (!filtered.length) {
    grid.innerHTML = `<div class="empty-search">Aramanızla eşleşen araç bulunamadı. Filtreyi temizleyip tekrar deneyin.</div>`;
    return;
  }

  for (const tool of filtered) {
    const card = document.createElement("button");
    card.type = "button";
    const isStagedMatch = stagedSource && stagedSource === tool.source;
    card.className = `tool-card ${isStagedMatch ? "staged-ready" : ""}`;
    const pillHtml = tool.badge === "popular"
      ? `<span class="card-pill popular">Popüler</span>`
      : (tool.badge === "new" ? `<span class="card-pill new">Yeni</span>` : "");

    card.innerHTML = `
      ${pillHtml}
      <span class="tool-icon ${tool.tint}">${tool.icon}</span>
      <div class="tool-copy">
        <h3>${tool.name}</h3>
        <p>${tool.short}</p>
      </div>
    `;
    card.addEventListener("click", () => {
      const preload = isStagedMatch ? [...stagedFiles] : [];
      openTool(tool.id, preload);
    });
    grid.appendChild(card);
  }
}

document.querySelectorAll("#sourceTabs .source-pill").forEach((btn) => {
  btn.addEventListener("click", () => setSourceFilter(btn.dataset.source));
});

document.getElementById("toolSearchInput").addEventListener("input", (e) => {
  searchQuery = e.target.value;
  renderToolGrid();
});

// Smart Drop Handler on Home Screen
const smartDrop = document.getElementById("smartDrop");
const smartFileInput = document.getElementById("smartFileInput");
const stagedBanner = document.getElementById("stagedBanner");

function stageSmartFiles(fileList) {
  const arr = Array.from(fileList || []);
  if (!arr.length) return;
  const detected = detectFileSource(arr[0].name);
  if (!detected) {
    showToast("Bu dosya uzantısı desteklenmiyor.");
    return;
  }
  stagedFiles = arr;
  stagedSource = detected;

  document.getElementById("stagedTypeBadge").textContent = SOURCE_LABELS[detected];
  const label = arr.length === 1
    ? `<strong>${arr[0].name}</strong> (${formatBytes(arr[0].size)}) algılandı — aşağıdan yapmak istediğin işlemi seç, dosyan otomatik yüklensin.`
    : `<strong>${arr.length} dosya</strong> algılandı — aşağıdan uygun işlemi seç, dosyalar otomatik yüklensin.`;
  document.getElementById("stagedFileText").innerHTML = label;
  stagedBanner.hidden = false;

  setSourceFilter(detected);
  showToast(`${SOURCE_LABELS[detected]} algılandı — uygun araçlar listelendi`);
}

function clearStaged() {
  stagedFiles = [];
  stagedSource = null;
  stagedBanner.hidden = true;
  setSourceFilter("all");
}

document.getElementById("smartPickBtn").addEventListener("click", (e) => {
  e.stopPropagation();
  smartFileInput.click();
});
smartDrop.addEventListener("click", () => smartFileInput.click());
smartFileInput.addEventListener("change", () => {
  stageSmartFiles(smartFileInput.files);
  smartFileInput.value = "";
});
["dragover", "dragenter"].forEach((ev) => smartDrop.addEventListener(ev, (e) => { e.preventDefault(); smartDrop.classList.add("dragover"); }));
["dragleave", "drop"].forEach((ev) => smartDrop.addEventListener(ev, (e) => { e.preventDefault(); smartDrop.classList.remove("dragover"); }));
smartDrop.addEventListener("drop", (e) => stageSmartFiles(e.dataTransfer.files));
document.getElementById("stagedClearBtn").addEventListener("click", clearStaged);

function showHub() {
  activeDocTool = null;
  hubView.hidden = false;
  docWorkspace.hidden = true;
  imageWorkspace.hidden = true;
  navToolsBtn.classList.add("active");
  window.scrollTo({ top: 0, behavior: "smooth" });
}

navToolsBtn.addEventListener("click", showHub);
brandHomeLink.addEventListener("click", (e) => { e.preventDefault(); showHub(); });
document.getElementById("docBackBtn").addEventListener("click", showHub);
document.getElementById("imgBackBtn").addEventListener("click", showHub);

function renderQuickSwitch(containerId, currentId) {
  const el = document.getElementById(containerId);
  el.innerHTML = "";
  const cur = TOOL_MAP[currentId];
  const siblings = TOOLS.filter((t) => t.source === cur.source).slice(0, 7);
  for (const t of siblings) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = `qs-pill ${t.id === currentId ? "active" : ""}`;
    btn.textContent = t.name;
    btn.addEventListener("click", () => openTool(t.id, []));
    el.appendChild(btn);
  }
}

function openTool(toolId, preloadFiles = []) {
  hubView.hidden = true;
  navToolsBtn.classList.remove("active");

  if (toolId === "image-optimize") {
    docWorkspace.hidden = true;
    imageWorkspace.hidden = false;
    renderQuickSwitch("imgQuickSwitch", toolId);
    if (preloadFiles.length) acceptFile(preloadFiles[0]);
    window.scrollTo({ top: 0, behavior: "smooth" });
    return;
  }

  imageWorkspace.hidden = true;
  docWorkspace.hidden = false;
  activeDocTool = TOOL_MAP[toolId];
  docFiles = [];
  activeDocResult = null;
  docOptionsState = {};

  renderQuickSwitch("docQuickSwitch", toolId);

  const iconEl = document.getElementById("docToolIcon");
  iconEl.className = `ws-icon ${activeDocTool.tint}`;
  iconEl.innerHTML = activeDocTool.icon;
  document.getElementById("docToolTitle").textContent = activeDocTool.name;
  document.getElementById("docToolDesc").textContent = activeDocTool.short;
  document.getElementById("docSubmitLabel").textContent = activeDocTool.cta;

  const fi = document.getElementById("docFileInput");
  fi.accept = activeDocTool.accept;
  fi.multiple = activeDocTool.multiple;
  fi.value = "";

  document.getElementById("docDropHeading").textContent = activeDocTool.multiple
    ? "Dosyalarınızı buraya bırakın (çoklu seçim)"
    : "Dosyanızı buraya bırakın";
  document.getElementById("docDropSub").textContent = `Desteklenen format: ${activeDocTool.accept} · Maks. 25 MB`;

  buildDocOptions(toolId);
  resetDocStage();

  if (preloadFiles.length) {
    addDocFiles(activeDocTool.multiple ? preloadFiles : [preloadFiles[0]]);
  }
  window.scrollTo({ top: 0, behavior: "smooth" });
}

// ==================== DYNAMIC OPTIONS PER TOOL ====================
function buildDocOptions(toolId) {
  const box = document.getElementById("docDynamicOptions");
  box.innerHTML = "";
  docOptionsState = {};

  const seg = (id, cols, items) => `
    <div class="seg-3 ${cols === 2 ? "cols-2" : ""}" id="${id}">
      ${items.map((it, idx) => `<button type="button" class="seg-opt ${it.active ? "active" : ""}" data-val="${it.val}"><strong>${it.label}</strong><span>${it.sub || ""}</span></button>`).join("")}
    </div>
  `;

  if (toolId === "pdf-merge") {
    box.innerHTML = `<div class="opt-group"><div class="info-box">Birden fazla PDF yükleyin. Sol listedeki oklarla birleştirme sırasını değiştirebilirsiniz.</div></div>`;
  } else if (toolId === "pdf-split") {
    docOptionsState = { split_mode: "extract", page_spec: "1-2" };
    box.innerHTML = `
      <div class="opt-group">
        <label class="opt-label">Bölme Yöntemi</label>
        ${seg("splitModeSeg", 2, [
          { val: "extract", label: "Sayfa Seç", sub: "Tek PDF çıkar", active: true },
          { val: "each", label: "Tüm Sayfalar", sub: "Ayrı PDF (ZIP)" },
        ])}
      </div>
      <div class="opt-group" id="splitRangeGroup">
        <label class="opt-label" for="splitRangeInput">Sayfa Aralığı</label>
        <input type="text" id="splitRangeInput" class="text-input mono" value="1-2" placeholder="Örn. 1-3, 5" />
      </div>
    `;
    bindSeg("splitModeSeg", (v) => {
      docOptionsState.split_mode = v;
      document.getElementById("splitRangeGroup").hidden = v === "each";
    });
    document.getElementById("splitRangeInput").addEventListener("input", (e) => { docOptionsState.page_spec = e.target.value; });
  } else if (toolId === "pdf-delete-pages") {
    docOptionsState = { page_spec: "2" };
    box.innerHTML = `
      <div class="opt-group">
        <label class="opt-label" for="delPagesInput">Silinecek Sayfalar</label>
        <input type="text" id="delPagesInput" class="text-input mono" value="2" placeholder="Örn. 2 veya 2-3, 5" />
        <span class="opt-hint">Belirtilen sayfalar kaldırılır, kalan sayfalar yeni PDF olarak kaydedilir.</span>
      </div>
    `;
    document.getElementById("delPagesInput").addEventListener("input", (e) => { docOptionsState.page_spec = e.target.value; });
  } else if (toolId === "pdf-compress") {
    docOptionsState = { compression_level: "high" };
    box.innerHTML = `
      <div class="opt-group">
        <label class="opt-label">Sıkıştırma Seviyesi</label>
        ${seg("compSeg", 3, [
          { val: "balanced", label: "Dengeli", sub: "Yüksek kalite" },
          { val: "high", label: "Yüksek", sub: "Önerilen", active: true },
          { val: "maximum", label: "Maksimum", sub: "En küçük" },
        ])}
      </div>
      <div class="opt-group"><div class="info-box">Gömülü görseller yeniden örneklenir ve gereksiz PDF nesneleri temizlenir.</div></div>
    `;
    bindSeg("compSeg", (v) => { docOptionsState.compression_level = v; });
  } else if (toolId === "pdf-grayscale") {
    docOptionsState = { dpi: 150 };
    box.innerHTML = `
      <div class="opt-group">
        <label class="opt-label">Çıktı Kalitesi (DPI)</label>
        ${seg("grayDpiSeg", 3, [
          { val: "120", label: "120 DPI", sub: "Hafif" },
          { val: "150", label: "150 DPI", sub: "Standart", active: true },
          { val: "200", label: "200 DPI", sub: "Baskı" },
        ])}
      </div>
    `;
    bindSeg("grayDpiSeg", (v) => { docOptionsState.dpi = Number(v); });
  } else if (toolId === "images-to-pdf") {
    docOptionsState = { page_size: "a4", margin: "small" };
    box.innerHTML = `
      <div class="opt-group">
        <label class="opt-label">Sayfa Boyutu</label>
        ${seg("pageSizeSeg", 2, [
          { val: "a4", label: "A4", sub: "Otomatik yön", active: true },
          { val: "original", label: "Orijinal", sub: "Görsel boyutu" },
        ])}
      </div>
      <div class="opt-group">
        <label class="opt-label">Kenar Boşluğu</label>
        ${seg("marginSeg", 3, [
          { val: "none", label: "Yok", sub: "Tam sayfa" },
          { val: "small", label: "İnce", sub: "24 pt", active: true },
          { val: "large", label: "Geniş", sub: "48 pt" },
        ])}
      </div>
    `;
    bindSeg("pageSizeSeg", (v) => { docOptionsState.page_size = v; });
    bindSeg("marginSeg", (v) => { docOptionsState.margin = v; });
  } else if (toolId === "pdf-to-images") {
    docOptionsState = { img_format: "PNG", dpi: 150 };
    box.innerHTML = `
      <div class="opt-group">
        <label class="opt-label">Görsel Formatı</label>
        ${seg("p2iFmtSeg", 3, [
          { val: "PNG", label: "PNG", sub: "Keskin", active: true },
          { val: "JPEG", label: "JPEG", sub: "Hafif" },
          { val: "WEBP", label: "WEBP", sub: "En küçük" },
        ])}
      </div>
      <div class="opt-group">
        <label class="opt-label">Çözünürlük (DPI)</label>
        ${seg("p2iDpiSeg", 3, [
          { val: "120", label: "120", sub: "Hızlı" },
          { val: "150", label: "150", sub: "Dengeli", active: true },
          { val: "200", label: "200", sub: "Yüksek" },
        ])}
      </div>
    `;
    bindSeg("p2iFmtSeg", (v) => { docOptionsState.img_format = v; });
    bindSeg("p2iDpiSeg", (v) => { docOptionsState.dpi = Number(v); });
  } else if (toolId === "pdf-to-text") {
    docOptionsState = { text_format: "txt" };
    box.innerHTML = `
      <div class="opt-group">
        <label class="opt-label">Çıktı Formatı</label>
        ${seg("p2tFmtSeg", 3, [
          { val: "txt", label: "TXT", sub: "Düz metin", active: true },
          { val: "md", label: "MD", sub: "Markdown" },
          { val: "json", label: "JSON", sub: "Yapısal" },
        ])}
      </div>
      <div class="opt-group"><div class="info-box">Belgedeki toplam sayfa, kelime ve karakter sayısı da otomatik hesaplanır.</div></div>
    `;
    bindSeg("p2tFmtSeg", (v) => { docOptionsState.text_format = v; });
  } else if (toolId === "pdf-to-pptx") {
    docOptionsState = { dpi: 160 };
    box.innerHTML = `
      <div class="opt-group">
        <label class="opt-label">Slayt Kalitesi (DPI)</label>
        ${seg("p2pDpiSeg", 3, [
          { val: "120", label: "120", sub: "Hafif" },
          { val: "160", label: "160", sub: "HD", active: true },
          { val: "200", label: "200", sub: "Ultra" },
        ])}
      </div>
      <div class="opt-group"><div class="info-box">Her PDF sayfası ayrı slayta çevrilir ve sayfa metni konuşmacı notlarına aktarılır.</div></div>
    `;
    bindSeg("p2pDpiSeg", (v) => { docOptionsState.dpi = Number(v); });
  } else if (toolId === "pdf-rotate") {
    docOptionsState = { angle: 90, page_spec: "" };
    box.innerHTML = `
      <div class="opt-group">
        <label class="opt-label">Döndürme Açısı</label>
        ${seg("rotSeg", 3, [
          { val: "90", label: "90°", sub: "Sağa", active: true },
          { val: "180", label: "180°", sub: "Ters" },
          { val: "270", label: "270°", sub: "Sola" },
        ])}
      </div>
      <div class="opt-group">
        <label class="opt-label" for="rotPages">Sayfalar (opsiyonel)</label>
        <input type="text" id="rotPages" class="text-input mono" placeholder="Boş = tüm sayfalar (örn. 1, 3)" />
      </div>
    `;
    bindSeg("rotSeg", (v) => { docOptionsState.angle = Number(v); });
    document.getElementById("rotPages").addEventListener("input", (e) => { docOptionsState.page_spec = e.target.value; });
  } else if (toolId === "pdf-page-numbers") {
    docOptionsState = { number_position: "bottom-center", start_at: 1 };
    box.innerHTML = `
      <div class="opt-group">
        <label class="opt-label">Numara Konumu</label>
        ${seg("numPosSeg", 3, [
          { val: "bottom-center", label: "Alt Orta", sub: "Klasik", active: true },
          { val: "bottom-right", label: "Alt Sağ", sub: "Rapor" },
          { val: "top-right", label: "Üst Sağ", sub: "Başlık" },
        ])}
      </div>
      <div class="opt-group">
        <label class="opt-label" for="startNum">Başlangıç Sayısı</label>
        <input type="number" id="startNum" class="text-input mono" value="1" min="1" max="999" />
      </div>
    `;
    bindSeg("numPosSeg", (v) => { docOptionsState.number_position = v; });
    document.getElementById("startNum").addEventListener("input", (e) => { docOptionsState.start_at = Number(e.target.value) || 1; });
  } else if (toolId === "pdf-watermark") {
    docOptionsState = { watermark_text: "© Furkan Canım", watermark_position: "diagonal", watermark_opacity: 0.28 };
    box.innerHTML = `
      <div class="opt-group">
        <label class="opt-label" for="pdfWmText">Filigran Metni</label>
        <input type="text" id="pdfWmText" class="text-input" value="© Furkan Canım" maxlength="60" />
      </div>
      <div class="opt-group">
        <label class="opt-label">Konum</label>
        ${seg("pdfWmPos", 2, [
          { val: "diagonal", label: "Çapraz", sub: "Sayfa ortası", active: true },
          { val: "footer", label: "Alt Bilgi", sub: "Sağ alt" },
        ])}
      </div>
      <div class="opt-group">
        <div class="opt-row"><label class="opt-label" for="pdfWmOp">Opaklık</label><span class="mono val-chip" id="pdfWmOpVal">28%</span></div>
        <input type="range" id="pdfWmOp" class="range-input" min="10" max="75" value="28" />
      </div>
    `;
    document.getElementById("pdfWmText").addEventListener("input", (e) => { docOptionsState.watermark_text = e.target.value; });
    bindSeg("pdfWmPos", (v) => { docOptionsState.watermark_position = v; });
    document.getElementById("pdfWmOp").addEventListener("input", (e) => {
      docOptionsState.watermark_opacity = Number(e.target.value) / 100;
      document.getElementById("pdfWmOpVal").textContent = `${e.target.value}%`;
    });
  } else if (toolId === "pdf-encrypt") {
    docOptionsState = { password: "" };
    box.innerHTML = `
      <div class="opt-group">
        <label class="opt-label" for="encPw">PDF Parolası (AES-256)</label>
        <input type="password" id="encPw" class="text-input" placeholder="En az 3 karakter parola girin" />
        <span class="opt-hint">Belgeyi açmak için bu parola gerekecektir.</span>
      </div>
    `;
    document.getElementById("encPw").addEventListener("input", (e) => { docOptionsState.password = e.target.value; });
  } else if (toolId === "pdf-unlock") {
    docOptionsState = { password: "" };
    box.innerHTML = `
      <div class="opt-group">
        <label class="opt-label" for="unlPw">Mevcut PDF Parolası</label>
        <input type="text" id="unlPw" class="text-input mono" placeholder="Parolayı girin (örnek dosya: 1234)" />
        <span class="opt-hint">Örnek kilitli dosyanın parolası otomatik <strong>1234</strong> olarak doldurulur.</span>
      </div>
    `;
    document.getElementById("unlPw").addEventListener("input", (e) => { docOptionsState.password = e.target.value; });
  } else if (toolId === "pdf-metadata") {
    docOptionsState = { meta_title: "", meta_author: "", meta_subject: "" };
    box.innerHTML = `
      <div class="opt-group">
        <label class="opt-label" for="metaTitle">Başlık (Title)</label>
        <input type="text" id="metaTitle" class="text-input" placeholder="Örn. Bulut Bilişim Raporu" />
      </div>
      <div class="opt-group">
        <label class="opt-label" for="metaAuthor">Yazar (Author)</label>
        <input type="text" id="metaAuthor" class="text-input" placeholder="Örn. Furkan Canım" />
      </div>
      <div class="opt-group">
        <label class="opt-label" for="metaSubj">Konu (Subject)</label>
        <input type="text" id="metaSubj" class="text-input" placeholder="Opsiyonel açıklama" />
      </div>
    `;
    document.getElementById("metaTitle").addEventListener("input", (e) => { docOptionsState.meta_title = e.target.value; });
    document.getElementById("metaAuthor").addEventListener("input", (e) => { docOptionsState.meta_author = e.target.value; });
    document.getElementById("metaSubj").addEventListener("input", (e) => { docOptionsState.meta_subject = e.target.value; });
  } else {
    const info = {
      "pdf-reverse": "Belgedeki tüm sayfalar sondan başa yeniden sıralanır.",
      "pdf-extract-images": "PDF içinde gömülü tüm fotoğraflar orijinal kalitede çıkarılır (çoklu görseller ZIP olur).",
      "docx-to-pdf": "Word belgesindeki başlıklar, kalın/italik metinler, listeler ve tablolar A4 PDF'e çevrilir.",
      "pptx-to-pdf": "PowerPoint slaytları 16:9 oranında temiz PDF sayfalarına dönüştürülür.",
      "pdf-to-docx": "PDF metinleri, başlıkları ve gömülü görselleri düzenlenebilir Word (.docx) dosyasına aktarılır.",
      "markdown-to-pdf": "Markdown başlıkları, listeleri ve kod blokları şık tipografili A4 PDF'e dönüştürülür.",
      "data-to-pdf": "CSV veya JSON verileri otomatik başlık satırlı, okunaklı PDF tablosuna çevrilir.",
      "text-to-pdf": "Düz metin veya HTML dosyası Türkçe karakter destekli A4 PDF olarak üretilir.",
    };
    box.innerHTML = `<div class="opt-group"><div class="info-box">${info[toolId] || "Dosyayı yükleyip işlemi başlatın."}</div></div>`;
  }
}

function bindSeg(id, onChange) {
  const wrap = document.getElementById(id);
  if (!wrap) return;
  wrap.querySelectorAll(".seg-opt").forEach((b) => {
    b.addEventListener("click", () => {
      wrap.querySelectorAll(".seg-opt").forEach((x) => x.classList.remove("active"));
      b.classList.add("active");
      onChange(b.dataset.val);
    });
  });
}

// ==================== DOCUMENT QUEUE & SUBMISSION ====================
const docEmptyState = document.getElementById("docEmptyState");
const docQueueState = document.getElementById("docQueueState");
const docResultState = document.getElementById("docResultState");
const docJsonState = document.getElementById("docJsonState");
const docErrorBox = document.getElementById("docErrorBox");
const docAddMoreBtn = document.getElementById("docAddMoreBtn");
const docResetBtn = document.getElementById("docResetBtn");
const docDownloadBtn = document.getElementById("docDownloadBtn");
const docJsonTab = document.getElementById("docJsonTab");

function showDocError(msg) {
  docErrorBox.textContent = msg;
  docErrorBox.hidden = !msg;
}

function setDocViewTab(view) {
  document.querySelectorAll("#docResultTabs .seg-tab").forEach((t) => t.classList.toggle("active", t.dataset.docview === view));
  if (view === "json" && activeDocResult) {
    docEmptyState.hidden = true;
    docQueueState.hidden = true;
    docResultState.hidden = true;
    docJsonState.hidden = false;
  } else {
    docJsonState.hidden = true;
    docResultState.hidden = !activeDocResult;
    docQueueState.hidden = Boolean(activeDocResult) || docFiles.length === 0;
    docEmptyState.hidden = Boolean(activeDocResult) || docFiles.length > 0;
  }
}

document.querySelectorAll("#docResultTabs .seg-tab").forEach((tab) => {
  tab.addEventListener("click", () => { if (!tab.disabled) setDocViewTab(tab.dataset.docview); });
});

function resetDocStage() {
  docFiles = [];
  activeDocResult = null;
  showDocError("");
  docAddMoreBtn.hidden = true;
  docResetBtn.hidden = true;
  docDownloadBtn.hidden = true;
  docJsonTab.disabled = true;
  document.getElementById("docOptionsSub").textContent = "Dosya bekleniyor";
  setDocViewTab("preview");
}

function renderDocQueue() {
  activeDocResult = null;
  docDownloadBtn.hidden = true;
  docJsonTab.disabled = true;
  showDocError("");
  if (!docFiles.length) { resetDocStage(); return; }

  const totalBytes = docFiles.reduce((acc, f) => acc + f.size, 0);
  document.getElementById("docQueueSummary").textContent = `${docFiles.length} dosya · ${formatBytes(totalBytes)}`;
  document.getElementById("docQueueHint").textContent = activeDocTool.multiple ? "Sıralamayı oklarla değiştirebilirsiniz" : "İşleme hazır";
  document.getElementById("docOptionsSub").textContent = docFiles.length === 1 ? docFiles[0].name : `${docFiles.length} dosya`;
  docAddMoreBtn.hidden = !activeDocTool.multiple;
  docResetBtn.hidden = false;

  const list = document.getElementById("docFileList");
  list.innerHTML = "";
  docFiles.forEach((file, idx) => {
    const ext = (file.name.split(".").pop() || "FILE").slice(0, 4);
    const row = document.createElement("div");
    row.className = "file-row";
    row.innerHTML = `
      <div class="file-row-left">
        <span class="file-ext">${ext}</span>
        <div class="file-meta">
          <div class="file-name" title="${file.name}">${file.name}</div>
          <div class="file-size mono">${formatBytes(file.size)}</div>
        </div>
      </div>
      <div class="file-row-actions">
        ${activeDocTool.multiple ? `<button type="button" class="icon-sm-btn up">↑</button><button type="button" class="icon-sm-btn dn">↓</button>` : ""}
        <button type="button" class="icon-sm-btn del">✕</button>
      </div>
    `;
    if (activeDocTool.multiple) {
      row.querySelector(".up").addEventListener("click", () => { if (idx > 0) { [docFiles[idx - 1], docFiles[idx]] = [docFiles[idx], docFiles[idx - 1]]; renderDocQueue(); } });
      row.querySelector(".dn").addEventListener("click", () => { if (idx < docFiles.length - 1) { [docFiles[idx + 1], docFiles[idx]] = [docFiles[idx], docFiles[idx + 1]]; renderDocQueue(); } });
    }
    row.querySelector(".del").addEventListener("click", () => { docFiles.splice(idx, 1); renderDocQueue(); });
    list.appendChild(row);
  });
  setDocViewTab("preview");
}

function addDocFiles(fileList) {
  const incoming = Array.from(fileList || []);
  if (!incoming.length) return;
  if (activeDocTool.multiple) docFiles.push(...incoming);
  else docFiles = [incoming[0]];
  renderDocQueue();
}

const docFileInput = document.getElementById("docFileInput");
document.getElementById("docBrowseBtn").addEventListener("click", () => docFileInput.click());
docAddMoreBtn.addEventListener("click", () => docFileInput.click());
docResetBtn.addEventListener("click", resetDocStage);
document.getElementById("docRunAnotherBtn").addEventListener("click", resetDocStage);
docFileInput.addEventListener("change", () => { addDocFiles(docFileInput.files); docFileInput.value = ""; });

const docDropzone = document.getElementById("docDropzone");
["dragover", "dragenter"].forEach((ev) => docDropzone.addEventListener(ev, (e) => { e.preventDefault(); docDropzone.classList.add("dragover"); }));
["dragleave", "drop"].forEach((ev) => docDropzone.addEventListener(ev, (e) => { e.preventDefault(); docDropzone.classList.remove("dragover"); }));
docDropzone.addEventListener("drop", (e) => addDocFiles(e.dataTransfer.files));

async function fetchSampleAsFile(kind, fallbackName) {
  const res = await fetch(`/api/samples/${kind}`);
  if (!res.ok) throw new Error("Örnek dosya indirilemedi.");
  const blob = await res.blob();
  const cd = res.headers.get("content-disposition") || "";
  const m = cd.match(/filename="([^"]+)"/);
  return new File([blob], m ? m[1] : fallbackName, { type: blob.type });
}

document.getElementById("docSampleBtn").addEventListener("click", async () => {
  if (!activeDocTool) return;
  const sampleBtn = document.getElementById("docSampleBtn");
  const submitBtnEl = document.getElementById("docSubmitBtn");
  sampleBtn.disabled = true;
  submitBtnEl.disabled = true;
  sampleBtn.textContent = "Yükleniyor…";
  try {
    const s = activeDocTool.sample;
    if (s === "pdf-pair") {
      docFiles = await Promise.all([fetchSampleAsFile("pdf", "ornek_rapor.pdf"), fetchSampleAsFile("pdf2", "ornek_ek.pdf")]);
    } else if (s === "images") {
      docFiles = await Promise.all([fetchSampleAsFile("image", "ornek_1.png"), fetchSampleAsFile("image2", "ornek_2.png")]);
    } else {
      docFiles = [await fetchSampleAsFile(s, `ornek.${s}`)];
      if (s === "pdf-locked") {
        const pwInput = document.getElementById("unlPw");
        if (pwInput) { pwInput.value = "1234"; docOptionsState.password = "1234"; }
      }
    }
    renderDocQueue();
    showToast("Örnek dosya yüklendi");
  } catch (err) {
    showDocError(err.message);
  } finally {
    sampleBtn.disabled = false;
    submitBtnEl.disabled = false;
    sampleBtn.textContent = "Örnek Dosyayla Dene";
  }
});

function renderDocResult(job) {
  activeDocResult = job;
  docAddMoreBtn.hidden = true;
  docResetBtn.hidden = false;
  docDownloadBtn.href = job.download_url;
  docDownloadBtn.hidden = false;
  docJsonTab.disabled = false;

  const previewWrap = document.getElementById("docPreviewWrap");
  if (job.preview_url) {
    document.getElementById("docPreviewImg").src = job.preview_url;
    previewWrap.hidden = false;
  } else {
    previewWrap.hidden = true;
  }

  document.getElementById("docResultFilename").textContent = job.output_filename;
  document.getElementById("docResInSize").textContent = formatBytes(job.input_size_bytes);
  document.getElementById("docResOutSize").textContent = formatBytes(job.output_size_bytes);

  const savEl = document.getElementById("docResSavings");
  if (job.savings_percent > 0) {
    savEl.textContent = `-%${job.savings_percent}`;
    savEl.classList.add("emerald");
  } else if (job.savings_percent < 0) {
    savEl.textContent = `+%${Math.abs(job.savings_percent)}`;
    savEl.classList.remove("emerald");
  } else {
    savEl.textContent = "%0";
    savEl.classList.remove("emerald");
  }

  document.getElementById("docResPages").textContent = job.page_count != null ? `${job.page_count}` : "—";
  document.getElementById("docResTime").textContent = `${job.processing_time_ms} ms`;
  document.getElementById("docResEnv").textContent = job.deploy_mode;
  document.getElementById("docBigDownloadBtn").href = job.download_url;

  const extra = document.getElementById("docResultExtra");
  if (job.tool === "pdf-to-text" && job.details) {
    extra.hidden = false;
    extra.innerHTML = `<strong>Belge Analizi:</strong> ${job.details.total_words} kelime · ${job.details.total_characters} karakter · Format: ${job.details.format}`;
  } else if (job.tool === "pdf-metadata" && job.details) {
    extra.hidden = false;
    extra.innerHTML = `<strong>Belge İstatistikleri:</strong> ${job.details.word_count} kelime · ${job.details.embedded_images} gömülü görsel · ${job.details.links} bağlantı`;
  } else if (job.tool === "pdf-encrypt") {
    extra.hidden = false;
    extra.innerHTML = `<strong>AES-256 Şifreleme:</strong> Belgeniz parolayla koruma altına alındı.`;
  } else {
    extra.hidden = true;
  }

  document.getElementById("docJsonEndpoint").textContent = `POST /api/tools/${job.tool}`;
  document.getElementById("docJsonOutput").textContent = JSON.stringify(job, null, 2);
  setDocViewTab("preview");
}

document.getElementById("docCopyJsonBtn").addEventListener("click", async () => {
  if (!activeDocResult) return;
  try { await navigator.clipboard.writeText(JSON.stringify(activeDocResult, null, 2)); showToast("JSON kopyalandı"); } catch {}
});

document.getElementById("docToolForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  showDocError("");
  if (!docFiles.length) {
    showDocError("Önce dosya seçin veya 'Örnek Dosyayla Dene' butonuna tıklayın.");
    return;
  }
  const body = new FormData();
  for (const f of docFiles) body.append("files", f);
  for (const [k, v] of Object.entries(docOptionsState)) body.append(k, String(v));

  const btn = document.getElementById("docSubmitBtn");
  const overlay = document.getElementById("docScanOverlay");
  btn.disabled = true;
  overlay.hidden = false;
  try {
    const res = await fetch(`/api/tools/${activeDocTool.id}`, { method: "POST", body });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "İşlem sırasında bir hata oluştu.");
    renderDocResult(data);
    showToast(`${activeDocTool.name} tamamlandı`);
    await Promise.all([refreshArchive(), refreshHealth()]);
  } catch (err) {
    showDocError(err.message);
  } finally {
    overlay.hidden = true;
    btn.disabled = false;
  }
});

// ==================== IMAGE OPTIMIZER STUDIO ====================
const imgForm = document.getElementById("uploadForm");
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
const enableWatermarkInput = document.getElementById("enableWatermark");
const watermarkFields = document.getElementById("watermarkFields");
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
const modeTabs = imageWorkspace.querySelectorAll(".seg-tab");

let selectedFile = null;
let localPreviewUrl = null;
let activeResult = null;
let splitPercent = 50;

function showError(msg) { errorBox.textContent = msg; errorBox.hidden = !msg; }

function renderLivePreviewOverlays() {
  liveCanvasWrap.classList.toggle("is-gray", grayscaleInput.checked);
  const pos = watermarkPositionInput.value;
  liveWmLayer.className = `live-wm-layer pos-${pos}`;
  liveWmLayer.innerHTML = "";
  if (!enableWatermarkInput.checked) return;
  const text = watermarkTextInput.value.trim();
  if (!text) return;
  if (pos === "tiled") {
    for (let i = 0; i < 9; i++) {
      const s = document.createElement("span");
      s.className = "live-wm-tile"; s.textContent = text;
      liveWmLayer.appendChild(s);
    }
  } else {
    const b = document.createElement("span");
    b.className = "live-wm-badge"; b.textContent = text;
    liveWmLayer.appendChild(b);
  }
}

enableWatermarkInput.addEventListener("change", () => {
  watermarkFields.hidden = !enableWatermarkInput.checked;
  renderLivePreviewOverlays();
});

function setSplit(pct) {
  splitPercent = Math.max(2, Math.min(98, pct));
  compareOriginalImg.style.clipPath = `inset(0 ${100 - splitPercent}% 0 0)`;
  compareDivider.style.left = `${splitPercent}%`;
}

let isDragging = false;
function updateSplitFromPointer(e) {
  const rect = compareStage.getBoundingClientRect();
  setSplit(((e.clientX - rect.left) / rect.width) * 100);
}
compareStage.addEventListener("pointerdown", (e) => { isDragging = true; compareStage.setPointerCapture(e.pointerId); updateSplitFromPointer(e); });
compareStage.addEventListener("pointermove", (e) => { if (isDragging) updateSplitFromPointer(e); });
compareStage.addEventListener("pointerup", () => { isDragging = false; });

function setStageView(view) {
  if (!activeResult) return;
  modeTabs.forEach((t) => t.classList.toggle("active", t.dataset.view === view));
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
modeTabs.forEach((tab) => tab.addEventListener("click", () => { if (!tab.disabled) setStageView(tab.dataset.view); }));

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
  modeTabs.forEach((t) => { t.disabled = true; t.classList.remove("active"); });
}

browseBtn.addEventListener("click", () => fileInput.click());
pickAnotherBtn.addEventListener("click", () => fileInput.click());
fileInput.addEventListener("change", () => { if (fileInput.files && fileInput.files[0]) acceptFile(fileInput.files[0]); });
["dragover", "dragenter"].forEach((ev) => dropzone.addEventListener(ev, (e) => { e.preventDefault(); dropzone.classList.add("dragover"); }));
["dragleave", "drop"].forEach((ev) => dropzone.addEventListener(ev, (e) => { e.preventDefault(); dropzone.classList.remove("dragover"); }));
dropzone.addEventListener("drop", (e) => { if (e.dataTransfer.files && e.dataTransfer.files[0]) acceptFile(e.dataTransfer.files[0]); });

function addFilmGrain(ctx, w, h, amount = 8) {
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
    title: "Alacakaranlık", filename: "alacakaranlik.png",
    draw(ctx, w, h) {
      const g = ctx.createLinearGradient(0, 0, 0, h);
      g.addColorStop(0, "#0B1021"); g.addColorStop(0.55, "#1E3A8A"); g.addColorStop(1, "#F59E0B");
      ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
      for (const b of [{ x: 0.08, y: 0.25, bw: 0.2, bh: 0.75 }, { x: 0.34, y: 0.16, bw: 0.2, bh: 0.84 }, { x: 0.65, y: 0.3, bw: 0.22, bh: 0.7 }]) {
        ctx.fillStyle = "#0F172A"; ctx.fillRect(b.x * w, b.y * h, b.bw * w, b.bh * h);
      }
      addFilmGrain(ctx, w, h, 8);
    },
  },
  {
    title: "Topografi", filename: "topografi.png",
    draw(ctx, w, h) {
      ctx.fillStyle = "#0F172A"; ctx.fillRect(0, 0, w, h);
      const glow = ctx.createRadialGradient(w * 0.4, h * 0.45, 20, w * 0.4, h * 0.45, w * 0.5);
      glow.addColorStop(0, "rgba(37,99,235,0.65)"); glow.addColorStop(1, "transparent");
      ctx.fillStyle = glow; ctx.fillRect(0, 0, w, h);
      for (let k = 0; k < 18; k++) {
        ctx.beginPath();
        for (let x = 0; x <= w; x += 20) {
          const y = (k / 17) * h + Math.sin(x * 0.005 + k * 0.45) * 46;
          if (x === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.strokeStyle = "rgba(255,255,255,0.2)"; ctx.lineWidth = 1.6; ctx.stroke();
      }
      addFilmGrain(ctx, w, h, 8);
    },
  },
  {
    title: "Kompozisyon", filename: "kompozisyon.png",
    draw(ctx, w, h) {
      ctx.fillStyle = "#F8FAFC"; ctx.fillRect(0, 0, w, h);
      ctx.fillStyle = "#0F172A"; ctx.fillRect(w * 0.08, h * 0.1, w * 0.84, h * 0.8);
      ctx.beginPath(); ctx.arc(w * 0.66, h * 0.44, h * 0.25, 0, Math.PI * 2); ctx.fillStyle = "#2563EB"; ctx.fill();
      ctx.beginPath(); ctx.arc(w * 0.54, h * 0.62, h * 0.18, 0, Math.PI * 2); ctx.fillStyle = "#10B981"; ctx.fill();
      addFilmGrain(ctx, w, h, 7);
    },
  },
];

function buildSampleGallery() {
  const c = document.getElementById("sampleCards");
  c.innerHTML = "";
  for (const p of SAMPLE_PRESETS) {
    const tc = document.createElement("canvas");
    tc.width = 280; tc.height = 175;
    p.draw(tc.getContext("2d"), 280, 175);
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "sample-card";
    btn.innerHTML = `<img src="${tc.toDataURL("image/jpeg", 0.85)}" alt="${p.title}" /><span>${p.title}</span>`;
    btn.addEventListener("click", () => {
      const fc = document.createElement("canvas");
      fc.width = 1440; fc.height = 900;
      p.draw(fc.getContext("2d"), 1440, 900);
      fc.toBlob((blob) => { acceptFile(new File([blob], p.filename, { type: "image/png" })); showToast(`${p.title} yüklendi`); }, "image/png");
    });
    c.appendChild(btn);
  }
}

document.querySelectorAll("#formatSegment .seg-opt").forEach((b) => {
  b.addEventListener("click", () => {
    document.querySelectorAll("#formatSegment .seg-opt").forEach((x) => x.classList.remove("active"));
    b.classList.add("active");
    outputFormatInput.value = b.dataset.value;
    qualityBlock.classList.toggle("is-disabled", b.dataset.value === "PNG");
  });
});
qualityInput.addEventListener("input", () => {
  qualityVal.textContent = qualityInput.value;
  document.querySelectorAll("[data-quality]").forEach((c) => c.classList.toggle("active", c.dataset.quality === qualityInput.value));
});
document.querySelectorAll("[data-quality]").forEach((c) => c.addEventListener("click", () => {
  qualityInput.value = c.dataset.quality; qualityVal.textContent = c.dataset.quality;
  document.querySelectorAll("[data-quality]").forEach((x) => x.classList.toggle("active", x === c));
}));
document.querySelectorAll("[data-width]").forEach((c) => c.addEventListener("click", () => {
  document.querySelectorAll("[data-width]").forEach((x) => x.classList.remove("active"));
  c.classList.add("active"); maxWidthInput.value = c.dataset.width;
}));
document.querySelectorAll("#positionGrid .pos-btn").forEach((b) => b.addEventListener("click", () => {
  document.querySelectorAll("#positionGrid .pos-btn").forEach((x) => x.classList.remove("active"));
  b.classList.add("active"); watermarkPositionInput.value = b.dataset.pos; renderLivePreviewOverlays();
}));
watermarkTextInput.addEventListener("input", renderLivePreviewOverlays);
grayscaleInput.addEventListener("change", renderLivePreviewOverlays);

function renderImageResult(item) {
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
    btn.type = "button"; btn.className = "swatch-btn";
    btn.innerHTML = `<span class="swatch-dot" style="background:${hex}"></span>${hex}`;
    btn.addEventListener("click", async () => { try { await navigator.clipboard.writeText(hex); showToast(`${hex} kopyalandı`); } catch {} });
    palette.appendChild(btn);
  }
  document.getElementById("jsonOutput").textContent = JSON.stringify(item, null, 2);
  stageDownloadBtn.href = item.download_url;
  stageDownloadBtn.hidden = false;
  pickAnotherBtn.hidden = false;
  stageFooter.hidden = false;
  modeTabs.forEach((t) => { t.disabled = false; });
  setStageView("compare");
}

document.getElementById("copyJsonBtn").addEventListener("click", async () => {
  if (!activeResult) return;
  try { await navigator.clipboard.writeText(JSON.stringify(activeResult, null, 2)); showToast("JSON kopyalandı"); } catch {}
});

imgForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  showError("");
  if (!selectedFile) { showError("Önce bir görsel seçin veya örnek görsellerden birine tıklayın."); return; }

  const body = new FormData();
  body.append("file", selectedFile);
  body.append("output_format", outputFormatInput.value);
  body.append("quality", qualityInput.value);
  if (maxWidthInput.value.trim()) body.append("max_width", maxWidthInput.value.trim());
  body.append("watermark_text", enableWatermarkInput.checked ? watermarkTextInput.value : "");
  body.append("watermark_position", watermarkPositionInput.value);
  body.append("grayscale", grayscaleInput.checked ? "true" : "false");

  submitBtn.disabled = true;
  scanOverlay.hidden = false;
  try {
    const res = await fetch("/api/images", { method: "POST", body });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "İşlem başarısız.");
    renderImageResult(data);
    showToast("Görsel optimize edildi");
    await Promise.all([refreshArchive(), refreshHealth()]);
  } catch (err) {
    showError(err.message);
  } finally {
    scanOverlay.hidden = true;
    submitBtn.disabled = false;
  }
});

// ==================== TELEMETRY DRAWER ====================
const envTrigger = document.getElementById("envTrigger");
const telemetryDrawer = document.getElementById("telemetryDrawer");
const drawerBackdrop = document.getElementById("drawerBackdrop");
const closeDrawerBtn = document.getElementById("closeDrawerBtn");

function openDrawer() {
  drawerBackdrop.hidden = false;
  requestAnimationFrame(() => { telemetryDrawer.classList.add("open"); telemetryDrawer.setAttribute("aria-hidden", "false"); });
}
function closeDrawer() {
  telemetryDrawer.classList.remove("open"); telemetryDrawer.setAttribute("aria-hidden", "true");
  setTimeout(() => { drawerBackdrop.hidden = true; }, 220);
}
envTrigger.addEventListener("click", openDrawer);
closeDrawerBtn.addEventListener("click", closeDrawer);
drawerBackdrop.addEventListener("click", closeDrawer);
document.addEventListener("keydown", (e) => { if (e.key === "Escape" && telemetryDrawer.classList.contains("open")) closeDrawer(); });
document.getElementById("copyCurlBtn").addEventListener("click", async () => {
  try { await navigator.clipboard.writeText(document.getElementById("curlSnippet").textContent); showToast("cURL kopyalandı"); } catch {}
});

// ==================== HEALTH & ARCHIVE ====================
async function refreshHealth() {
  try {
    const data = await (await fetch("/api/health")).json();
    document.getElementById("envModeShort").textContent = data.deploy_mode;
    document.getElementById("envProviderShort").textContent = data.cloud_provider;

    const totalOps = data.stats.total_operations ?? 0;
    document.getElementById("kpiCount").textContent = totalOps;
    document.getElementById("kpiSaved").textContent = formatBytes(data.stats.total_saved_bytes);
    document.getElementById("navArchiveCount").textContent = totalOps;

    const freeGb = (data.storage.free_mb / 1024).toFixed(1);
    const totalGb = (data.storage.total_mb / 1024).toFixed(1);
    const usedPct = data.storage.total_mb > 0 ? Math.min(100, Math.round((data.storage.used_mb / data.storage.total_mb) * 100)) : 0;

    document.getElementById("kpiDisk").textContent = `${freeGb} GB`;
    document.getElementById("archiveStorageLine").textContent = `Depolama: ${data.storage.path} · ${freeGb} GB boş / ${totalGb} GB`;
    document.getElementById("footerRuntime").textContent = `${data.deploy_mode} · Python ${data.runtime.python_version} · ${data.runtime.hostname}`;

    document.getElementById("teleMode").textContent = data.deploy_mode;
    document.getElementById("teleProvider").textContent = data.cloud_provider;
    document.getElementById("teleHost").textContent = data.runtime.hostname;
    document.getElementById("teleOs").textContent = data.runtime.os;
    document.getElementById("telePython").textContent = `Python ${data.runtime.python_version}`;
    document.getElementById("teleTools").textContent = `${data.tools_available} araç`;
    document.getElementById("teleStoragePath").textContent = data.storage.path;
    document.getElementById("teleDiskPercent").textContent = `%${usedPct} dolu`;
    document.getElementById("teleDiskFill").style.width = `${Math.max(usedPct, 2)}%`;
    document.getElementById("teleDiskUsed").textContent = `${data.storage.used_mb} MB kullanıldı`;
    document.getElementById("teleDiskFree").textContent = `${freeGb} GB boş`;
    document.getElementById("curlSnippet").textContent = `curl -s ${window.location.origin}/api/health`;
  } catch (err) {
    console.error("Health alınamadı", err);
  }
}

async function refreshArchive() {
  const grid = document.getElementById("galleryGrid");
  try {
    const [jobsRes, imgsRes] = await Promise.all([fetch("/api/jobs"), fetch("/api/images")]);
    const jobsData = await jobsRes.json();
    const imgsData = await imgsRes.json();

    const combined = [
      ...jobsData.items.map((j) => ({ kind: "job", created_at: j.created_at, data: j })),
      ...imgsData.items.map((i) => ({ kind: "image", created_at: i.created_at, data: i })),
    ].sort((a, b) => (b.created_at || "").localeCompare(a.created_at || ""));

    if (!combined.length) {
      grid.innerHTML = `<div class="archive-empty">Henüz kaydedilmiş işlem yok. Yukarıdan bir dosya bırakın veya araç seçin.</div>`;
      return;
    }

    grid.innerHTML = "";
    for (const entry of combined) {
      const card = document.createElement("article");
      card.className = "sheet-card";
      if (entry.kind === "job") {
        const j = entry.data;
        const badgeText = j.savings_percent > 0 ? `-%${j.savings_percent}` : (j.page_count ? `${j.page_count} s.` : j.deploy_mode);
        const thumb = j.preview_url
          ? `<img src="${j.preview_url}" alt="${j.output_filename}" loading="lazy" />`
          : `<span class="mono muted-sm">${j.output_filename.split(".").pop().toUpperCase()}</span>`;
        card.innerHTML = `
          <div class="sheet-thumb doc-thumb">${thumb}<span class="sheet-tool-tag">${j.tool_label}</span><span class="sheet-tag">${badgeText}</span></div>
          <div class="sheet-body">
            <div class="sheet-title" title="${j.output_filename}">${j.output_filename}</div>
            <div class="sheet-meta"><span>${formatBytes(j.input_size_bytes)} → ${formatBytes(j.output_size_bytes)}</span><span>${j.processing_time_ms}ms</span></div>
            <div class="sheet-actions">
              <button type="button" class="sheet-btn inspect-btn">İncele</button>
              <a href="${j.download_url}" class="sheet-btn">İndir</a>
              <button type="button" class="sheet-btn danger delete-btn">Sil</button>
            </div>
          </div>
        `;
        const openJob = () => { openTool(j.tool); renderDocResult(j); };
        card.querySelector(".sheet-thumb").addEventListener("click", openJob);
        card.querySelector(".inspect-btn").addEventListener("click", openJob);
        card.querySelector(".delete-btn").addEventListener("click", async () => {
          await fetch(`/api/jobs/${j.id}`, { method: "DELETE" });
          showToast("Kayıt silindi");
          await Promise.all([refreshArchive(), refreshHealth()]);
        });
      } else {
        const item = entry.data;
        const sign = item.savings_percent >= 0 ? "-" : "+";
        card.innerHTML = `
          <div class="sheet-thumb"><img src="${item.processed_url}" alt="${item.original_filename}" loading="lazy" /><span class="sheet-tool-tag">Görsel · ${item.output_format}</span><span class="sheet-tag">${sign}%${Math.abs(item.savings_percent)}</span></div>
          <div class="sheet-body">
            <div class="sheet-title" title="${item.original_filename}">${item.original_filename}</div>
            <div class="sheet-meta"><span>${formatBytes(item.original_size_bytes)} → ${formatBytes(item.processed_size_bytes)}</span><span>${item.processing_time_ms}ms</span></div>
            <div class="sheet-actions">
              <button type="button" class="sheet-btn inspect-btn">Karşılaştır</button>
              <a href="${item.download_url}" class="sheet-btn">İndir</a>
              <button type="button" class="sheet-btn danger delete-btn">Sil</button>
            </div>
          </div>
        `;
        const openImg = () => { openTool("image-optimize"); renderImageResult(item); };
        card.querySelector(".sheet-thumb").addEventListener("click", openImg);
        card.querySelector(".inspect-btn").addEventListener("click", openImg);
        card.querySelector(".delete-btn").addEventListener("click", async () => {
          await fetch(`/api/images/${item.id}`, { method: "DELETE" });
          showToast("Görsel silindi");
          await Promise.all([refreshArchive(), refreshHealth()]);
        });
      }
      grid.appendChild(card);
    }
  } catch {
    grid.innerHTML = `<div class="archive-empty">Arşiv yüklenirken hata oluştu.</div>`;
  }
}

// ==================== INIT ====================
renderToolGrid();
buildSampleGallery();
refreshHealth();
refreshArchive();
