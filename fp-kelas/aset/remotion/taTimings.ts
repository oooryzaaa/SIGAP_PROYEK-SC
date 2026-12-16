// Auto-generated TA V2 timings synced 1:1 to latest real 1.0x team dubbing (snappy cues)
export const TA_FPS = 30;
export const TA_TRANSITION_FRAMES = 15;
export const TA_TOTAL_FRAMES = 14506;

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
    "audioSec": 51.93,
    "durationInFrames": 1592,
    "subtitles": [
      {
        "startFrame": 9,
        "endFrame": 82,
        "text": "Surabaya berpenduduk tiga juta jiwa,"
      },
      {
        "startFrame": 82,
        "endFrame": 210,
        "text": "namun hingga tahun 2032 seluruh sampah kota hanya bertumpu pada satu"
      },
      {
        "startFrame": 210,
        "endFrame": 351,
        "text": "tempat pemrosesan akhir aktif, yaitu TPA Benowo. Pada tahun 2021,"
      },
      {
        "startFrame": 351,
        "endFrame": 487,
        "text": "pemerintah meresmikan fasilitas pengolahan sampah menjadi energi listrik"
      },
      {
        "startFrame": 487,
        "endFrame": 635,
        "text": "dengan kapasitas gasifikasi seribu ton per hari. Namun pada tahun 2025,"
      },
      {
        "startFrame": 635,
        "endFrame": 753,
        "text": "sampah yang masuk sudah mencapai 1.624 ton setiap hari,"
      },
      {
        "startFrame": 753,
        "endFrame": 870,
        "text": "naik 5,7 persen dibanding tahun sebelumnya. Artinya,"
      },
      {
        "startFrame": 870,
        "endFrame": 1005,
        "text": "sekitar 624 ton residu atau 38,4 persen sampah terus menumpuk di zona"
      },
      {
        "startFrame": 1005,
        "endFrame": 1085,
        "text": "landfill setiap hari. Di sisi hulu,"
      },
      {
        "startFrame": 1085,
        "endFrame": 1179,
        "text": "pengurangan sampah baru mencapai 7,43 persen,"
      },
      {
        "startFrame": 1179,
        "endFrame": 1314,
        "text": "jauh di bawah target Perwali 64 tahun 2018 sebesar 35,29 persen."
      },
      {
        "startFrame": 1314,
        "endFrame": 1371,
        "text": "Risiko penumpukan ini nyata,"
      },
      {
        "startFrame": 1371,
        "endFrame": 1501,
        "text": "termasuk insiden kebakaran Blok 1B seluas 900 meter persegi pada Juli"
      },
      {
        "startFrame": 1501,
        "endFrame": 1573,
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
    "audioSec": 48.02,
    "durationInFrames": 1475,
    "subtitles": [
      {
        "startFrame": 9,
        "endFrame": 139,
        "text": "Untuk menjawab akar masalah hilir dan hulu tanpa membebani APBD,"
      },
      {
        "startFrame": 139,
        "endFrame": 199,
        "text": "kami merancang SIGAP Sampah,"
      },
      {
        "startFrame": 199,
        "endFrame": 340,
        "text": "sistem pemantauan tonase aktual harian dan peringatan dini kapasitas TPA"
      },
      {
        "startFrame": 340,
        "endFrame": 435,
        "text": "Benowo. Berdasarkan analisis AHP dan WDM,"
      },
      {
        "startFrame": 435,
        "endFrame": 573,
        "text": "kami memilih arsitektur IoT Hibrida dengan skor tertinggi 3,76."
      },
      {
        "startFrame": 573,
        "endFrame": 710,
        "text": "Sistem ini terdiri dari empat lapisan: perangkat lapangan berupa Smart"
      },
      {
        "startFrame": 710,
        "endFrame": 835,
        "text": "Scale IoT di 9 TPS3R utama, integrasi jembatan timbang TPA,"
      },
      {
        "startFrame": 835,
        "endFrame": 941,
        "text": "serta aplikasi PWA ringan bagi ratusan TPS kecil."
      },
      {
        "startFrame": 941,
        "endFrame": 1086,
        "text": "Data dikirim melalui jaringan 4G LTE menggunakan protokol MQTT dengan ring"
      },
      {
        "startFrame": 1086,
        "endFrame": 1224,
        "text": "buffer offline menuju Cloud Jakarta yang patuh UU PDP 27 tahun 2022,"
      },
      {
        "startFrame": 1224,
        "endFrame": 1363,
        "text": "lalu diolah menjadi peringatan dini berlatensi di bawah lima menit bagi"
      },
      {
        "startFrame": 1363,
        "endFrame": 1456,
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
    "audioSec": 29.74,
    "durationInFrames": 927,
    "subtitles": [
      {
        "startFrame": 9,
        "endFrame": 111,
        "text": "Sekarang mari kita lihat langsung prototipe web SIGAP Sampah yang telah"
      },
      {
        "startFrame": 111,
        "endFrame": 176,
        "text": "berjalan. Pada halaman beranda publik,"
      },
      {
        "startFrame": 176,
        "endFrame": 282,
        "text": "masyarakat dan pemangku kepentingan dapat melihat kondisi beban TPA Benowo"
      },
      {
        "startFrame": 282,
        "endFrame": 311,
        "text": "secara terbuka."
      },
      {
        "startFrame": 311,
        "endFrame": 411,
        "text": "Grafik aliran Sankey menampilkan perbandingan nyata antara sampah yang"
      },
      {
        "startFrame": 411,
        "endFrame": 458,
        "text": "masuk 1.624 ton per hari,"
      },
      {
        "startFrame": 458,
        "endFrame": 546,
        "text": "kapasitas olah gasifikasi PSEL sebesar seribu ton per hari,"
      },
      {
        "startFrame": 546,
        "endFrame": 650,
        "text": "dan selisih residu 624 ton per hari yang masih menumpuk di landfill."
      },
      {
        "startFrame": 650,
        "endFrame": 752,
        "text": "Desain antarmuka ini dibuat bersih dan informatif agar persoalan sampah"
      },
      {
        "startFrame": 752,
        "endFrame": 836,
        "text": "kota mudah dipahami oleh pemerintah, kader lingkungan,"
      },
      {
        "startFrame": 836,
        "endFrame": 907,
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
    "audioSec": 46.76,
    "durationInFrames": 1437,
    "subtitles": [
      {
        "startFrame": 9,
        "endFrame": 118,
        "text": "Inti pengumpulan data otomatis kami adalah perangkat keras Smart Scale"
      },
      {
        "startFrame": 118,
        "endFrame": 186,
        "text": "modular yang dipasang di 9 TPS3R utama."
      },
      {
        "startFrame": 186,
        "endFrame": 264,
        "text": "Pada tampilan tiga dimensi interaktif di dasbor,"
      },
      {
        "startFrame": 264,
        "endFrame": 380,
        "text": "petugas dapat memutar sudut pandang dari isometrik, depan, samping,"
      },
      {
        "startFrame": 380,
        "endFrame": 455,
        "text": "hingga atas. Saat tombol Bongkar ditekan,"
      },
      {
        "startFrame": 455,
        "endFrame": 564,
        "text": "terlihat susunan komponen internalnya secara jelas: dek timbang dengan"
      },
      {
        "startFrame": 564,
        "endFrame": 657,
        "text": "empat sensor load cell, modul penguat ADC 24-bit HX711,"
      },
      {
        "startFrame": 657,
        "endFrame": 728,
        "text": "mikrokontroler ESP32, layar OLED SSD1306,"
      },
      {
        "startFrame": 728,
        "endFrame": 840,
        "text": "serta empat tombol fisik untuk memilih kategori organik, anorganik,"
      },
      {
        "startFrame": 840,
        "endFrame": 880,
        "text": "residu, dan kirim."
      },
      {
        "startFrame": 880,
        "endFrame": 979,
        "text": "Seluruh elektronik dilindungi casing IP65 tahan air dan debu,"
      },
      {
        "startFrame": 979,
        "endFrame": 1085,
        "text": "dilengkapi panel surya, baterai cadangan, heartbeat 15 detik,"
      },
      {
        "startFrame": 1085,
        "endFrame": 1195,
        "text": "serta ring buffer lokal agar data tetap aman saat sinyal terputus."
      },
      {
        "startFrame": 1195,
        "endFrame": 1230,
        "text": "Pada simulasi Wokwi,"
      },
      {
        "startFrame": 1230,
        "endFrame": 1343,
        "text": "timbangan memakai skala 1 banding 100 dan mengirim data real-time melalui"
      },
      {
        "startFrame": 1343,
        "endFrame": 1418,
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
    "audioSec": 37.8,
    "durationInFrames": 1168,
    "subtitles": [
      {
        "startFrame": 9,
        "endFrame": 105,
        "text": "Untuk ratusan TPS kecil yang belum memakai timbangan sensor,"
      },
      {
        "startFrame": 105,
        "endFrame": 217,
        "text": "kami menyediakan Progressive Web App berukuran di bawah 30 megabita."
      },
      {
        "startFrame": 217,
        "endFrame": 320,
        "text": "Setelah masuk dengan autentikasi sesi terenkripsi scrypt dan cookie"
      },
      {
        "startFrame": 320,
        "endFrame": 338,
        "text": "HttpOnly,"
      },
      {
        "startFrame": 338,
        "endFrame": 455,
        "text": "petugas lapangan dapat mencatat setoran hanya dalam maksimal tiga klik."
      },
      {
        "startFrame": 455,
        "endFrame": 574,
        "text": "Pertama, pilih titik TPS dan ikon kategori sampah: organik, anorganik,"
      },
      {
        "startFrame": 574,
        "endFrame": 615,
        "text": "atau residu. Kedua,"
      },
      {
        "startFrame": 615,
        "endFrame": 727,
        "text": "masukkan berat timbangan misalnya 180 kilogram dan ambil foto bukti wajib"
      },
      {
        "startFrame": 727,
        "endFrame": 845,
        "text": "untuk mencegah input fiktif. Ketiga, tekan tombol Kirim Setoran."
      },
      {
        "startFrame": 845,
        "endFrame": 938,
        "text": "Sistem langsung memvalidasi rentang berat secara otomatis,"
      },
      {
        "startFrame": 938,
        "endFrame": 997,
        "text": "menyimpan secara lokal bila offline,"
      },
      {
        "startFrame": 997,
        "endFrame": 1149,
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
    "audioSec": 37.96,
    "durationInFrames": 1173,
    "subtitles": [
      {
        "startFrame": 9,
        "endFrame": 93,
        "text": "Seluruh kiriman dari Smart Scale IoT, PWA petugas,"
      },
      {
        "startFrame": 93,
        "endFrame": 203,
        "text": "dan jembatan timbang TPA langsung bermuara di Dasbor Eksekutif DLH."
      },
      {
        "startFrame": 203,
        "endFrame": 306,
        "text": "Di bagian atas tampil ringkasan real-time: tonase masuk hari ini,"
      },
      {
        "startFrame": 306,
        "endFrame": 400,
        "text": "proyeksi akhir hari, serta proyeksi penumpukan residu."
      },
      {
        "startFrame": 400,
        "endFrame": 500,
        "text": "Panel peringatan di sisi kanan otomatis memicu status WASPADA bila"
      },
      {
        "startFrame": 500,
        "endFrame": 560,
        "text": "proyeksi melampaui rata-rata 30 hari,"
      },
      {
        "startFrame": 560,
        "endFrame": 670,
        "text": "dan status KRITIS ketika proyeksi residu melewati ambang batas DLH."
      },
      {
        "startFrame": 670,
        "endFrame": 790,
        "text": "Di bawahnya, pimpinan DLH dapat membaca grafik tren harian selama 30 hari,"
      },
      {
        "startFrame": 790,
        "endFrame": 907,
        "text": "komposisi sampah organik, anorganik, dan residu, rata-rata bulanan,"
      },
      {
        "startFrame": 907,
        "endFrame": 961,
        "text": "daftar 5 titik pengirim terbesar,"
      },
      {
        "startFrame": 961,
        "endFrame": 1074,
        "text": "serta riwayat setoran terbaru yang dapat difilter menurut sumber sensor,"
      },
      {
        "startFrame": 1074,
        "endFrame": 1154,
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
    "audioSec": 25.19,
    "durationInFrames": 790,
    "subtitles": [
      {
        "startFrame": 9,
        "endFrame": 38,
        "text": "Pada menu Titik,"
      },
      {
        "startFrame": 38,
        "endFrame": 146,
        "text": "DLH dapat memantau peta interaktif yang mencakup 31 kecamatan di Kota"
      },
      {
        "startFrame": 146,
        "endFrame": 257,
        "text": "Surabaya beserta 21 titik timbang aktif yang terdiri dari 9 TPS3R Smart"
      },
      {
        "startFrame": 257,
        "endFrame": 304,
        "text": "Scale dan 12 klaster TPS."
      },
      {
        "startFrame": 304,
        "endFrame": 405,
        "text": "Gradasi warna choropleth menunjukkan tingkat beban sampah di tiap"
      },
      {
        "startFrame": 405,
        "endFrame": 425,
        "text": "kecamatan,"
      },
      {
        "startFrame": 425,
        "endFrame": 541,
        "text": "sehingga DLH dapat segera melihat wilayah mana yang mengirim residu paling"
      },
      {
        "startFrame": 541,
        "endFrame": 676,
        "text": "tinggi. Saat pin diklik, muncul rincian status perangkat, mode pencatatan,"
      },
      {
        "startFrame": 676,
        "endFrame": 771,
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
    "audioSec": 38.98,
    "durationInFrames": 1204,
    "subtitles": [
      {
        "startFrame": 9,
        "endFrame": 138,
        "text": "Keunggulan utama SIGAP Sampah dalam menjaga integritas data adalah modul"
      },
      {
        "startFrame": 138,
        "endFrame": 252,
        "text": "Pencocokan atau Rekonsiliasi Hulu ke Hilir. Setiap hari,"
      },
      {
        "startFrame": 252,
        "endFrame": 378,
        "text": "sistem membandingkan total catatan tonase dari hulu dengan angka resmi"
      },
      {
        "startFrame": 378,
        "endFrame": 505,
        "text": "jembatan timbang TPA Benowo menggunakan batas toleransi plus minus lima"
      },
      {
        "startFrame": 505,
        "endFrame": 636,
        "text": "persen. Pada data simulasi 30 hari ini, 29 hari tercatat cocok,"
      },
      {
        "startFrame": 636,
        "endFrame": 767,
        "text": "sementara satu hari pada 29 November menunjukkan selisih anomali minus 12"
      },
      {
        "startFrame": 767,
        "endFrame": 826,
        "text": "persen atau sekitar 185 ton."
      },
      {
        "startFrame": 826,
        "endFrame": 957,
        "text": "Sistem langsung menandai hari tersebut dengan warna merah dan menyertakan"
      },
      {
        "startFrame": 957,
        "endFrame": 1084,
        "text": "tabel angka harian agar DLH dapat mengaudit indikasi salah timbang atau"
      },
      {
        "startFrame": 1084,
        "endFrame": 1184,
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
    "audioSec": 43.01,
    "durationInFrames": 1325,
    "subtitles": [
      {
        "startFrame": 9,
        "endFrame": 60,
        "text": "Selain pemantauan harian,"
      },
      {
        "startFrame": 60,
        "endFrame": 193,
        "text": "dasbor juga menyediakan modul Simulasi What-If untuk mendukung perumusan"
      },
      {
        "startFrame": 193,
        "endFrame": 246,
        "text": "kebijakan berbasis data."
      },
      {
        "startFrame": 246,
        "endFrame": 356,
        "text": "Dengan menggeser persentase pengurangan sampah di sumber,"
      },
      {
        "startFrame": 356,
        "endFrame": 446,
        "text": "DLH dapat melihat dampaknya secara seketika."
      },
      {
        "startFrame": 446,
        "endFrame": 537,
        "text": "Pada kondisi sekarang tanpa tambahan pemilahan,"
      },
      {
        "startFrame": 537,
        "endFrame": 638,
        "text": "residu masih menumpuk lebih dari 600 ton per hari."
      },
      {
        "startFrame": 638,
        "endFrame": 770,
        "text": "Ketika slider diarahkan ke target Perwali 64 tahun 2018 sebesar 35,29"
      },
      {
        "startFrame": 770,
        "endFrame": 913,
        "text": "persen, penumpukan residu turun drastis menjadi hanya 51 ton per hari."
      },
      {
        "startFrame": 913,
        "endFrame": 1011,
        "text": "Bahkan bila pemilahan hulu mencapai 38,4 persen,"
      },
      {
        "startFrame": 1011,
        "endFrame": 1147,
        "text": "Surabaya mencapai titik impas nol residu di landfill karena seluruh sampah"
      },
      {
        "startFrame": 1147,
        "endFrame": 1305,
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
    "audioSec": 33.89,
    "durationInFrames": 1051,
    "subtitles": [
      {
        "startFrame": 9,
        "endFrame": 48,
        "text": "Pada menu Pengaturan,"
      },
      {
        "startFrame": 48,
        "endFrame": 170,
        "text": "admin DLH memiliki kendali penuh untuk mengkalibrasi ambang kritis residu"
      },
      {
        "startFrame": 170,
        "endFrame": 234,
        "text": "dan batas toleransi rekonsiliasi."
      },
      {
        "startFrame": 234,
        "endFrame": 358,
        "text": "Tersedia pula fitur Mode Pengamatan selama satu hingga dua bulan awal agar"
      },
      {
        "startFrame": 358,
        "endFrame": 477,
        "text": "tim dapat menguji kalibrasi alarm tanpa mengirim notifikasi palsu."
      },
      {
        "startFrame": 477,
        "endFrame": 577,
        "text": "Untuk pelaporan nasional ke Kementerian Lingkungan Hidup,"
      },
      {
        "startFrame": 577,
        "endFrame": 684,
        "text": "petugas tidak perlu lagi mengetik ulang data secara manual."
      },
      {
        "startFrame": 684,
        "endFrame": 769,
        "text": "Cukup satu klik pada tombol Unduh JSON Hari Ini,"
      },
      {
        "startFrame": 769,
        "endFrame": 890,
        "text": "sistem langsung menghasilkan berkas terstruktur yang siap diintegrasikan"
      },
      {
        "startFrame": 890,
        "endFrame": 1032,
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
    "audioSec": 39.95,
    "durationInFrames": 1233,
    "subtitles": [
      {
        "startFrame": 9,
        "endFrame": 126,
        "text": "Keterlibatan warga menjadi kunci keberhasilan pemilahan dari rumah tangga."
      },
      {
        "startFrame": 126,
        "endFrame": 246,
        "text": "Melalui Portal Layanan Publik SIGAP Sampah, tersedia lima layanan terpadu."
      },
      {
        "startFrame": 246,
        "endFrame": 363,
        "text": "Pertama, tab Kepatuhan untuk pelaporan pemilahan harian oleh Horeka, RW,"
      },
      {
        "startFrame": 363,
        "endFrame": 441,
        "text": "dan Bank Sampah yang diverifikasi DLH. Kedua,"
      },
      {
        "startFrame": 441,
        "endFrame": 541,
        "text": "tab KPI Kelurahan yang membuka capaian pemilahan 21 kelurahan secara"
      },
      {
        "startFrame": 541,
        "endFrame": 669,
        "text": "transparan. Ketiga, tab Poin Insentif untuk mengapresiasi RW, Bank Sampah,"
      },
      {
        "startFrame": 669,
        "endFrame": 747,
        "text": "dan pelaku usaha yang aktif memilah. Keempat,"
      },
      {
        "startFrame": 747,
        "endFrame": 843,
        "text": "tab Aduan Warga TPA yang memudahkan masyarakat sekitar TPA Benowo"
      },
      {
        "startFrame": 843,
        "endFrame": 949,
        "text": "melaporkan keluhan bau atau asap langsung dari ponsel dengan nomor tiket"
      },
      {
        "startFrame": 949,
        "endFrame": 1000,
        "text": "yang dapat dilacak. Kelima,"
      },
      {
        "startFrame": 1000,
        "endFrame": 1105,
        "text": "tab Privasi dan Data yang menjamin persetujuan serta jejak audit sesuai"
      },
      {
        "startFrame": 1105,
        "endFrame": 1213,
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
    "audioSec": 42.06,
    "durationInFrames": 1296,
    "subtitles": [
      {
        "startFrame": 9,
        "endFrame": 112,
        "text": "Dengan implementasi bertahap selama sembilan bulan,"
      },
      {
        "startFrame": 112,
        "endFrame": 247,
        "text": "SIGAP Sampah menghadirkan dampak nyata di empat dimensi: keputusan DLH"
      },
      {
        "startFrame": 247,
        "endFrame": 312,
        "text": "berlatensi di bawah lima menit,"
      },
      {
        "startFrame": 312,
        "endFrame": 450,
        "text": "pemantauan residu 624 ton per hari untuk mencegah kebakaran landfill,"
      },
      {
        "startFrame": 450,
        "endFrame": 544,
        "text": "transparansi KPI 21 kelurahan dan aduan warga,"
      },
      {
        "startFrame": 544,
        "endFrame": 675,
        "text": "serta efisiensi APBD melalui arsitektur IoT hibrida di 9 TPS3R."
      },
      {
        "startFrame": 675,
        "endFrame": 737,
        "text": "Standar terbuka MQTT, REST,"
      },
      {
        "startFrame": 737,
        "endFrame": 874,
        "text": "dan JSON SIPSN juga membuat solusi ini siap direplikasi ke kota lain di"
      },
      {
        "startFrame": 874,
        "endFrame": 960,
        "text": "Indonesia. Kami, Erlinda, Oryza,"
      },
      {
        "startFrame": 960,
        "endFrame": 1071,
        "text": "dan Fika dari Departemen Teknologi Informasi FTEIC ITS,"
      },
      {
        "startFrame": 1071,
        "endFrame": 1277,
        "text": "mengucapkan terima kasih. SIGAP Sampah: Sampah terpantau, Surabaya lega."
      }
    ]
  }
] as const;
