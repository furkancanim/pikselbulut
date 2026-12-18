# PikselBulut — Bulut Tabanlı Görsel Optimizasyon & Filigran Servisi

**Ders:** YMH437 – Bulut Bilişim (2026–2027 Güz Dönemi)  
**Öğrenci:** Furkan Canım (22290910)

PikselBulut, aynı Python/FastAPI kod tabanının hem **IaaS** (sanal sunucu + ek depolama diski + Nginx + systemd) hem **PaaS** (yönetilen Python platformu) üzerinde çalıştırılıp karşılaştırılması için geliştirilmiş görsel optimizasyon ve filigran servisidir.

## Özellikler
- **Görsel Sıkıştırma & Format Dönüşümü:** WEBP, JPEG ve PNG çıktıları, ayarlanabilir kalite ve maksimum genişlik ölçekleme.
- **Filigran (Watermark):** Sağ alt, orta, sol üst veya tekrarlı koruma (`tiled`) konum seçenekleri.
- **Renk Analizi & Filtre:** Siyah-beyaz (grayscale) dönüşümü ve baskın renk paleti (HEX) çıkarımı.
- **Depolama & Arşiv:** Orijinal ve işlenmiş görsellerin dosya sisteminde, meta verilerin SQLite veritabanında saklanması.
- **Ortam Farkındalığı:** `/api/health` uç noktası çalışma modelini (`IaaS`/`PaaS`), sağlayıcıyı, çalışma zamanını ve disk kullanımını JSON olarak raporlar.

## Yerel Kurulum ve Çalıştırma
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

## Testler
```bash
pytest -v
```
