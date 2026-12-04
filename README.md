<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="prototype/frontend/assets/logo-white.png" />
    <img src="prototype/frontend/assets/logo.png" alt="SIGAP Sampah" width="124" />
  </picture>
</p>

<p align="center"><b>SIGAP Sampah — Pemantauan tonase dan peringatan dini kapasitas TPA Benowo berbasis IoT hibrida.</b><br/>
Timbangan pintar di 9 TPS3R utama, PWA 3-klik untuk petugas lapangan, dasbor eksekutif DLH dengan peta 31 kecamatan, rekonsiliasi 30 hari, simulasi target Perwali, dan portal layanan publik Kota Surabaya.<br/>
<i>"Sampah terpantau, Surabaya lega."</i></p>

<p align="center">Kelompok 7 · <b>Proyek Smart City 2026</b> · Departemen Teknologi Informasi, FTEIC ITS · Surabaya, Indonesia</p>

<p align="center">
  <img alt="frontend" src="https://img.shields.io/badge/frontend-HTML%20%2B%20Three.js%20%2B%20Leaflet-146c43" />
  <img alt="backend" src="https://img.shields.io/badge/backend-FastAPI%20%2B%20SQLite%20%2B%20MQTT-08342c" />
  <img alt="hardware" src="https://img.shields.io/badge/iot-ESP32%20%2B%20HX711%20(Wokwi)-1aa4b8" />
  <img alt="video" src="https://img.shields.io/badge/demo%20video-Remotion%201080p-1b5677" />
  <img alt="tests" src="https://img.shields.io/badge/tests-18%20e2e%20smoke%20checks-5fae20" />
  <img alt="regulasi" src="https://img.shields.io/badge/acuan-Perwali%2064%2F2018%20%C2%B7%20UU%20PDP-d9822b" />
</p>

<p align="center">
  <a href="https://aryarefman.github.io/sigap-demo/">Pratinjau web</a> ·
  <a href="https://wokwi.com/projects/482322268047801345">Wokwi IoT</a> ·
  <a href="#deliverable-final">Deliverable final</a> ·
  <a href="#coba-dalam-tiga-langkah">Coba 3 langkah</a> ·
  <a href="#jalankan-secara-lokal">Jalankan lokal</a> ·
  <a href="#validasi-dan-batasan">Batasan</a>
</p>

![Beranda SIGAP Sampah: portal kertas berlapis TPS3R dan Truk 3D DLH Surabaya](demo-video/public/screens/landing_hero.png)

> [!WARNING]
> SIGAP Sampah adalah prototipe *Proof of Concept* akademik (Kelompok 7 TI FTEIC ITS), **bukan sistem peringatan operasional resmi DLH Kota Surabaya**. Data historis 30 hari pada dasbor adalah data sintetis yang dikalibrasi terhadap angka resmi 2025 (`1.623,95 ton/hari` masuk TPA Benowo, kapasitas gasifikasi `1.000 ton/hari`), dengan 1 unit Smart Scale diemulasikan di Wokwi dan 8 TPS3R serta jembatan timbang dijalankan melalui simulator.

## Daftar isi

1. [Masalah](#masalah)
2. [Ringkasan](#ringkasan)
3. [Fitur](#fitur)
4. [Tangkapan layar](#tangkapan-layar)
5. [Deliverable final](#deliverable-final)
6. [Coba dalam tiga langkah](#coba-dalam-tiga-langkah)
7. [Jalankan secara lokal](#jalankan-secara-lokal)
8. [Arsitektur](#arsitektur)
9. [Metode dan dasar keputusan](#metode-dan-dasar-keputusan)
10. [Validasi dan batasan](#validasi-dan-batasan)
11. [Sumber data dan regulasi](#sumber-data-dan-regulasi)
12. [API](#api)
13. [Pengujian](#pengujian)
14. [Struktur repositori](#struktur-repositori)
15. [Keselarasan proposal dan prototipe](#keselarasan-proposal-dan-prototipe)
16. [Dokumentasi lain](#dokumentasi-lain)
17. [Tim](#tim)
18. [Atribusi dan sumber media](#atribusi-dan-sumber-media)

## Masalah

Kota Surabaya hanya bertumpu pada **satu TPA aktif (TPA Benowo)** hingga akhir masa kontrak BOT 2032, namun pencatatan beban hulu–hilir belum tersedia harian secara cepat dan terverifikasi sehingga penumpukan residu baru disadari setelah melewati ambang aman.

| Fokus | Mengapa terlambat atau sulit |
|---|---|
| Kapasitas TPA tunggal | Fasilitas gasifikasi PSEL PT Sumber Organik (BOT 2012–2032) berkapasitas olah `1.000 ton/hari`, sedangkan sampah masuk pada 2025 mencapai `1.623,95 ton/hari` (`±624 ton/hari` atau `38,4%` tertimbun sebagai residu landfill). |
| Evaluasi masih lambat | Pemantauan kapasitas selama ini bertumpu pada rekapitulasi berkala dan proyeksi tahunan, belum berbasis tonase aktual harian dan proyeksi akhir hari. |
| Kesenjangan pengurangan hulu | Realisasi pengurangan sampah di hulu baru mencapai `7,43%` (`49.090,68 ton` pada 2024) dibanding target `35,29%` Perwali Surabaya No. 64/2018. |
| Celah kepatuhan regulasi | Perda Surabaya No. 5/2014 Pasal 15 mewajibkan pemilahan di sumber, tetapi Pasal 41 dan 43 belum menyasar kelalaian memilah, sementara evaluasi program masih menghitung jumlah sosialisasi alih-alih tonase terpilah. |
| Risiko keselamatan landfill | Akumulasi residu harian terbukti memicu bahaya nyata: kebakaran Landfill Blok 1B TPA Benowo pada 19 Juli 2026 melanda area `±900 m²` (pukul `18.49–23.58 WIB`, ditangani 8 unit pemadam kebakaran). |

Data resmi Surabaya: populasi `3.003.860 jiwa` dengan kepadatan `8.980 jiwa/km²` (BPS Kota Surabaya, 2026); sampah masuk TPA Benowo naik `+5,7%` dari `1.536,74 ton/hari` (2024) menjadi `1.623,95 ton/hari` (2025) dengan dominasi rumah tangga `85,2%` dan fraksi organik `~60%` (sisa makanan `55,5%`, DLH & Bappeda Kota Surabaya, 2026).

## Ringkasan

SIGAP Sampah menghubungkan **pencatatan tonase hulu–hilir harian ke dalam satu dasbor eksekutif DLH dengan peringatan dini otomatis WASPADA dan KRITIS**. Pendekatan **IoT hibrida (Paket C)** menyeimbangkan akurasi dan efisiensi APBD: **Smart Scale IoT otomatis** dipasang di 9 TPS3R utama dan jembatan timbang TPA Benowo, sementara TPS kecil tetap tercatat cepat lewat **PWA 3-klik** di ponsel petugas.

| Modul | Fokus masalah | Yang dikerjakan | Lokasi |
|---|---|---|---|
| **Smart Scale IoT** | Otomatisasi titik utama | ESP32 + load cell + ADC 24-bit HX711 + OLED SSD1306 + 4 tombol kategori/kirim + ring buffer offline, mengirim telemetri via MQTT | 9 TPS3R (`firmware/wokwi`, `/dashboard.html#alat`) |
| **PWA Petugas** | Pencatatan TPS non-IoT | Aplikasi web ringan (`< 30 MB`), maksimal 3 klik (pilih bak Organik/Anorganik/Residu, isi berat, foto bukti wajib), antrean offline Service Worker | `/pwa.html` |
| **Dasbor DLH** | Pemantauan & peringatan dini | Ringkasan harian, proyeksi akhir hari, status `NORMAL / WASPADA / KRITIS`, notifikasi Telegram, peta choropleth 31 kecamatan dan 21 titik aktif | `/dashboard.html` |
| **Pencocokan & What-If** | Audit selisih & kebijakan | Rekonsiliasi tonase hulu vs jembatan timbang TPA (`±5%`) selama 30 hari, simulator pengurangan hulu (target Perwali `35,29%` hingga impas `38,4%`), ekspor JSON SIPSN | `/dashboard.html#cocok`, `#simulasi`, `#atur` |
| **Portal Layanan Publik** | Transparansi & aduan warga | Pelaporan kepatuhan pemilahan RW/Bank Sampah/Horeka, KPI 21 kelurahan, poin insentif, aduan bau/asap kawasan TPA, serta persetujuan dan audit log UU PDP | `/layanan.html` |

## Fitur

| Fitur | Yang dikerjakan |
|---|---|
| Beranda cerita interaktif | `/`: narasi gulir Kota Surabaya dari masalah `1.624 ton/hari` (diagram Sankey `61,6%` terolah vs `38,4%` residu), cuplikan lapangan, alur 4 langkah, model Smart Scale 3D interaktif (putar & bongkar komponen), slider uji target Perwali, hingga panorama Surabaya malam. |
| Smart Scale 3D & Wokwi | Model 3D Three.js interaktif (tampak terakit & terbongkar, unduh PNG transparan) dan firmware Arduino nyata di [Wokwi](https://wokwi.com/projects/482322268047801345) yang mengirim pembacaan HX711 skala `1:100` (`5 kg = 500 kg`) via MQTT ke `broker.hivemq.com`. |
| PWA Petugas 3-klik | `/pwa.html`: antarmuka tombol besar ramah seluruh petugas lapangan, wajib unggah foto bukti, validasi rentang berat wajar otomatis (menolak nilai tidak masuk akal seperti `99.999 kg`), dan antrean sinkronisasi otomatis saat sinyal pulih. |
| Ringkasan & peringatan dini | `/dashboard.html#ringkasan`: grafik batang 30 hari terhadap garis batas `1.000 ton/hari`, komposisi sampah hulu (Organik/Anorganik/Residu), proyeksi akhir hari berbasis progres jam, serta pemicu otomatis `WASPADA` (`proyeksi > rata-rata 30 hari`) dan `KRITIS` (`proyeksi residu > ambang DLH`). |
| Peta 31 kecamatan Surabaya | `/dashboard.html#titik`: peta Leaflet berbasis GeoJSON 31 kecamatan asli Kota Surabaya dengan choropleth indeks beban wilayah, status aktif 21 titik (9 TPS3R, 12 klaster TPS, TPA Benowo), dan kartu status perangkat IoT. |
| Rekonsiliasi hulu–hilir 30 hari | `/dashboard.html#cocok`: membandingkan catatan hulu terhadap jembatan timbang TPA setiap hari dengan toleransi `±5%` (misalnya `29/30` hari cocok dan anomali `-12,0%` / `-185 ton` otomatis ditandai lengkap dengan rincian tabel harian). |
| Simulasi kebijakan What-If | `/dashboard.html#simulasi`: menggeser persentase pengurangan sampah di hulu untuk menghitung residu TPA secara langsung — target Perwali `35,29%` menurunkan residu ke `51 ton/hari`, dan titik impas `0 ton` residu memerlukan pengurangan `38,4%`. |
| Pengaturan, replay & SIPSN | `/dashboard.html#atur`: kalibrasi ambang `KRITIS` dan toleransi rekonsiliasi, tombol **Mode pengamatan** (tanpa kirim notifikasi eskalasi), replay skenario sintetis (`Hari normal`, `Hari waspada`, `Hari kritis`), dan ekspor JSON harian format SIPSN (Permen LHK No. 6/2022). |
| Portal layanan & privasi UU PDP | `/layanan.html`: pengiriman laporan pemilahan bermedia foto, verifikasi admin, papan KPI 21 kelurahan dan poin insentif, formulir aduan bau/asap warga sekitar TPA Benowo dengan pelacakan tiket, serta manajemen persetujuan data dan jejak audit sesuai UU No. 27/2022. |
| Notifikasi Telegram | Pengiriman alert otomatis melalui Bot API Telegram apabila `TELEGRAM_BOT_TOKEN` dan `TELEGRAM_CHAT_ID` diset; tanpa token, seluruh peringatan tetap tercatat rapi pada panel **Peringatan** di dasbor. |
| Produksi video demo | `demo-video/`: proyek Remotion 1080p 30 fps dengan 11 klip interaksi langsung, bingkai laptop & ponsel 3D, narasi Bahasa Indonesia, dan soundtrack stereo ter-master. |

## Tangkapan layar

**Cerita beranda dan portal layanan.**

<table>
  <tr>
    <td align="center" width="50%"><img src="demo-video/public/screens/landing_masalah.png" alt="Diagram Sankey aliran harian TPA Benowo" /><br/><sub>Masalah: 1.624 ton/hari masuk TPA, 61,6% terolah PSEL dan 38,4% menumpuk</sub></td>
    <td align="center" width="50%"><img src="demo-video/public/screens/landing_alat.png" alt="Model 3D interaktif Smart Scale SIGAP" /><br/><sub>Smart Scale 3D interaktif: putar 360° dan bongkar komponen ESP32 + HX711</sub></td>
  </tr>
  <tr>
    <td align="center" width="50%"><img src="demo-video/public/screens/landing_target.png" alt="Simulasi interaktif target Perwali Surabaya" /><br/><sub>Uji target Perwali 35,29% hingga titik impas 38,4% langsung di beranda</sub></td>
    <td align="center" width="50%"><img src="demo-video/public/screens/layanan_kpi.png" alt="Portal Layanan Publik: KPI 21 Kelurahan" /><br/><sub>Portal Layanan Publik: transparansi KPI 21 kelurahan dan poin insentif</sub></td>
  </tr>
</table>

**Dasbor Eksekutif DLH Surabaya.**

<table>
  <tr>
    <td align="center" width="50%"><img src="demo-video/public/screens/dash_ringkasan.png" alt="Dasbor Ringkasan: status Kritis, grafik 30 hari, komposisi hulu" /><br/><sub>Ringkasan: 1.790 ton masuk, 790 ton proyeksi residu, status Kritis & daftar peringatan</sub></td>
    <td align="center" width="50%"><img src="demo-video/public/screens/dash_titik.png" alt="Peta Choropleth 31 Kecamatan dan 21 titik timbang Surabaya" /><br/><sub>Titik timbang: choropleth 31 kecamatan Surabaya dan status 9 TPS3R + 12 klaster TPS</sub></td>
  </tr>
  <tr>
    <td align="center" width="50%"><img src="demo-video/public/screens/dash_cocok.png" alt="Rekonsiliasi hulu-hilir 30 hari dengan anomali -12,0%" /><br/><sub>Pencocokan ±5%: 29/30 hari cocok, anomali −12,0% (−185 ton) otomatis ditandai</sub></td>
    <td align="center" width="50%"><img src="demo-video/public/screens/dash_simulasi.png" alt="Simulasi What-If pengurangan sampah hulu" /><br/><sub>Simulasi What-If: target Perwali 35,29% menekan residu ke 51 ton/hari</sub></td>
  </tr>
  <tr>
    <td align="center" width="50%"><img src="demo-video/public/screens/dash_alat.png" alt="Tab Smart Scale 3D terhubung telemetri Wokwi" /><br/><sub>Tab Alat: model 3D Smart Scale terhubung pembacaan telemetri Wokwi</sub></td>
    <td align="center" width="50%"><img src="demo-video/public/screens/dash_atur.png" alt="Pengaturan ambang Kritis, mode pengamatan, replay, ekspor SIPSN" /><br/><sub>Pengaturan: kalibrasi ambang Kritis, mode pengamatan, replay skenario & ekspor SIPSN</sub></td>
  </tr>
</table>

**Di ponsel (PWA Petugas dan Aduan Warga TPA).**

<table>
  <tr>
    <td align="center" width="33%"><img src="demo-video/public/screens/pwa_input.png" alt="PWA Petugas: pilih bak Organik, isi 180 kg, foto bukti" width="235" /><br/><sub>PWA Petugas: 3 klik pilih bak &amp; foto bukti</sub></td>
    <td align="center" width="33%"><img src="demo-video/public/screens/pwa_saved.png" alt="PWA Petugas: setoran 180 kg tervalidasi dan tercatat" width="235" /><br/><sub>Validasi rentang otomatis: Tercatat 180,0 kg</sub></td>
    <td align="center" width="33%"><img src="demo-video/public/screens/layanan_mobile_aduan.png" alt="Portal Warga: aduan bau/asap kawasan TPA Benowo" width="235" /><br/><sub>Portal Warga: aduan TPA &amp; privasi UU PDP</sub></td>
  </tr>
</table>

## Deliverable final

Seluruh berkas presentasi dan pelaporan final tersimpan di `docs/final/`:

| Deliverable | Berkas | Ringkasan |
|---|---|---|
| Proposal Final (PDF) | [docs/final/Proposal_SIGAP_Sampah.pdf](docs/final/Proposal_SIGAP_Sampah.pdf) | 30 halaman, 4 diagram resolusi cetak (arsitektur 4 lapis, DFD, flowchart, Smart Scale 3D), tangkapan layar prototipe lengkap, dan analisis APKL/USG/AHP/WDM. |
| Proposal Final (DOCX) | [docs/final/Proposal_SIGAP_Sampah_Final.docx](docs/final/Proposal_SIGAP_Sampah_Final.docx) | Versi sumber Word yang dapat disunting, dibangun terprogram lewat `docs/final/aset/buat_dokumen.py`. |
| Slide Presentasi (PDF) | [docs/final/PPT_SIGAP_Sampah.pdf](docs/final/PPT_SIGAP_Sampah.pdf) | 13 slide 16:9 yang menyatukan tema risograph kelompok dengan motif visual Proposal, ilustrasi vektor SIGAP, Smart Scale 3D, foto lapangan, dan roadmap 9 bulan. |
| Video Demo (MP4) | [docs/final/Demo_SIGAP_Sampah.mp4](docs/final/Demo_SIGAP_Sampah.mp4) | Video Full HD 1080p (30 fps, `2 menit 14 detik`), narasi Bahasa Indonesia, alur pengguna utuh beranda hingga portal aduan warga, dengan thumbnail Landing Page Slide 1. |
| Catatan Perubahan | [docs/final/PERUBAHAN.md](docs/final/PERUBAHAN.md) | Riwayat rinci pembaruan dokumen, diagram, presentasi, dan video demo. |

## Coba dalam tiga langkah

**Tanpa instalasi (pratinjau daring):**
1. Buka **[Pratinjau Web Statis SIGAP Sampah](https://aryarefman.github.io/sigap-demo/)**, gulir dari beranda ke diagram Sankey, bongkar Smart Scale 3D, lalu uji slider target Perwali `35,29%`.
2. Buka **[Proyek Wokwi SIGAP_KEL7](https://wokwi.com/projects/482322268047801345)** → klik **Start Simulation** → geser slider beban pada modul HX711 → pilih kategori (**Organik/Anorganik/Residu**) → tekan tombol biru **KIRIM**.
3. Untuk alur penuh (login, PWA 3-klik, dasbor live, pencocokan, simulasi, SIPSN, dan portal aduan), jalankan server lokal di bawah ini.

## Jalankan secara lokal

Prasyarat: **Python 3.10+** (dan **Node.js 20+** hanya jika ingin membuka atau merender proyek video `demo-video/`).

**1. Pasang dependensi & buat akun admin (sekali saja)**

```powershell
cd prototype
pip install -r requirements.txt
python scripts/create_user.py "Admin DLH" admin@sigap.id admin
python backend/history.py          # opsional: isi riwayat sintetis 30 hari terkalibrasi
```

**2. Jalankan server FastAPI**

```powershell
cd prototype/backend
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Buka halaman berikut di browser:

| Halaman | Alamat lokal | Peran |
|---|---|---|
| Beranda cerita & Smart Scale 3D | `http://127.0.0.1:8000/` | Publik |
| Masuk / Daftar petugas | `http://127.0.0.1:8000/login.html` | Publik (pendaftaran web otomatis berperan `petugas`) |
| Dasbor Eksekutif DLH | `http://127.0.0.1:8000/dashboard.html` | Admin / Petugas |
| PWA Petugas Lapangan (3 klik) | `http://127.0.0.1:8000/pwa.html` | Petugas / Admin |
| Portal Layanan Publik & UU PDP | `http://127.0.0.1:8000/layanan.html` | Publik & Pengguna masuk |

**3. Jalankan simulator 8 TPS3R & jembatan timbang TPA *(terminal terpisah)***

```powershell
cd prototype
python simulator/simulator.py --mode mqtt --interval 3
# Jika jaringan memblokir port MQTT 1883:
python simulator/simulator.py --mode http --base-url http://127.0.0.1:8000 --interval 3
```

**4. Pratinjau atau render ulang video demo *(opsional)***

```powershell
cd demo-video
npm install
npm run dev                        # buka Remotion Studio
```

**Konfigurasi environment variable *(semua opsional)***

| Variabel | Bawaan | Fungsi |
|---|---|---|
| `SIGAP_DB` | `prototype/backend/sigap.db` | Lokasi berkas database SQLite. |
| `MQTT_HOST` / `MQTT_PORT` | `broker.hivemq.com` / `1883` | Broker MQTT untuk subscriber telemetri Smart Scale Wokwi dan simulator. |
| `SIGAP_NO_MQTT` | `0` | Set `1` untuk menonaktifkan subscriber MQTT saat pengujian lokal offline. |
| `TELEGRAM_BOT_TOKEN` / `TELEGRAM_CHAT_ID` | kosong | Mengaktifkan pengiriman alert `WASPADA` dan `KRITIS` ke Telegram DLH. |
| `TELEGRAM_API_URL` | `https://api.telegram.org` | Endpoint dasar Bot API Telegram (dipakai stub lokal saat smoke test). |
| `SIGAP_SIPSN_TOKEN` | kosong | Token header `X-API-Token` untuk akses eksternal endpoint ekspor SIPSN. |

## Arsitektur

```mermaid
flowchart LR
  S1[Smart Scale IoT<br/>9 TPS3R · ESP32 + HX711] -->|MQTT 4G / HiveMQ| B[FastAPI Backend<br/>Ingest · Validasi · Auth]
  S2[Jembatan Timbang<br/>TPA Benowo] -->|API / CSV / MQTT| B
  S3[PWA Petugas TPS<br/>3 Klik · Offline-First] -->|HTTPS REST + Foto| B
  S4[Warga & RW / Horeka<br/>Portal Layanan] -->|HTTPS + Consent UU PDP| B
  B --> DB[(SQLite /<br/>TimescaleDB)]
  B --> E[Mesin Proyeksi,<br/>Rekonsiliasi ±5% & What-If]
  E --> D[Dasbor Eksekutif DLH<br/>Peta 31 Kec · Smart Scale 3D]
  E --> T[Notifikasi Telegram<br/>WASPADA / KRITIS]
  E --> K[Ekspor JSON SIPSN<br/>Permen LHK 6/2022]
```

| Lapis | Lokasi | Catatan |
|---|---|---|
| Perangkat lapangan | `prototype/firmware/wokwi`, `prototype/simulator` | Firmware ESP32 + HX711 + OLED SSD1306 + ring buffer offline; simulator 8 TPS3R dan jembatan timbang TPA. |
| Backend & mesin analitik | `prototype/backend/{app,db,logic,mqtt_client,notifier,auth,layanan,history,seed}.py` | FastAPI REST API, subscriber MQTT QoS 1, validasi rentang wajar, proyeksi akhir hari, rekonsiliasi 30 hari, What-If, dan audit log UU PDP. |
| Antarmuka web & PWA | `prototype/frontend/{index,login,register,dashboard,pwa,layanan}.html`, `css/`, `js/` | Vanilla HTML/CSS/JS ringan tanpa build step; Three.js untuk Smart Scale 3D, Leaflet untuk peta 31 kecamatan, Service Worker untuk antrean offline PWA. |
| Generator dokumen & media | `docs/final/aset/`, `demo-video/` | Skrip Playwright + python-docx + PyMuPDF untuk proposal & presentasi; Remotion 4 untuk video demo 1080p. |

## Metode dan dasar keputusan

| Komponen | Metode / Rumus | Acuan |
|---|---|---|
| Penapisan isu prioritas | **APKL** (`19/20`: Aktual 5, Problematik 5, Kekhalayakan 5, Layak 4) dan **USG** (`15/15`: Urgency 5, Seriousness 5, Growth 5) menempatkan krisis TPA Benowo pada peringkat `#1` | Modul 1.3 Smart City ITS |
| Validasi akar masalah | Validasi silang **Iceberg Model**, **Fishbone Diagram**, dan **5 Whys** sisi hilir (TPA) serta sisi hulu (pemilahan & sanksi) | Modul 1.4 Smart City ITS |
| Pemetaan aktor & pilar | **Matriks Mendelow** (*Manage Closely*: Pemkot Surabaya, DLH, PT Sumber Organik) dan penyelarasan **Smart Environment** (utama) + *Governance, Society, Economy* | Modul 1.5–1.6 Smart City ITS |
| Pemilihan solusi (AHP & WDM) | Bobot AHP (`Kinerja 0,32`, `Biaya 0,24`, `Kemudahan 0,14`, `Reliabilitas 0,14`, `Keamanan 0,08`, `Interoperabilitas 0,08`; `CR = 0,014 < 0,10`). Skor WDM skala `0–5`: **Paket C IoT Hibrida `3,76`** vs Paket A Manual `3,58` vs Paket B IoT Semua TPS `3,42` | Saaty AHP & WDM (Bab 3 Proposal) |
| Proyeksi & peringatan dini | `proyeksi_masuk = ton_terkumpul / progres_jam`; `WASPADA` bila proyeksi melewati rata-rata 30 hari (`1.624 ton/hari`), `KRITIS` bila `proyeksi_residu = proyeksi_masuk − 1.000 ton` melampaui ambang DLH | `prototype/backend/logic.py` |
| Rekonsiliasi hulu–hilir | `selisih_pct = (ton_hulu − ton_tpa) / ton_tpa × 100%`; hari dengan `|selisih_pct| > 5%` otomatis ditandai tidak cocok untuk audit | `prototype/backend/logic.py` |
| Simulasi kebijakan What-If | `masuk_baru = 1.623,95 × (1 − pct/100)`, `residu_baru = max(0, masuk_baru − 1.000)`; pada `35,29%` residu turun ke `51 ton/hari`, titik impas `0 ton` pada `38,4%` | Perwali Surabaya No. 64/2018 |
| Tata kelola data publik | Persetujuan eksplisit sebelum unggah laporan/aduan, kontrol pencabutan persetujuan, dan jejak audit aksi admin/pengguna | UU No. 27/2022 (UU PDP) |

## Validasi dan batasan

- **Data operasional pada PoC bersifat sintetis terkalibrasi.** Angka 30 hari di dasbor dihasilkan oleh `prototype/backend/history.py` dan `simulator.py` agar merepresentasikan profil nyata 2025 (`1.623,95 ton/hari`, `±624 ton/hari` residu), bukan aliran langsung dari jembatan timbang PT Sumber Organik.
- **Emulasi perangkat keras 1:100 di Wokwi.** Satu unit Smart Scale berjalan pada simulator Wokwi (`wokwi-hx711` 5 kg dengan skala `1:100` menjadi `500 kg`); 8 TPS3R lain dijalankan simulator Python. Pustaka `PubSubClient` pada firmware Arduino mengirim MQTT pada **QoS 0**, sedangkan simulator Python dan subscriber backend menggunakan **QoS 1**.
- **Kalibrasi lapangan tetap wajib sebelum alarm aktif.** Nilai ambang `KRITIS` (`700 ton/hari` bawaan PoC) dan toleransi selisih `±5%` harus diuji pada **Mode pengamatan** selama 1–2 bulan bersama DLH (Bulan 4–5 roadmap) sebelum notifikasi eskalasi diaktifkan penuh.
- **Database & integrasi eksternal.** Prototipe memakai SQLite lokal untuk kemudahan demo tanpa instalasi server basis data, sedangkan rancangan produksi pada Proposal menggunakan PostgreSQL/TimescaleDB di region Cloud Indonesia beserta enkripsi AES-256 & TLS.
- **Ekspor SIPSN berbentuk JSON terstruktur.** Pengiriman langsung ke server KLH/BPLH menunggu kredensial dan PKS integrasi resmi DLH Kota Surabaya.

## Sumber data dan regulasi

| Sumber | Digunakan untuk | Periode / Sifat |
|---|---|---|
| DLH & Bappeda Kota Surabaya | Tonase masuk TPA Benowo (`1.623,95 t/h` 2025; `1.536,74 t/h` 2024), komposisi sampah (`85,2%` rumah tangga, `~60%` organik, `55,5%` sisa makanan), realisasi pengurangan `7,43%` | Laporan resmi 2024–2026 |
| BPS Kota Surabaya | Jumlah penduduk (`3.003.860 jiwa`) dan kepadatan (`8.980 jiwa/km²`) | 2026 |
| Kontrak BOT PT Sumber Organik | Kapasitas olah gasifikasi PSEL Benowo (`1.000 ton/hari`) | 2012–2032 |
| Perwali Surabaya No. 64/2018 | Target pengurangan sampah hulu (`35,29%` Jakstrada) | Regulasi daerah |
| Perda Surabaya No. 5/2014 | Kewajiban pemilahan sumber (Pasal 15) & analisis celah sanksi (Pasal 41, 43) | Regulasi daerah |
| Permen LHK No. 6/2022 | Struktur skema pelaporan ekspor JSON SIPSN | Regulasi nasional |
| UU No. 27/2022 (UU PDP) | Persetujuan pemrosesan data, hak pencabutan, dan audit log layanan publik | Regulasi nasional |
| GeoJSON 31 Kecamatan Surabaya | Poligon peta choropleth pada dasbor (`prototype/frontend/assets/surabaya-kecamatan.geojson`) | Geospasial statis |
| Wikimedia Commons | Foto landmark Surabaya dan TPA Benowo (rincian lisensi di [CREDITS.md](prototype/frontend/assets/surabaya/CREDITS.md)) | CC BY / Public Domain |

## API

Seluruh endpoint dasbor dilindungi sesi cookie (kecuali `/api/ingest` untuk perangkat/simulator, `/api/auth/login`, `/api/auth/register`, dan `/api/sipsn/export` dengan header `X-API-Token` bila `SIGAP_SIPSN_TOKEN` diisi).

| Metode | Path | Fungsi |
|---|---|---|
| POST | `/api/auth/register`, `/api/auth/login`, `/api/auth/logout` | Pendaftaran petugas, masuk sesi cookie, dan keluar |
| GET | `/api/auth/me`, `/api/profile`, POST `/api/profile/photo` | Profil pengguna aktif dan unggah foto profil |
| GET | `/api/summary`, `/api/daily`, `/api/insights` | Ringkasan harian, seri 30 hari, agregasi bulanan & petugas |
| GET / POST | `/api/entries` | Daftar setoran / kirim setoran manual PWA + foto bukti (validasi rentang) |
| POST | `/api/ingest` | Ingest telemetri JSON dari perangkat Smart Scale IoT / simulator HTTP |
| GET | `/api/sites`, `/api/devices`, `/api/alerts` | Daftar 21 titik + TPA, status heartbeat perangkat IoT, dan log peringatan |
| GET | `/api/reconciliation`, `/api/whatif` | Audit selisih hulu–hilir 30 hari (`±5%`) dan simulasi pengurangan hulu |
| GET / PUT | `/api/settings` | Baca / ubah ambang `KRITIS`, toleransi rekonsiliasi, dan mode pengamatan (admin) |
| POST / GET | `/api/sim/replay`, `/api/sim/reset`, `/api/sim/status` | Jalankan / reset replay skenario sintetis normal, waspada, atau kritis (admin) |
| GET | `/api/sipsn/export` | Ekspor rekap tonase harian JSON terstruktur standar SIPSN |
| GET / POST / DELETE | `/api/layanan/consent` | Cek, setujui, atau cabut persetujuan pemrosesan data pribadi (UU PDP) |
| GET / POST | `/api/layanan/reports`, POST `/api/layanan/reports/{id}/verify` | Kirim/lihat laporan kepatuhan & aduan TPA, serta verifikasi admin |
| GET | `/api/layanan/rekap`, `/api/layanan/audit` | Rekap KPI kelurahan & poin insentif, serta jejak audit admin |

## Pengujian

```powershell
cd prototype
python scripts/smoke_test.py
```

Skrip `smoke_test.py` menjalankan **18 pemeriksaan otomatis end-to-end** terhadap server FastAPI lokal dan basis data uji sementara: registrasi/login berbasis peran, penolakan akses tanpa sesi, pengiriman PWA + validasi foto wajib & rentang wajar, replay skenario `normal / waspada / kritis`, rekonsiliasi `±5%`, idempotensi `history.py`, kontrak JSON `/api/insights`, format angka Indonesia, seluruh alur layanan publik + persetujuan + audit log UU PDP, serta jalur pesan MQTT murni dengan stub Telegram lokal. Output akhir yang diharapkan: `ALL CHECKS PASSED`.

## Struktur repositori

```text
├── README.md · .gitignore
├── docs/
│   ├── final/
│   │   ├── Proposal_SIGAP_Sampah.pdf · Proposal_SIGAP_Sampah_Final.docx
│   │   ├── PPT_SIGAP_Sampah.pdf · Demo_SIGAP_Sampah.mp4 · PERUBAHAN.md
│   │   └── aset/                # generator proposal, presentasi, diagram, chrome & tangkapan layar
│   └── ...                      # bahan referensi bab awal dan lembar kerja analisis
├── demo-video/
│   ├── src/                     # komposisi Remotion (SigapDemo, Devices, SceneChrome, timings)
│   └── public/                  # klip 30 fps, tangkapan layar, aset 3D, font & soundtrack ter-master
└── prototype/
    ├── README.md · requirements.txt
    ├── backend/                 # FastAPI, SQLite, MQTT, auth, logic, layanan publik, notifier, seed, history
    ├── firmware/wokwi/          # sketch.ino, diagram.json, libraries.txt (ESP32 + HX711 + OLED)
    ├── frontend/
    │   ├── *.html · manifest.json · sw.js
    │   ├── css/ · js/           # tema, halaman, scene.js (ilustrasi kertas berlapis), iot3d.js (Three.js)
    │   ├── assets/              # logo, ikon, model 3D, GeoJSON 31 kecamatan, foto & footage Surabaya
    │   └── vendor/              # Leaflet lokal
    ├── simulator/               # simulator.py (8 TPS3R + rit jembatan timbang TPA Benowo)
    └── scripts/                 # smoke_test.py (18 cek otomatis), create_user.py
```

## Keselarasan proposal dan prototipe

Perbandingan spesifikasi arsitektur pada *Proposal SIGAP Sampah* dengan implementasi prototipe PoC saat ini:

| Lapis | Spesifikasi Proposal | Implementasi Prototipe | Alasan |
|---|---|---|---|
| Timbangan pintar TPS3R | 9 unit fisik IP65 + panel surya + modem 4G LTE | 1 unit virtual di Wokwi (`sketch.ino`) + 8 unit simulator Python | Menunjukkan firmware ESP32 + HX711 + MQTT yang identik tanpa pengadaan fisik 9 unit |
| Jembatan timbang TPA | Integrasi API / CSV terjadwal bersama PT Sumber Organik | Simulator rit truk TPA & replay skenario 30 hari | Menunggu PKS akses data resmi DLH–PT Sumber Organik (Bulan 1–2 roadmap) |
| Basis data | PostgreSQL + TimescaleDB di Cloud region Indonesia | SQLite lokal (`sigap.db`) thread-safe | Nol konfigurasi untuk demo dan smoke test; skema siap dimigrasikan ke PostgreSQL |
| Antarmuka web & PWA | PWA `< 30 MB`, dasbor DLH latensi `≤ 5 menit`, portal warga | HTML/CSS/JS + Service Worker + Leaflet + Three.js | Sesuai rancangan; dapat dijalankan lokal maupun sebagai pratinjau statis GitHub Pages |
| Ekspor SIPSN | Integrasi API harian standar Permen LHK No. 6/2022 | Endpoint `GET /api/sipsn/export` JSON terstruktur + token opsional | Skema payload siap pakai menunggu endpoint resmi instansi |
| Notifikasi eskalasi | Telegram / WhatsApp DLH dengan mode pengamatan awal | Telegram Bot API + panel Peringatan dasbor + sakelar mode pengamatan | Sesuai rancangan; tetap dapat didemokan tanpa token Telegram |

## Dokumentasi lain

[prototype/README.md](prototype/README.md) · [demo-video/README.md](demo-video/README.md) · [docs/final/PERUBAHAN.md](docs/final/PERUBAHAN.md) · [prototype/frontend/assets/surabaya/CREDITS.md](prototype/frontend/assets/surabaya/CREDITS.md)

## Tim

**Kelompok 7**, Departemen Teknologi Informasi, Fakultas Teknologi Elektro dan Informatika Cerdas (FTEIC), Institut Teknologi Sepuluh Nopember (ITS), Surabaya:

- **Oryza Qiara Ramadhani** (`5027241084`, Kelas A) — analisis kebijakan, riset regulasi, dan dokumentasi
- **Arya Bisma Putra Refman** (`5027241036`, Kelas C) — arsitektur sistem, prototipe web/backend, IoT Wokwi, dan produksi media
- **Fika Arka Nuriyah** (`5027241071`, Kelas C) — desain layanan, analisis data, dan validasi alur pengguna

## Atribusi dan sumber media

Atribusi foto Surabaya dari Wikimedia Commons tercantum lengkap pada [prototype/frontend/assets/surabaya/CREDITS.md](prototype/frontend/assets/surabaya/CREDITS.md). Peta dasar menggunakan Leaflet dan kontributor OpenStreetMap. Visualisasi 3D menggunakan Three.js; emulasi mikrokontroler menggunakan Wokwi dan broker MQTT publik HiveMQ; produksi video demo menggunakan Remotion.
