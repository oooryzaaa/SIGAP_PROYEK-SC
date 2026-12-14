// Auto-generated TA V2 timings & clean Indonesian subtitles
export const TA_FPS = 30;
export const TA_TRANSITION_FRAMES = 15;
export const TA_TOTAL_FRAMES = 14448;

export interface SubtitleCue {
  startFrame: number;
  endFrame: number;
  text: string;
}

export interface TaSceneMeta {
  id: string;
  speaker: string;
  chapter: string;
  title: string;
  audioFile: string;
  audioSec: number;
  durationInFrames: number;
  subtitles: readonly SubtitleCue[];
}

export const TA_SCENES: readonly TaSceneMeta[] = [
  {
    "id": "s01",
    "speaker": "Oryza",
    "chapter": "01 · LATAR BELAKANG MASALAH",
    "title": "Krisis Kapasitas TPA Benowo Surabaya",
    "audioFile": "audio_ta/s01.mp3",
    "audioSec": 56.74,
    "durationInFrames": 1738,
    "subtitles": [
      {
        "startFrame": 14,
        "endFrame": 97,
        "text": "Surabaya berpenduduk tiga juta jiwa,"
      },
      {
        "startFrame": 97,
        "endFrame": 255,
        "text": "namun hingga tahun 2032 seluruh sampah kota hanya bertumpu pada satu"
      },
      {
        "startFrame": 255,
        "endFrame": 406,
        "text": "tempat pemrosesan akhir aktif, yaitu TPA Benowo. Pada tahun 2021,"
      },
      {
        "startFrame": 406,
        "endFrame": 573,
        "text": "pemerintah meresmikan fasilitas pengolahan sampah menjadi energi listrik"
      },
      {
        "startFrame": 573,
        "endFrame": 738,
        "text": "dengan kapasitas gasifikasi seribu ton per hari. Namun pada tahun 2025,"
      },
      {
        "startFrame": 738,
        "endFrame": 866,
        "text": "sampah yang masuk sudah mencapai 1.624 ton setiap hari,"
      },
      {
        "startFrame": 866,
        "endFrame": 987,
        "text": "naik 5,7 persen dibanding tahun sebelumnya. Artinya,"
      },
      {
        "startFrame": 987,
        "endFrame": 1147,
        "text": "sekitar 624 ton residu atau 38,4 persen sampah terus menumpuk di zona"
      },
      {
        "startFrame": 1147,
        "endFrame": 1228,
        "text": "landfill setiap hari. Di sisi hulu,"
      },
      {
        "startFrame": 1228,
        "endFrame": 1332,
        "text": "pengurangan sampah baru mencapai 7,43 persen,"
      },
      {
        "startFrame": 1332,
        "endFrame": 1480,
        "text": "jauh di bawah target Perwali 64 tahun 2018 sebesar 35,29 persen."
      },
      {
        "startFrame": 1480,
        "endFrame": 1545,
        "text": "Risiko penumpukan ini nyata,"
      },
      {
        "startFrame": 1545,
        "endFrame": 1705,
        "text": "termasuk insiden kebakaran Blok 1B seluas 900 meter persegi pada Juli"
      },
      {
        "startFrame": 1705,
        "endFrame": 1724,
        "text": "2026."
      }
    ]
  },
  {
    "id": "s02",
    "speaker": "Oryza",
    "chapter": "02 · SOLUSI & ARSITEKTUR 4 LAPIS",
    "title": "SIGAP Sampah Berbasis IoT Hibrida",
    "audioFile": "audio_ta/s02.mp3",
    "audioSec": 46.48,
    "durationInFrames": 1430,
    "subtitles": [
      {
        "startFrame": 14,
        "endFrame": 146,
        "text": "Untuk menjawab akar masalah hilir dan hulu tanpa membebani APBD,"
      },
      {
        "startFrame": 146,
        "endFrame": 204,
        "text": "kami merancang SIGAP Sampah,"
      },
      {
        "startFrame": 204,
        "endFrame": 352,
        "text": "sistem pemantauan tonase aktual harian dan peringatan dini kapasitas TPA"
      },
      {
        "startFrame": 352,
        "endFrame": 436,
        "text": "Benowo. Berdasarkan analisis AHP dan WDM,"
      },
      {
        "startFrame": 436,
        "endFrame": 566,
        "text": "kami memilih arsitektur IoT Hibrida dengan skor tertinggi 3,76."
      },
      {
        "startFrame": 566,
        "endFrame": 710,
        "text": "Sistem ini terdiri dari empat lapisan: perangkat lapangan berupa Smart"
      },
      {
        "startFrame": 710,
        "endFrame": 831,
        "text": "Scale IoT di 9 TPS3R utama, integrasi jembatan timbang TPA,"
      },
      {
        "startFrame": 831,
        "endFrame": 932,
        "text": "serta aplikasi PWA ringan bagi ratusan TPS kecil."
      },
      {
        "startFrame": 932,
        "endFrame": 1084,
        "text": "Data dikirim melalui jaringan 4G LTE menggunakan protokol MQTT dengan ring"
      },
      {
        "startFrame": 1084,
        "endFrame": 1224,
        "text": "buffer offline menuju Cloud Jakarta yang patuh UU PDP 27 tahun 2022,"
      },
      {
        "startFrame": 1224,
        "endFrame": 1370,
        "text": "lalu diolah menjadi peringatan dini berlatensi di bawah lima menit bagi"
      },
      {
        "startFrame": 1370,
        "endFrame": 1416,
        "text": "DLH Kota Surabaya."
      }
    ]
  },
  {
    "id": "s03",
    "speaker": "Erlinda",
    "chapter": "03 · BERANDA & TRANSPARANSI BEBAN TPA",
    "title": "Visualisasi Aliran Sampah Kota Surabaya",
    "audioFile": "audio_ta/s03.mp3",
    "audioSec": 27.17,
    "durationInFrames": 851,
    "subtitles": [
      {
        "startFrame": 14,
        "endFrame": 116,
        "text": "Sekarang mari kita lihat langsung prototipe web SIGAP Sampah yang telah"
      },
      {
        "startFrame": 116,
        "endFrame": 171,
        "text": "berjalan. Pada halaman beranda publik,"
      },
      {
        "startFrame": 171,
        "endFrame": 277,
        "text": "masyarakat dan pemangku kepentingan dapat melihat kondisi beban TPA Benowo"
      },
      {
        "startFrame": 277,
        "endFrame": 299,
        "text": "secara terbuka."
      },
      {
        "startFrame": 299,
        "endFrame": 400,
        "text": "Grafik aliran Sankey menampilkan perbandingan nyata antara sampah yang"
      },
      {
        "startFrame": 400,
        "endFrame": 436,
        "text": "masuk 1.624 ton per hari,"
      },
      {
        "startFrame": 436,
        "endFrame": 521,
        "text": "kapasitas olah gasifikasi PSEL sebesar seribu ton per hari,"
      },
      {
        "startFrame": 521,
        "endFrame": 619,
        "text": "dan selisih residu 624 ton per hari yang masih menumpuk di landfill."
      },
      {
        "startFrame": 619,
        "endFrame": 721,
        "text": "Desain antarmuka ini dibuat bersih dan informatif agar persoalan sampah"
      },
      {
        "startFrame": 721,
        "endFrame": 799,
        "text": "kota mudah dipahami oleh pemerintah, kader lingkungan,"
      },
      {
        "startFrame": 799,
        "endFrame": 837,
        "text": "maupun warga Surabaya."
      }
    ]
  },
  {
    "id": "s04",
    "speaker": "Erlinda",
    "chapter": "04 · PENJELASAN ALAT SMART SCALE 3D",
    "title": "Arsitektur Modular ESP32, HX711 & Casing IP65",
    "audioFile": "audio_ta/s04.mp3",
    "audioSec": 44.25,
    "durationInFrames": 1364,
    "subtitles": [
      {
        "startFrame": 14,
        "endFrame": 129,
        "text": "Inti pengumpulan data otomatis kami adalah perangkat keras Smart Scale"
      },
      {
        "startFrame": 129,
        "endFrame": 193,
        "text": "modular yang dipasang di 9 TPS3R utama."
      },
      {
        "startFrame": 193,
        "endFrame": 272,
        "text": "Pada tampilan tiga dimensi interaktif di dasbor,"
      },
      {
        "startFrame": 272,
        "endFrame": 382,
        "text": "petugas dapat memutar sudut pandang dari isometrik, depan, samping,"
      },
      {
        "startFrame": 382,
        "endFrame": 449,
        "text": "hingga atas. Saat tombol Bongkar ditekan,"
      },
      {
        "startFrame": 449,
        "endFrame": 564,
        "text": "terlihat susunan komponen internalnya secara jelas: dek timbang dengan"
      },
      {
        "startFrame": 564,
        "endFrame": 654,
        "text": "empat sensor load cell, modul penguat ADC 24-bit HX711,"
      },
      {
        "startFrame": 654,
        "endFrame": 721,
        "text": "mikrokontroler ESP32, layar OLED SSD1306,"
      },
      {
        "startFrame": 721,
        "endFrame": 831,
        "text": "serta empat tombol fisik untuk memilih kategori organik, anorganik,"
      },
      {
        "startFrame": 831,
        "endFrame": 861,
        "text": "residu, dan kirim."
      },
      {
        "startFrame": 861,
        "endFrame": 961,
        "text": "Seluruh elektronik dilindungi casing IP65 tahan air dan debu,"
      },
      {
        "startFrame": 961,
        "endFrame": 1061,
        "text": "dilengkapi panel surya, baterai cadangan, heartbeat 15 detik,"
      },
      {
        "startFrame": 1061,
        "endFrame": 1169,
        "text": "serta ring buffer lokal agar data tetap aman saat sinyal terputus."
      },
      {
        "startFrame": 1169,
        "endFrame": 1202,
        "text": "Pada simulasi Wokwi,"
      },
      {
        "startFrame": 1202,
        "endFrame": 1322,
        "text": "timbangan memakai skala 1 banding 100 dan mengirim data real-time melalui"
      },
      {
        "startFrame": 1322,
        "endFrame": 1350,
        "text": "broker MQTT."
      }
    ]
  },
  {
    "id": "s05",
    "speaker": "Erlinda",
    "chapter": "05 · LOGIN & PWA PETUGAS (≤ 3 KLIK)",
    "title": "Pencatatan Lapangan Cepat & Offline-First",
    "audioFile": "audio_ta/s05.mp3",
    "audioSec": 35.09,
    "durationInFrames": 1089,
    "subtitles": [
      {
        "startFrame": 14,
        "endFrame": 109,
        "text": "Untuk ratusan TPS kecil yang belum memakai timbangan sensor,"
      },
      {
        "startFrame": 109,
        "endFrame": 217,
        "text": "kami menyediakan Progressive Web App berukuran di bawah 30 megabita."
      },
      {
        "startFrame": 217,
        "endFrame": 323,
        "text": "Setelah masuk dengan autentikasi sesi terenkripsi scrypt dan cookie"
      },
      {
        "startFrame": 323,
        "endFrame": 343,
        "text": "HttpOnly,"
      },
      {
        "startFrame": 343,
        "endFrame": 456,
        "text": "petugas lapangan dapat mencatat setoran hanya dalam maksimal tiga klik."
      },
      {
        "startFrame": 456,
        "endFrame": 567,
        "text": "Pertama, pilih titik TPS dan ikon kategori sampah: organik, anorganik,"
      },
      {
        "startFrame": 567,
        "endFrame": 597,
        "text": "atau residu. Kedua,"
      },
      {
        "startFrame": 597,
        "endFrame": 713,
        "text": "masukkan berat timbangan misalnya 180 kilogram dan ambil foto bukti wajib"
      },
      {
        "startFrame": 713,
        "endFrame": 815,
        "text": "untuk mencegah input fiktif. Ketiga, tekan tombol Kirim Setoran."
      },
      {
        "startFrame": 815,
        "endFrame": 907,
        "text": "Sistem langsung memvalidasi rentang berat secara otomatis,"
      },
      {
        "startFrame": 907,
        "endFrame": 964,
        "text": "menyimpan secara lokal bila offline,"
      },
      {
        "startFrame": 964,
        "endFrame": 1075,
        "text": "dan menyinkronkan data ke dasbor DLH begitu sinyal kembali tersedia."
      }
    ]
  },
  {
    "id": "s06",
    "speaker": "Erlinda",
    "chapter": "06 · DASBOR EKSEKUTIF DLH",
    "title": "Peringatan Dini WASPADA & KRITIS",
    "audioFile": "audio_ta/s06.mp3",
    "audioSec": 35.14,
    "durationInFrames": 1090,
    "subtitles": [
      {
        "startFrame": 14,
        "endFrame": 93,
        "text": "Seluruh kiriman dari Smart Scale IoT, PWA petugas,"
      },
      {
        "startFrame": 93,
        "endFrame": 198,
        "text": "dan jembatan timbang TPA langsung bermuara di Dasbor Eksekutif DLH."
      },
      {
        "startFrame": 198,
        "endFrame": 300,
        "text": "Di bagian atas tampil ringkasan real-time: tonase masuk hari ini,"
      },
      {
        "startFrame": 300,
        "endFrame": 385,
        "text": "proyeksi akhir hari, serta proyeksi penumpukan residu."
      },
      {
        "startFrame": 385,
        "endFrame": 489,
        "text": "Panel peringatan di sisi kanan otomatis memicu status WASPADA bila"
      },
      {
        "startFrame": 489,
        "endFrame": 547,
        "text": "proyeksi melampaui rata-rata 30 hari,"
      },
      {
        "startFrame": 547,
        "endFrame": 652,
        "text": "dan status KRITIS ketika proyeksi residu melewati ambang batas DLH."
      },
      {
        "startFrame": 652,
        "endFrame": 768,
        "text": "Di bawahnya, pimpinan DLH dapat membaca grafik tren harian selama 30 hari,"
      },
      {
        "startFrame": 768,
        "endFrame": 873,
        "text": "komposisi sampah organik, anorganik, dan residu, rata-rata bulanan,"
      },
      {
        "startFrame": 873,
        "endFrame": 925,
        "text": "daftar 5 titik pengirim terbesar,"
      },
      {
        "startFrame": 925,
        "endFrame": 1038,
        "text": "serta riwayat setoran terbaru yang dapat difilter menurut sumber sensor,"
      },
      {
        "startFrame": 1038,
        "endFrame": 1076,
        "text": "manual, maupun TPA."
      }
    ]
  },
  {
    "id": "s07",
    "speaker": "Erlinda",
    "chapter": "07 · PETA 31 KECAMATAN & 21 TITIK",
    "title": "Pemantauan Spasial Beban Wilayah Surabaya",
    "audioFile": "audio_ta/s07.mp3",
    "audioSec": 22.33,
    "durationInFrames": 706,
    "subtitles": [
      {
        "startFrame": 14,
        "endFrame": 38,
        "text": "Pada menu Titik,"
      },
      {
        "startFrame": 38,
        "endFrame": 143,
        "text": "DLH dapat memantau peta interaktif yang mencakup 31 kecamatan di Kota"
      },
      {
        "startFrame": 143,
        "endFrame": 251,
        "text": "Surabaya beserta 21 titik timbang aktif yang terdiri dari 9 TPS3R Smart"
      },
      {
        "startFrame": 251,
        "endFrame": 289,
        "text": "Scale dan 12 klaster TPS."
      },
      {
        "startFrame": 289,
        "endFrame": 388,
        "text": "Gradasi warna choropleth menunjukkan tingkat beban sampah di tiap"
      },
      {
        "startFrame": 388,
        "endFrame": 408,
        "text": "kecamatan,"
      },
      {
        "startFrame": 408,
        "endFrame": 520,
        "text": "sehingga DLH dapat segera melihat wilayah mana yang mengirim residu paling"
      },
      {
        "startFrame": 520,
        "endFrame": 632,
        "text": "tinggi. Saat pin diklik, muncul rincian status perangkat, mode pencatatan,"
      },
      {
        "startFrame": 632,
        "endFrame": 692,
        "text": "dan tonase harian dari titik tersebut."
      }
    ]
  },
  {
    "id": "s08",
    "speaker": "Fika",
    "chapter": "08 · AUDIT REKONSILIASI HULU–HILIR ±5%",
    "title": "Deteksi Otomatis Anomali Selisih Tonase",
    "audioFile": "audio_ta/s08.mp3",
    "audioSec": 38.93,
    "durationInFrames": 1204,
    "subtitles": [
      {
        "startFrame": 14,
        "endFrame": 153,
        "text": "Keunggulan utama SIGAP Sampah dalam menjaga integritas data adalah modul"
      },
      {
        "startFrame": 153,
        "endFrame": 261,
        "text": "Pencocokan atau Rekonsiliasi Hulu ke Hilir. Setiap hari,"
      },
      {
        "startFrame": 261,
        "endFrame": 396,
        "text": "sistem membandingkan total catatan tonase dari hulu dengan angka resmi"
      },
      {
        "startFrame": 396,
        "endFrame": 533,
        "text": "jembatan timbang TPA Benowo menggunakan batas toleransi plus minus lima"
      },
      {
        "startFrame": 533,
        "endFrame": 655,
        "text": "persen. Pada data simulasi 30 hari ini, 29 hari tercatat cocok,"
      },
      {
        "startFrame": 655,
        "endFrame": 796,
        "text": "sementara satu hari pada 29 November menunjukkan selisih anomali minus 12"
      },
      {
        "startFrame": 796,
        "endFrame": 850,
        "text": "persen atau sekitar 185 ton."
      },
      {
        "startFrame": 850,
        "endFrame": 991,
        "text": "Sistem langsung menandai hari tersebut dengan warna merah dan menyertakan"
      },
      {
        "startFrame": 991,
        "endFrame": 1128,
        "text": "tabel angka harian agar DLH dapat mengaudit indikasi salah timbang atau"
      },
      {
        "startFrame": 1128,
        "endFrame": 1190,
        "text": "kebocoran rute secara cepat."
      }
    ]
  },
  {
    "id": "s09",
    "speaker": "Fika",
    "chapter": "09 · SIMULASI KEBIJAKAN WHAT-IF",
    "title": "Uji Target Perwali 35,29% hingga Titik Impas",
    "audioFile": "audio_ta/s09.mp3",
    "audioSec": 42.3,
    "durationInFrames": 1305,
    "subtitles": [
      {
        "startFrame": 14,
        "endFrame": 64,
        "text": "Selain pemantauan harian,"
      },
      {
        "startFrame": 64,
        "endFrame": 207,
        "text": "dasbor juga menyediakan modul Simulasi What-If untuk mendukung perumusan"
      },
      {
        "startFrame": 207,
        "endFrame": 255,
        "text": "kebijakan berbasis data."
      },
      {
        "startFrame": 255,
        "endFrame": 369,
        "text": "Dengan menggeser persentase pengurangan sampah di sumber,"
      },
      {
        "startFrame": 369,
        "endFrame": 457,
        "text": "DLH dapat melihat dampaknya secara seketika."
      },
      {
        "startFrame": 457,
        "endFrame": 551,
        "text": "Pada kondisi sekarang tanpa tambahan pemilahan,"
      },
      {
        "startFrame": 551,
        "endFrame": 651,
        "text": "residu masih menumpuk lebih dari 600 ton per hari."
      },
      {
        "startFrame": 651,
        "endFrame": 788,
        "text": "Ketika slider diarahkan ke target Perwali 64 tahun 2018 sebesar 35,29"
      },
      {
        "startFrame": 788,
        "endFrame": 927,
        "text": "persen, penumpukan residu turun drastis menjadi hanya 51 ton per hari."
      },
      {
        "startFrame": 927,
        "endFrame": 1023,
        "text": "Bahkan bila pemilahan hulu mencapai 38,4 persen,"
      },
      {
        "startFrame": 1023,
        "endFrame": 1170,
        "text": "Surabaya mencapai titik impas nol residu di landfill karena seluruh sampah"
      },
      {
        "startFrame": 1170,
        "endFrame": 1291,
        "text": "masuk tertangani oleh kapasitas olah seribu ton per hari."
      }
    ]
  },
  {
    "id": "s10",
    "speaker": "Fika",
    "chapter": "10 · PENGATURAN AMBANG & EKSPOR SIPSN",
    "title": "Kalibrasi Mode Pengamatan & Interoperabilitas KLH",
    "audioFile": "audio_ta/s10.mp3",
    "audioSec": 34.34,
    "durationInFrames": 1066,
    "subtitles": [
      {
        "startFrame": 14,
        "endFrame": 53,
        "text": "Pada menu Pengaturan,"
      },
      {
        "startFrame": 53,
        "endFrame": 187,
        "text": "admin DLH memiliki kendali penuh untuk mengkalibrasi ambang kritis residu"
      },
      {
        "startFrame": 187,
        "endFrame": 248,
        "text": "dan batas toleransi rekonsiliasi."
      },
      {
        "startFrame": 248,
        "endFrame": 384,
        "text": "Tersedia pula fitur Mode Pengamatan selama satu hingga dua bulan awal agar"
      },
      {
        "startFrame": 384,
        "endFrame": 505,
        "text": "tim dapat menguji kalibrasi alarm tanpa mengirim notifikasi palsu."
      },
      {
        "startFrame": 505,
        "endFrame": 610,
        "text": "Untuk pelaporan nasional ke Kementerian Lingkungan Hidup,"
      },
      {
        "startFrame": 610,
        "endFrame": 718,
        "text": "petugas tidak perlu lagi mengetik ulang data secara manual."
      },
      {
        "startFrame": 718,
        "endFrame": 806,
        "text": "Cukup satu klik pada tombol Unduh JSON Hari Ini,"
      },
      {
        "startFrame": 806,
        "endFrame": 938,
        "text": "sistem langsung menghasilkan berkas terstruktur yang siap diintegrasikan"
      },
      {
        "startFrame": 938,
        "endFrame": 1052,
        "text": "ke standar API SIPSN sesuai Permen LHK Nomor 6 Tahun 2022."
      }
    ]
  },
  {
    "id": "s11",
    "speaker": "Fika",
    "chapter": "11 · PORTAL LAYANAN PUBLIK & UU PDP",
    "title": "KPI 21 Kelurahan, Poin Insentif & Aduan Warga TPA",
    "audioFile": "audio_ta/s11.mp3",
    "audioSec": 47.42,
    "durationInFrames": 1459,
    "subtitles": [
      {
        "startFrame": 14,
        "endFrame": 159,
        "text": "Keterlibatan warga menjadi kunci keberhasilan pemilahan dari rumah tangga."
      },
      {
        "startFrame": 159,
        "endFrame": 304,
        "text": "Melalui Portal Layanan Publik SIGAP Sampah, tersedia lima layanan terpadu."
      },
      {
        "startFrame": 304,
        "endFrame": 445,
        "text": "Pertama, tab Kepatuhan untuk pelaporan pemilahan harian oleh Horeka, RW,"
      },
      {
        "startFrame": 445,
        "endFrame": 533,
        "text": "dan Bank Sampah yang diverifikasi DLH. Kedua,"
      },
      {
        "startFrame": 533,
        "endFrame": 666,
        "text": "tab KPI Kelurahan yang membuka capaian pemilahan 21 kelurahan secara"
      },
      {
        "startFrame": 666,
        "endFrame": 811,
        "text": "transparan. Ketiga, tab Poin Insentif untuk mengapresiasi RW, Bank Sampah,"
      },
      {
        "startFrame": 811,
        "endFrame": 899,
        "text": "dan pelaku usaha yang aktif memilah. Keempat,"
      },
      {
        "startFrame": 899,
        "endFrame": 1026,
        "text": "tab Aduan Warga TPA yang memudahkan masyarakat sekitar TPA Benowo"
      },
      {
        "startFrame": 1026,
        "endFrame": 1167,
        "text": "melaporkan keluhan bau atau asap langsung dari ponsel dengan nomor tiket"
      },
      {
        "startFrame": 1167,
        "endFrame": 1220,
        "text": "yang dapat dilacak. Kelima,"
      },
      {
        "startFrame": 1220,
        "endFrame": 1359,
        "text": "tab Privasi dan Data yang menjamin persetujuan serta jejak audit sesuai"
      },
      {
        "startFrame": 1359,
        "endFrame": 1445,
        "text": "Undang-Undang Perlindungan Data Pribadi."
      }
    ]
  },
  {
    "id": "s12",
    "speaker": "Oryza",
    "chapter": "12 · DAMPAK TERUKUR & PENUTUP",
    "title": "Siap Pilot 9 Bulan · Sampah Terpantau, Surabaya Lega",
    "audioFile": "audio_ta/s12.mp3",
    "audioSec": 42.49,
    "durationInFrames": 1311,
    "subtitles": [
      {
        "startFrame": 14,
        "endFrame": 125,
        "text": "Dengan implementasi bertahap selama sembilan bulan,"
      },
      {
        "startFrame": 125,
        "endFrame": 277,
        "text": "SIGAP Sampah menghadirkan dampak nyata di empat dimensi: keputusan DLH"
      },
      {
        "startFrame": 277,
        "endFrame": 344,
        "text": "berlatensi di bawah lima menit,"
      },
      {
        "startFrame": 344,
        "endFrame": 494,
        "text": "pemantauan residu 624 ton per hari untuk mencegah kebakaran landfill,"
      },
      {
        "startFrame": 494,
        "endFrame": 594,
        "text": "transparansi KPI 21 kelurahan dan aduan warga,"
      },
      {
        "startFrame": 594,
        "endFrame": 731,
        "text": "serta efisiensi APBD melalui arsitektur IoT hibrida di 9 TPS3R."
      },
      {
        "startFrame": 731,
        "endFrame": 790,
        "text": "Standar terbuka MQTT, REST,"
      },
      {
        "startFrame": 790,
        "endFrame": 944,
        "text": "dan JSON SIPSN juga membuat solusi ini siap direplikasi ke kota lain di"
      },
      {
        "startFrame": 944,
        "endFrame": 1014,
        "text": "Indonesia. Kami, Erlinda, Oryza,"
      },
      {
        "startFrame": 1014,
        "endFrame": 1133,
        "text": "dan Fika dari Departemen Teknologi Informasi FTEIC ITS,"
      },
      {
        "startFrame": 1133,
        "endFrame": 1297,
        "text": "mengucapkan terima kasih. SIGAP Sampah: Sampah terpantau, Surabaya lega."
      }
    ]
  }
] as const;
