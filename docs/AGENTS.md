# Memory

## About
- Workspace ini: `C:\Users\Oryza\SEM5\SC-PRAK` — proposal proyek Smart City, Kelompok 7, Departemen Teknologi Informasi, FTEIC ITS.

## Project: SIGAP Sampah
- Judul: "SIGAP Sampah: Sistem Pemantauan Tonase dan Peringatan Dini Kapasitas TPA Benowo Berbasis IoT Hibrida di Kota Surabaya".
- Anggota: Oryza Qiara Ramadhani (5027241084, Kelas A), Arya Bisma Putra Refman (5027241036, Kelas C), Fika Arka Nuriyah (5027241071, Kelas C).
- Dokumen saat ini: `Proposal SIGAP Sampah - Bab 1-3.pdf` (10 halaman: Abstrak, Bab 1 Latar Belakang, Bab 2 Rumusan Masalah, Bab 3 Tujuan & Manfaat, Daftar Pustaka).

## Makna "IoT Hibrida" di proposal
- Akuisisi data campuran, bukan sekadar dua protokol jaringan:
  1. Smart scale ESP32 + HX711 otomatis di 9 TPS3R aktif (titik volume besar).
  2. Integrasi data jembatan timbang TPA Benowo (memanfaatkan data existing).
  3. Input manual tervalidasi (foto/resi) via PWA di TPS volume kecil.
  4. Cloud terkelola region Indonesia.
- Dipilih lewat AHP + Weighted Decision Matrix sebagai Paket C (Hibrida), skor 3,76.
- Prototipe: pendekatan "satu nyata, sisanya simulasi", dikalibrasi data resmi 2025.

## Angka kunci (harus konsisten di semua bab)
- Sampah masuk TPA Benowo 2025: 1.623,95 ton/hari (DLH & Bappeda, 2026).
- Pembanding 2024: 1.536,74 ton/hari (Pemkot Surabaya, 2025).
- Kapasitas olah gasifikasi aktif: 1.000 ton/hari -> residu +/-624 ton/hari.
- Kebakaran landfill Blok 1B 19 Juli 2026, +/-900 m2, 8 unit damkar.
- Timbulan Surabaya 2024 (SIPSN): 660.946,82 ton/tahun atau +/-1.810,81 ton/hari.
- Pengurangan sampah 2024 DLH: 7,43% (49.090,68 ton) vs target Perwali 64/2018 35,29%.
- Komposisi: rumah tangga 85,2%; sisa makanan 55,5%; organik +/-60%.
- Prioritas isu: APKL 19 / USG 15 / Peringkat 1.

## Rencana prototipe (saran sesi sebelumnya)
- Opsi 1: mockup klikabel (cepat, kurang meyakinkan).
- Opsi 2 (rekomendasi): working MVP + simulator, ESP32/MQTT mock (skrip Python) + MQTT + backend + DB + dasbor alert WASPADA/KRITIS.
- Opsi 3: hardware nyata (load cell + ESP32), paling impresif tapi butuh alat/biaya.
- Scope minimal opsi 2: F-01 s.d. F-04 (input tonase otomatis+manual+foto, validasi rentang, dasbor residu harian, alert bertingkat). Tambahan bila waktu ada: F-09 laporan harian + verifikasi DLH, MP4, poin insentif, pengaduan, SIPPIN cukup mockup.
- Alur demo: petugas input tonase -> smart scale kirim data -> dasbor residu -> alert WASPADA lalu KRITIS -> DLH terima notifikasi.

## TODO / isu yang belum beres
- Konsistensi tabel timbulan: 1.536,74 (2024) vs 1.623,95 (2025) — pilih satu basis dan sebutkan sumbernya.
- Konsistensi narasi pembiayaan/validasi antar bab (finansial "perbaikan bukan kelebihan", dll).
- Angka Pokir Cepu dan dimensi prototipe 3,70 x 1,50; sensitivitas 1,3x.
- Asumsi biaya: sensor di 9 TPS3R, akses data jembatan timbang PT Sumber Organik, kapasitas 60, API SIPSN — perlu dipertegas.
- Laporan Modul 1 masih "Soon To Be".

## Stack
- Preferensi stack MVP belum final: Next.js (PWA) + Supabase + simulator MQTT vs FastAPI (Python) yang lebih ringan.
- Diputuskan: prototipe Opsi B — Wokwi ESP32+HX711 (firmware asli, MQTT broker.hivemq.com, topik `sigap-kel7-its/#`) + FastAPI + SQLite + dasbor HTML/JS di folder `prototype/`; narasi proposal 'satu nyata' perlu diubah jadi 'satu smart scale diemulasikan di Wokwi'.
- Proyek Wokwi resmi (`SIGAP_KEL7`): https://wokwi.com/projects/482322268047801345
- Repositori GitHub: https://github.com/oooryzaaa/SIGAP_PROYEK-SC.git

## Do Not
- Jangan hapus bagian lain saat menambah entri baru.
- Jangan catat info sesaat (isi bug, path sementara, percobaan gagal) ke file ini.
