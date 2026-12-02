**SIGAP Sampah: Sistem Pemantauan Tonase dan Peringatan Dini Kapasitas TPA Benowo Berbasis IoT Hibrida di Kota Surabaya**

Disusun Oleh : 

1. Arya Bisma Putra Refman (5027241036)  
2. Fika Arka Nuriyah (5027241071)  
3. Oryza Qiara Ramadhani (5027241084)

**DEPARTEMEN TEKNOLOGI INFORMASI**

**FAKULTAS TEKNOLOGI ELEKTRO DAN INFORMATIKA CERDAS INSTITUT TEKNOLOGI SEPULUH NOPEMBER**

**SURABAYA 2026**

# **Abstrak** {#abstrak}

Tempat Pemrosesan Akhir (TPA) Benowo sebagai satu-satunya TPA aktif Kota Surabaya menerima 1.623,95 ton sampah per hari pada tahun 2025, sedangkan kapasitas olah aktif fasilitas gasifikasinya hanya 1.000 ton per hari sehingga menyisakan residu tertimbun sekitar ±624 ton per hari. Insiden kebakaran landfill Blok 1B seluas ±900 m² pada 19 Juli 2026 membuktikan bahwa tekanan kapasitas tersebut telah berubah menjadi risiko keselamatan operasional. Analisis akar masalah menunjukkan dua penyebab utama: evaluasi kapasitas hilir belum berbasis data tonase aktual harian serta bertumpu pada satu fasilitas gasifikasi, sementara kewajiban pemilahan normatif pada Perda Kota Surabaya No. 5 Tahun 2014 (Pemerintah Kota Surabaya, 2014\) belum disertai sanksi spesifik dan kepatuhannya tidak terpantau. Proposal ini mengusulkan SIGAP Sampah berbasis IoT hibrida yang mendukung pilar utama Smart Environment serta pilar pendukung Smart Governance, Smart Society, dan Smart Economy. Melalui Analytic Hierarchy Process dan Weighted Decision Matrix, Paket C (Hibrida) terpilih dengan skor tertinggi 3,76 melalui kombinasi smart scale berbasis ESP32 dan HX711 di 9 TPS3R, integrasi jembatan timbang TPA Benowo, Progressive Web App untuk input manual di TPS lain, dan cloud terkelola region Indonesia. Prototipe bukti konsep berpendekatan “satu nyata, sisanya simulasi” dikalibrasi dengan data resmi 2025 untuk mendemonstrasikan alur sensor hingga notifikasi WASPADA/KRITIS, rekonsiliasi hulu–hilir, serta simulasi skenario pengurangan di sumber.

***Kata kunci:** smart city, pengelolaan sampah, Internet of Things, smart scale, peringatan dini, TPA Benowo*

Daftar Isi  
[Abstrak	2](#abstrak)

[1\. Latar Belakang	4](#1.-latar-belakang)

[2\. Rumusan Masalah	4](#2.-rumusan-masalah)

[3\. Tujuan dan Manfaat	4](#3.-tujuan-dan-manfaat)

[a.	Tujuan:	4](#heading=h.pe5gx0qdyml1)

[b.	Manfaat:	4](#3.2-manfaat:)

[4\. Ruang Batasan dan Lingkup	4](#4.-ruang-batasan-dan-lingkup)

[4.1 Batasan Sistem	4](#heading=h.qo0cpu9mww3e)

[4.1.1 Batasan Teknis	4](#4.1.1-batasan-teknis)

[4.1.2 Batasan Operasional	4](#4.1.2-batasan-operasional)

[4.2 Lingkup Penelitian	5](#4.2-lingkup-penelitian)

[4.2.1 Lingkup Geografis	5](#4.2.1-lingkup-geografis)

[4.2.2 Lingkup Teknis	5](#4.2.2-lingkup-teknis)

[4.2.3 Lingkup Waktu	5](#4.2.3-lingkup-waktu)

[4.3 Asumsi dan Keterbatasan Penelitian	5](#4.3-asumsi-dan-keterbatasan-penelitian)

[4.3.1 Asumsi	6](#4.3.1-asumsi)

[5\. Implementasi	6](#5.-implementasi)

[5.1 Deskripsi Sistem	6](#5.1-deskripsi-sistem)

[5.2  Alur Kerja Sistem	6](#5.2-alur-kerja-sistem)

[5.3 Desain Sistem	6](#5.3-desain-sistem)

[5.3.1 Rincian Perangkat Keras (Hardware)	6](#5.3.1-rincian-perangkat-keras-\(hardware\))

[5.3.2 Rincian Perangkat Lunak (Software)	6](#5.3.2-rincian-perangkat-lunak-\(software\))

[5.3.3 Flowchart System	6](#5.3.3-flowchart-system)

[5.4 Tahapan Implementasi	6](#5.4-tahapan-implementasi)

[5.4.1 Studi Kebutuhan dan Analisis Masalah	6](#5.4.1-studi-kebutuhan-dan-analisis-masalah)

[5.4.2 Desain Arsitektur Sistem	7](#5.4.2-desain-arsitektur-sistem)

[5.4.3  Pengadaan dan Instalasi Hardware	7](#5.4.3-pengadaan-dan-instalasi-hardware)

[5.4.4   Pengembangan dan Integrasi Perangkat Lunak	7](#5.4.4-pengembangan-dan-integrasi-perangkat-lunak)

[5.4.5  Uji Coba Sistem	7](#5.4.5-uji-coba-sistem)

[5.4.6   Peluncuran dan Operasionalisasi	7](#5.4.6-peluncuran-dan-operasionalisasi)

[5.4.7   Monitoring, Pemeliharaan, dan Evaluasi Berkala	7](#5.4.7-monitoring,-pemeliharaan,-dan-evaluasi-berkala)

[5.5 Rencana Pengembangan Produk	7](#5.5-rencana-pengembangan-produk)

[5.5.1  Rencana Jangka Pendek	7](#5.5.1-rencana-jangka-pendek)

[5.5.2  Rencana Jangka Panjang	7](#5.5.2-rencana-jangka-panjang)

[6\. Screenshot Mockup	7](#6.-screenshot-mockup)

[7\. Target Pengguna Aplikasi	7](#7.-target-pengguna-aplikasi)

[Daftar Pustaka	8](#daftar-pustaka)

**Daftar Gambar**  
Gambar 1\. Arsitektur sistem empat lapis SIGAP Sampah

Gambar 2\. Data Flow Diagram (DFD) solusi PoC

Gambar 3\. Flowchart logika validasi dan peringatan dini

Gambar 4\. Rangkaian smart scale prototipe (ESP32 \+ HX711 \+ load cell)

Gambar 5–9. Tangkapan layar mockup dan prototipe

# **1\. Latar Belakang** {#1.-latar-belakang}

Kota Surabaya pada tahun 2025 dihuni oleh 3.003.860 jiwa dengan kepadatan penduduk mencapai 8.980 jiwa/km² (Badan Pusat Statistik Kota Surabaya, 2026). Aktivitas perkotaan tersebut menghasilkan timbulan sampah sebesar 660.946,82 ton/tahun atau sekitar 1.810,81 ton/hari berdasarkan realisasi tahun 2024 pada Sistem Informasi Pengelolaan Sampah Nasional (SIPSN) yang dikutip dalam Keputusan Wali Kota (Kepwali) Surabaya Nomor 100.3.3.3/210/436.1.2/2025 (yang pada portal indikatif SIPSN tercatat berlabel tahun 2025 dengan proyeksi timbulan 2025 sebesar 667,87 ribu ton) (Kementerian Lingkungan Hidup, 2025; Pemerintah Kota Surabaya, 2025). Konteks struktural pengelolaan sampah perkotaan Surabaya dan tingginya ketergantungan pada pemrosesan akhir terpusat juga ditegaskan dalam kajian akademik terdahulu (Wibisono et al., 2020). Seluruh sampah yang tidak tertangani di sumber bermuara ke Tempat Pemrosesan Akhir (TPA) Benowo di Kelurahan Romokalisari, Kecamatan Benowo, yang dikelola PT Sumber Organik melalui skema Build-Operate-Transfer (BOT) periode 2012–2032. Karena TPA Benowo merupakan satu-satunya fasilitas pemrosesan akhir aktif kota, gangguan operasional di lokasi tersebut berdampak langsung terhadap seluruh sistem kebersihan kota.

Data resmi menunjukkan kesenjangan antara beban sampah masuk dan kapasitas pengolahan di hilir terus melebar. Tonase sampah yang masuk ke TPA Benowo meningkat dari 1.536,74 ton/hari pada tahun 2024 (Pemerintah Kota Surabaya, 2025\) menjadi 1.623,95 ton/hari pada tahun 2025 (Dinas Lingkungan Hidup & Badan Perencanaan Pembangunan Daerah Kota Surabaya \[DLH & Bappeda\], 2026). Beban tersebut melampaui kapasitas olah aktif fasilitas gasifikasi sebesar 1.000 ton/hari, sehingga sekitar

±623,95 ton/hari (atau ±624 ton/hari) tertimbun sebagai residu. Di sisi hulu, capaian pengurangan sampah tahun 2024 menurut Dinas Lingkungan Hidup (DLH) baru mencapai 7,43% (49.090,68 ton), jauh di bawah target 35,29% dalam Peraturan Wali Kota (Perwali) Surabaya Nomor 64 Tahun 2018 (Pemerintah Kota Surabaya, 2018), sedangkan pencatatan pada portal indikatif SIPSN tahun 2025 menunjukkan pengurangan 0,32% terhadap target nasional 30% dalam Peraturan Presiden (Perpres) Nomor 97 Tahun 2017 (Republik Indonesia, 2017); keduanya menggunakan basis dan tahun pelaporan yang berbeda, namun sama-sama menegaskan bahwa pengurangan di sumber masih jauh di bawah target (Kementerian Lingkungan Hidup, 2025; Pemerintah Kota Surabaya, 2025). Dari sisi komposisi, timbulan sampah didominasi sumber rumah tangga sebesar 85,2% dengan komponen terbesar berupa sisa makanan sebesar 55,5% (Kementerian Lingkungan Hidup, 2025; Pemerintah Kota Surabaya, 2025), dan total sampah organik (mencakup sisa makanan, sayuran, serta organik lainnya) 

mencapai sekitar 60% (Pemerintah Kota Surabaya, 2023). Akumulasi residu tersebut terbukti memicu risiko keselamatan nyata saat terjadi kebakaran landfill Blok 1B TPA Benowo seluas ±900 m² pada 19 Juli 2026 pukul 18.49–23.58 WIB yang membutuhkan penanganan delapan unit pemadam kebakaran (Jawa Pos, 2026).

Untuk menetapkan prioritas intervensi yang paling mendesak, kelompok menyaring tiga isu kandidat Kota Surabaya menggunakan metode APKL (Aktual, Problematik, Kekhalayakan, Layak) dan memeringkatkannya dengan metode USG (Urgency, Seriousness, Growth). Hasil evaluasi menunjukkan bahwa isu timbulan sampah dan kapasitas TPA Benowo memperoleh skor tertinggi (APKL 19; USG 15; Peringkat 1), mengungguli isu kemiskinan dan permukiman kumuh pesisir Kenjeran–Bulak (APKL 17; USG 12; Peringkat 2\) serta isu genangan air dan keterbatasan ruang terbuka hijau (APKL 16; USG 11; Peringkat 3), sebagaimana disajikan pada Tabel 1.1.

**Tabel 1.1 Perbandingan Hasil Penyaringan APKL dan Pemeringkatan USG Tiga Isu Kandidat Kota Surabaya**

| No. | Isu Kandidat Kota Surabaya | Skor APKL | Kelayakan APKL | Skor USG | Peringkat Prioritas |
| :---: | :---- | ----- | ----- | ----- | ----- |
| 1 | Timbulan sampah berlebih dan tekanan kapasitas TPA Benowo (1.623,95 ton/hari vs 1.000 ton/hari) | 19 | Layak (Prioritas Utama) | 15 | Peringkat 1 |
| 2 | Kemiskinan dan penataan permukiman kumuh pesisir wilayah Kenjeran–Bulak | 17 | Layak | 12 | Peringkat 2 |
| 3 | Genangan air perkotaan dan keterbatasan Ruang Terbuka Hijau (RTH) | 16 | Layak | 11 | Peringkat 3 |

Analisis lanjutan menggunakan Iceberg Model, Fishbone Diagram, dan 5 Whys yang divalidasi silang pada Modul 1.4 mengidentifikasi dua akar masalah utama. Pertama, pada sisi hilir, evaluasi dan perencanaan kapasitas pengolahan akhir belum berbasis data tonase aktual harian serta masih bertumpu pada satu fasilitas gasifikasi dalam kontrak BOT tunggal; fasilitas pirolisis baru berada pada tahap uji coba sejak Januari 2026, sementara proyek Pengolahan Sampah menjadi Energi Listrik (PSEL) Pakal berkapasitas 2.000 ton/hari yang dibiayai pemerintah pusat baru direncanakan memasuki tahap konstruksi pada akhir 2026\. Kedua, pada sisi hulu, Peraturan Daerah (Perda) Kota Surabaya Nomor 5 Tahun 2014 Pasal 15 sebenarnya sudah mewajibkan pemilahan sampah di sumber secara normatif (Pemerintah Kota Surabaya, 2014), namun ketentuan sanksi pada Pasal 41 dan Pasal 43 belum menyasar kelalaian 

memilah, kepatuhannya tidak terpantau, pendekatan regulatif semata belum efektif mengubah perilaku pemilahan masyarakat (Andina, 2019), serta indikator keberhasilan program masih berbasis jumlah aktivitas sosialisasi alih-alih tonase sampah yang berhasil dicegah masuk ke TPA.

Kedua akar masalah tersebut bertumpu pada satu kebutuhan fundamental yang sama, yaitu ketersediaan data tonase yang akurat, cepat, dan tertelusur dari hulu (TPS/TPS3R) sampai hilir (jembatan timbang TPA Benowo). Sejalan dengan tinjauan sistematis pemanfaatan Internet of Things (IoT) untuk tata kelola sampah di kota cerdas (Sosunova & Porras, 2022), kelompok mengusulkan SIGAP Sampah: sistem pemantauan tonase dan peringatan dini kapasitas TPA Benowo berbasis IoT hibrida. Rancangan ini menempatkan Smart Environment sebagai pilar utama untuk menekan timbunan residu dan risiko kebakaran landfill, didukung oleh Smart Governance (pengawasan berbasis data aktual dan instrumen penegakan Perda), Smart Society (kanal pengaduan warga sekitar TPA dan partisipasi pemilahan), serta Smart Economy (mekanisme poin insentif bagi RW, Bank Sampah, dan pelaku usaha Horeka).

# **2\. Rumusan Masalah** {#2.-rumusan-masalah}

Berdasarkan kesenjangan data dan analisis akar masalah pada Bab 1, volume sampah masuk TPA Benowo sebesar 1.623,95 ton/hari pada tahun 2025 telah melampaui kapasitas olah aktif fasilitas gasifikasi 1.000 ton/hari sebesar ±624 ton/hari (DLH & Bappeda, 2026). Tekanan kapasitas tersebut telah berubah menjadi risiko keselamatan operasional sebagaimana ditunjukkan oleh insiden kebakaran landfill Blok 1B seluas ±900 m² pada 19 Juli 2026 (Jawa Pos, 2026), sementara belum tersedia sistem pencatatan tonase aktual harian dari hulu ke hilir maupun pemantauan kepatuhan pemilahan di sumber.

Dari rumusan masalah tersebut, pertanyaan penelitian yang ingin dijawab meliputi:

1. Bagaimana merancang sistem yang mencatat tonase sampah harian dari TPS/TPS3R hingga TPA Benowo secara akurat dengan biaya yang realistis bagi APBD Kota Surabaya?  
2. Bagaimana sistem dapat memberikan peringatan dini yang bermakna kepada DLH, mengingat volume masuk sudah melampaui kapasitas 1.000 ton/hari sehingga ambang tetap berpotensi memicu alarm setiap hari?  
3. Bagaimana data tonase hulu–hilir dapat digunakan untuk memantau kepatuhan pemilahan di sumber sekaligus menunjukkan besarnya pengurangan di hulu yang diperlukan untuk menekan residu tertimbun

# **3\. Tujuan dan Manfaat** {#3.-tujuan-dan-manfaat}

## **3.1 Tujuan**

1. Merancang sistem SIGAP Sampah yang mencatat tonase harian dari hulu ke hilir melalui akuisisi hibrida berupa smart scale otomatis di 9 TPS3R aktif dan integrasi jembatan timbang TPA Benowo, serta input manual tervalidasi melalui PWA di TPS lain.

2. Menyediakan dasbor residu harian dan peringatan dini bertingkat (WASPADA berbasis tren rata-rata 30 hari dan KRITIS berbasis ambang residu tertimbun) dengan keterlambatan data paling lama 5 menit.

3. Menyediakan instrumen pemantauan kepatuhan pemilahan berbasis bukti foto atau resi serta indikator kinerja berbasis tonase per kelurahan dan poin insentif.

4. Membuktikan kelayakan rancangan melalui prototipe fungsional (Proof of Concept) dengan pendekatan “satu nyata, sisanya simulasi” yang menjalankan alur sensor hingga notifikasi menggunakan data terkalibrasi angka resmi tahun 2025\.  
   

## **3.2 Manfaat:** {#3.2-manfaat:}

### ***3.2.1 Bagi Pemerintah Kota / Instansi***

1. DLH memperoleh data tonase aktual harian sehingga evaluasi kapasitas TPA Benowo tidak lagi bergantung pada rekapitulasi lambat atau proyeksi tahunan.  
2. Peringatan dini bertingkat membantu DLH dan operator TPA mengambil tindakan mitigasi sebelum penumpukan residu memicu insiden seperti kebakaran landfill.  
3. Penegakan Perda Kota Surabaya No. 5 Tahun 2014 (Pemerintah Kota Surabaya, 2014\) memiliki instrumen teknis berupa laporan kepatuhan pemilahan Horeka dan RW yang terverifikasi.  
4. Data tonase harian dapat dikirimkan secara terstruktur ke SIPSN (Kementerian Lingkungan Hidup, 2025\) melalui antarmuka API sehingga petugas terhindar dari input ganda.

### ***3.2.2 Bagi Masyarakat***

1. Warga di sekitar kawasan TPA Benowo memiliki kanal pengaduan khusus untuk melaporkan keluhan bau, asap, atau indikasi kebakaran yang status tindak lanjutnya dapat dilacak secara transparan.  
2. RW dan Bank Sampah yang aktif memilah sampah memperoleh poin insentif terukur sebagai bentuk apresiasi atas pemenuhan kewajiban pemilahan di sumber.

### ***3.2.3 Bagi Lingkungan***

1. Penumpukan residu di TPA Benowo dapat dipantau harian dan ditekan secara bertahap sehingga risiko pencemaran lindi, emisi metana, dan kebakaran landfill berkurang.  
2. Keberhasilan pemilahan sampah organik, yang mencapai sekitar 60% dari total timbulan dengan komponen utama sisa makanan sebesar 55,5% (Kementerian Lingkungan Hidup, 2025; Pemerintah Kota Surabaya, 2023), dapat diukur dan ditingkatkan sebelum sampah masuk ke TPA.

### ***3.2.4 Bagi Pengembangan Teknologi***

1. Menunjukkan penerapan arsitektur IoT hibrida berbiaya terkendali dengan menempatkan otomatisasi sensor di titik penyumbang tonase besar dan input manual tervalidasi di titik bervolume lebih kecil.  
2. Menyediakan pola rancangan peringatan dini berbasis tren 30 hari yang dapat direplikasi pada fasilitas pengolahan sampah atau infrastruktur publik lain yang telah beroperasi di atas kapasitas desain.

   

# **4\. Ruang Batasan dan Lingkup** {#4.-ruang-batasan-dan-lingkup}

# 4.1 Batasan Sistem

### 4.1.1 Batasan Teknis {#4.1.1-batasan-teknis}

- Akuisisi data bersifat hibrida. Smart scale otomatis hanya dipasang di 9 TPS3R aktif dan pada integrasi jembatan timbang TPA Benowo; TPS lain menggunakan input manual melalui PWA.

- Kategori sampah (organik, anorganik, residu) ditentukan oleh petugas saat penimbangan. Sistem tidak mendeteksi komposisi sampah secara otomatis.

- Data dashboard ditargetkan tertunda paling lama 5 menit dari input atau sensor, waktu muat dasbor paling lama 3 detik (persentil ke-95), dan kapasitas 1.500 pengguna bersamaan.

- Aplikasi petugas berbentuk PWA berukuran kurang dari 30 MB dengan input paling banyak 3 klik, karena perangkat petugas umumnya Android kelas menengah ke bawah.

- Sistem hanya mencakup wilayah administratif Kota Surabaya dan tidak memantau sampah kiriman lintas daerah.

- Pada prototipe (PoC), hanya satu smart scale fisik skala mini yang dibangun. Bobotnya dikonversi dengan faktor skala, dan titik lain dijalankan oleh simulator. Data PoC adalah data sintetis, bukan data operasional riil DLH.

### 4.1.2 Batasan Operasional {#4.1.2-batasan-operasional}

1. Kondisi Lingkungan  
- TPS3R dan TPA merupakan lingkungan panas, lembap, berdebu, dan berbau, dengan risiko vandalisme dan listrik padam. Perangkat perlu casing tahan air dan debu serta cadangan input manual.

2. Infrastruktur Pendukung  
- Sistem bergantung pada cakupan 4G LTE di lokasi TPS3R dan TPA, keberadaan timbangan di TPS3R yang dapat dipasangi sensor, serta akses data jembatan timbang milik PT Sumber Organik.

3. Pemeliharaan  
- Smart scale memerlukan kalibrasi berkala dengan beban standar, pemantauan heartbeat agar perangkat yang mati segera terdeteksi, dan unit cadangan. Platform cloud dipantau uptime-nya terhadap target 99,5% per bulan.

## 4.2 Lingkup Penelitian {#4.2-lingkup-penelitian}

### 4.2.1 Lingkup Geografis {#4.2.1-lingkup-geografis}

1. Area Implementasi Awal  
- Kota Surabaya, dengan titik awal di 9 TPS3R aktif, jembatan timbang TPA Benowo, dan TPS di kelurahan yang dipilih sebagai lokasi pilot bersama DLH.

2. Karakteristik Lokasi  
- TPA Benowo adalah satu-satunya TPA aktif kota dan sudah beroperasi di atas kapasitas olah aktifnya. TPS3R adalah titik bervolume besar di hulu, sedangkan TPS kecil tersebar dan umumnya dikelola petugas berusia lanjut dengan literasi digital menengah ke bawah.

### 4.2.2 Lingkup Teknis {#4.2.2-lingkup-teknis}

1. Parameter yang Diukur  
- Bobot sampah per penimbangan (kg) dari smart scale atau input manual, beserta kategori, waktu, dan titik asal.

- Tonase per rit truk yang masuk TPA Benowo dari jembatan timbang.

- Status perangkat (heartbeat, waktu kirim terakhir) dan keterlambatan data.

2. Variabel yang Dianalisis  
- Tonase harian kota, per kelurahan, dan per kategori.

- Residu tertimbun harian, yaitu tonase masuk TPA dikurangi kapasitas olah 1.000 ton per hari.

- Proyeksi tonase hari berjalan dibandingkan rata-rata 30 hari terakhir.

- Selisih antara total tonase yang dicatat di hulu dan tonase yang tiba di TPA (rekonsiliasi).

- Proporsi sampah terpilah dan pengaruh skenario pengurangan di sumber terhadap residu.

### 4.2.3 Lingkup Waktu {#4.2.3-lingkup-waktu}

1. Fase Pengembangan: 3 bulan

| Bulan | Kegiatan | Keluaran |
| :---- | :---- | :---- |
| 1 | Studi kebutuhan, survei 9 TPS3R dan jembatan timbang, penjajakan kerja sama DLH–PT Sumber Organik | Laporan survei dan verifikasi asumsi |
| 2 | Desain arsitektur, basis data, UI PWA dan dasbor; perakitan smart scale pilot | Desain final dan 1–2 unit smart scale |
| 3 | Pengembangan backend, PWA, dasbor, modul peringatan; uji laboratorium | Sistem siap uji lapangan |

2. Fase Implementasi: 4 bulan

| Bulan | Kegiatan | Keluaran |
| :---- | :---- | :---- |
| 4 | Pilot di 1–2 TPS3R dan TPS kelurahan pilot; pelatihan petugas; peringatan dalam mode pengamatan | Data riil pertama dan log alarm |
| 5 | Kalibrasi ambang WASPADA/KRITIS bersama DLH berdasarkan data riil | Ambang yang ditetapkan DLH |
| 6–7 | Perluasan ke 9 TPS3R, aktivasi notifikasi, pelaporan kepatuhan Horeka/RW | Sistem beroperasi penuh di titik strategis |

3. Fase Evaluasi: 2 bulan

| Bulan | Kegiatan | Keluaran |
| :---- | :---- | :---- |
| 8 | Evaluasi akurasi (rekonsiliasi hulu–hilir), uptime, kepatuhan input, alarm palsu | Laporan evaluasi teknis |
| 9 | Evaluasi dampak terhadap KPI pengurangan per kelurahan; rekomendasi perluasan dan integrasi SIPSN | Rekomendasi kebijakan dan rencana skala kota |

*\[Durasi di atas adalah usulan awal kelompok dan dapat disesuaikan.\]*

## 4.3 Asumsi dan Keterbatasan Penelitian {#4.3-asumsi-dan-keterbatasan-penelitian}

### 4.3.1 Asumsi {#4.3.1-asumsi}

1. Infrastruktur  
- Timbangan di TPS3R dapat dipasangi load cell dan mikrokontroler, jembatan timbang TPA dapat mengekspor data, dan cakupan 4G memadai. Ketiganya belum disurvei dan menjadi asumsi desain.

2. Lingkungan Operasional  
- DLH bersedia menetapkan ambang KRITIS serta aturan poin insentif, PT Sumber Organik bersedia berbagi data jembatan timbang, dan petugas TPS mau menggunakan PWA setelah pendampingan.

3. Teknis  
- Layanan cloud terkelola di region Indonesia memenuhi SLA uptime 99,5%. Mekanisme interoperabilitas SIPSN sesuai Permen LHK No. 6 Tahun 2022 tersedia, meskipun spesifikasi API-nya belum terverifikasi.

- Data simulator pada PoC merepresentasikan pola harian secara wajar karena dikalibrasi terhadap angka resmi 2025, tetapi tidak menggantikan data operasional riil.

# **5\. Implementasi** {#5.-implementasi}

## 5.1 Deskripsi Sistem {#5.1-deskripsi-sistem}

SIGAP Sampah adalah sistem informasi tata kelola sampah yang mencatat tonase dari hulu sampai hilir, menghitung residu harian TPA Benowo, dan memberi peringatan dini bertingkat kepada DLH. Rancangan ini mengikuti Paket C (hibrida) yang memperoleh skor tertinggi pada Weighted Decision Matrix, yaitu 3,76 dibandingkan Paket A (input manual penuh) 3,58 dan Paket B (IoT di seluruh TPS). Kriteria dengan bobot terbesar adalah Kinerja (0,32) dan Biaya (0,24). Paket C menyeimbangkan keduanya dengan memasang otomatisasi hanya di titik penyumbang tonase terbesar.

Untuk membuktikan kelayakan rancangan, kelompok membangun prototipe fungsional (proof of concept) dengan prinsip “satu nyata, sisanya simulasi”. Satu smart scale fisik skala mini mewakili satu TPS3R, sedangkan delapan TPS3R lain, jembatan timbang TPA, dan TPS manual dijalankan oleh simulator. Pendekatan ini mencerminkan Paket C secara langsung: sebagian titik otomatis, sebagian manual, dan semuanya bertemu di satu platform. Prototipe tidak dirancang untuk membuktikan bahwa data bisa mengalir saja, tetapi untuk memperlihatkan kesenjangan antara tonase masuk dan kapasitas olah serta bagaimana sistem membantu menutupnya. Karena itu, prototipe memiliki lima komponen inti:

1. **Smart scale fisik.** ESP32, HX711, dan load cell membaca bobot nyata dan mengirimkannya melalui MQTT. Bobot dikonversi dengan faktor skala yang dinyatakan terbuka (misalnya 1 kg pada prototipe mewakili 100 kg di TPS3R).

2. **Simulator terkalibrasi.** Simulator menghasilkan data harian berdasarkan angka resmi: rata-rata sekitar 1.623,95 ton per hari masuk TPA, komposisi organik 55,5%, variasi hari kerja dan akhir pekan, serta lonjakan musim hujan. Mode replay memutar 30 hari data dalam beberapa menit sehingga peringatan berbasis tren 30 hari dapat didemonstrasikan secara jujur.

3. **Peringatan dini dengan ambang yang dapat diatur.** Level WASPADA muncul bila proyeksi tonase hari berjalan melebihi rata-rata 30 hari, dan Level KRITIS muncul bila proyeksi residu tertimbun melebihi ambang. Karena ambang KRITIS belum ditetapkan DLH, nilainya dapat diubah admin, dan tersedia mode pengamatan (alarm dicatat tetapi belum dikirim) untuk masa kalibrasi.

4. **Rekonsiliasi hulu–hilir.** Sistem membandingkan total tonase yang dicatat TPS/TPS3R dengan tonase yang tiba di TPA. Selisih di atas batas toleransi ditandai sebagai anomali, sebagai mitigasi terhadap input manual yang salah atau dimanipulasi.

5. **Panel simulasi skenario (what-if).** Pengguna menggeser persentase tambahan pengurangan sampah di sumber dan melihat dampaknya terhadap tonase masuk dan residu tertimbun. Panel ini menghubungkan monitoring hilir dengan akar masalah di hulu, yaitu pemilahan yang belum berjalan.

Sebagai ilustrasi panel what-if, dengan model sederhana di mana pengurangan di sumber langsung mengurangi tonase masuk TPA, residu tertimbun baru mendekati nol bila tonase masuk turun sekitar 38,4% (dari 1.623,95 menjadi 1.000 ton per hari). Pada pengurangan 35,29%, yang setara angka target Perwali, tonase masuk masih sekitar 1.050,9 ton per hari sehingga residu sekitar 51 ton per hari tetap tertimbun. Angka ini bersifat ilustratif karena target Perwali dihitung terhadap timbulan, bukan terhadap tonase masuk TPA, tetapi menunjukkan bahwa pengurangan di hulu dan penambahan kapasitas hilir (TPST, pirolisis) perlu berjalan bersama.

Tabel 1 merangkum fitur sistem dan statusnya pada prototipe.

Tabel 1\. Ruang lingkup fitur pada prototipe

| Kode | Fitur | Prioritas | Status pada PoC |
| :---- | :---- | :---- | :---- |
| F-01 | Input tonase harian dari TPS/TPS3R (otomatis dan manual \+ foto) | Wajib | Berfungsi |
| F-02 | Klasifikasi organik, anorganik, residu | Wajib | Berfungsi |
| F-03 | Dasbor residu harian real-time | Wajib | Berfungsi |
| F-04 | Peringatan dini bertingkat WASPADA/KRITIS | Wajib | Berfungsi |
| F-05 | Laporan kepatuhan Horeka/RW dengan bukti foto/resi | Wajib | Berfungsi bila waktu cukup, minimal mockup |
| F-06 | Rekap KPI pengurangan per kelurahan | Diinginkan | Mockup |
| F-07 | Poin insentif Bank Sampah/RW | Diinginkan | Mockup |
| F-08 | Pengaduan publik sekitar TPA | Diinginkan | Mockup |
| N-05 | Integrasi API ke SIPSN | Wajib | Endpoint ekspor tiruan |
| Tambahan | Rekonsiliasi hulu–hilir dan panel what-if | \- | Berfungsi |

## 5.2  Alur Kerja Sistem {#5.2-alur-kerja-sistem}

Alur kerja sistem mengikuti Data Flow Diagram yang disusun kelompok (Gambar 2\) dan terdiri atas enam proses:

1. **Terima dan validasi tonase.** Data masuk dari smart scale TPS3R (MQTT), input manual petugas TPS beserta foto (PWA), dan tonase per rit dari jembatan timbang TPA. Angka di luar rentang wajar berdasarkan riwayat titik tersebut ditolak atau ditandai, dan petugas langsung menerima hasil validasi.

2. **Dasbor, peringatan, dan pengaturan.** Sistem menghitung proyeksi tonase hari berjalan, membandingkannya dengan rata-rata 30 hari (WASPADA), dan menghitung residu tertimbun terhadap ambang DLH (KRITIS). Peringatan tampil di dasbor dan dikirim melalui email atau Telegram.

3. **Verifikasi kepatuhan pemilahan.** Horeka, RW, dan Bank Sampah mengunggah laporan dengan foto atau resi. Laporan tanpa bukti ditolak, dan verifikator DLH menyetujui atau menolak laporan.

4. **Perhitungan KPI dan insentif.** Setiap bulan sistem menghitung KPI pengurangan per kelurahan dan poin insentif berdasarkan aturan yang ditetapkan DLH.

5. **Pengelolaan pengaduan publik.** Warga mengirim aduan beserta foto, dengan lokasi hanya bila diizinkan, lalu dapat melacak status tindak lanjutnya.

6. **Integrasi SIPSN.** Tonase harian dikirim ke SIPSN melalui API agar petugas tidak menginput dua kali.

Pada prototipe, alur demonstrasinya adalah: (1) masalah ditampilkan sebagai grafik tonase masuk terhadap kapasitas 1.000 ton per hari; (2) beban diletakkan di smart scale fisik dan angka di dasbor ikut naik; (3) petugas TPS menginput tonase manual dengan foto; (4) input yang tidak wajar ditolak oleh validasi; (5) mode replay menjalankan 30 hari data sampai peringatan WASPADA lalu KRITIS muncul dan DLH menerima notifikasi; (6) rekonsiliasi menandai selisih hulu–hilir; dan (7) panel what-if menunjukkan besarnya pengurangan di sumber yang dibutuhkan.

## 5.3 Desain Sistem {#5.3-desain-sistem}

Sistem dirancang dalam empat lapisan seperti pada Gambar 1\. Lapisan perangkat terdiri atas smart scale di 9 TPS3R, integrasi jembatan timbang TPA, dan smartphone petugas. Lapisan jaringan menggunakan 4G LTE dengan protokol MQTT untuk perangkat IoT dan HTTPS/REST untuk PWA. Lapisan platform berupa cloud terkelola di region Indonesia yang menyediakan API gateway, basis data PostgreSQL/TimescaleDB, dan MQTT broker. Lapisan aplikasi mencakup PWA petugas, dasbor eksekutif dengan peringatan dini, portal kepatuhan dan pengaduan, modul KPI dan insentif, serta integrasi SIPSN.

*\[Gambar 1\. Sisipkan diagram arsitektur empat lapis (PNG dari Modul 2.4)\]*

Gambar 1\. Arsitektur sistem empat lapis SIGAP Sampah

### 5.3.1 Rincian Perangkat Keras (Hardware) {#5.3.1-rincian-perangkat-keras-(hardware)}

Tabel 2 membedakan perangkat keras untuk rancangan implementasi dan untuk prototipe.

Tabel 2\. Rincian perangkat keras

| Komponen | Rancangan implementasi | Prototipe (PoC) | Fungsi |
| :---- | :---- | :---- | :---- |
| Mikrokontroler | ESP32 dalam casing tahan air dan debu | ESP32 DevKit | Membaca sensor dan mengirim data via MQTT |
| ADC load cell | HX711 (ADC 24-bit) | HX711 | Menguatkan dan mengonversi sinyal load cell |
| Sensor bobot | Load cell pada timbangan platform eksisting di TPS3R | Load cell batang 5–20 kg | Mengukur bobot sampah |
| Konektivitas | Modem 4G LTE dengan kartu SIM IoT | Wi-Fi bawaan ESP32 | Mengirim telemetri ke broker |
| Daya | Listrik PLN dengan cadangan baterai | USB 5V | Catu daya perangkat |
| Jembatan timbang TPA | Integrasi data eksisting milik PT Sumber Organik (API atau ekspor CSV terjadwal) | Disimulasikan | Sumber tonase masuk TPA per rit |
| Smartphone | Android petugas (kelas menengah ke bawah) | Smartphone anggota kelompok | Input manual dan foto bukti |

*\[Lengkapi estimasi harga per komponen dari e-katalog atau marketplace saat survei.\]*

*\[Gambar 4\. Sisipkan foto rangkaian smart scale prototipe\]*

Gambar 4\. Rangkaian smart scale prototipe (ESP32 \+ HX711 \+ load cell)

### 5.3.2 Rincian Perangkat Lunak (Software) {#5.3.2-rincian-perangkat-lunak-(software)}

Tabel 3\. Rincian perangkat lunak prototipe

| Komponen | Teknologi | Fungsi |
| :---- | :---- | :---- |
| Firmware smart scale | Arduino/C++ dengan pustaka HX711 dan klien MQTT | Kalibrasi, pembacaan bobot, heartbeat, buffer lokal saat koneksi putus |
| Simulator data | Skrip Python yang mem-publish MQTT | Membangkitkan data 8 TPS3R, jembatan timbang TPA, dan TPS manual; mode replay 30 hari |
| Broker pesan | MQTT (Mosquitto atau HiveMQ Cloud), QoS 1 | Menerima telemetri perangkat tanpa kehilangan pesan |
| Backend dan basis data | Supabase (PostgreSQL \+ Realtime) atau FastAPI \+ PostgreSQL | Penyimpanan, validasi rentang, perhitungan proyeksi, rekonsiliasi, dan peringatan |
| Aplikasi petugas | Progressive Web App (Next.js) | Input tonase maksimal 3 klik, foto bukti, antrean offline |
| Dasbor DLH | Next.js dengan pustaka grafik | Residu harian, peringatan, rekonsiliasi, panel what-if, pengaturan ambang |
| Notifikasi | Bot Telegram dan email | Pengiriman peringatan WASPADA/KRITIS |

Pada implementasi penuh, layanan yang sama dijalankan di cloud terkelola region Indonesia dengan enkripsi AES-256 saat disimpan, TLS saat dikirim, kontrol akses berbasis peran, audit log, dan halaman persetujuan sesuai UU Pelindungan Data Pribadi. Standar terbuka (PostgreSQL, MQTT) dipilih agar Pemkot tidak terkunci pada satu penyedia.

### 5.3.3 Flowchart System {#5.3.3-flowchart-system}

Flowchart pada Gambar 3 menggambarkan logika inti sistem. Setiap data tonase yang masuk diperiksa kelengkapan dan rentangnya. Data valid disimpan dan memperbarui tonase hari berjalan. Sistem kemudian menghitung proyeksi tonase harian dan membandingkannya dengan rata-rata 30 hari. Bila melebihi, status menjadi WASPADA. Sistem lalu menghitung proyeksi residu tertimbun (proyeksi tonase masuk dikurangi 1.000 ton) dan membandingkannya dengan ambang KRITIS. Bila mode pengamatan aktif, peringatan hanya dicatat; bila tidak, peringatan dikirim ke DLH. Secara terpisah, proses rekonsiliasi harian membandingkan total tonase hulu dengan tonase TPA dan menandai selisih yang melebihi toleransi.

*\[Gambar 3\. Sisipkan flowchart sistem buatan kelompok\]*

Gambar 3\. Flowchart logika validasi dan peringatan dini

*\[Gambar 2\. Sisipkan DFD dari Modul 3.1\]*

Gambar 2\. Data Flow Diagram (DFD) solusi PoC

## 5.4 Tahapan Implementasi {#5.4-tahapan-implementasi}

Implementasi dilakukan bertahap, dimulai dari verifikasi asumsi di lapangan, kemudian pilot di titik terbatas, baru diperluas. Urutan ini dipilih karena beberapa komponen penting, seperti akses data jembatan timbang dan kondisi timbangan TPS3R, masih berupa asumsi desain.

### 5.4.1 Studi Kebutuhan dan Analisis Masalah {#5.4.1-studi-kebutuhan-dan-analisis-masalah}

Tahap ini telah dilakukan melalui Modul 1 dan 2: identifikasi isu kota, penyaringan APKL dan USG, analisis akar masalah (Iceberg Model, Fishbone, 5 Whys), validasi silang, pemetaan pemangku kepentingan dengan matriks Mendelow, dan penyusunan 8 kebutuhan fungsional serta 5 kebutuhan nonfungsional. Sebelum pengadaan, kelompok merekomendasikan survei ke 9 TPS3R dan TPA Benowo untuk memverifikasi keberadaan timbangan, cakupan 4G, dan format data jembatan timbang.

### 5.4.2 Desain Arsitektur Sistem  {#5.4.2-desain-arsitektur-sistem}

Paket C dipilih melalui AHP dan WDM dengan enam kriteria: Kinerja, Biaya, Kemudahan implementasi, Reliabilitas, Keamanan dan privasi, serta Interoperabilitas. Arsitektur empat lapis kemudian diturunkan dari paket tersebut, beserta penilaian kesiapan dari sisi infrastruktur, pemangku kepentingan, SDM, dan data.

### 5.4.3  Pengadaan dan Instalasi Hardware {#5.4.3-pengadaan-dan-instalasi-hardware}

Pengadaan dimulai dari 1–2 unit smart scale untuk pilot. Bila timbangan eksisting tidak dapat dimodifikasi, alternatifnya adalah platform scale baru dengan biaya dari penawaran vendor, atau sementara menggunakan PWA dengan foto bukti. Setiap unit dikalibrasi dengan beban standar sebelum dipasang dan diberi casing tahan air dan debu.

### 5.4.4   Pengembangan dan Integrasi Perangkat Lunak {#5.4.4-pengembangan-dan-integrasi-perangkat-lunak}

Pengembangan perangkat lunak mencakup firmware, backend, PWA, dan dasbor. Prototipe dikembangkan lebih dulu sebagai bukti konsep dengan cakupan F-01 sampai F-04 yang berfungsi penuh, ditambah rekonsiliasi dan panel what-if. Integrasi dengan jembatan timbang dimulai dari ekspor CSV terjadwal bila API belum tersedia, dan integrasi SIPSN dibuat sebagai modul terpisah agar mudah disesuaikan setelah spesifikasinya terverifikasi.

### 5.4.5  Uji Coba Sistem {#5.4.5-uji-coba-sistem}

Uji coba mengikuti kriteria verifikasi pada kebutuhan sistem:

Tabel 4\. Skenario uji

| Kebutuhan | Skenario uji | Kriteria lulus |
| :---- | :---- | :---- |
| F-01 | Input satu hari penuh di minimal 3 titik (pada PoC: 1 smart scale fisik \+ titik simulasi \+ input manual) | Seluruh entri tersimpan dan tampil di dasbor ≤5 detik |
| F-02 | Setiap entri diberi kategori | Total per kategori sama dengan total tonase (selisih 0 kg) |
| F-03 | Data dari sensor dan input masuk ke dasbor | Keterlambatan ≤5 menit |
| F-04 | Tiga skenario data: normal, waspada, kritis | Hanya skenario waspada/kritis memicu notifikasi dengan level benar dalam ≤5 menit; 0 alarm palsu pada skenario normal |
| Validasi | Input angka di luar rentang wajar | Entri ditolak atau ditandai |
| Rekonsiliasi | Simulasi selisih hulu–hilir di atas toleransi | Anomali tampil di dasbor |
| Koneksi | Smart scale diputus dari jaringan lalu disambungkan kembali | Data ter-buffer terkirim; dasbor menandai perangkat offline melalui heartbeat |
| N-01 | Uji Lighthouse pada koneksi 4G | Waktu muat dasbor ≤3 detik (persentil ke-95) |

### 5.4.6   Peluncuran dan Operasionalisasi  {#5.4.6-peluncuran-dan-operasionalisasi}

Peluncuran diawali pilot di 1–2 TPS3R dan TPS di kelurahan pilot, dengan peringatan dalam mode pengamatan selama 1–2 bulan. Selama periode ini, ambang KRITIS dikalibrasi bersama DLH menggunakan data riil. Petugas mendapatkan pelatihan dan pendampingan, dengan satu kader pendamping per kelurahan. Setelah ambang ditetapkan, notifikasi diaktifkan dan sistem diperluas ke seluruh 9 TPS3R.

### 5.4.7   Monitoring, Pemeliharaan, dan Evaluasi Berkala  {#5.4.7-monitoring,-pemeliharaan,-dan-evaluasi-berkala}

Pemantauan rutin mencakup uptime bulanan terhadap target 99,5%, status heartbeat perangkat, jadwal kalibrasi smart scale, daftar TPS yang belum menginput setiap hari, dan log alarm untuk mengevaluasi alarm palsu. Evaluasi berkala menilai akurasi melalui rekonsiliasi hulu–hilir dan dampak sistem terhadap KPI pengurangan per kelurahan.

## 5.5 Rencana Pengembangan Produk {#5.5-rencana-pengembangan-produk}

### 5.5.1  Rencana Jangka Pendek {#5.5.1-rencana-jangka-pendek}

- Menyelesaikan prototipe dan video demonstrasi dengan cakupan F-01 sampai F-04, rekonsiliasi, dan panel what-if.

- Melakukan survei lapangan untuk memverifikasi asumsi timbangan TPS3R, cakupan 4G, dan akses data jembatan timbang.

- Menjalankan pilot di 1–2 TPS3R dengan peringatan dalam mode pengamatan.

### 5.5.2  Rencana Jangka Panjang {#5.5.2-rencana-jangka-panjang}

- Memperluas smart scale ke seluruh 9 TPS3R dan mengoperasikan modul KPI, poin insentif, serta pengaduan publik.

- Mengintegrasikan data ke SIPSN melalui API dan ke data operasional fasilitas baru seperti TPST dan pirolisis.

- Mengembangkan model prediksi timbulan harian berbasis data historis agar peringatan dapat diberikan lebih awal.

- Mereplikasi rancangan ke kota lain dengan TPA yang beroperasi di atas kapasitasnya.

# **6\. Screenshot Mockup** {#6.-screenshot-mockup}

Bagian ini memuat tangkapan layar mockup dan prototipe. Layar yang perlu ditampilkan:

1. PWA petugas TPS: input tonase dengan tombol besar, pilihan kategori, dan foto bukti (maksimal 3 klik).

2. Dasbor DLH: grafik tonase masuk terhadap kapasitas 1.000 ton per hari, residu harian, dan status peringatan.

3. Notifikasi WASPADA dan KRITIS di dasbor serta di Telegram.

4. Panel rekonsiliasi hulu–hilir dan panel what-if pengurangan di sumber.

5. Halaman admin pengaturan ambang dan mode pengamatan.

*\[Gambar 5–9. Sisipkan tangkapan layar mockup/prototipe\]*

Gambar 5–9. Tangkapan layar mockup dan prototipe

# **7\. Target Pengguna Aplikasi** {#7.-target-pengguna-aplikasi}

Tabel 5\. Target pengguna aplikasi

| Pengguna | Peran dalam sistem | Antarmuka |
| :---- | :---- | :---- |
| Pimpinan DLH / Pemkot Surabaya | Memantau tonase dan residu, menerima peringatan, menetapkan ambang dan aturan poin | Dasbor eksekutif |
| Petugas verifikator DLH | Memverifikasi laporan kepatuhan dan menindaklanjuti aduan | Dasbor |
| Operator jembatan timbang (PT Sumber Organik) | Menyediakan data tonase per rit (otomatis atau input PWA) | Integrasi data / PWA |
| Petugas TPS dan TPS3R | Menginput tonase dan kategori, memantau perangkat | PWA |
| Horeka, RW, dan Bank Sampah | Melaporkan kepatuhan pemilahan dan melihat saldo poin | Portal kepatuhan |
| Warga Surabaya, khususnya sekitar TPA Benowo | Mengirim dan melacak aduan | Portal pengaduan |

# **Daftar Pustaka** {#daftar-pustaka}

(Format APA)  
Avia Semiconductor. (n.d.). *HX711: 24-bit analog-to-digital converter (ADC) for weigh scales* \[Datasheet\].

Badan Pusat Statistik Kota Surabaya. (2025). *Kota Surabaya dalam Angka 2025*. BPS Kota Surabaya.

Dinas Lingkungan Hidup & Bappeda Kota Surabaya. (2026). *Laporan Evaluasi Kinerja Pengelolaan Sampah Kota Surabaya Tahun 2025*. Pemerintah Kota Surabaya.

Kementerian Lingkungan Hidup. (2025). *Data timbulan sampah Kota Surabaya*. Sistem Informasi Pengelolaan Sampah Nasional (SIPSN). [https\://sampahnasional.kemenlh.go.id/portal-indikatif/data/timbulan-sampah](https://sampahnasional.kemenlh.go.id/portal-indikatif/data/timbulan-sampah)

Kompas.com. (2026, Juli 20). *Kebakaran landfill TPA Benowo Surabaya seluas 900 meter persegi*. Kompas.com.

Pemerintah Kota Surabaya. (2014). *Peraturan Daerah Kota Surabaya Nomor 5 Tahun 2014 tentang Pengelolaan Sampah dan Kebersihan di Kota Surabaya*. Lembaran Daerah Kota Surabaya Tahun 2014 Nomor 5\.

Pemerintah Kota Surabaya. (2018). *Peraturan Wali Kota Surabaya Nomor 64 Tahun 2018 tentang Kebijakan dan Strategi Daerah dalam Pengelolaan Sampah Rumah Tangga dan Sampah Sejenis Sampah Rumah Tangga*. Berita Daerah Kota Surabaya Tahun 2018 Nomor 65\.

Pemerintah Kota Surabaya. (2025). *Keputusan Wali Kota Surabaya Nomor 100.3.3.3/210/436.1.2/2025 tentang Capaian Pengelolaan Sampah Rumah Tangga dan Sampah Sejenis Sampah Rumah Tangga Kota Surabaya Tahun 2024*. JDIH Kota Surabaya. [https\://jdih.surabaya.go.id](https://jdih.surabaya.go.id)