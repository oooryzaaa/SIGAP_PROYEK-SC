# Perubahan teks dan tata letak proposal

Sumber: `Proposal_1_SC.docx` (tidak diubah). Keluaran: `Proposal_SIGAP_Sampah_Final.docx` dan `.pdf`. Spreadsheet acuan: `SMARTCITY KEL 7 - SURABAYA (31).xlsx`; nilai sel dan gambarnya identik dengan salinan di `docs/`.
Kode B/F/C/2D merujuk laporan fact-checker.

| No | Lokasi | Sebelum | Sesudah | Alasan / bukti |
|---|---|---|---|---|
| 1 | Bab 1 (tiga paragraf) | Kalimat terputus oleh section break setelah "sekitar", "organik lainnya)", dan "kelalaian" | Disambung dalam satu paragraf (teks tidak berubah) | Tata letak; sesuai paragraf pada Bab 1-3.pdf |
| 2 | Abstrak | “satu nyata, sisanya simulasi” | “satu perangkat teremulasi (Wokwi), sisanya simulasi” | Prototipe nyatanya emulasi Wokwi (prototype/README.md, docs/AGENTS.md; fact-checker C3) |
| 3 | 3.1 butir 4 | “satu nyata, sisanya simulasi” | “satu perangkat teremulasi (Wokwi), sisanya simulasi” | Prototipe nyatanya emulasi Wokwi (prototype/README.md, docs/AGENTS.md; fact-checker C3) |
| 4 | 5.1 | “satu nyata, sisanya simulasi”. Satu smart scale fisik skala mini mewakili | “satu perangkat teremulasi, sisanya simulasi”. Satu smart scale skala mini yang diemulasikan di Wokwi mewakili | Prototipe nyatanya emulasi Wokwi (prototype/README.md, docs/AGENTS.md; fact-checker C3) |
| 5 | 4.1.1 | satu smart scale fisik skala mini yang dibangun | satu smart scale skala mini yang diemulasikan di Wokwi (ESP32 + HX711 + load cell 5 kg) | Prototipe nyatanya emulasi Wokwi (prototype/README.md, docs/AGENTS.md; fact-checker C3) |
| 6 | 5.1 komponen 1 | Smart scale fisik. ESP32, HX711, dan load cell membaca bobot nyata dan mengirimkannya | Smart scale teremulasi. ESP32, HX711, dan load cell pada simulator Wokwi membaca bobot dari penggeser beban dan mengirimkannya | Prototipe nyatanya emulasi Wokwi (prototype/README.md, docs/AGENTS.md; fact-checker C3) |
| 7 | 5.2 alur demonstrasi | beban diletakkan di smart scale fisik | beban diatur pada smart scale di Wokwi | Prototipe nyatanya emulasi Wokwi (prototype/README.md, docs/AGENTS.md; fact-checker C3) |
| 8 | Bab 1 | (yang pada portal indikatif SIPSN tercatat berlabel tahun 2025 dengan proyeksi timbulan 2025 sebesar 667,87 ribu ton) | (Kepwali yang sama memproyeksikan timbulan 2025 sekitar 667,87 ribu ton) | Terverifikasi pada Kepwali 210/2025 hlm. 11-12; label portal SIPSN tidak dapat diverifikasi (F3) |
| 9 | Bab 1 | ±623,95 ton/hari (atau ±624 ton/hari) | 623,95 ton/hari | Bahasa: angka diulang dan didahului "sekitar" (fact-checker 2D) |
| 10 | Bab 1 | jauh di bawah target 35,29% dalam | jauh di bawah target tahun 2024 sebesar 35,29% dalam | Kepwali 210/2025: 35,29% adalah target tahun 2024 (F14) |
| 11 | Bab 1 | mencapai sekitar 60% (Pemerintah Kota Surabaya, 2023) | mencapai sekitar 60% dari sampah yang masuk ke TPA Benowo (Pemerintah Kota Surabaya, 2023) | Sumber surabaya.go.id berita 74939: basisnya sampah masuk TPA (F2) |
| 12 | Bab 1 | pada 19 Juli 2026 pukul 18.49–23.58 WIB | pada 19 Juli 2026 (dilaporkan pukul 18.49 WIB dan dinyatakan kondusif pukul 23.58 WIB) | Jawa Pos: 18.49 waktu laporan, 23.58 kondusif (F10) |
| 13 | Bab 1 | kepatuhannya tidak terpantau, pendekatan | kepatuhannya tidak terpantau; selain itu, pendekatan | Bahasa (2D) |
| 14 | Bab 2 pertanyaan 3 | residu tertimbun | residu tertimbun? | Tanda tanya hilang; ada di Bab 1-3.pdf |
| 15 | Judul Bab 4 | Ruang Batasan dan Lingkup | Batasan dan Ruang Lingkup | Salah susun kata (2D) |
| 16 | Judul 3.2 | Manfaat: | Manfaat | Titik dua pada judul (2D) |
| 17 | 3.2.3 | mencapai sekitar 60% dari total timbulan dengan komponen utama sisa makanan sebesar 55,5% | mencapai sekitar 60% dari sampah yang masuk ke TPA Benowo, dengan komponen utama timbulan berupa sisa makanan sebesar 55,5% | Basis 60% adalah sampah masuk TPA (F2) |
| 18 | 4.1.1 | Data dashboard | Data dasbor | Konsistensi istilah (2D) |
| 19 | 4.3.1 | Permen LHK No. 6 Tahun 2022 tersedia | Permen LHK No. 6 Tahun 2022 (Kementerian Lingkungan Hidup dan Kehutanan, 2022) tersedia | Disebut tanpa entri pustaka (B7) |
| 20 | 5.1 | dan Paket B (IoT di seluruh TPS). | dan Paket B (IoT di seluruh TPS) 3,42. | Spreadsheet (31), sheet 2.3 AHP dan WDM, sel E27 = 3.42 (C5) |
| 21 | 5.1 | (tidak ada) | Uji sensitivitas menunjukkan Paket C tidak lagi unggul bila bobot Biaya dikali 1,5 atau 2, atau bobot Kinerja dikali 0,5. | Spreadsheet (31), sheet 2.3, sel B35 (C6) |
| 22 | 5.1 komponen 2 | komposisi organik 55,5% | komposisi organik sekitar 60% (sisa makanan 55,5%) | Kode prototipe backend/history.py memakai organik 60% (C14) |
| 23 | 5.1 | setara angka target Perwali, | setara angka target Perwali untuk tahun 2024, | Kepwali 210/2025 (F14) |
| 24 | 5.3.1 | (tidak ada) | Spesifikasi konverter HX711 mengacu pada lembar data produsen (Avia Semiconductor, n.d.). | Entri pustaka tidak pernah disitasi (B6) |
| 25 | Caption Gambar 3 | Rangkaian smart scale prototipe (ESP32 + HX711 + load cell) | Purwarupa industrial dan rangkaian smart scale pada emulasi Wokwi (ESP32 + HX711 + load cell) | Prototipe nyatanya emulasi Wokwi (prototype/README.md, docs/AGENTS.md; fact-checker C3) |
| 26 | 5.3.2 | sesuai UU Pelindungan Data Pribadi. | sesuai UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi (Republik Indonesia, 2022). | Nomor UU dan sitasi (B7) |
| 27 | Judul 5.3.3 | Flowchart System | Flowchart Sistem | Bahasa (2D) |
| 28 | Bab 6 | Layar yang perlu ditampilkan: | Layar yang ditampilkan: | Kalimat catatan draf; layar kini sudah dimuat |
| 29 | Bab 1 | Tabel 1.1. | Tabel 1. | Standarisasi penomoran berurutan Tabel 1–Tabel 7 (C12) |
| 30 | Tabel 1 | Tabel 1.1 Perbandingan Hasil Penyaringan APKL dan Pemeringkatan USG Tiga Isu Kandidat Kota Surabaya | Tabel 1. Perbandingan hasil penyaringan APKL dan pemeringkatan USG tiga isu kandidat Kota Surabaya | Standarisasi penomoran berurutan Tabel 1–Tabel 7 (C12) |
| 31 | 5.1 | Tabel 1 | Tabel 3 | Standarisasi penomoran berurutan Tabel 1–Tabel 7 (C12) |
| 32 | Tabel 3 | Tabel 1. | Tabel 3. | Standarisasi penomoran berurutan Tabel 1–Tabel 7 (C12) |
| 33 | 5.2 | (Gambar 2) | (Gambar 1) | Urutan kronologis Gambar 1–Gambar 9 (C12) |
| 34 | 5.3 | Gambar 1. | Gambar 2. | Urutan kronologis Gambar 1–Gambar 9 (C12) |
| 35 | Caption Gambar 2 | Gambar 1. | Gambar 2. | Urutan kronologis Gambar 1–Gambar 9 (C12) |
| 36 | 5.3.1 | Tabel 2 membedakan perangkat keras untuk rancangan implementasi dan untuk prototipe. | Tabel 4 membedakan perangkat keras untuk rancangan implementasi dan untuk prototipe, sedangkan purwarupa industrial dan skema rangkaian emulasi Wokwi (ESP32 + HX711 + load cell) ditunjukkan pada Gambar 3. | Penomoran Tabel 4 dan rujukan kronologis Gambar 3 (C12) |
| 37 | Tabel 4 | Tabel 2. | Tabel 4. | Standarisasi penomoran berurutan Tabel 1–Tabel 7 (C12) |
| 38 | Caption Gambar 3 | Gambar 4. | Gambar 3. | Urutan kronologis Gambar 1–Gambar 9 (C12) |
| 39 | Tabel 5 | Tabel 3. | Tabel 5. | Standarisasi penomoran berurutan Tabel 1–Tabel 7 (C12) |
| 40 | 5.3.3 | Gambar 3 | Gambar 4 | Urutan kronologis Gambar 1–Gambar 9 (C12) |
| 41 | Caption Gambar 4 | Gambar 3. | Gambar 4. | Urutan kronologis Gambar 1–Gambar 9 (C12) |
| 42 | Caption Gambar 1 | Gambar 2. | Gambar 1. | Urutan kronologis Gambar 1–Gambar 9 (C12) |
| 43 | 5.4.4 | Prototipe dikembangkan lebih dulu sebagai bukti konsep dengan cakupan F-01 sampai F-04 yang berfungsi penuh, ditambah rekonsiliasi dan panel what-if. | Prototipe dikembangkan sebagai bukti konsep (PoC) yang telah menjalankan fitur F-01 hingga F-08 (termasuk modul Portal Layanan PoC), rekonsiliasi hulu–hilir, panel simulasi what-if, serta endpoint ekspor tiruan SIPSN dengan data sintetis terkalibrasi. | Menyelaraskan status PoC F-05 s.d. F-08 pada Portal Layanan PoC |
| 44 | 5.4.5 | Uji coba mengikuti kriteria verifikasi pada kebutuhan sistem: | Tabel 6 merangkum skenario uji beserta kriteria lulus berdasarkan kebutuhan sistem: | Menyebutkan Tabel 6 pada teks dan standarisasi nomor tabel (C12) |
| 45 | Tabel 6 | Tabel 4. | Tabel 6. | Standarisasi penomoran berurutan Tabel 1–Tabel 7 (C12) |
| 46 | 5.5.1 | Menyelesaikan prototipe dan video demonstrasi dengan cakupan F-01 sampai F-04, rekonsiliasi, dan panel what-if. | Menuntaskan validasi prototipe PoC (cakupan F-01 sampai F-08 pada Portal Layanan PoC, rekonsiliasi, panel what-if, serta ekspor tiruan SIPSN berbasis data sintetis terkalibrasi) bersama DLH sebelum uji lapangan. | Menyelaraskan rencana jangka pendek dengan cakupan PoC F-01 s.d. F-08 yang sudah berjalan |
| 47 | 5.5.1 | Melakukan survei lapangan untuk memverifikasi asumsi timbangan TPS3R, cakupan 4G, dan akses data jembatan timbang. | Melakukan survei lapangan ke 9 TPS3R dan TPA Benowo untuk memverifikasi kondisi timbangan, cakupan 4G, dan akses data jembatan timbang. | Menegaskan fokus survei lapangan 9 TPS3R dan verifikasi akses jembatan timbang |
| 48 | Bab 6 | PWA petugas TPS: input tonase dengan tombol besar, pilihan kategori, dan foto bukti (maksimal 3 klik). | PWA petugas TPS (Gambar 5): antarmuka ponsel untuk input tonase maksimal 3 klik dengan tombol kategori besar, foto bukti, dan umpan balik validasi. | Penyelarasan deskripsi Bab 6 dengan Gambar 5 |
| 49 | Bab 6 | Dasbor DLH: grafik tonase masuk terhadap kapasitas 1.000 ton per hari, residu harian, dan status peringatan. | Dasbor Ringkasan, Peta 31 Kecamatan, dan Smart Scale 3D (Gambar 6): grafik tonase masuk harian terhadap kapasitas 1.000 ton/hari, peta sebaran titik timbang 31 kecamatan Surabaya, serta model Smart Scale 3D. | Penyelarasan deskripsi Bab 6 dengan Gambar 6 |
| 50 | Bab 6 | Notifikasi WASPADA dan KRITIS di dasbor serta di Telegram. | Status Kritis, Peringatan Dini, Beranda, dan Autentikasi (Gambar 7): tampilan status KRITIS dan peringatan WASPADA/KRITIS di dasbor (integrasi notifikasi Telegram tersedia opsional melalui bot webhook), bersama halaman beranda dan masuk portal. | Penyelarasan deskripsi Bab 6 dengan Gambar 7 tanpa mengklaim tangkapan layar Telegram |
| 51 | Bab 6 | Panel rekonsiliasi hulu–hilir dan panel what-if pengurangan di sumber. | Rekonsiliasi Hulu–Hilir dan Simulasi What-If (Gambar 8): perbandingan selisih tonase hulu–TPA selama 30 hari serta simulasi interaktif target pengurangan Perwali 35,29% hingga titik impas 38,4%. | Penyelarasan deskripsi Bab 6 dengan Gambar 8 |
| 52 | Bab 6 | Halaman admin pengaturan ambang dan mode pengamatan. | Pengaturan Admin, Ekspor SIPSN, dan Portal Layanan Publik (Gambar 9): konfigurasi ambang kritis, toleransi selisih, mode pengamatan, dan unduhan JSON SIPSN, bersama Portal Layanan Publik untuk KPI kelurahan, poin insentif, dan aduan warga. | Penyelarasan deskripsi Bab 6 dengan Gambar 9 |
| 53 | Tabel 7 | Tabel 5. | Tabel 7. | Standarisasi penomoran berurutan Tabel 1–Tabel 7 (C12) |
| 54 | 4.2.3 | [Durasi di atas adalah usulan awal kelompok dan dapat disesuaikan.] | (dihapus) | Catatan draf tertinggal (C2) |
| 55 | 5.3.1 | [Lengkapi estimasi harga per komponen dari e-katalog atau marketplace saat survei.] | (dihapus) | Catatan draf tertinggal; harga komponen belum ada dan tidak dikarang (C2) |
| 56 | Placeholder gambar | [Gambar 1. Sisipkan diagram arsitektur empat lapis (PNG dari Modul 2.4)] | (diganti gambar) | Diisi diagram/tangkapan layar; draf dihapus (C1) |
| 57 | Placeholder gambar | [Gambar 4. Sisipkan foto rangkaian smart scale prototipe] | (diganti gambar) | Diisi diagram/tangkapan layar; draf dihapus (C1) |
| 58 | Placeholder gambar | [Gambar 3. Sisipkan flowchart sistem buatan kelompok] | (diganti gambar) | Diisi diagram/tangkapan layar; draf dihapus (C1) |
| 59 | Placeholder gambar | [Gambar 2. Sisipkan DFD dari Modul 3.1] | (diganti gambar) | Diisi diagram/tangkapan layar; draf dihapus (C1) |
| 60 | Placeholder gambar | [Gambar 5–9. Sisipkan tangkapan layar mockup/prototipe] | (diganti gambar) | Diisi diagram/tangkapan layar; draf dihapus (C1) |
| 61 | Sampul | Judul, "Disusun Oleh :", tiga nama + NRP, logo, departemen | Sampul desain baru dengan isi sama, ditambah label "Proposal Proyek Smart City", "Kelompok 7", kelas, tiga kata kunci fitur, truk sampah 3D + TPA Benowo, dan foto asli 3 anggota Kelompok 7 | Permintaan pemilik; identitas dari Bab 1-3.pdf, foto/, dan README.md |
| 62 | Daftar Isi | Daftar isi manual/blok lama (nomor halaman salah, entri "a. Tujuan" tidak cocok) | Daftar isi otomatis dengan nomor halaman nyata | C11 |
| 63 | Daftar Gambar | Daftar manual 4 gambar + "Gambar 5–9" tanpa halaman | Daftar otomatis dengan nomor halaman | Permintaan pemilik |
| 64 | Daftar Tabel | (tidak ada) | Ditambahkan setelah Daftar Gambar | Permintaan pemilik (C12) |
| 65 | 4.2.3 | 3 tabel terpisah tanpa nomor (Fase Pengembangan, Implementasi, Evaluasi) | Digabung menjadi Tabel 2 (Fase \| Bulan \| Kegiatan \| Keluaran) selama 9 bulan | Konsistensi penomoran Tabel 1–7 dan sinkronisasi roadmap presentasi (C12) |
| 66 | 4.3.2 | (tidak ada) | Subbab 4.3.2 Keterbatasan Penelitian dengan 3 butir keterbatasan PoC, survei fisik, dan model what-if | Melengkapi pasangan judul Bab 4.3 Asumsi dan Keterbatasan Penelitian (C13) |
| 67 | Tabel 3, baris 5 kolom 4 | Berfungsi bila waktu cukup, minimal mockup | Berfungsi (Portal Layanan PoC) | Fitur F-05 s.d. F-08 telah diimplementasikan pada Portal Layanan PoC (layanan.html) |
| 68 | Tabel 3, baris 6 kolom 4 | Mockup | Berfungsi (Portal Layanan PoC) | Fitur F-05 s.d. F-08 telah diimplementasikan pada Portal Layanan PoC (layanan.html) |
| 69 | Tabel 3, baris 7 kolom 4 | Mockup | Berfungsi (Portal Layanan PoC) | Fitur F-05 s.d. F-08 telah diimplementasikan pada Portal Layanan PoC (layanan.html) |
| 70 | Tabel 3, baris 8 kolom 4 | Mockup | Berfungsi (Portal Layanan PoC) | Fitur F-05 s.d. F-08 telah diimplementasikan pada Portal Layanan PoC (layanan.html) |
| 71 | Tabel 4, baris 1 kolom 3 | ESP32 DevKit | ESP32 DevKit (emulasi Wokwi) | Spesifikasi emulasi Wokwi (firmware/wokwi/diagram.json); fact-checker C3 |
| 72 | Tabel 4, baris 2 kolom 3 | HX711 | HX711 (emulasi Wokwi) | Spesifikasi emulasi Wokwi (firmware/wokwi/diagram.json); fact-checker C3 |
| 73 | Tabel 4, baris 3 kolom 3 | Load cell batang 5–20 kg | Load cell 5 kg (emulasi Wokwi) | Spesifikasi emulasi Wokwi (firmware/wokwi/diagram.json); fact-checker C3 |
| 74 | Tabel 4, baris 4 kolom 3 | Wi-Fi bawaan ESP32 | Wi-Fi virtual Wokwi (ESP32) | Spesifikasi emulasi Wokwi (firmware/wokwi/diagram.json); fact-checker C3 |
| 75 | Tabel 4, baris 5 kolom 3 | USB 5V | Tidak ada (disimulasikan) | Spesifikasi emulasi Wokwi (firmware/wokwi/diagram.json); fact-checker C3 |
| 76 | 5.3.2 | (tidak ada) | Kalimat pengantar yang merujuk Tabel 5 | Setiap tabel dirujuk eksplisit di teks |
| 77 | Tabel 5, baris 2 kolom 2 | Skrip Python yang mem-publish MQTT | Skrip Python yang mem-publish MQTT (alternatif HTTP) | Disesuaikan dengan kode prototipe (fact-checker C4) |
| 78 | Tabel 5, baris 2 kolom 3 | Membangkitkan data 8 TPS3R, jembatan timbang TPA, dan TPS manual; mode replay 30 hari | Membangkitkan data 8 TPS3R dan jembatan timbang TPA; data TPS manual dan mode replay 30 hari dijalankan backend | Disesuaikan dengan kode prototipe (fact-checker C4) |
| 79 | Tabel 5, baris 3 kolom 2 | MQTT (Mosquitto atau HiveMQ Cloud), QoS 1 | MQTT, broker publik HiveMQ (broker.hivemq.com); QoS 0 pada firmware, QoS 1 pada simulator dan subscriber | Disesuaikan dengan kode prototipe (fact-checker C4) |
| 80 | Tabel 5, baris 3 kolom 3 | Menerima telemetri perangkat tanpa kehilangan pesan | Menerima telemetri perangkat | Disesuaikan dengan kode prototipe (fact-checker C4) |
| 81 | Tabel 5, baris 4 kolom 2 | Supabase (PostgreSQL + Realtime) atau FastAPI + PostgreSQL | FastAPI + SQLite | Disesuaikan dengan kode prototipe (fact-checker C4) |
| 82 | Tabel 5, baris 5 kolom 2 | Progressive Web App (Next.js) | Progressive Web App (HTML, CSS, JavaScript) | Disesuaikan dengan kode prototipe (fact-checker C4) |
| 83 | Tabel 5, baris 6 kolom 2 | Next.js dengan pustaka grafik | HTML, CSS, dan JavaScript | Disesuaikan dengan kode prototipe (fact-checker C4) |
| 84 | Tabel 5, baris 7 kolom 2 | Bot Telegram dan email | Bot Telegram (opsional, diatur lewat variabel lingkungan); email belum diimplementasikan | Disesuaikan dengan kode prototipe (fact-checker C4) |
| 85 | Tabel 6, baris 1 kolom 2 | Input satu hari penuh di minimal 3 titik (pada PoC: 1 smart scale fisik + titik simulasi + input manual) | Input satu hari penuh di minimal 3 titik (pada PoC: 1 smart scale teremulasi di Wokwi + titik simulasi + input manual) | Prototipe nyatanya emulasi Wokwi (prototype/README.md, docs/AGENTS.md; fact-checker C3) |
| 86 | Bab 6 | Satu caption "Gambar 5–9. Tangkapan layar mockup dan prototipe" | Lima caption: Gambar 5. PWA petugas TPS (tampilan ponsel): form input dengan foto bukti (kiri) dan hasil validasi tercatat (kanan); Gambar 6. Dasbor DLH (tampilan laptop): ringkasan tonase harian, peta 31 kecamatan Surabaya, dan Smart Scale 3D; Gambar 7. Status Kritis serta peringatan WASPADA dan KRITIS di dasbor, bersama halaman beranda dan autentikasi SIGAP (tampilan laptop); Gambar 8. Panel rekonsiliasi hulu–hilir 30 hari (atas) dan panel simulasi what-if target Perwali 35,29% (bawah, tampilan laptop); Gambar 9. Halaman admin pengaturan ambang dan ekspor SIPSN (atas) serta Portal Layanan Publik KPI dan aduan warga (bawah, tampilan laptop) | Satu gambar per layar, mengikuti urutan daftar layar; data pada layar adalah data sintetis replay "Hari kritis" |
| 87 | Bab 6 | (tidak ada) | Data pada tangkapan layar adalah data sintetis (mode replay skenario kritis), bukan data operasional DLH. | Batasan data PoC (4.1.1) |
| 88 | Bab 7 | (tidak ada) | Kalimat pengantar yang merujuk Tabel 7 | Setiap tabel dirujuk eksplisit di teks |
| 89 | Daftar Pustaka | (Format APA) | (dihapus) | Catatan draf (2D) |
| 90 | Daftar Pustaka (entri lama) | Avia Semiconductor. (n.d.). HX711: 24-bit analog-to-digital converter (ADC) for weigh scales [Datasheet]. | Diganti daftar di baris berikut | B1, B2, B3, B5, B8 |
| 91 | Daftar Pustaka (entri lama) | Badan Pusat Statistik Kota Surabaya. (2025). Kota Surabaya dalam Angka 2025. BPS Kota Surabaya. | Diganti daftar di baris berikut | B1, B2, B3, B5, B8 |
| 92 | Daftar Pustaka (entri lama) | Dinas Lingkungan Hidup & Bappeda Kota Surabaya. (2026). Laporan Evaluasi Kinerja Pengelolaan Sampah Kota Surabaya Tahun 2025. Pemerintah Kota Surabaya. | Diganti daftar di baris berikut | B1, B2, B3, B5, B8 |
| 93 | Daftar Pustaka (entri lama) | Kementerian Lingkungan Hidup. (2025). Data timbulan sampah Kota Surabaya. Sistem Informasi Pengelolaan Sampah Nasional (SIPSN). https://sampahnasional.kemenlh.go.id/portal-indikatif/data/timbulan-sampah | Diganti daftar di baris berikut | B1, B2, B3, B5, B8 |
| 94 | Daftar Pustaka (entri lama) | Kompas.com. (2026, Juli 20). Kebakaran landfill TPA Benowo Surabaya seluas 900 meter persegi. Kompas.com. | Diganti daftar di baris berikut | B1, B2, B3, B5, B8 |
| 95 | Daftar Pustaka (entri lama) | Pemerintah Kota Surabaya. (2014). Peraturan Daerah Kota Surabaya Nomor 5 Tahun 2014 tentang Pengelolaan Sampah dan Kebersihan di Kota Surabaya. Lembaran Daerah Kota Surabaya Tahun 2014 Nomor 5. | Diganti daftar di baris berikut | B1, B2, B3, B5, B8 |
| 96 | Daftar Pustaka (entri lama) | Pemerintah Kota Surabaya. (2018). Peraturan Wali Kota Surabaya Nomor 64 Tahun 2018 tentang Kebijakan dan Strategi Daerah dalam Pengelolaan Sampah Rumah Tangga dan Sampah Sejenis Sampah Rumah Tangga. Berita Daerah Kota Surabaya Tahun 2018 Nomor 65. | Diganti daftar di baris berikut | B1, B2, B3, B5, B8 |
| 97 | Daftar Pustaka (entri lama) | Pemerintah Kota Surabaya. (2025). Keputusan Wali Kota Surabaya Nomor 100.3.3.3/210/436.1.2/2025 tentang Capaian Pengelolaan Sampah Rumah Tangga dan Sampah Sejenis Sampah Rumah Tangga Kota Surabaya Tahun 2024. JDIH Kota Surabaya. https://jdih.surabaya.go.id | Diganti daftar di baris berikut | B1, B2, B3, B5, B8 |
| 98 | Daftar Pustaka (baru) | - | Andina, E. (2019). Analisis perilaku pemilahan sampah di Kota Surabaya. Aspirasi: Jurnal Masalah-Masalah Sosial, 10(2), 119–138. https://doi.org/10.46807/aspirasi.v10i2.1424 | Basis Bab 1-3.pdf (terverifikasi fact-checker); Avia, Permen LHK, UU 27/2022 ditambahkan (B6, B7) |
| 99 | Daftar Pustaka (baru) | - | Avia Semiconductor. (n.d.). HX711: 24-bit analog-to-digital converter (ADC) for weigh scales [Datasheet]. | Basis Bab 1-3.pdf (terverifikasi fact-checker); Avia, Permen LHK, UU 27/2022 ditambahkan (B6, B7) |
| 100 | Daftar Pustaka (baru) | - | Badan Pusat Statistik Kota Surabaya. (2026). Kota Surabaya dalam angka 2026. https://surabayakota.bps.go.id | Basis Bab 1-3.pdf (terverifikasi fact-checker); Avia, Permen LHK, UU 27/2022 ditambahkan (B6, B7) |
| 101 | Daftar Pustaka (baru) | - | Dinas Lingkungan Hidup & Badan Perencanaan Pembangunan Daerah Kota Surabaya. (2026). Data tonase sampah masuk TPA Benowo Tahun 2025 (Tabel 3.19) [Tabel dokumen perencanaan dan evaluasi daerah]. Pemerintah Kota Surabaya. | Basis Bab 1-3.pdf (terverifikasi fact-checker); Avia, Permen LHK, UU 27/2022 ditambahkan (B6, B7) |
| 102 | Daftar Pustaka (baru) | - | Jawa Pos. (2026, 20 Juli). TPA Benowo Surabaya terbakar hebat usai laga Persebaya di GBT, diduga akibat flare. https://www.jawapos.com/surabaya-raya/2607200147/tpa-benowo-surabaya-terbakar-hebat-usai-laga-persebaya-di-gbt-diduga-akibat-flare | Basis Bab 1-3.pdf (terverifikasi fact-checker); Avia, Permen LHK, UU 27/2022 ditambahkan (B6, B7) |
| 103 | Daftar Pustaka (baru) | - | Kementerian Lingkungan Hidup. (2025). Data timbulan sampah Kota Surabaya. Sistem Informasi Pengelolaan Sampah Nasional (SIPSN). https://sampahnasional.kemenlh.go.id/portal-indikatif/data/timbulan-sampah | Basis Bab 1-3.pdf (terverifikasi fact-checker); Avia, Permen LHK, UU 27/2022 ditambahkan (B6, B7) |
| 104 | Daftar Pustaka (baru) | - | Kementerian Lingkungan Hidup dan Kehutanan. (2022). Peraturan Menteri Lingkungan Hidup dan Kehutanan Nomor 6 Tahun 2022 tentang Sistem Informasi Pengelolaan Sampah Nasional. https://simba.menlhk.go.id/portal/uploads/dokumen/1660532566_2022pmlhk006.pdf | Basis Bab 1-3.pdf (terverifikasi fact-checker); Avia, Permen LHK, UU 27/2022 ditambahkan (B6, B7) |
| 105 | Daftar Pustaka (baru) | - | Pemerintah Kota Surabaya. (2014). Peraturan Daerah Kota Surabaya Nomor 5 Tahun 2014 tentang Pengelolaan Sampah dan Kebersihan di Kota Surabaya. JDIH Kota Surabaya. https://jdih.surabaya.go.id/uploads/peraturan/perda_730.pdf | Basis Bab 1-3.pdf (terverifikasi fact-checker); Avia, Permen LHK, UU 27/2022 ditambahkan (B6, B7) |
| 106 | Daftar Pustaka (baru) | - | Pemerintah Kota Surabaya. (2018). Peraturan Wali Kota Surabaya Nomor 64 Tahun 2018 tentang Kebijakan dan Strategi Pengelolaan Sampah Rumah Tangga dan Sampah Sejenis Sampah Rumah Tangga. JDIH Kota Surabaya. https://jdih.surabaya.go.id | Basis Bab 1-3.pdf (terverifikasi fact-checker); Avia, Permen LHK, UU 27/2022 ditambahkan (B6, B7) |
| 107 | Daftar Pustaka (baru) | - | Pemerintah Kota Surabaya. (2023, 6 Juli). Volume sampah harian di Surabaya 60 persen didominasi organik. https://www.surabaya.go.id/id/berita/74939/volume-sampah-harian-di-surabaya-60-persen-didominasi-organik | Basis Bab 1-3.pdf (terverifikasi fact-checker); Avia, Permen LHK, UU 27/2022 ditambahkan (B6, B7) |
| 108 | Daftar Pustaka (baru) | - | Pemerintah Kota Surabaya. (2025). Keputusan Wali Kota Surabaya Nomor 100.3.3.3/210/436.1.2/2025 tentang Peta Jalan (Roadmap) Rencana Aksi Akselerasi Penuntasan Pengelolaan Sampah Kota Surabaya Tahun 2025–2026. JDIH Kota Surabaya. https://jdih.surabaya.go.id/uploads/peraturan/2025kepwali3578100-3-3-3-210-436-1-2-2025.pdf | Basis Bab 1-3.pdf (terverifikasi fact-checker); Avia, Permen LHK, UU 27/2022 ditambahkan (B6, B7) |
| 109 | Daftar Pustaka (baru) | - | Republik Indonesia. (2017). Peraturan Presiden Nomor 97 Tahun 2017 tentang Kebijakan dan Strategi Nasional Pengelolaan Sampah Rumah Tangga dan Sampah Sejenis Sampah Rumah Tangga. JDIH BPK RI. https://peraturan.bpk.go.id/Details/73225/perpres-no-97-tahun-2017 | Basis Bab 1-3.pdf (terverifikasi fact-checker); Avia, Permen LHK, UU 27/2022 ditambahkan (B6, B7) |
| 110 | Daftar Pustaka (baru) | - | Republik Indonesia. (2022). Undang-Undang Nomor 27 Tahun 2022 tentang Pelindungan Data Pribadi. JDIH BPK RI. https://peraturan.bpk.go.id/Details/229798/uu-no-27-tahun-2022 | Basis Bab 1-3.pdf (terverifikasi fact-checker); Avia, Permen LHK, UU 27/2022 ditambahkan (B6, B7) |
| 111 | Daftar Pustaka (baru) | - | Sosunova, I., & Porras, J. (2022). IoT-enabled smart waste management systems for smart cities: A systematic review. IEEE Access, 10, 73326–73363. https://doi.org/10.1109/ACCESS.2022.3188308 | Basis Bab 1-3.pdf (terverifikasi fact-checker); Avia, Permen LHK, UU 27/2022 ditambahkan (B6, B7) |
| 112 | Daftar Pustaka (baru) | - | Wibisono, H., Firdausi, F., & Kusuma, M. E. (2020). Municipal solid waste management in small and metropolitan cities in Indonesia: A review of Surabaya and Mojokerto. IOP Conference Series: Earth and Environmental Science, 447(1), 012050. https://doi.org/10.1088/1755-1315/447/1/012050 | Basis Bab 1-3.pdf (terverifikasi fact-checker); Avia, Permen LHK, UU 27/2022 ditambahkan (B6, B7) |
| 113 | Seluruh dokumen | Ukuran Letter, format campuran | A4, margin 2,5 cm, gaya judul/isi/tabel/caption seragam, header dan footer tema SIGAP | Permintaan pemilik |
| 114 | Seluruh dokumen | Spasi ganda pada judul 5.2, 5.4.x, 5.5.x; "4.1 Batasan Sistem" bergaya Heading 1 | Spasi dirapikan; 4.1 menjadi Heading 2 | C/2D, konsistensi hierarki |
| 115 | Istilah asing | Tegak | Sebagian dimiringkan pada paragraf isi | 2D |

## Perlu keputusan tim (tidak diubah)

| ID | Hal | Mengapa belum diubah |
|---|---|---|
| F1 | "9 TPS3R aktif" | Kepwali menyebut 12 unit fasilitas 3R (9 bernama TPS 3R). Spreadsheet (31) sheet 2.3 sel G20 tetap menulis 9 (detik.com/DLH). Status aktif 2026 belum terverifikasi. |
| F3 | Klaim label tahun 2025 pada portal SIPSN dihapus dari kalimat 667,87 ribu ton | Kembalikan hanya bila tim punya tangkapan layar portal SIPSN. |
| F4 | PSEL Pakal 2.000 ton/hari, konstruksi akhir 2026 | Sumber terbuka menyebut sekitar 1.000-1.100 ton/hari dan jadwal belum pasti. Cek sebelum dikirim. |
| F5 | "sanksi Pasal 41 dan 43 belum menyasar kelalaian memilah" / "belum disertai sanksi spesifik" | Pasal 35-37 membuka disinsentif; tim memutuskan apakah ditambah kalimat. |
| F6 | Tiga kategori sampah vs Perda Pasal 15 (minimal 5 jenis) | Keputusan rancangan. |
| F7 | Pirolisis uji coba sejak Januari 2026 tanpa sitasi | Tambah sitasi bila disetujui (kabarbaik.co). |
| F8 | Klaim yang disandarkan pada Wibisono et al. (2020) | Isi artikel lengkap belum dibaca. |
| F11 | Pengurangan 0,32% (SIPSN 2025) | Tidak terverifikasi. |
| F12/B4 | 1.623,95 ton/hari dan judul dokumen Tabel 3.19 | Spreadsheet (31) sheet 1.3 AKPL+USG sel F17 menyebut "Tabel 3.19 (DLH & Bappeda, 2026)", tetapi dokumen aslinya belum diperiksa. Lampirkan tabelnya. |
| F13 | "kesenjangan terus melebar" | Hanya dua titik data. |
| C9 | Tabel 6 F-01 (<=5 detik) vs keterlambatan <=5 menit | Target dari spreadsheet; tim menegaskan. |
| C10 | Kalibrasi ambang "WASPADA/KRITIS" vs hanya KRITIS | Keputusan rancangan. |
| Harga komponen | Belum ada | Catatan draf dihapus; harga tidak dikarang sebelum survei lapangan. |
| N-03, F-08 | N-03 dan persisten backend penuh F-08 pada versi produksi | Portal Layanan PoC telah menjalankan F-05 s.d. F-08 di antarmuka web; versi produksi tetap memerlukan integrasi basis data penuh dan uji kapasitas 1.500 pengguna. |
| 5.1 simulator | Teks menyebut variasi hari kerja/akhir pekan dan hujan | Ada di replay backend, bukan di simulator.py. |
