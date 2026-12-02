# SIGAP Sampah: Sistem Pemantauan Tonase dan Peringatan Dini Kapasitas TPA Benowo Berbasis IoT Hibrida di Kota Surabaya

Proyek Smart City (**Kelompok 7**) — **Departemen Teknologi Informasi, Fakultas Teknologi Elektro dan Informatika Cerdas (FTEIC), Institut Teknologi Sepuluh Nopember (ITS), Surabaya (2026)**.

---

## Tim Penyusun — Kelompok 7

| No. | Nama | NRP | Kelas |
| :---: | :--- | :---: | :---: |
| 1 | Oryza Qiara Ramadhani | `5027241084` | A |
| 2 | Arya Bisma Putra Refman | `5027241036` | C |
| 3 | Fika Arka Nuriyah | `5027241071` | C |

---

## Tautan Proyek

- **Simulator Smart Scale Wokwi (ESP32 + HX711 + OLED):** [SIGAP_KEL7 - Wokwi ESP32 Simulator](https://wokwi.com/projects/482322268047801345)
- **Repositori GitHub:** https://github.com/oooryzaaa/SIGAP_PROYEK-SC.git

---

## Struktur Repositori

```text
.
├── docs/
│   ├── AGENTS.md
│   ├── Proposal SIGAP Sampah - Bab 1-3.pdf
│   ├── Proposal_1_SC.md
│   ├── Proposal_1_SC.pdf
│   └── SMARTCITY KEL 7 - SURABAYA.xlsx
├── prototype/
│   ├── backend/          # FastAPI + SQLite + MQTT Subscriber + Logika Peringatan Dini
│   ├── firmware/wokwi/   # Kode ESP32 + HX711 + SSD1306 OLED (terhubung ke SIGAP_KEL7)
│   ├── frontend/         # Dasbor Eksekutif DLH + PWA Petugas TPS
│   ├── simulator/        # Simulator 8 TPS3R + Jembatan Timbang TPA Benowo
│   ├── scripts/          # Pengujian otomatis (smoke_test.py)
│   ├── README.md
│   └── requirements.txt
└── README.md
```

---

## Cara Menjalankan Prototipe (Singkat)

1. **Pasang dependensi Python:**
   ```powershell
   cd prototype
   pip install -r requirements.txt
   ```
2. **Jalankan Backend + Dasbor & PWA:**
   ```powershell
   cd prototype\backend
   python -m uvicorn app:app --port 8000
   ```
   - Dasbor DLH: http://127.0.0.1:8000/
   - PWA Petugas TPS: http://127.0.0.1:8000/pwa.html
3. **Jalankan Simulator 8 TPS3R + Jembatan Timbang TPA** *(terminal terpisah)*:
   ```powershell
   cd prototype
   python simulator/simulator.py --mode mqtt --interval 3
   ```
4. **Jalankan Smart Scale Virtual di Wokwi:**
   Buka [SIGAP_KEL7 di Wokwi](https://wokwi.com/projects/482322268047801345), tekan **Start Simulation**, geser slider beban pada modul HX711, pilih kategori, lalu tekan tombol **KIRIM**.

Panduan lengkap demo video 7 langkah, detail arsitektur, dan cara pengujian otomatis tersedia di [prototype/README.md](prototype/README.md).
