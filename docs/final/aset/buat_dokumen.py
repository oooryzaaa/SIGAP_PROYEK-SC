"""Bangun docs/final/Proposal_SIGAP_Sampah_Final.docx (+PDF via Microsoft Word) dan PERUBAHAN.md
dari Proposal_1_SC.docx. Berkas sumber hanya dibaca."""
import copy
import difflib
import re
from pathlib import Path

import docx
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Emu, Pt, RGBColor

HERE = Path(__file__).resolve().parent
FINAL = HERE.parent
ROOT = FINAL.parents[1]
SRC = ROOT / "Proposal_1_SC.docx"
OUT = FINAL / "Proposal_SIGAP_Sampah_Final.docx"
PDF = OUT.with_suffix(".pdf")

DEEP, NIGHT, LEAF = RGBColor(0x1B, 0x6B, 0x36), RGBColor(0x0B, 0x3B, 0x2E), RGBColor(0x5F, 0xAE, 0x20)
INK, MUTED = RGBColor(0x22, 0x2B, 0x22), RGBColor(0x5B, 0x6B, 0x57)
HEAD_FONT, BODY_FONT = "Segoe UI", "Calibri"
TEXT_W = Cm(16)

src = docx.Document(str(SRC))
blocks = list(src.element.body.iterchildren())


def ptext(i):
    return docx.text.paragraph.Paragraph(blocks[i], src).text


# ---------------------------------------------------------------- koreksi teks
CHANGES = []  # (lokasi, sebelum, sesudah, alasan)
T = {i: re.sub(r"\s+", " ", ptext(i)).strip() for i, b in enumerate(blocks) if b.tag == qn("w:p")}


def fix(i, old, new, why, where):
    assert old in T[i], (i, old, T[i])
    T[i] = T[i].replace(old, new, 1).strip()
    CHANGES.append((where, old, new or "(dihapus)", why))


# Kalimat yang terpotong oleh section break di berkas asli disambung kembali.
for a, b in ((36, 37), (37, 38), (44, 45)):
    if a == 36:
        T[36] = T[36] + " " + T[37]
        first = 36
    if a == 37:
        T[36] = T[36] + " " + T[38]
    if a == 44:
        T[44] = T[44] + " " + T[45]
del T[37], T[38], T[45]
CHANGES.append(("Bab 1 (tiga paragraf)", "Kalimat terputus oleh section break setelah \"sekitar\", \"organik lainnya)\", dan \"kelalaian\"",
                "Disambung dalam satu paragraf (teks tidak berubah)", "Tata letak; sesuai paragraf pada Bab 1-3.pdf"))

W = "Prototipe nyatanya emulasi Wokwi (prototype/README.md, docs/AGENTS.md; fact-checker C3)"
fix(19, "“satu nyata, sisanya simulasi”", "“satu perangkat teremulasi (Wokwi), sisanya simulasi”", W, "Abstrak")
fix(62, "“satu nyata, sisanya simulasi”", "“satu perangkat teremulasi (Wokwi), sisanya simulasi”", W, "3.1 butir 4")
fix(148, "“satu nyata, sisanya simulasi”. Satu smart scale fisik skala mini mewakili",
    "“satu perangkat teremulasi, sisanya simulasi”. Satu smart scale skala mini yang diemulasikan di Wokwi mewakili", W, "5.1")
fix(91, "satu smart scale fisik skala mini yang dibangun", "satu smart scale skala mini yang diemulasikan di Wokwi (ESP32 + HX711 + load cell 5 kg)", W, "4.1.1")
fix(149, "Smart scale fisik. ESP32, HX711, dan load cell membaca bobot nyata dan mengirimkannya",
    "Smart scale teremulasi. ESP32, HX711, dan load cell pada simulator Wokwi membaca bobot dari penggeser beban dan mengirimkannya", W, "5.1 komponen 1")
fix(168, "beban diletakkan di smart scale fisik", "beban diatur pada smart scale di Wokwi", W, "5.2 alur demonstrasi")

fix(35, "(yang pada portal indikatif SIPSN tercatat berlabel tahun 2025 dengan proyeksi timbulan 2025 sebesar 667,87 ribu ton)",
    "(Kepwali yang sama memproyeksikan timbulan 2025 sekitar 667,87 ribu ton)",
    "Terverifikasi pada Kepwali 210/2025 hlm. 11-12; label portal SIPSN tidak dapat diverifikasi (F3)", "Bab 1")
fix(36, "±623,95 ton/hari (atau ±624 ton/hari)", "623,95 ton/hari", "Bahasa: angka diulang dan didahului \"sekitar\" (fact-checker 2D)", "Bab 1")
fix(36, "jauh di bawah target 35,29% dalam", "jauh di bawah target tahun 2024 sebesar 35,29% dalam", "Kepwali 210/2025: 35,29% adalah target tahun 2024 (F14)", "Bab 1")
fix(36, "mencapai sekitar 60% (Pemerintah Kota Surabaya, 2023)", "mencapai sekitar 60% dari sampah yang masuk ke TPA Benowo (Pemerintah Kota Surabaya, 2023)",
    "Sumber surabaya.go.id berita 74939: basisnya sampah masuk TPA (F2)", "Bab 1")
fix(36, "pada 19 Juli 2026 pukul 18.49–23.58 WIB", "pada 19 Juli 2026 (dilaporkan pukul 18.49 WIB dan dinyatakan kondusif pukul 23.58 WIB)",
    "Jawa Pos: 18.49 waktu laporan, 23.58 kondusif (F10)", "Bab 1")
fix(44, "kepatuhannya tidak terpantau, pendekatan", "kepatuhannya tidak terpantau; selain itu, pendekatan", "Bahasa (2D)", "Bab 1")
fix(55, "residu tertimbun", "residu tertimbun?", "Tanda tanya hilang; ada di Bab 1-3.pdf", "Bab 2 pertanyaan 3")
fix(81, "Ruang Batasan dan Lingkup", "Batasan dan Ruang Lingkup", "Salah susun kata (2D)", "Judul Bab 4")
fix(64, "Manfaat:", "Manfaat", "Titik dua pada judul (2D)", "Judul 3.2")
fix(75, "mencapai sekitar 60% dari total timbulan dengan komponen utama sisa makanan sebesar 55,5%",
    "mencapai sekitar 60% dari sampah yang masuk ke TPA Benowo, dengan komponen utama timbulan berupa sisa makanan sebesar 55,5%",
    "Basis 60% adalah sampah masuk TPA (F2)", "3.2.3")
fix(88, "Data dashboard", "Data dasbor", "Konsistensi istilah (2D)", "4.1.1")
fix(141, "Permen LHK No. 6 Tahun 2022 tersedia", "Permen LHK No. 6 Tahun 2022 (Kementerian Lingkungan Hidup dan Kehutanan, 2022) tersedia",
    "Disebut tanpa entri pustaka (B7)", "4.3.1")
fix(147, "dan Paket B (IoT di seluruh TPS).", "dan Paket B (IoT di seluruh TPS) 3,42.",
    "Spreadsheet (31), sheet 2.3 AHP dan WDM, sel E27 = 3.42 (C5)", "5.1")
sens = " Uji sensitivitas menunjukkan Paket C tidak lagi unggul bila bobot Biaya dikali 1,5 atau 2, atau bobot Kinerja dikali 0,5."
T[147] += sens
CHANGES.append(("5.1", "(tidak ada)", sens.strip(), "Spreadsheet (31), sheet 2.3, sel B35 (C6)"))
fix(150, "komposisi organik 55,5%", "komposisi organik sekitar 60% (sisa makanan 55,5%)",
    "Kode prototipe backend/history.py memakai organik 60% (C14)", "5.1 komponen 2")
fix(154, "setara angka target Perwali,", "setara angka target Perwali untuk tahun 2024,", "Kepwali 210/2025 (F14)", "5.1")
T[176] += " Spesifikasi konverter HX711 mengacu pada lembar data produsen (Avia Semiconductor, n.d.)."
CHANGES.append(("5.3.1", "(tidak ada)", "Spesifikasi konverter HX711 mengacu pada lembar data produsen (Avia Semiconductor, n.d.).", "Entri pustaka tidak pernah disitasi (B6)"))
fix(182, "Rangkaian smart scale prototipe (ESP32 + HX711 + load cell)", "Purwarupa industrial dan rangkaian smart scale pada emulasi Wokwi (ESP32 + HX711 + load cell)", W, "Caption Gambar 3")
fix(188, "sesuai UU Pelindungan Data Pribadi.", "sesuai UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi (Republik Indonesia, 2022).", "Nomor UU dan sitasi (B7)", "5.3.2")
fix(190, "Flowchart System", "Flowchart Sistem", "Bahasa (2D)", "Judul 5.3.3")
fix(238, "Layar yang perlu ditampilkan:", "Layar yang ditampilkan:", "Kalimat catatan draf; layar kini sudah dimuat", "Bab 6")

# Penyelarasan Round 9: penomoran Tabel 1-7, urutan kronologis Gambar 1-9, status PoC F-05..F-08, dan rincian Bab 6
fix(39, "Tabel 1.1.", "Tabel 1.", "Standarisasi penomoran berurutan Tabel 1–Tabel 7 (C12)", "Bab 1")
fix(40, "Tabel 1.1 Perbandingan Hasil Penyaringan APKL dan Pemeringkatan USG Tiga Isu Kandidat Kota Surabaya",
    "Tabel 1. Perbandingan hasil penyaringan APKL dan pemeringkatan USG tiga isu kandidat Kota Surabaya",
    "Standarisasi penomoran berurutan Tabel 1–Tabel 7 (C12)", "Tabel 1")
fix(155, "Tabel 1", "Tabel 3", "Standarisasi penomoran berurutan Tabel 1–Tabel 7 (C12)", "5.1")
fix(156, "Tabel 1.", "Tabel 3.", "Standarisasi penomoran berurutan Tabel 1–Tabel 7 (C12)", "Tabel 3")
fix(161, "(Gambar 2)", "(Gambar 1)", "Urutan kronologis Gambar 1–Gambar 9 (C12)", "5.2")
fix(171, "Gambar 1.", "Gambar 2.", "Urutan kronologis Gambar 1–Gambar 9 (C12)", "5.3")
fix(173, "Gambar 1.", "Gambar 2.", "Urutan kronologis Gambar 1–Gambar 9 (C12)", "Caption Gambar 2")
fix(176, "Tabel 2 membedakan perangkat keras untuk rancangan implementasi dan untuk prototipe.",
    "Tabel 4 membedakan perangkat keras untuk rancangan implementasi dan untuk prototipe, sedangkan purwarupa industrial dan skema rangkaian emulasi Wokwi (ESP32 + HX711 + load cell) ditunjukkan pada Gambar 3.",
    "Penomoran Tabel 4 dan rujukan kronologis Gambar 3 (C12)", "5.3.1")
fix(177, "Tabel 2.", "Tabel 4.", "Standarisasi penomoran berurutan Tabel 1–Tabel 7 (C12)", "Tabel 4")
fix(182, "Gambar 4.", "Gambar 3.", "Urutan kronologis Gambar 1–Gambar 9 (C12)", "Caption Gambar 3")
fix(185, "Tabel 3.", "Tabel 5.", "Standarisasi penomoran berurutan Tabel 1–Tabel 7 (C12)", "Tabel 5")
fix(191, "Gambar 3", "Gambar 4", "Urutan kronologis Gambar 1–Gambar 9 (C12)", "5.3.3")
fix(193, "Gambar 3.", "Gambar 4.", "Urutan kronologis Gambar 1–Gambar 9 (C12)", "Caption Gambar 4")
fix(195, "Gambar 2.", "Gambar 1.", "Urutan kronologis Gambar 1–Gambar 9 (C12)", "Caption Gambar 1")
fix(210, "Prototipe dikembangkan lebih dulu sebagai bukti konsep dengan cakupan F-01 sampai F-04 yang berfungsi penuh, ditambah rekonsiliasi dan panel what-if.",
    "Prototipe dikembangkan sebagai bukti konsep (PoC) yang telah menjalankan fitur F-01 hingga F-08 (termasuk modul Portal Layanan PoC), rekonsiliasi hulu–hilir, panel simulasi what-if, serta endpoint ekspor tiruan SIPSN dengan data sintetis terkalibrasi.",
    "Menyelaraskan status PoC F-05 s.d. F-08 pada Portal Layanan PoC", "5.4.4")
fix(213, "Uji coba mengikuti kriteria verifikasi pada kebutuhan sistem:",
    "Tabel 6 merangkum skenario uji beserta kriteria lulus berdasarkan kebutuhan sistem:",
    "Menyebutkan Tabel 6 pada teks dan standarisasi nomor tabel (C12)", "5.4.5")
fix(214, "Tabel 4.", "Tabel 6.", "Standarisasi penomoran berurutan Tabel 1–Tabel 7 (C12)", "Tabel 6")
fix(227, "Menyelesaikan prototipe dan video demonstrasi dengan cakupan F-01 sampai F-04, rekonsiliasi, dan panel what-if.",
    "Menuntaskan validasi prototipe PoC (cakupan F-01 sampai F-08 pada Portal Layanan PoC, rekonsiliasi, panel what-if, serta ekspor tiruan SIPSN berbasis data sintetis terkalibrasi) bersama DLH sebelum uji lapangan.",
    "Menyelaraskan rencana jangka pendek dengan cakupan PoC F-01 s.d. F-08 yang sudah berjalan", "5.5.1")
fix(228, "Melakukan survei lapangan untuk memverifikasi asumsi timbangan TPS3R, cakupan 4G, dan akses data jembatan timbang.",
    "Melakukan survei lapangan ke 9 TPS3R dan TPA Benowo untuk memverifikasi kondisi timbangan, cakupan 4G, dan akses data jembatan timbang.",
    "Menegaskan fokus survei lapangan 9 TPS3R dan verifikasi akses jembatan timbang", "5.5.1")
fix(239, T[239],
    "PWA petugas TPS (Gambar 5): antarmuka ponsel untuk input tonase maksimal 3 klik dengan tombol kategori besar, foto bukti, dan umpan balik validasi.",
    "Penyelarasan deskripsi Bab 6 dengan Gambar 5", "Bab 6")
fix(240, T[240],
    "Dasbor Ringkasan, Peta 31 Kecamatan, dan Smart Scale 3D (Gambar 6): grafik tonase masuk harian terhadap kapasitas 1.000 ton/hari, peta sebaran titik timbang 31 kecamatan Surabaya, serta model Smart Scale 3D.",
    "Penyelarasan deskripsi Bab 6 dengan Gambar 6", "Bab 6")
fix(241, T[241],
    "Status Kritis, Peringatan Dini, Beranda, dan Autentikasi (Gambar 7): tampilan status KRITIS dan peringatan WASPADA/KRITIS di dasbor (integrasi notifikasi Telegram tersedia opsional melalui bot webhook), bersama halaman beranda dan masuk portal.",
    "Penyelarasan deskripsi Bab 6 dengan Gambar 7 tanpa mengklaim tangkapan layar Telegram", "Bab 6")
fix(242, T[242],
    "Rekonsiliasi Hulu–Hilir dan Simulasi What-If (Gambar 8): perbandingan selisih tonase hulu–TPA selama 30 hari serta simulasi interaktif target pengurangan Perwali 35,29% hingga titik impas 38,4%.",
    "Penyelarasan deskripsi Bab 6 dengan Gambar 8", "Bab 6")
fix(243, T[243],
    "Pengaturan Admin, Ekspor SIPSN, dan Portal Layanan Publik (Gambar 9): konfigurasi ambang kritis, toleransi selisih, mode pengamatan, dan unduhan JSON SIPSN, bersama Portal Layanan Publik untuk KPI kelurahan, poin insentif, dan aduan warga.",
    "Penyelarasan deskripsi Bab 6 dengan Gambar 9", "Bab 6")
fix(248, "Tabel 5.", "Tabel 7.", "Standarisasi penomoran berurutan Tabel 1–Tabel 7 (C12)", "Tabel 7")

REMOVED = {131: "Catatan draf tertinggal (C2)", 180: "Catatan draf tertinggal; harga komponen belum ada dan tidak dikarang (C2)"}
for i, why in REMOVED.items():
    CHANGES.append(("4.2.3" if i == 131 else "5.3.1", T[i], "(dihapus)", why))
for i in (172, 181, 192, 194, 244):
    CHANGES.append(("Placeholder gambar", T[i], "(diganti gambar)", "Diisi diagram/tangkapan layar; draf dihapus (C1)"))

# ---------------------------------------------------------------- dokumen baru
doc = docx.Document()


def set_font(style, name, size, color=INK, bold=False, italic=False):
    f = style.font
    f.name, f.size, f.bold, f.italic = name, Pt(size), bold, italic
    f.color.rgb = color
    rpr = style.element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    for k in list(rf.attrib):
        del rf.attrib[k]
    for k in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(k), name)


def style(name, base=None, **pf):
    try:
        s = doc.styles[name]
    except KeyError:
        s = doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
    if base:
        s.base_style = doc.styles[base]
    for k, v in pf.items():
        setattr(s.paragraph_format, k, v)
    return s


s = style("Normal", space_before=Pt(0), space_after=Pt(6), line_spacing=1.15, widow_control=True)
set_font(s, BODY_FONT, 11.5)
lang = OxmlElement("w:lang")
lang.set(qn("w:val"), "id-ID")
s.element.get_or_add_rPr().append(lang)
J = WD_ALIGN_PARAGRAPH.JUSTIFY
s = style("Heading 1", space_before=Pt(0), space_after=Pt(14), keep_with_next=True, line_spacing=1.1, page_break_before=True)
set_font(s, HEAD_FONT, 16, NIGHT, True)
s.element.pPr.append(parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="12" w:space="5" w:color="96D435"/></w:pBdr>'))
s = style("Heading 2", space_before=Pt(12), space_after=Pt(6), keep_with_next=True, line_spacing=1.1)
set_font(s, HEAD_FONT, 12.5, DEEP, True)
s = style("Heading 3", space_before=Pt(8), space_after=Pt(4), keep_with_next=True, line_spacing=1.1)
set_font(s, HEAD_FONT, 11, DEEP, True)
s = style("Judul Depan", "Normal", space_after=Pt(14), keep_with_next=True)
set_font(s, HEAD_FONT, 16, NIGHT, True)
s = style("Isi", "Normal", alignment=J)
s = style("Butir", "Isi", space_after=Pt(3))
s = style("Caption Gambar", "Normal", alignment=WD_ALIGN_PARAGRAPH.CENTER, space_before=Pt(4), space_after=Pt(12))
set_font(s, BODY_FONT, 10, MUTED, True)
s = style("Caption Tabel", "Normal", alignment=WD_ALIGN_PARAGRAPH.CENTER, space_before=Pt(8), space_after=Pt(5), keep_with_next=True)
set_font(s, BODY_FONT, 10, MUTED, True)
s = style("Gambar", "Normal", alignment=WD_ALIGN_PARAGRAPH.CENTER, keep_with_next=True, space_before=Pt(6), space_after=Pt(0), line_spacing=1.0)
s = style("Sel Tabel", "Normal", space_after=Pt(0), line_spacing=1.0)
set_font(s, BODY_FONT, 9.5)
s = style("Pustaka", "Normal", left_indent=Cm(1.25), first_line_indent=Cm(-1.25), space_after=Pt(8))
for name, ind, bold, before in (("toc 1", 0, True, 5), ("toc 2", 0.6, False, 1), ("toc 3", 1.2, False, 0), ("table of figures", 0, False, 2)):
    s = style(name, "Normal", left_indent=Cm(ind), space_before=Pt(before), space_after=Pt(1), line_spacing=1.05)
    set_font(s, BODY_FONT, 11, INK, bold)
    s.paragraph_format.tab_stops.add_tab_stop(TEXT_W, WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
    if name == "table of figures":
        s.paragraph_format.right_indent = Cm(1.0)

# penomoran: bullet dan angka
numbering = doc.part.numbering_part.element


def new_abstract(aid, fmt, text, left):
    a = parse_xml(
        f'<w:abstractNum {nsdecls("w")} w:abstractNumId="{aid}"><w:multiLevelType w:val="singleLevel"/><w:lvl w:ilvl="0">'
        f'<w:start w:val="1"/><w:numFmt w:val="{fmt}"/><w:lvlText w:val="{text}"/><w:lvlJc w:val="left"/>'
        f'<w:pPr><w:ind w:left="{left}" w:hanging="360"/></w:pPr></w:lvl></w:abstractNum>')
    numbering.insert(0, a)


new_abstract(90, "decimal", "%1.", 720)
new_abstract(91, "bullet", "•", 1080)
_nums = {}


def num_for(src_num):
    """Satu instance penomoran per daftar sumber, sehingga penomoran mulai ulang seperti aslinya."""
    if src_num not in _nums:
        z = src.part.numbering_part.element
        aid = next(n for n in z.findall(qn("w:num")) if n.get(qn("w:numId")) == src_num).find(qn("w:abstractNumId")).get(qn("w:val"))
        a = next(a for a in z.findall(qn("w:abstractNum")) if a.get(qn("w:abstractNumId")) == aid)
        bullet = a.find(qn("w:lvl")).find(qn("w:numFmt")).get(qn("w:val")) == "bullet"
        n = numbering.add_num(91 if bullet else 90)
        n.add_lvlOverride(ilvl=0).add_startOverride(1)
        _nums[src_num] = n.numId
    return _nums[src_num]


def src_numid(i):
    n = blocks[i].find(".//" + qn("w:numPr"))
    return None if n is None else n.find(qn("w:numId")).get(qn("w:val"))


ITALIC = re.compile(r"(smart scale|Smart scale|Smart Scale|real-time|heartbeat|load cell|load time|what-if|Proof of Concept|proof of concept|"
                    r"Smart Environment|Smart Governance|Smart Society|Smart Economy|e-katalog|marketplace)")


FIG_CAPS = []  # (bookmark_name, caption_text)
TBL_CAPS = []  # (bookmark_name, caption_text)
_BM_ID = 100


def add_bookmark(paragraph, bm_name):
    global _BM_ID
    _BM_ID += 1
    p_el = paragraph._p
    start = OxmlElement("w:bookmarkStart")
    start.set(qn("w:id"), str(_BM_ID))
    start.set(qn("w:name"), bm_name)
    end = OxmlElement("w:bookmarkEnd")
    end.set(qn("w:id"), str(_BM_ID))
    ppr = p_el.find(qn("w:pPr"))
    if ppr is not None:
        ppr.addnext(start)
    else:
        p_el.insert(0, start)
    p_el.append(end)


def para(text, st="Isi", italic_terms=False):
    p = doc.add_paragraph(style=st)
    if italic_terms:
        for k, part in enumerate(ITALIC.split(text)):
            if part:
                p.add_run(part).italic = bool(k % 2)
    else:
        p.add_run(text)
    if st == "Caption Gambar":
        bm = f"fig_{len(FIG_CAPS) + 1}"
        add_bookmark(p, bm)
        FIG_CAPS.append((bm, text))
    elif st == "Caption Tabel":
        bm = f"tbl_{len(TBL_CAPS) + 1}"
        add_bookmark(p, bm)
        TBL_CAPS.append((bm, text))
    return p


def listed(i, italic_terms=False):
    p = para(T[i], "Butir", italic_terms=italic_terms)
    nid = src_numid(i)
    p._p.get_or_add_pPr().get_or_add_numPr().get_or_add_numId().val = num_for(nid)
    p._p.pPr.numPr.get_or_add_ilvl().val = 0
    return p


_EXTRA_BULLET_NUMID = None


def bullet_para(text, italic_terms=True):
    global _EXTRA_BULLET_NUMID
    if _EXTRA_BULLET_NUMID is None:
        n = numbering.add_num(91)
        n.add_lvlOverride(ilvl=0).add_startOverride(1)
        _EXTRA_BULLET_NUMID = n.numId
    p = para(text, "Butir", italic_terms=italic_terms)
    p._p.get_or_add_pPr().get_or_add_numPr().get_or_add_numId().val = _EXTRA_BULLET_NUMID
    p._p.pPr.numPr.get_or_add_ilvl().val = 0
    return p


def field(paragraph, instr, placeholder="1"):
    def run(xml):
        r = paragraph.add_run()
        r._r.append(parse_xml(xml))
    run(f'<w:fldChar {nsdecls("w")} w:fldCharType="begin" w:dirty="true"/>')
    run(f'<w:instrText {nsdecls("w")} xml:space="preserve"> {instr} </w:instrText>')
    run(f'<w:fldChar {nsdecls("w")} w:fldCharType="separate"/>')
    paragraph.add_run(placeholder)
    run(f'<w:fldChar {nsdecls("w")} w:fldCharType="end"/>')


def shade(cell, color):
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="{color}"/>'))


def render_table(rows, widths, centers=(), merge_col0_groups=()):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    b = "".join(f'<w:{e} w:val="single" w:sz="4" w:space="0" w:color="B9D7A5"/>' for e in ("top", "left", "bottom", "right", "insideH", "insideV"))
    pr = t._tbl.tblPr
    pr.append(parse_xml(f'<w:tblBorders {nsdecls("w")}>{b}</w:tblBorders>'))
    pr.append(parse_xml(f'<w:tblCellMar {nsdecls("w")}><w:top w:w="45" w:type="dxa"/><w:left w:w="90" w:type="dxa"/>'
                        f'<w:bottom w:w="45" w:type="dxa"/><w:right w:w="90" w:type="dxa"/></w:tblCellMar>'))
    for gc, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), widths):
        gc.set(qn("w:w"), str(int(w * 567)))
    merged_starts = {r0: r1 for r0, r1 in merge_col0_groups}
    merged_skip = {r for r0, r1 in merge_col0_groups for r in range(r0 + 1, r1 + 1)}
    for r0, r1 in merge_col0_groups:
        t.cell(r0, 0).merge(t.cell(r1, 0))
    for r, row in enumerate(rows):
        trpr = t.rows[r]._tr.get_or_add_trPr()
        trpr.append(OxmlElement("w:cantSplit"))
        if r == 0:
            trpr.append(OxmlElement("w:tblHeader"))
        for c, val in enumerate(row):
            if c == 0 and r in merged_skip:
                continue
            cell = t.cell(r, c)
            cell.width = Cm(widths[c])
            cell.vertical_alignment = 1
            p = cell.paragraphs[0]
            p.style = doc.styles["Sel Tabel"]
            run = p.add_run(val)
            if r == 0:
                shade(cell, "1B6B36")
                run.bold = True
                run.font.color.rgb = RGBColor(255, 255, 255)
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            elif c == 0 and r in merged_starts:
                shade(cell, "F1F8EA")
                run.bold = True
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                if r % 2 == 0:
                    shade(cell, "F1F8EA")
                if c in centers:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            # jaga tabel pendek tetap satu halaman
            if r < len(rows) - 1 and len(rows) <= 11:
                p.paragraph_format.keep_with_next = True
    return t


def table(i, widths, centers=(), cell_fix=None):
    old = docx.table.Table(blocks[i], src)
    rows = [[re.sub(r"[ \t]+", " ", c.text).strip() for c in r.cells] for r in old.rows]
    for (r, c), (new, why, where) in (cell_fix or {}).items():
        CHANGES.append((f"{where}, baris {r} kolom {c + 1}", rows[r][c], new, why))
        rows[r][c] = new
    return render_table(rows, widths, centers=centers)


def picture(name, width=None, height=None, alt=""):
    p = doc.add_paragraph(style="Gambar")
    shape = p.add_run().add_picture(str(HERE / name), width=width, height=height)
    shape._inline.docPr.set("descr", alt)
    return p


def floating(run, path, w, h, x, y, alt=""):
    """Gambar mengambang di belakang teks, posisi relatif halaman."""
    shape = run.add_picture(str(path), width=w, height=h)
    inline = shape._inline
    inline.docPr.set("descr", alt)
    anchor = parse_xml(
        f'<wp:anchor {nsdecls("wp", "a", "r")} distT="0" distB="0" distL="0" distR="0" simplePos="0" relativeHeight="0" '
        f'behindDoc="1" locked="0" layoutInCell="1" allowOverlap="1"><wp:simplePos x="0" y="0"/>'
        f'<wp:positionH relativeFrom="page"><wp:posOffset>{int(x)}</wp:posOffset></wp:positionH>'
        f'<wp:positionV relativeFrom="page"><wp:posOffset>{int(y)}</wp:posOffset></wp:positionV>'
        f'<wp:extent cx="{int(w)}" cy="{int(h)}"/><wp:wrapNone/></wp:anchor>')
    for tag in ("wp:docPr", "wp:cNvGraphicFramePr", "a:graphic"):
        el = inline.find(qn(tag))
        if el is not None:
            anchor.append(el)
    inline.getparent().replace(inline, anchor)


def page_setup(sec, top=2.55, bottom=2.45):
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(2.5)
    sec.top_margin, sec.bottom_margin = Cm(top), Cm(bottom)
    sec.header_distance, sec.footer_distance = Cm(0.45), Cm(0.38)


def page_numbering(sec, fmt):
    for old in sec._sectPr.findall(qn("w:pgNumType")):
        sec._sectPr.remove(old)
    el = OxmlElement("w:pgNumType")
    el.set(qn("w:fmt"), fmt)
    el.set(qn("w:start"), "1")
    sec._sectPr.find(qn("w:pgMar")).addnext(el)


# ---- sampul
cover = doc.sections[0]
page_setup(cover)
p = doc.add_paragraph()
floating(p.add_run(), HERE / "sampul.png", Cm(21), Cm(29.7), 0, 0,
         "Sampul. " + T[0] + ". Disusun Oleh: Arya Bisma Putra Refman (5027241036), Fika Arka Nuriyah (5027241071), "
         "Oryza Qiara Ramadhani (5027241084). Departemen Teknologi Informasi, FTEIC, Institut Teknologi Sepuluh Nopember, Surabaya 2026.")
CHANGES.append(("Sampul", "Judul, \"Disusun Oleh :\", tiga nama + NRP, logo, departemen",
                "Sampul desain baru dengan isi sama, ditambah label \"Proposal Proyek Smart City\", \"Kelompok 7\", kelas, "
                "tiga kata kunci fitur, truk sampah 3D + TPA Benowo, dan foto asli 3 anggota Kelompok 7",
                "Permintaan pemilik; identitas dari Bab 1-3.pdf, foto/, dan README.md"))

# ---- bagian depan
front = doc.add_section(WD_SECTION.NEW_PAGE)
page_setup(front)
page_numbering(front, "lowerRoman")
front.header.is_linked_to_previous = False
front.footer.is_linked_to_previous = False

hp = front.header.paragraphs[0]
hp.paragraph_format.space_before = Pt(0)
hp.paragraph_format.space_after = Pt(0)
floating(hp.add_run(), HERE / "header-band.png", Cm(21), Cm(1.90), 0, 0, "Header SIGAP Sampah")
floating(hp.add_run(), HERE / "watermark.png", Cm(9.5), Cm(9.5), Cm(5.75), Cm(10.1), "Watermark emblem SIGAP Sampah")

fp = front.footer.paragraphs[0]
fp.style = doc.styles["Normal"]
fp.paragraph_format.space_before = Pt(0)
fp.paragraph_format.space_after = Pt(0)
fp.paragraph_format.line_spacing = 1.0
fp._p.get_or_add_pPr().append(parse_xml(
    f'<w:tabs {nsdecls("w")}>'
    f'<w:tab w:val="clear" w:pos="4536"/><w:tab w:val="clear" w:pos="9072"/>'
    f'<w:tab w:val="center" w:pos="8731"/></w:tabs>'
))
foot_h = Cm(1.65)
floating(fp.add_run(), HERE / "footer-band.png", Cm(21), foot_h, 0, Cm(29.7) - foot_h, "Footer SIGAP Sampah dengan siluet Patung Sura dan Baya")
fp.add_run("\t")
n0 = len(fp.runs)
field(fp, "PAGE")
for r in fp.runs[n0:]:
    r.font.name, r.font.size, r.font.bold = HEAD_FONT, Pt(11), True
    r.font.color.rgb = NIGHT

h = para(T[18], "Heading 1")
h.paragraph_format.page_break_before = False
para(T[19])
k = doc.add_paragraph(style="Isi")
label, rest = T[20].split(":", 1)
k.add_run(label + ":").bold = True
k.add_run(rest).italic = True


def front_title(text):
    p = para(text, "Judul Depan")
    p.paragraph_format.page_break_before = True


front_title(T[22])
field(doc.add_paragraph(style="toc 1"), r'TOC \o "1-3" \h \z \u', "Daftar isi")
front_title(T[26])
fig_list_anchor = doc.add_paragraph(style="table of figures")
p = para("Daftar Tabel", "Judul Depan")
p.paragraph_format.space_before = Pt(22)
tbl_list_anchor = doc.add_paragraph(style="table of figures")
CHANGES += [
    ("Daftar Isi", "Daftar isi manual/blok lama (nomor halaman salah, entri \"a. Tujuan\" tidak cocok)", "Daftar isi otomatis dengan nomor halaman nyata", "C11"),
    ("Daftar Gambar", "Daftar manual 4 gambar + \"Gambar 5–9\" tanpa halaman", "Daftar otomatis dengan nomor halaman", "Permintaan pemilik"),
    ("Daftar Tabel", "(tidak ada)", "Ditambahkan setelah Daftar Gambar", "Permintaan pemilik (C12)"),
]

# ---- isi
body = doc.add_section(WD_SECTION.NEW_PAGE)
page_setup(body)
page_numbering(body, "decimal")

first = para(T[34], "Heading 1")
first.paragraph_format.page_break_before = False
for i in (35, 36, 39):
    para(T[i], italic_terms=True)
para(T[40], "Caption Tabel")
table(42, [1.1, 5.9, 1.7, 2.9, 1.7, 2.7], centers=(0, 2, 3, 4, 5))
para(T[44]).paragraph_format.space_before = Pt(10)
para(T[46], italic_terms=True)

para(T[49], "Heading 1")
para(T[50])
para(T[51])
for i in (53, 54, 55):
    listed(i)

para(T[57], "Heading 1")
para(T[58], "Heading 2")
for i in range(59, 63):
    listed(i)
para(T[64], "Heading 2")
for i in range(65, 79):
    if i in T and T[i]:
        listed(i) if src_numid(i) else para(T[i], "Heading 3")

para(T[81], "Heading 1")
para(T[83], "Heading 2")
para(T[85], "Heading 3")
for i in range(86, 92):
    listed(i)
para(T[93], "Heading 3")


def grouped(rng):
    """Daftar dua tingkat: butir bernomor (judul kelompok) diikuti bullet."""
    for i in rng:
        p = listed(i)
        if _nums[src_numid(i)] and p._p.pPr.numPr.numId.val and src_numid(i) in HEAD_NUMS:
            for r in p.runs:
                r.bold = True
            p.paragraph_format.keep_with_next = True


HEAD_NUMS = {"5", "8", "7", "25"}
grouped(range(94, 100))
para(T[101], "Heading 2")
para(T[103], "Heading 3")
grouped(range(104, 108))
para(T[109], "Heading 3")
grouped(range(110, 120))
h423 = para(T[121], "Heading 3")
h423.paragraph_format.page_break_before = True
p_423 = para("Jadwal pengembangan, implementasi, dan evaluasi sistem disusun selama sembilan bulan dalam tiga fase utama sebagaimana dirangkum pada Tabel 2.")
p_423.paragraph_format.keep_with_next = True
para("Tabel 2. Jadwal pengembangan, implementasi, dan evaluasi SIGAP Sampah (9 bulan)", "Caption Tabel")


def tbl_rows(idx):
    old = docx.table.Table(blocks[idx], src)
    return [[re.sub(r"[ \t]+", " ", c.text).strip() for c in r.cells] for r in old.rows[1:]]


ROADMAP_ROWS = (
    [["Fase", "Bulan", "Kegiatan", "Keluaran"]]
    + [["Pengembangan\n(3 bulan)", *r] for r in tbl_rows(123)]
    + [["Implementasi\n(4 bulan)", *r] for r in tbl_rows(126)]
    + [["Evaluasi\n(2 bulan)", *r] for r in tbl_rows(129)]
)
render_table(ROADMAP_ROWS, [3.0, 1.3, 6.7, 5.0], centers=(0, 1), merge_col0_groups=((1, 3), (4, 6), (7, 8)))
CHANGES.append(("4.2.3", "3 tabel terpisah tanpa nomor (Fase Pengembangan, Implementasi, Evaluasi)",
                "Digabung menjadi Tabel 2 (Fase | Bulan | Kegiatan | Keluaran) selama 9 bulan",
                "Konsistensi penomoran Tabel 1–7 dan sinkronisasi roadmap presentasi (C12)"))
para(T[133], "Heading 2")
para(T[135], "Heading 3")
grouped(range(136, 143))
para("4.3.2 Keterbatasan Penelitian", "Heading 3")
LIMITS = [
    "Pengujian prototipe (PoC) masih memakai satu unit smart scale teremulasi di Wokwi beserta simulator data sintetis terkalibrasi angka resmi tahun 2025, sehingga belum merepresentasikan data operasional riil DLH Kota Surabaya.",
    "Survei fisik terhadap kondisi timbangan di 9 TPS3R aktif, cakupan sinyal 4G di lokasi, serta izin akses API atau ekspor data jembatan timbang PT Sumber Organik belum dilaksanakan pada tahap penyusunan proposal ini.",
    "Model perhitungan pada panel simulasi skenario (what-if) bersifat ilustratif linier dengan asumsi setiap tambahan pengurangan di sumber langsung menurunkan tonase masuk TPA Benowo secara proporsional.",
]
for lim in LIMITS:
    bullet_para(lim, italic_terms=True)
CHANGES.append(("4.3.2", "(tidak ada)", "Subbab 4.3.2 Keterbatasan Penelitian dengan 3 butir keterbatasan PoC, survei fisik, dan model what-if",
                "Melengkapi pasangan judul Bab 4.3 Asumsi dan Keterbatasan Penelitian (C13)"))

para(T[144], "Heading 1")
para(T[146], "Heading 2")
para(T[147], italic_terms=True)
para(T[148], italic_terms=True)
for i in range(149, 154):
    listed(i)
para(T[154], italic_terms=True)
para(T[155])
para(T[156], "Caption Tabel")
POC_PORTAL = "Fitur F-05 s.d. F-08 telah diimplementasikan pada Portal Layanan PoC (layanan.html)"
table(157, [2.0, 7.1, 2.4, 4.5], centers=(0, 2), cell_fix={
    (5, 3): ("Berfungsi (Portal Layanan PoC)", POC_PORTAL, "Tabel 3"),
    (6, 3): ("Berfungsi (Portal Layanan PoC)", POC_PORTAL, "Tabel 3"),
    (7, 3): ("Berfungsi (Portal Layanan PoC)", POC_PORTAL, "Tabel 3"),
    (8, 3): ("Berfungsi (Portal Layanan PoC)", POC_PORTAL, "Tabel 3"),
})

para(T[160], "Heading 2")
para(T[161])
for i in range(162, 168):
    listed(i)
para(T[168], italic_terms=True)
picture("g2-dfd.png", width=Cm(15.6), alt="Data Flow Diagram (DFD) solusi PoC")
para(T[195], "Caption Gambar")

para(T[170], "Heading 2")
para(T[171], italic_terms=True)
picture("g1-arsitektur.png", width=Cm(15.6), alt="Arsitektur sistem empat lapis SIGAP Sampah")
para(T[173], "Caption Gambar")
para(T[175], "Heading 3")
para(T[176], italic_terms=True)
para(T[177], "Caption Tabel")
OLD_PROTO = "Spesifikasi emulasi Wokwi (firmware/wokwi/diagram.json); fact-checker C3"
table(178, [3.1, 4.7, 4.0, 4.2], cell_fix={
    (1, 2): ("ESP32 DevKit (emulasi Wokwi)", OLD_PROTO, "Tabel 4"),
    (2, 2): ("HX711 (emulasi Wokwi)", OLD_PROTO, "Tabel 4"),
    (3, 2): ("Load cell 5 kg (emulasi Wokwi)", OLD_PROTO, "Tabel 4"),
    (4, 2): ("Wi-Fi virtual Wokwi (ESP32)", OLD_PROTO, "Tabel 4"),
    (5, 2): ("Tidak ada (disimulasikan)", OLD_PROTO, "Tabel 4"),
})
picture("g4-wokwi.png", width=Cm(15.8), alt="Purwarupa industrial dan rangkaian smart scale pada emulasi Wokwi")
para(T[182], "Caption Gambar", italic_terms=False)
para(T[184], "Heading 3")
para("Tabel 5 merangkum rincian komponen perangkat lunak beserta teknologi dan fungsinya pada prototipe.")
CHANGES.append(("5.3.2", "(tidak ada)", "Kalimat pengantar yang merujuk Tabel 5", "Setiap tabel dirujuk eksplisit di teks"))
para(T[185], "Caption Tabel")
ST = "Disesuaikan dengan kode prototipe (fact-checker C4)"
table(186, [3.2, 5.6, 7.2], cell_fix={
    (2, 1): ("Skrip Python yang mem-publish MQTT (alternatif HTTP)", ST, "Tabel 5"),
    (2, 2): ("Membangkitkan data 8 TPS3R dan jembatan timbang TPA; data TPS manual dan mode replay 30 hari dijalankan backend", ST, "Tabel 5"),
    (3, 1): ("MQTT, broker publik HiveMQ (broker.hivemq.com); QoS 0 pada firmware, QoS 1 pada simulator dan subscriber", ST, "Tabel 5"),
    (3, 2): ("Menerima telemetri perangkat", ST, "Tabel 5"),
    (4, 1): ("FastAPI + SQLite", ST, "Tabel 5"),
    (5, 1): ("Progressive Web App (HTML, CSS, JavaScript)", ST, "Tabel 5"),
    (6, 1): ("HTML, CSS, dan JavaScript", ST, "Tabel 5"),
    (7, 1): ("Bot Telegram (opsional, diatur lewat variabel lingkungan); email belum diimplementasikan", ST, "Tabel 5"),
})
para(T[188]).paragraph_format.space_before = Pt(10)
para(T[190], "Heading 3")
para(T[191], italic_terms=True)
picture("g3-flowchart.png", width=Cm(15.6), alt="Flowchart logika validasi dan peringatan dini")
para(T[193], "Caption Gambar")

para(T[197], "Heading 2")
para(T[198])
for h_i, p_i in ((200, 201), (203, 204), (206, 207), (209, 210)):
    para(T[h_i], "Heading 3")
    para(T[p_i], italic_terms=True)
para(T[212], "Heading 3")
para(T[213])
para(T[214], "Caption Tabel")
table(215, [2.6, 6.8, 6.6], cell_fix={
    (1, 1): ("Input satu hari penuh di minimal 3 titik (pada PoC: 1 smart scale teremulasi di Wokwi + titik simulasi + input manual)", W, "Tabel 6"),
})
for h_i, p_i in ((218, 219), (221, 222)):
    para(T[h_i], "Heading 3")
    para(T[p_i], italic_terms=True)
para(T[224], "Heading 2")
para(T[226], "Heading 3")
for i in range(227, 230):
    listed(i, italic_terms=True)
para(T[231], "Heading 3")
for i in range(232, 236):
    listed(i)

para(T[237], "Heading 1")
para(T[238])
for i in range(239, 244):
    listed(i, italic_terms=True)
SHOTS = [
    ("g5-pwa.png", dict(width=Cm(11.0)), "Gambar 5. PWA petugas TPS (tampilan ponsel): form input dengan foto bukti (kiri) dan hasil validasi tercatat (kanan)"),
    ("g6-ringkasan.png", dict(width=TEXT_W), "Gambar 6. Dasbor DLH (tampilan laptop): ringkasan tonase harian, peta 31 kecamatan Surabaya, dan Smart Scale 3D"),
    ("g7-notifikasi.png", dict(width=TEXT_W), "Gambar 7. Status Kritis serta peringatan WASPADA dan KRITIS di dasbor, bersama halaman beranda dan autentikasi SIGAP (tampilan laptop)"),
    ("g8-gabung.png", dict(width=Cm(14.5)), "Gambar 8. Panel rekonsiliasi hulu–hilir 30 hari (atas) dan panel simulasi what-if target Perwali 35,29% (bawah, tampilan laptop)"),
    ("g9-atur.png", dict(width=TEXT_W), "Gambar 9. Halaman admin pengaturan ambang dan ekspor SIPSN (atas) serta Portal Layanan Publik KPI dan aduan warga (bawah, tampilan laptop)"),
]
for name, size, cap in SHOTS:
    picture(name, alt=cap, **size)
    para(cap, "Caption Gambar")
CHANGES.append(("Bab 6", "Satu caption \"Gambar 5–9. Tangkapan layar mockup dan prototipe\"",
                "Lima caption: " + "; ".join(c for _, _, c in SHOTS),
                "Satu gambar per layar, mengikuti urutan daftar layar; data pada layar adalah data sintetis replay \"Hari kritis\""))
p = para("Data pada tangkapan layar adalah data sintetis (mode replay skenario kritis), bukan data operasional DLH.", "Isi")
p.runs[0].italic = True
CHANGES.append(("Bab 6", "(tidak ada)", p.text, "Batasan data PoC (4.1.1)"))

para(T[247], "Heading 1")
para("Tabel 7 memetakan enam kelompok target pengguna beserta peran dan antarmuka masing-masing pada sistem SIGAP Sampah.")
CHANGES.append(("Bab 7", "(tidak ada)", "Kalimat pengantar yang merujuk Tabel 7", "Setiap tabel dirujuk eksplisit di teks"))
para(T[248], "Caption Tabel")
table(249, [5.0, 7.4, 3.6])

# ---- daftar pustaka (dasar: Bab 1-3.pdf, ditambah tiga entri)
KW = "https://jdih.surabaya.go.id/uploads/peraturan/2025kepwali3578100-3-3-3-210-436-1-2-2025.pdf"
REFS = [
    "Andina, E. (2019). Analisis perilaku pemilahan sampah di Kota Surabaya. *Aspirasi: Jurnal Masalah-Masalah Sosial, 10*(2), 119–138. https://doi.org/10.46807/aspirasi.v10i2.1424",
    "Avia Semiconductor. (n.d.). *HX711: 24-bit analog-to-digital converter (ADC) for weigh scales* [Datasheet].",
    "Badan Pusat Statistik Kota Surabaya. (2026). *Kota Surabaya dalam angka 2026*. https://surabayakota.bps.go.id",
    "Dinas Lingkungan Hidup & Badan Perencanaan Pembangunan Daerah Kota Surabaya. (2026). *Data tonase sampah masuk TPA Benowo Tahun 2025 (Tabel 3.19)* [Tabel dokumen perencanaan dan evaluasi daerah]. Pemerintah Kota Surabaya.",
    "Jawa Pos. (2026, 20 Juli). *TPA Benowo Surabaya terbakar hebat usai laga Persebaya di GBT, diduga akibat flare*. https://www.jawapos.com/surabaya-raya/2607200147/tpa-benowo-surabaya-terbakar-hebat-usai-laga-persebaya-di-gbt-diduga-akibat-flare",
    "Kementerian Lingkungan Hidup. (2025). *Data timbulan sampah Kota Surabaya*. Sistem Informasi Pengelolaan Sampah Nasional (SIPSN). https://sampahnasional.kemenlh.go.id/portal-indikatif/data/timbulan-sampah",
    "Kementerian Lingkungan Hidup dan Kehutanan. (2022). *Peraturan Menteri Lingkungan Hidup dan Kehutanan Nomor 6 Tahun 2022 tentang Sistem Informasi Pengelolaan Sampah Nasional*. https://simba.menlhk.go.id/portal/uploads/dokumen/1660532566_2022pmlhk006.pdf",
    "Pemerintah Kota Surabaya. (2014). *Peraturan Daerah Kota Surabaya Nomor 5 Tahun 2014 tentang Pengelolaan Sampah dan Kebersihan di Kota Surabaya*. JDIH Kota Surabaya. https://jdih.surabaya.go.id/uploads/peraturan/perda_730.pdf",
    "Pemerintah Kota Surabaya. (2018). *Peraturan Wali Kota Surabaya Nomor 64 Tahun 2018 tentang Kebijakan dan Strategi Pengelolaan Sampah Rumah Tangga dan Sampah Sejenis Sampah Rumah Tangga*. JDIH Kota Surabaya. https://jdih.surabaya.go.id",
    "Pemerintah Kota Surabaya. (2023, 6 Juli). *Volume sampah harian di Surabaya 60 persen didominasi organik*. https://www.surabaya.go.id/id/berita/74939/volume-sampah-harian-di-surabaya-60-persen-didominasi-organik",
    "Pemerintah Kota Surabaya. (2025). *Keputusan Wali Kota Surabaya Nomor 100.3.3.3/210/436.1.2/2025 tentang Peta Jalan (Roadmap) Rencana Aksi Akselerasi Penuntasan Pengelolaan Sampah Kota Surabaya Tahun 2025–2026*. JDIH Kota Surabaya. " + KW,
    "Republik Indonesia. (2017). *Peraturan Presiden Nomor 97 Tahun 2017 tentang Kebijakan dan Strategi Nasional Pengelolaan Sampah Rumah Tangga dan Sampah Sejenis Sampah Rumah Tangga*. JDIH BPK RI. https://peraturan.bpk.go.id/Details/73225/perpres-no-97-tahun-2017",
    "Republik Indonesia. (2022). *Undang-Undang Nomor 27 Tahun 2022 tentang Pelindungan Data Pribadi*. JDIH BPK RI. https://peraturan.bpk.go.id/Details/229798/uu-no-27-tahun-2022",
    "Sosunova, I., & Porras, J. (2022). IoT-enabled smart waste management systems for smart cities: A systematic review. *IEEE Access, 10*, 73326–73363. https://doi.org/10.1109/ACCESS.2022.3188308",
    "Wibisono, H., Firdausi, F., & Kusuma, M. E. (2020). Municipal solid waste management in small and metropolitan cities in Indonesia: A review of Surabaya and Mojokerto. *IOP Conference Series: Earth and Environmental Science, 447*(1), 012050. https://doi.org/10.1088/1755-1315/447/1/012050",
]
para(T[252], "Heading 1")
for ref in REFS:
    p = doc.add_paragraph(style="Pustaka")
    for k, part in enumerate(ref.split("*")):
        if part:
            p.add_run(part).italic = bool(k % 2)
CHANGES.append(("Daftar Pustaka", "(Format APA)", "(dihapus)", "Catatan draf (2D)"))
for i in range(254, 262):
    CHANGES.append(("Daftar Pustaka (entri lama)", T[i], "Diganti daftar di baris berikut", "B1, B2, B3, B5, B8"))
for ref in REFS:
    CHANGES.append(("Daftar Pustaka (baru)", "-", ref.replace("*", ""),
                    "Basis Bab 1-3.pdf (terverifikasi fact-checker); Avia, Permen LHK, UU 27/2022 ditambahkan (B6, B7)"))
CHANGES += [
    ("Seluruh dokumen", "Ukuran Letter, format campuran", "A4, margin 2,5 cm, gaya judul/isi/tabel/caption seragam, header dan footer tema SIGAP", "Permintaan pemilik"),
    ("Seluruh dokumen", "Spasi ganda pada judul 5.2, 5.4.x, 5.5.x; \"4.1 Batasan Sistem\" bergaya Heading 1", "Spasi dirapikan; 4.1 menjadi Heading 2", "C/2D, konsistensi hierarki"),
    ("Istilah asing", "Tegak", "Sebagian dimiringkan pada paragraf isi", "2D"),
]

def populate_caption_list(anchor, entries):
    for bm, caption_text in entries:
        item = anchor.insert_paragraph_before(style="table of figures")
        item.add_run(caption_text + "\t")
        field(item, f"PAGEREF {bm} \\h", "1")
    anchor._element.getparent().remove(anchor._element)


populate_caption_list(fig_list_anchor, FIG_CAPS)
populate_caption_list(tbl_list_anchor, TBL_CAPS)

doc.core_properties.title = T[0]
doc.core_properties.author = "Kelompok 7"
doc.core_properties.last_modified_by = "Kelompok 7"
doc.core_properties.comments = ""
doc.save(str(OUT))

# ---------------------------------------------------------------- Word: perbarui TOC, simpan, ekspor PDF
import win32com.client as win32  # noqa: E402

word = win32.DispatchEx("Word.Application")
word.Visible = False
word.DisplayAlerts = 0
try:
    d = word.Documents.Open(str(OUT))
    d.EmbedTrueTypeFonts = True
    for _ in range(3):
        d.Repaginate()
        for t in d.TablesOfContents:
            t.Update()
        for t in d.TablesOfFigures:
            t.Update()
        d.Fields.Update()
    d.Save()
    d.ExportAsFixedFormat(str(PDF), 17, CreateBookmarks=1, DocStructureTags=True)
    print("halaman:", d.ComputeStatistics(2), "toc:", d.TablesOfContents.Count, "figs:", len(FIG_CAPS), "tbls:", len(TBL_CAPS))
    d.Close(False)
finally:
    word.Quit()


# ---------------------------------------------------------------- PERUBAHAN.md
def md(s):
    return s.replace("|", "\\|").replace("\n", " ")


TEAM = """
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
"""
rows = "\n".join(f"| {n} | {md(a)} | {md(b)} | {md(c)} | {md(d_)} |" for n, (a, b, c, d_) in enumerate(CHANGES, 1))
(FINAL / "PERUBAHAN.md").write_text(
    "# Perubahan teks dan tata letak proposal\n\n"
    "Sumber: `Proposal_1_SC.docx` (tidak diubah). Keluaran: `Proposal_SIGAP_Sampah_Final.docx` dan `.pdf`. "
    "Spreadsheet acuan: `SMARTCITY KEL 7 - SURABAYA (31).xlsx`; nilai sel dan gambarnya identik dengan salinan di `docs/`.\n"
    "Kode B/F/C/2D merujuk laporan fact-checker.\n\n"
    "| No | Lokasi | Sebelum | Sesudah | Alasan / bukti |\n|---|---|---|---|---|\n" + rows + "\n" + TEAM, encoding="utf-8")
print("perubahan:", len(CHANGES))
