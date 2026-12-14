# Naskah Dubbing Video Tugas Akhir — SIGAP Sampah (Kelompok 7)

> **Syarat Brief:** Video 5–10 menit, simulasi berjalan + penjelasan alat + UI/UX + aplikasi, **WAJIB Dubbing tim sendiri**.
> **Cara Pakai:** Putar `Demo_SIGAP_TA_GuideAI.mp4` untuk dengar tempo & lihat transisi zoom-in/zoom-out, lalu rekam suara asli kalian dan timpa di atas `Demo_SIGAP_TA_NoVoice.mp4` (BGM saja, tanpa suara AI).
> **Total Durasi Final:** **8 menit 01 detik**

## 01 · LATAR BELAKANG MASALAH — Krisis Kapasitas TPA Benowo Surabaya
- **Pembicara:** **Oryza** | **Timestamp:** `00:00 – 00:57` (56.7 dtk)

> Surabaya berpenduduk tiga juta jiwa, namun hingga tahun 2032 seluruh sampah kota hanya bertumpu pada satu tempat pemrosesan akhir aktif, yaitu TPA Benowo. Pada tahun 2021, pemerintah meresmikan fasilitas pengolahan sampah menjadi energi listrik dengan kapasitas gasifikasi seribu ton per hari. Namun pada tahun 2025, sampah yang masuk sudah mencapai 1.624 ton setiap hari, naik 5,7 persen dibanding tahun sebelumnya. Artinya, sekitar 624 ton residu atau 38,4 persen sampah terus menumpuk di zona landfill setiap hari. Di sisi hulu, pengurangan sampah baru mencapai 7,43 persen, jauh di bawah target Perwali 64 tahun 2018 sebesar 35,29 persen. Risiko penumpukan ini nyata, termasuk insiden kebakaran Blok 1B seluas 900 meter persegi pada Juli 2026.

## 02 · SOLUSI & ARSITEKTUR 4 LAPIS — SIGAP Sampah Berbasis IoT Hibrida
- **Pembicara:** **Oryza** | **Timestamp:** `00:57 – 01:44` (46.5 dtk)

> Untuk menjawab akar masalah hilir dan hulu tanpa membebani APBD, kami merancang SIGAP Sampah, sistem pemantauan tonase aktual harian dan peringatan dini kapasitas TPA Benowo. Berdasarkan analisis AHP dan WDM, kami memilih arsitektur IoT Hibrida dengan skor tertinggi 3,76. Sistem ini terdiri dari empat lapisan: perangkat lapangan berupa Smart Scale IoT di 9 TPS3R utama, integrasi jembatan timbang TPA, serta aplikasi PWA ringan bagi ratusan TPS kecil. Data dikirim melalui jaringan 4G LTE menggunakan protokol MQTT dengan ring buffer offline menuju Cloud Jakarta yang patuh UU PDP 27 tahun 2022, lalu diolah menjadi peringatan dini berlatensi di bawah lima menit bagi DLH Kota Surabaya.

## 03 · BERANDA & TRANSPARANSI BEBAN TPA — Visualisasi Aliran Sampah Kota Surabaya
- **Pembicara:** **Erlinda** | **Timestamp:** `01:44 – 02:12` (27.2 dtk)

> Sekarang mari kita lihat langsung prototipe web SIGAP Sampah yang telah berjalan. Pada halaman beranda publik, masyarakat dan pemangku kepentingan dapat melihat kondisi beban TPA Benowo secara terbuka. Grafik aliran Sankey menampilkan perbandingan nyata antara sampah yang masuk 1.624 ton per hari, kapasitas olah gasifikasi PSEL sebesar seribu ton per hari, dan selisih residu 624 ton per hari yang masih menumpuk di landfill. Desain antarmuka ini dibuat bersih dan informatif agar persoalan sampah kota mudah dipahami oleh pemerintah, kader lingkungan, maupun warga Surabaya.

## 04 · PENJELASAN ALAT SMART SCALE 3D — Arsitektur Modular ESP32, HX711 & Casing IP65
- **Pembicara:** **Erlinda** | **Timestamp:** `02:12 – 02:57` (44.2 dtk)

> Inti pengumpulan data otomatis kami adalah perangkat keras Smart Scale modular yang dipasang di 9 TPS3R utama. Pada tampilan tiga dimensi interaktif di dasbor, petugas dapat memutar sudut pandang dari isometrik, depan, samping, hingga atas. Saat tombol Bongkar ditekan, terlihat susunan komponen internalnya secara jelas: dek timbang dengan empat sensor load cell, modul penguat ADC 24-bit HX711, mikrokontroler ESP32, layar OLED SSD1306, serta empat tombol fisik untuk memilih kategori organik, anorganik, residu, dan kirim. Seluruh elektronik dilindungi casing IP65 tahan air dan debu, dilengkapi panel surya, baterai cadangan, heartbeat 15 detik, serta ring buffer lokal agar data tetap aman saat sinyal terputus. Pada simulasi Wokwi, timbangan memakai skala 1 banding 100 dan mengirim data real-time melalui broker MQTT.

## 05 · LOGIN & PWA PETUGAS (≤ 3 KLIK) — Pencatatan Lapangan Cepat & Offline-First
- **Pembicara:** **Erlinda** | **Timestamp:** `02:57 – 03:33` (35.1 dtk)

> Untuk ratusan TPS kecil yang belum memakai timbangan sensor, kami menyediakan Progressive Web App berukuran di bawah 30 megabita. Setelah masuk dengan autentikasi sesi terenkripsi scrypt dan cookie HttpOnly, petugas lapangan dapat mencatat setoran hanya dalam maksimal tiga klik. Pertama, pilih titik TPS dan ikon kategori sampah: organik, anorganik, atau residu. Kedua, masukkan berat timbangan misalnya 180 kilogram dan ambil foto bukti wajib untuk mencegah input fiktif. Ketiga, tekan tombol Kirim Setoran. Sistem langsung memvalidasi rentang berat secara otomatis, menyimpan secara lokal bila offline, dan menyinkronkan data ke dasbor DLH begitu sinyal kembali tersedia.

## 06 · DASBOR EKSEKUTIF DLH — Peringatan Dini WASPADA & KRITIS
- **Pembicara:** **Erlinda** | **Timestamp:** `03:33 – 04:09` (35.1 dtk)

> Seluruh kiriman dari Smart Scale IoT, PWA petugas, dan jembatan timbang TPA langsung bermuara di Dasbor Eksekutif DLH. Di bagian atas tampil ringkasan real-time: tonase masuk hari ini, proyeksi akhir hari, serta proyeksi penumpukan residu. Panel peringatan di sisi kanan otomatis memicu status WASPADA bila proyeksi melampaui rata-rata 30 hari, dan status KRITIS ketika proyeksi residu melewati ambang batas DLH. Di bawahnya, pimpinan DLH dapat membaca grafik tren harian selama 30 hari, komposisi sampah organik, anorganik, dan residu, rata-rata bulanan, daftar 5 titik pengirim terbesar, serta riwayat setoran terbaru yang dapat difilter menurut sumber sensor, manual, maupun TPA.

## 07 · PETA 31 KECAMATAN & 21 TITIK — Pemantauan Spasial Beban Wilayah Surabaya
- **Pembicara:** **Erlinda** | **Timestamp:** `04:09 – 04:32` (22.3 dtk)

> Pada menu Titik, DLH dapat memantau peta interaktif yang mencakup 31 kecamatan di Kota Surabaya beserta 21 titik timbang aktif yang terdiri dari 9 TPS3R Smart Scale dan 12 klaster TPS. Gradasi warna choropleth menunjukkan tingkat beban sampah di tiap kecamatan, sehingga DLH dapat segera melihat wilayah mana yang mengirim residu paling tinggi. Saat pin diklik, muncul rincian status perangkat, mode pencatatan, dan tonase harian dari titik tersebut.

## 08 · AUDIT REKONSILIASI HULU–HILIR ±5% — Deteksi Otomatis Anomali Selisih Tonase
- **Pembicara:** **Fika** | **Timestamp:** `04:32 – 05:11` (38.9 dtk)

> Keunggulan utama SIGAP Sampah dalam menjaga integritas data adalah modul Pencocokan atau Rekonsiliasi Hulu ke Hilir. Setiap hari, sistem membandingkan total catatan tonase dari hulu dengan angka resmi jembatan timbang TPA Benowo menggunakan batas toleransi plus minus lima persen. Pada data simulasi 30 hari ini, 29 hari tercatat cocok, sementara satu hari pada 29 November menunjukkan selisih anomali minus 12 persen atau sekitar 185 ton. Sistem langsung menandai hari tersebut dengan warna merah dan menyertakan tabel angka harian agar DLH dapat mengaudit indikasi salah timbang atau kebocoran rute secara cepat.

## 09 · SIMULASI KEBIJAKAN WHAT-IF — Uji Target Perwali 35,29% hingga Titik Impas
- **Pembicara:** **Fika** | **Timestamp:** `05:11 – 05:54` (42.3 dtk)

> Selain pemantauan harian, dasbor juga menyediakan modul Simulasi What-If untuk mendukung perumusan kebijakan berbasis data. Dengan menggeser persentase pengurangan sampah di sumber, DLH dapat melihat dampaknya secara seketika. Pada kondisi sekarang tanpa tambahan pemilahan, residu masih menumpuk lebih dari 600 ton per hari. Ketika slider diarahkan ke target Perwali 64 tahun 2018 sebesar 35,29 persen, penumpukan residu turun drastis menjadi hanya 51 ton per hari. Bahkan bila pemilahan hulu mencapai 38,4 persen, Surabaya mencapai titik impas nol residu di landfill karena seluruh sampah masuk tertangani oleh kapasitas olah seribu ton per hari.

## 10 · PENGATURAN AMBANG & EKSPOR SIPSN — Kalibrasi Mode Pengamatan & Interoperabilitas KLH
- **Pembicara:** **Fika** | **Timestamp:** `05:54 – 06:29` (34.3 dtk)

> Pada menu Pengaturan, admin DLH memiliki kendali penuh untuk mengkalibrasi ambang kritis residu dan batas toleransi rekonsiliasi. Tersedia pula fitur Mode Pengamatan selama satu hingga dua bulan awal agar tim dapat menguji kalibrasi alarm tanpa mengirim notifikasi palsu. Untuk pelaporan nasional ke Kementerian Lingkungan Hidup, petugas tidak perlu lagi mengetik ulang data secara manual. Cukup satu klik pada tombol Unduh JSON Hari Ini, sistem langsung menghasilkan berkas terstruktur yang siap diintegrasikan ke standar API SIPSN sesuai Permen LHK Nomor 6 Tahun 2022.

## 11 · PORTAL LAYANAN PUBLIK & UU PDP — KPI 21 Kelurahan, Poin Insentif & Aduan Warga TPA
- **Pembicara:** **Fika** | **Timestamp:** `06:29 – 07:17` (47.4 dtk)

> Keterlibatan warga menjadi kunci keberhasilan pemilahan dari rumah tangga. Melalui Portal Layanan Publik SIGAP Sampah, tersedia lima layanan terpadu. Pertama, tab Kepatuhan untuk pelaporan pemilahan harian oleh Horeka, RW, dan Bank Sampah yang diverifikasi DLH. Kedua, tab KPI Kelurahan yang membuka capaian pemilahan 21 kelurahan secara transparan. Ketiga, tab Poin Insentif untuk mengapresiasi RW, Bank Sampah, dan pelaku usaha yang aktif memilah. Keempat, tab Aduan Warga TPA yang memudahkan masyarakat sekitar TPA Benowo melaporkan keluhan bau atau asap langsung dari ponsel dengan nomor tiket yang dapat dilacak. Kelima, tab Privasi dan Data yang menjamin persetujuan serta jejak audit sesuai Undang-Undang Perlindungan Data Pribadi.

## 12 · DAMPAK TERUKUR & PENUTUP — Siap Pilot 9 Bulan · Sampah Terpantau, Surabaya Lega
- **Pembicara:** **Oryza** | **Timestamp:** `07:17 – 08:00` (42.0 dtk)

> Dengan implementasi bertahap selama sembilan bulan, SIGAP Sampah menghadirkan dampak nyata di empat dimensi: keputusan DLH berlatensi di bawah lima menit, pemantauan residu 624 ton per hari untuk mencegah kebakaran landfill, transparansi KPI 21 kelurahan dan aduan warga, serta efisiensi APBD melalui arsitektur IoT hibrida di 9 TPS3R. Standar terbuka MQTT, REST, dan JSON SIPSN juga membuat solusi ini siap direplikasi ke kota lain di Indonesia. Kami, Erlinda, Oryza, dan Fika dari Departemen Teknologi Informasi FTEIC ITS, mengucapkan terima kasih. SIGAP Sampah: Sampah terpantau, Surabaya lega.
