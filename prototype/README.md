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
    index.html          # Beranda
    login.html, register.html
    dashboard.html      # Dasbor (perlu masuk)
    pwa.html, sw.js     # Aplikasi petugas, antrean offline
    css/, js/, assets/, vendor/
  scripts/
    smoke_test.py       # Pengujian otomatis terintegrasi
    create_user.py      # Membuat akun admin/petugas
```

---

## 2. Instalasi & Menjalankan di Komputer Lokal

> **Penting:** Jalankan server di terminal biasa (PowerShell / Command Prompt) pada komputer Anda sendiri agar dapat diakses browser (`http://127.0.0.1:8000`) dan terhubung ke broker MQTT publik (`broker.hivemq.com`).

### Langkah 1 — Pasang Dependensi
```powershell
cd prototype
pip install -r requirements.txt
```

### Langkah 2 — Buat Akun Admin lalu Jalankan Server
```powershell
cd prototype
python scripts/create_user.py "Nama Admin" admin@contoh.id admin
cd backend
python -m uvicorn app:app --port 8000
```
*(Opsional Telegram sungguhan: set environment variable `TELEGRAM_BOT_TOKEN` dan `TELEGRAM_CHAT_ID` sebelum menjalankan uvicorn. Tanpa env var tersebut, alert tetap tampil rapi di panel **Notifikasi (Pratinjau Telegram DLH)** pada dasbor.)*

Buka di browser:
- **Beranda:** http://127.0.0.1:8000/
- **Dasbor (admin):** http://127.0.0.1:8000/dashboard.html
- **Aplikasi petugas:** http://127.0.0.1:8000/pwa.html

API data memerlukan sesi masuk. `/api/ingest` (alat/simulator) tetap terbuka untuk prototipe. Ekspor SIPSN untuk sistem luar aktif hanya bila env `SIGAP_SIPSN_TOKEN` diisi (header `X-API-Token`).

### Langkah 3 — Jalankan Simulator Python *(terminal terpisah)*
Untuk mengisi data live dari 8 TPS3R lain (`TPS3R-02..09`) dan jembatan timbang TPA Benowo:
```powershell
cd prototype
python simulator/simulator.py --mode mqtt --interval 3
```
*(Jika jaringan memblokir port MQTT 1883, gunakan `--mode http --base-url http://127.0.0.1:8000`.)*

### Langkah 4 — Jalankan Smart Scale Virtual di Wokwi
1. Buka proyek Wokwi kelompok kami langsung di **[SIGAP_KEL7 - Wokwi ESP32 Simulator](https://wokwi.com/projects/482322268047801345)** *(atau bila membuat proyek baru dari awal di https://wokwi.com/, salin isi `firmware/wokwi/sketch.ino`, `firmware/wokwi/diagram.json`, dan pustaka dari `firmware/wokwi/libraries.txt`)*.
2. Klik **Start Simulation**. Tunggu bilah atas OLED menampilkan `WiFi MQTT` dan LED hijau menyala.
3. Klik modul **HX711** di kanvas → geser slider beban (misal `2,4 kg` = `240 kg` skala TPS3R).
4. Pilih kategori (**ORGANIK / ANORGANIK / RESIDU**) lalu tekan tombol biru **KIRIM**.
5. Data otomatis masuk ke Dasbor menu **Titik** dan **Ringkasan** dengan `source = sensor`.

> **Catatan Teknis Firmware:**
> - `CALIBRATION_FACTOR` diset `420.0f` untuk `wokwi-hx711` tipe `5kg`. Silakan verifikasi ulang saat simulasi pertama (bila pembacaan `1.0 kg` di slider menyimpang, sesuaikan konstanta ini).
> - `PubSubClient::publish()` mengirim telemetri pada **QoS 0** (keterbatasan pustaka `PubSubClient`), sedangkan simulator Python dan subscriber backend menggunakan **QoS 1**.

---

## 3. Alur Demo Video (7 Langkah Sesuai Bab 5.2 Proposal)

Gunakan urutan berikut saat merekam video demo layar terbagi (Wokwi + Dasbor DLH + PWA):

1. **Masalah awal:** menu **Atur** → **Hari normal**, lalu **Ringkasan** (batang 30 hari melewati kapasitas 1.000 ton/hari).
2. **Smart Scale (Wokwi):** geser slider HX711, pilih **Organik**, tekan **KIRIM**. Data muncul di **Ringkasan** dan **Titik** (`TPS3R-01` aktif).
3. **Input petugas:** buka `/pwa.html`, pilih **Organik**, isi `180`, ambil foto, **Kirim setoran** → `Tercatat`.
4. **Validasi rentang:** isi `99999` → ditolak karena melebihi batas wajar TPS.
5. **Peringatan dini:** menu **Atur** → **Hari waspada**, lalu **Hari kritis** → status **Kritis** dan daftar **Peringatan** terisi.
6. **Rekonsiliasi:** menu **Cocokkan** → batang bertanda saat selisih melewati toleransi.
7. **Simulasi:** menu **Simulasi** → **Perwali 35,29%**, lalu **Impas 38,4%**.

---

## 4. Daftar Screenshot untuk Proposal (Gambar 4–9)

- **Gambar 4:** Tangkapan layar rangkaian `ESP32 + HX711 + OLED + 4 Tombol` di Wokwi (`firmware/wokwi/diagram.json` saat simulasi berjalan).
- **Gambar 5:** Tangkapan layar **PWA Petugas TPS** (`http://127.0.0.1:8000/pwa.html`) saat input 3 langkah + hasil validasi.
- **Gambar 6:** Dasbor menu **Ringkasan** (tonase 30 hari, kapasitas, status).
- **Gambar 7:** Status **Kritis** dan daftar **Peringatan**.
- **Gambar 8:** Menu **Cocokkan** (hari tidak cocok) dan menu **Simulasi**.
- **Gambar 9:** Menu **Atur** (ambang kritis dan mode pengamatan).
- **Tambahan PPT/Video:** menu **Alat** → putar model 3D, tekan **Bongkar**, lalu **Unduh PNG**.

---

## 5. Menjalankan Smoke Test Otomatis

```powershell
cd prototype
python scripts/smoke_test.py
```
Output yang diharapkan di akhir adalah `ALL CHECKS PASSED`.
