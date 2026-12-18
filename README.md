# PikselBulut Suite — Bulut Tabanlı PDF, Office & Görsel Stüdyosu

**Ders:** YMH437 – Bulut Bilişim (2026–2027 Güz Dönemi)  
**Öğrenci:** Furkan Canım (22290910)

PikselBulut, aynı Python/FastAPI kod tabanının hem **IaaS** (Azure VM + 64 GiB Managed Data Disk + Nginx + systemd) hem **PaaS** (yönetilen Python platformu) üzerinde çalıştırılıp karşılaştırılması için geliştirilmiş 12 araçlık belge ve görsel dönüştürme platformudur.

## 12 Bulut Aracı
1. **PDF Birleştir** (`POST /api/tools/pdf-merge`)
2. **PDF Böl** (`POST /api/tools/pdf-split` — sayfa aralığı veya tüm sayfalar ZIP)
3. **PDF Sıkıştır** (`POST /api/tools/pdf-compress` — Dengeli / Yüksek / Maksimum)
4. **Görseller → PDF** (`POST /api/tools/images-to-pdf` — A4 veya orijinal boyut)
5. **PDF → Görsel** (`POST /api/tools/pdf-to-images` — PNG/JPEG, ayarlanabilir DPI)
6. **PDF → PowerPoint** (`POST /api/tools/pdf-to-pptx` — slayt + konuşmacı notları)
7. **PowerPoint → PDF** (`POST /api/tools/pptx-to-pdf`)
8. **Word → PDF** (`POST /api/tools/docx-to-pdf` — Türkçe karakter & tablo desteği)
9. **PDF → Word** (`POST /api/tools/pdf-to-docx`)
10. **PDF Döndür** (`POST /api/tools/pdf-rotate` — 90°/180°/270°)
11. **PDF Filigran** (`POST /api/tools/pdf-watermark` — isteğe bağlı)
12. **Görsel Sıkıştır & Dönüştür** (`POST /api/images` — WEBP/JPEG/PNG, boyutlandırma, renk paleti, canlı karşılaştırma, isteğe bağlı filigran)

## Yerel Kurulum ve Test
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest -v
uvicorn app.main:app --reload --port 8000
```
