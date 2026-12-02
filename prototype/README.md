# Prototipe SIGAP Sampah (Opsi B — Wokwi + FastAPI + Dasbor DLH & PWA)

Prototipe bukti konsep (**Proof of Concept**) untuk **SIGAP Sampah: Sistem Pemantauan Tonase dan Peringatan Dini Kapasitas TPA Benowo Berbasis IoT Hibrida di Kota Surabaya** (Kelompok 7, Departemen Teknologi Informasi, FTEIC ITS).

- **Proyek Wokwi Smart Scale:** [SIGAP_KEL7 - Wokwi ESP32 Simulator](https://wokwi.com/projects/482322268047801345)

> **Catatan Data & Status PoC:** Seluruh data historis dan operasional yang ditampilkan di dasbor adalah **data sintetis terkalibrasi angka resmi 2025** (`1.623,95 ton/hari` masuk TPA Benowo, kapasitas gasifikasi `1.000 ton/hari`, residu `±624 ton/hari`, komposisi organik `~60%` termasuk sisa makanan `55,5%`). Satu smart scale diemulasikan di **Wokwi (ESP32 + HX711 + load cell 5 kg)** menggunakan firmware Arduino yang sama dengan perangkat fisik, sedangkan 8 TPS3R lainnya, jembatan timbang TPA, dan TPS manual dijalankan simulator.

---

## 1. Struktur Folder

```text
prototype/
  README.md
  requirements.txt
  firmware/wokwi/
    sketch.ino          # Firmware ESP32 + HX711 + SSD1306 OLED + MQTT + ring buffer
    diagram.json        # Skema rangkaian Wokwi (ESP32, HX711 5kg, OLED, 4 tombol, LED)
    libraries.txt       # Daftar pustaka Arduino
    wokwi-project.txt   # Langkah salin-tempel ke wokwi.com
  backend/
    app.py              # FastAPI server, API REST, replay 30 hari, ekspor SIPSN tiruan
    db.py               # SQLite schema & koneksi thread-safe
    logic.py            # Validasi rentang, proyeksi, alert WASPADA/KRITIS, rekonsiliasi, what-if
    mqtt_client.py      # Subscriber MQTT (broker.hivemq.com:1883, topik sigap-kel7-its/#)
    notifier.py         # Pengirim notifikasi Telegram (opsional via env var)
    seed.py             # Data awal 9 TPS3R, 12 klaster TPS manual, dan TPA Benowo
  simulator/
    simulator.py        # Simulator 8 TPS3R (TPS3R-02..09) + rit jembatan timbang TPA
  frontend/
    index.html, app.js  # Dasbor DLH (Ringkasan, Perangkat IoT, Rekonsiliasi, What-If, Admin, Mockup)
    pwa.html, pwa.js    # PWA Petugas TPS (3 langkah, foto bukti wajib, antrean offline)
    style.css, manifest.json, sw.js, vendor/chart.umd.min.js
  scripts/
    smoke_test.py       # Pengujian otomatis terintegrasi
```

---

## 2. Instalasi & Menjalankan di Komputer Lokal

> **Penting:** Jalankan server di terminal biasa (PowerShell / Command Prompt) pada komputer Anda sendiri agar dapat diakses browser (`http://127.0.0.1:8000`) dan terhubung ke broker MQTT publik (`broker.hivemq.com`).

### Langkah 1 — Pasang Dependensi
```powershell
cd C:\Users\Oryza\SEM5\SC-PRAK\prototype
pip install -r requirements.txt
```

### Langkah 2 — Jalankan Backend + Dasbor
```powershell
cd C:\Users\Oryza\SEM5\SC-PRAK\prototype\backend
python -m uvicorn app:app --port 8000
```
*(Opsional Telegram sungguhan: set environment variable `TELEGRAM_BOT_TOKEN` dan `TELEGRAM_CHAT_ID` sebelum menjalankan uvicorn. Tanpa env var tersebut, alert tetap tampil rapi di panel **Notifikasi (Pratinjau Telegram DLH)** pada dasbor.)*

Buka di browser:
- **Dasbor DLH:** http://127.0.0.1:8000/
- **PWA Petugas TPS:** http://127.0.0.1:8000/pwa.html

### Langkah 3 — Jalankan Simulator Python *(terminal terpisah)*
Untuk mengisi data live dari 8 TPS3R lain (`TPS3R-02..09`) dan jembatan timbang TPA Benowo:
```powershell
cd C:\Users\Oryza\SEM5\SC-PRAK\prototype
python simulator/simulator.py --mode mqtt --interval 3
```
*(Jika jaringan memblokir port MQTT 1883, gunakan `--mode http --base-url http://127.0.0.1:8000`.)*

### Langkah 4 — Jalankan Smart Scale Virtual di Wokwi
1. Buka proyek Wokwi kelompok kami langsung di **[SIGAP_KEL7 - Wokwi ESP32 Simulator](https://wokwi.com/projects/482322268047801345)** *(atau bila membuat proyek baru dari awal di https://wokwi.com/, salin isi `firmware/wokwi/sketch.ino`, `firmware/wokwi/diagram.json`, dan pustaka dari `firmware/wokwi/libraries.txt`)*.
2. Klik **Start Simulation**. Tunggu OLED menampilkan `W:OK M:OK` dan LED hijau menyala.
3. Klik modul **HX711** di kanvas → geser slider beban (misal `2,4 kg` = `240 kg` skala TPS3R).
4. Pilih kategori (**ORGANIK / ANORGANIK / RESIDU**) lalu tekan tombol biru **KIRIM**.
5. Data otomatis masuk ke Dasbor tab **Perangkat IoT** & **Ringkasan** dengan `source = sensor`.

> **Catatan Teknis Firmware:**
> - `CALIBRATION_FACTOR` diset `420.0f` untuk `wokwi-hx711` tipe `5kg`. Silakan verifikasi ulang saat simulasi pertama (bila pembacaan `1.0 kg` di slider menyimpang, sesuaikan konstanta ini).
> - `PubSubClient::publish()` mengirim telemetri pada **QoS 0** (keterbatasan pustaka `PubSubClient`), sedangkan simulator Python dan subscriber backend menggunakan **QoS 1**.

---

## 3. Alur Demo Video (7 Langkah Sesuai Bab 5.2 Proposal)

Gunakan urutan berikut saat merekam video demo layar terbagi (Wokwi + Dasbor DLH + PWA):

1. **Tunjukkan Masalah Awal:** Buka tab **Ringkasan** Dasbor DLH → klik **Replay Normal** (atau tunjukkan grafik garis `~1.623,95 ton/hari` melampaui garis kapasitas gasifikasi `1.000 ton/hari`, menghasilkan residu `±624 ton/hari`).
2. **Aksi Smart Scale IoT (Wokwi):** Di jendela Wokwi, geser slider HX711 (misal `2,5 kg` → `250 kg`), pilih **Organik**, tekan **KIRIM**. Tunjukkan angka langsung masuk di tabel Entri Terbaru & tab **Perangkat IoT** (`SS-TPS3R-01` Online).
3. **Input Manual PWA Petugas:** Buka `http://127.0.0.1:8000/pwa.html`, pilih kategori **Organik**, isi bobot `180`, unggah foto bukti, klik **KIRIM DATA TONASE** → muncul status hijau `VALID`.
4. **Uji Validasi Rentang:** Di PWA, masukkan bobot tidak wajar `99999` → klik **KIRIM** → muncul status merah `DITOLAK` karena melebihi batas wajar TPS.
5. **Replay 30 Hari & Peringatan Dini (WASPADA → KRITIS):** Di Dasbor DLH, klik **Replay Waspada** (hanya level **WASPADA** terpicu), lalu klik **Replay Kritis** → banner merah berkedip muncul, status menjadi **KRITIS**, dan panel **Notifikasi (Pratinjau Telegram DLH)** menampilkan pesan alert.
6. **Rekonsiliasi Hulu–Hilir:** Buka tab **Rekonsiliasi** → tunjukkan grafik hulu vs TPA dan baris berwarna merah (**ANOMALI**) saat selisih hulu–hilir melebihi toleransi.
7. **Simulasi What-If:** Buka tab **Simulasi What-If** → klik preset **35,29% (Target Perwali)** (residu masih ~51 ton/hari) dan geser ke **38,4%** (residu mendekati 0 ton/hari).

---

## 4. Daftar Screenshot untuk Proposal (Gambar 4–9)

- **Gambar 4:** Tangkapan layar rangkaian `ESP32 + HX711 + OLED + 4 Tombol` di Wokwi (`firmware/wokwi/diagram.json` saat simulasi berjalan).
- **Gambar 5:** Tangkapan layar **PWA Petugas TPS** (`http://127.0.0.1:8000/pwa.html`) saat input 3 langkah + hasil validasi.
- **Gambar 6:** Tangkapan layar **Dasbor DLH — Tab Ringkasan** (grafik tonase masuk vs kapasitas 1.000 ton/hari, residu harian, dan status).
- **Gambar 7:** Tangkapan layar **Notifikasi WASPADA & KRITIS** (banner merah + panel Pratinjau Telegram DLH).
- **Gambar 8:** Tangkapan layar **Tab Rekonsiliasi** (baris anomali) & **Tab Simulasi What-If**.
- **Gambar 9:** Tangkapan layar **Tab Admin & Ambang** (pengaturan ambang KRITIS dan toggle Mode Pengamatan).
- **Tambahan PPT/Video (Mockup 3D IoT):** Buka tab **Mockup 3D IoT** di dasbor untuk memutar model 3D Smart Scale TPS3R (`SS-TPS3R-01`), aktifkan **Exploded View** atau **Transparan X-Ray** untuk menjelaskan ESP32 + HX711 + Modem 4G + Load Cell di video, lalu klik **Unduh PNG** untuk memasukkan gambar bersihnya ke PPT.

---

## 5. Menjalankan Smoke Test Otomatis

```powershell
cd C:\Users\Oryza\SEM5\SC-PRAK\prototype
python scripts/smoke_test.py
```
Output yang diharapkan di akhir adalah `ALL CHECKS PASSED`.
