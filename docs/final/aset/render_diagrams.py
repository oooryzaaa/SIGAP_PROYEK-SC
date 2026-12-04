"""Renderer 300-DPI berbasis Playwright HTML/SVG (Gaya GDGOC Overseas+) untuk 4 diagram SIGAP Sampah:
1. docs/final/aset/g1-arsitektur.png  (880x620 CSS px @ scale=3 -> 2640x1860 px)
2. docs/final/aset/g2-dfd.png         (940x580 CSS px @ scale=3 -> 2820x1740 px)
3. docs/final/aset/g3-flowchart.png   (880x560 CSS px @ scale=3 -> 2640x1680 px)
4. docs/final/aset/g4-wokwi.png       (920x490 CSS px @ scale=3 -> 2760x1470 px)
"""
import base64
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUTFIT_WOFF2 = ROOT / "demo-video" / "public" / "fonts" / "Outfit-var.woff2"


def load_font_css() -> str:
    if OUTFIT_WOFF2.exists():
        b64 = base64.b64encode(OUTFIT_WOFF2.read_bytes()).decode("ascii")
        return (
            "@font-face {"
            "  font-family: 'Outfit';"
            f"  src: url('data:font/woff2;base64,{b64}') format('woff2');"
            "  font-weight: 100 900;"
            "  font-style: normal;"
            "  font-display: block;"
            "}"
        )
    return ""


# ---------------------------------------------------------------------------
# Restrained SIGAP Semantic Palette (GDGOC+ White-Card Craft)
# ---------------------------------------------------------------------------
INK = "#0F241F"
BODY = "#334A43"
MUTED = "#597069"
BORDER_SOFT = "#CBD8D3"
CONN = "#4A5D68"

ANCHOR_BG = "#0B3D32"       # Deep Emerald Slate (Primary Entry/Exit Anchors & Step Badges)

OCEAN = "#23649E"           # Acquisition, Field UI & Client Apps
OCEAN_TINT = "#F3F8FC"
OCEAN_TXT = "#184B78"

EMERALD = "#157A57"         # Core Platform, Cloud & Verified/Normal
EMERALD_TINT = "#F1FAF5"
EMERALD_TXT = "#0E5A3F"

OCHRE = "#C67A19"           # Decision Engine, WASPADA & Guardrails
OCHRE_TINT = "#FFF9F0"
OCHRE_TXT = "#8C520B"

CRIMSON = "#C94242"         # KRITIS, Rejection & Anomaly
CRIMSON_TINT = "#FEF4F4"
CRIMSON_TXT = "#962929"

INDIGO = "#4E4699"          # Audit, SIPSN & Secondary Governance
INDIGO_TINT = "#F5F4FC"
INDIGO_TXT = "#3A3378"

SLATE = "#4A5D68"
SLATE_TINT = "#F8FAFC"


def wrap_doc(width: int, height: int, extra_css: str, body_html: str) -> str:
    font_face = load_font_css()
    return (
        "<!DOCTYPE html><html lang='id'><head><meta charset='utf-8'>"
        "<style>"
        f"{font_face}"
        "* { margin: 0; padding: 0; box-sizing: border-box; }"
        f"html, body {{ width: {width}px; height: {height}px; overflow: hidden; background: #FFFFFF; color: {INK}; "
        "font-family: 'Inter', 'Segoe UI', system-ui, sans-serif; -webkit-font-smoothing: antialiased; }"
        ".canvas { width: 100%; height: 100%; background: #FFFFFF; display: flex; align-items: center; justify-content: center; }"
        f"{extra_css}"
        "</style></head>"
        f"<body><div class='canvas'>{body_html}</div></body></html>"
    )


def svg_card(
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    lines: list[str],
    *,
    border: str,
    fill: str = "#FFFFFF",
    ico: str = "",
    step_num: str = "",
    badge: tuple[str, str, str] | None = None,  # (text, bg, text_col)
    title_size: float = 13.8,
    body_size: float = 11.6,
    rx: float = 9.0,
) -> str:
    out = [f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='{rx}' fill='{fill}' stroke='{border}' stroke-width='1.5'/>"]
    tx = x + 13
    ty = y + 22
    if step_num:
        out.append(f"<circle cx='{x + 21}' cy='{y + 19}' r='9' fill='{ANCHOR_BG}'/>")
        out.append(
            f"<text x='{x + 21}' y='{y + 22.8}' text-anchor='middle' font-family='Outfit' "
            f"font-size='10.8' font-weight='800' fill='#FFFFFF'>{step_num}</text>"
        )
        tx = x + 36
    out.append(
        f"<text x='{tx}' y='{ty}' font-family='Outfit' font-size='{title_size}' font-weight='700' fill='{INK}'>{title}</text>"
    )
    body_start = y + 39
    if badge:
        btxt, bbg, bcol = badge
        bw = max(86, len(btxt) * 6.4 + 18)
        out.append(f"<rect x='{x + 13}' y='{y + 30}' width='{bw:.1f}' height='20' rx='6' fill='{bbg}'/>")
        out.append(
            f"<text x='{x + 13 + bw / 2:.1f}' y='{y + 43.5}' text-anchor='middle' font-family='Outfit' "
            f"font-size='10.4' font-weight='700' fill='{bcol}'>{btxt}</text>"
        )
        body_start = y + 66
    lh = body_size * 1.36
    for idx, line in enumerate(lines):
        out.append(
            f"<text x='{x + 13}' y='{body_start + idx * lh:.1f}' font-family=\"'Segoe UI', sans-serif\" "
            f"font-size='{body_size}' font-weight='500' fill='{BODY}'>{line}</text>"
        )
    if ico:
        out.append(
            f"<g transform='translate({x + w - 21},{y + h - 19})' stroke='{border}' fill='none' "
            f"stroke-width='1.5' stroke-linecap='round' stroke-linejoin='round' opacity='0.88'>{ico}</g>"
        )
    return "".join(out)


def svg_anchor(
    x: float,
    y: float,
    w: float,
    h: float,
    title_lines: list[str],
    sub_lines: list[str],
    ico: str = "",
) -> str:
    out = [f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='10' fill='{ANCHOR_BG}'/>"]
    cx = x + w / 2
    ty = y + 26
    for idx, line in enumerate(title_lines):
        out.append(
            f"<text x='{cx}' y='{ty + idx * 17:.1f}' text-anchor='middle' font-family='Outfit' "
            f"font-size='13.8' font-weight='700' fill='#FFFFFF'>{line}</text>"
        )
    sy = ty + len(title_lines) * 17 + 6
    for idx, line in enumerate(sub_lines):
        out.append(
            f"<text x='{cx}' y='{sy + idx * 15:.1f}' text-anchor='middle' font-family=\"'Segoe UI', sans-serif\" "
            f"font-size='11.2' font-weight='500' fill='rgba(255,255,255,0.86)'>{line}</text>"
        )
    if ico:
        out.append(
            f"<g transform='translate({x + w - 20},{y + h - 19})' stroke='#A7F3D0' fill='none' "
            f"stroke-width='1.55' stroke-linecap='round' stroke-linejoin='round'>{ico}</g>"
        )
    return "".join(out)


def svg_arrow(
    d: str,
    *,
    color: str = CONN,
    sw: float = 1.5,
    end_mk: str = "arrSlate",
    start_mk: str = "",
    dashed: bool = False,
) -> str:
    dash_attr = " stroke-dasharray='4 3'" if dashed else ""
    start_attr = f" marker-start='url(#{start_mk})'" if start_mk else ""
    return (
        f"<path d='{d}' fill='none' stroke='{color}' stroke-width='{sw}' stroke-linecap='round' "
        f"stroke-linejoin='round'{dash_attr}{start_attr} marker-end='url(#{end_mk})'/>"
    )


def svg_halo_label(
    x: float,
    y: float,
    lines: list[str],
    *,
    color: str = BODY,
    size: float = 10.6,
    bold: bool = False,
    anchor: str = "middle",
    bg: str = "#FFFFFF",
) -> str:
    fw = "700" if bold else "600"
    max_len = max(len(s) for s in lines)
    w = max_len * (size * 0.56) + 8
    lh = size * 1.25
    h = len(lines) * lh + 3
    rx_x = x - w / 2 if anchor == "middle" else (x - 4 if anchor == "start" else x - w + 4)
    out = [f"<rect x='{rx_x:.1f}' y='{y - h / 2:.1f}' width='{w:.1f}' height='{h:.1f}' rx='3' fill='{bg}'/>"]
    sy = y - ((len(lines) - 1) * lh) / 2 + size * 0.35
    for idx, line in enumerate(lines):
        out.append(
            f"<text x='{x:.1f}' y='{sy + idx * lh:.1f}' text-anchor='{anchor}' "
            f"font-family=\"'Segoe UI', sans-serif\" font-size='{size}' font-weight='{fw}' fill='{color}'>{line}</text>"
        )
    return "".join(out)


def svg_chip(x: float, y: float, text: str, bg: str, border: str, txt_col: str, align: str = "left") -> str:
    w = max(56, len(text) * 6.4 + 16)
    h = 20
    rx_x = x if align == "left" else x - w
    return (
        f"<rect x='{rx_x:.1f}' y='{y:.1f}' width='{w:.1f}' height='{h}' rx='5' fill='{bg}' stroke='{border}' stroke-width='1.1'/>"
        f"<text x='{rx_x + w / 2:.1f}' y='{y + 13.6:.1f}' text-anchor='middle' font-family='Outfit' "
        f"font-size='10.5' font-weight='700' fill='{txt_col}'>{text}</text>"
    )


def marker_defs() -> str:
    colors = [
        ("arrSlate", CONN),
        ("arrOcean", OCEAN),
        ("arrEmerald", EMERALD),
        ("arrOchre", OCHRE),
        ("arrCrimson", CRIMSON),
        ("arrIndigo", INDIGO),
        ("arrSlateStart", CONN),
        ("arrOceanStart", OCEAN),
        ("arrEmeraldStart", EMERALD),
    ]
    out = ["<defs>"]
    for mid, col in colors:
        if mid.endswith("Start"):
            out.append(
                f"<marker id='{mid}' viewBox='0 0 10 10' refX='2' refY='5' markerWidth='6' markerHeight='6' orient='auto'>"
                f"<path d='M9 1.5L1 5L9 8.5Z' fill='{col}'/></marker>"
            )
        else:
            out.append(
                f"<marker id='{mid}' viewBox='0 0 10 10' refX='8.5' refY='5' markerWidth='6' markerHeight='6' orient='auto'>"
                f"<path d='M1 1.5L9 5L1 8.5Z' fill='{col}'/></marker>"
            )
    out.append("</defs>")
    return "".join(out)


# ---------------------------------------------------------------------------
# 1. g1-arsitektur.png (880x620 CSS px @ scale=3 -> 2640x1860 px)
# ---------------------------------------------------------------------------
def build_g1_html() -> str:
    W, H = 880, 620

    # Minimal 18x18 monochrome icons centered at (0,0)
    i_scale = "<rect x='-7' y='-1' width='14' height='7' rx='1.5'/><path d='M-5-1l1.5-4h7L5-1M-4-7a5 5 0 0 1 8 0'/>"
    i_truck = "<path d='M-8 6H8M-7 3V-4H2v7M2-1h4l2 4v0H2'/><circle cx='-4.5' cy='4.5' r='1.7'/><circle cx='5' cy='4.5' r='1.7'/>"
    i_phone = "<rect x='-5' y='-8' width='10' height='16' rx='2'/><path d='M-2.5-3h5v5h-5zM-1 5.5h2'/>"
    i_gateway = "<rect x='-8' y='-5' width='6' height='10' rx='1.2'/><path d='M-2 0h4m0-4h4m-4 4h4m-4 4h4M2-4v8'/><circle cx='7' cy='-4' r='1.3'/><circle cx='7' cy='0' r='1.3'/><circle cx='7' cy='4' r='1.3'/>"
    i_db = "<ellipse cx='0' cy='-5.5' rx='6.5' ry='2.4'/><path d='M-6.5-5.5v11c0 1.3 2.9 2.4 6.5 2.4s6.5-1.1 6.5-2.4v-11'/><path d='M-6.5 0c0 1.3 2.9 2.4 6.5 2.4s6.5-1.1 6.5-2.4'/>"
    i_gear = "<circle cx='0' cy='0' r='2.6'/><path d='M0-7v2m0 10v2M-7 0h2m10 0h2M-5-5l1.5 1.5m7 7L5 5M5-5L3.5-3.5m-7 7L-5 5'/>"
    i_officer = "<rect x='-5.5' y='-8' width='11' height='16' rx='2'/><path d='M-2.5 0l2 2 3.5-4M-2 5h4'/>"
    i_msg = "<path d='M-7-6h14v9H-2l-4 3v-3h-1Z'/>"
    i_api = "<path d='M2-7h-7a2 2 0 0 0-2 2v10a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V-2Z'/><path d='M2-7v5h5M-3 2h5m-2-2 2 2-2 2'/>"
    i_monitor = "<rect x='-8' y='-6' width='16' height='10' rx='1.5'/><path d='M-3 7h6M0 4v3M-4 1v-2M0 1v-4M4 1v-1.5'/>"
    i_wrench = "<path d='M2-5a3.5 3.5 0 0 0-4.5 4.5L-6.5 3.5l2.5 2.5 4-4A3.5 3.5 0 0 0 4.5-2.5L2.7-.7 1.3-2.1 3.1-3.9Z'/>"
    i_users = "<circle cx='-2.5' cy='-3' r='2.5'/><circle cx='3.5' cy='-2' r='2'/><path d='M-7 6c.5-2.5 2.2-4 4.5-4s4 1.5 4.5 4M2 6c.4-1.8 1.5-2.8 3-2.8s2.5 1 2.8 2.8'/>"
    i_grad = "<circle cx='0' cy='-3' r='2.8'/><path d='M-6 6c.8-3 2.8-4.5 6-4.5s5.2 1.5 6 4.5'/>"
    i_shield = "<path d='M0-7.5 6-5v4.5C6 3.5 3.4 6.3 0 7.8-3.4 6.3-6 3.5-6-.5V-5l6-2.5Z'/><path d='m-2.2.2 1.6 1.6 3-3.2'/>"

    elems = []

    # Layer 1 Label
    elems.append(
        f"<text x='14' y='19' font-family='Outfit' font-size='11' font-weight='700' fill='{OCEAN}'>Lapis 1 &middot; Perangkat Lapangan</text>"
        f"<text x='866' y='19' text-anchor='end' font-family=\"'Segoe UI', sans-serif\" font-size='10.8' font-weight='600' fill='{MUTED}'>Akuisisi Data Kota Surabaya</text>"
    )

    # Layer 1 Cards (y=26..112, h=86)
    elems.append(svg_card(14, 26, 268, 86, "Smart Scale IoT (9 TPS3R)", ["Timbangan terpilah otomatis", "berbasis ESP32, HX711 & load cell."], border=OCEAN, ico=i_scale))
    elems.append(svg_card(306, 26, 268, 86, "Jembatan Timbang TPA", ["Ekspor data rit truk residu masuk", "TPA Benowo sebagai pembanding."], border=OCEAN, ico=i_truck))
    elems.append(svg_card(598, 26, 268, 86, "Smartphone Petugas & Warga", ["Input manual TPS kecil (&le; 3 klik", "+ foto) &amp; pelaporan aduan warga."], border=OCEAN, ico=i_phone))

    # Layer 3 Dashed Cloud Container (y=170..338)
    elems.append(
        f"<rect x='14' y='170' width='852' height='168' rx='10' fill='#FAFDFB' stroke='{EMERALD}' stroke-width='1.5' stroke-dasharray='6 4'/>"
        f"<rect x='310' y='158' width='394' height='22' rx='4' fill='#FFFFFF'/>"
        f"<text x='318' y='172.5' font-family='Outfit' font-size='11.2' font-weight='700' fill='{EMERALD_TXT}'>"
        "Lapis 3 &middot; Berjalan di Cloud Terkelola Jakarta (UU PDP 27/2022)"
        "</text>"
        "<g transform='translate(690,168.5)' stroke='#157A57' fill='none' stroke-width='1.5' stroke-linecap='round' stroke-linejoin='round'>"
        "<path d='M-5 3.5h9a3 3 0 0 0 .6-5.9A4.2 4.2 0 0 0-3-3.5 3.3 3.3 0 0 0-5 3.5Z'/></g>"
    )

    # Layer 3 Cloud Cards (y=188..324, h=136)
    elems.append(svg_card(28, 188, 252, 136, "API Gateway & MQTT", ["Validasi skema telemetri IoT,", "antrean pesan, autentikasi peran,", "serta endpoint REST API PWA."], border=INDIGO, ico=i_gateway))
    elems.append(svg_card(314, 188, 252, 136, "PostgreSQL & TimescaleDB", ["Simpan data tonase time-series,", "aduan warga, poin insentif KPI,", "serta jejak log audit terenkripsi."], border=EMERALD, ico=i_db))
    elems.append(svg_card(
        600, 188, 252, 136,
        "Mesin Peringatan & Rekonsiliasi",
        ["Baseline 30 hari, proyeksi residu", "(&minus;1.000 t) &amp; selisih hulu vs TPA."],
        border=OCHRE, fill=OCHRE_TINT,
        badge=("Evaluasi Harian & \u00b15%", OCHRE, "#FFFFFF"),
        ico=i_gear,
    ))

    # Layer 2 Routed Connectors (y=112..188)
    # 1) Smart Scale (x=148) -> API Gateway (x=148)
    elems.append(svg_arrow("M148 112 V185", color=OCEAN, end_mk="arrOcean"))
    elems.append(svg_halo_label(148, 142, ["4G LTE &middot; MQTT"], color=OCEAN_TXT))
    # 2) Jembatan Timbang (x=440) -> y=130 -> left to x=204 -> down to API Gateway (y=185)
    elems.append(svg_arrow("M440 112 V130 H204 V185", color=CONN, end_mk="arrSlate"))
    elems.append(svg_halo_label(346, 130, ["API / CSV Terjadwal"], color=BODY))
    # 3) Smartphone (x=732) -> y=148 -> left to x=246 -> down to API Gateway (y=185)
    elems.append(svg_arrow("M732 112 V148 H246 V185", color=INDIGO, end_mk="arrIndigo"))
    elems.append(svg_halo_label(506, 148, ["4G &middot; HTTPS / TLS"], color=INDIGO_TXT))
    elems.append(
        f"<text x='866' y='136' text-anchor='end' font-family='Outfit' font-size='10.6' font-weight='700' fill='{INDIGO}'>Lapis 2 &middot; Jaringan</text>"
    )

    # Intra-Cloud Horizontal Connectors
    elems.append(svg_arrow("M280 256 H311", color=CONN, end_mk="arrSlate"))
    elems.append(svg_arrow("M566 256 H597", color=OCHRE, end_mk="arrOchre", start_mk="arrSlateStart"))

    # Layer 4 Label (cleanly clear of x=182 arrow!)
    elems.append(
        f"<text x='14' y='393' font-family='Outfit' font-size='11' font-weight='700' fill='{OCEAN}'>Lapis 4 &middot; Lapisan Aplikasi</text>"
    )

    # Layer 4 Application Cards (y=402..496, h=94) - ordered to avoid ANY crossing from Layer 3
    elems.append(svg_card(14, 402, 201, 94, "PWA Petugas TPS", ["Input tonase TPS non-IoT", "(&le; 3 klik) &amp; foto bukti."], border=OCEAN, ico=i_officer, title_size=13.2, body_size=11.3))
    elems.append(svg_card(231, 402, 201, 94, "Portal Layanan & Aduan", ["Aduan warga, laporan", "pemilahan RW &amp; poin KPI."], border=OCEAN, ico=i_msg, title_size=13.2, body_size=11.3))
    elems.append(svg_card(448, 402, 201, 94, "Integrasi API SIPSN", ["Ekspor harian terstruktur", "standar Permen LHK 6/2022."], border=INDIGO, ico=i_api, title_size=13.2, body_size=11.3))
    elems.append(svg_card(665, 402, 201, 94, "Dasbor Eksekutif DLH", ["Pantau tonase, proyeksi TPA", "&amp; peringatan WASPADA/KRITIS."], border=ANCHOR_BG, ico=i_monitor, title_size=13.2, body_size=11.3))

    # Layer 3 -> Layer 4 Routed Connectors (zero crossings, zero label collisions!)
    # API Gateway (184) <-> PWA Petugas (184)
    elems.append(svg_arrow("M184 327 V399", color=OCEAN, end_mk="arrOcean", start_mk="arrOceanStart"))
    elems.append(svg_halo_label(184, 362, ["input &amp; validasi"], color=OCEAN_TXT, size=10.3))
    # API Gateway (248) -> down to y=362 -> right to 331 -> Portal Layanan (331)
    elems.append(svg_arrow("M248 327 V362 H331 V399", color=OCEAN, end_mk="arrOcean", start_mk="arrOceanStart"))
    elems.append(svg_halo_label(331, 362, ["aduan &amp; KPI"], color=OCEAN_TXT, size=10.3))
    # PostgreSQL (548) -> SIPSN (548)
    elems.append(svg_arrow("M548 324 V399", color=INDIGO, end_mk="arrIndigo"))
    elems.append(svg_halo_label(548, 362, ["JSON SIPSN"], color=INDIGO_TXT, size=10.3))
    # Mesin Peringatan (765) -> Dasbor DLH (765)
    elems.append(svg_arrow("M765 324 V399", color=CRIMSON, sw=1.7, end_mk="arrCrimson"))
    elems.append(svg_halo_label(765, 362, ["WASPADA / KRITIS"], color=CRIMSON_TXT, size=10.3, bold=True))

    # Bottom Compact 4-Column Kesiapan Pra-Implementasi Strip (y=512..608)
    elems.append(
        f"<rect x='14' y='512' width='852' height='96' rx='10' fill='{OCHRE_TINT}' stroke='{OCHRE}' stroke-width='1.4' stroke-dasharray='5 4'/>"
        f"<rect x='26' y='502' width='260' height='18' rx='4' fill='#FFFFFF'/>"
        f"<text x='32' y='515' font-family='Outfit' font-size='11' font-weight='700' fill='{OCHRE_TXT}'>"
        "Kesiapan Pra-Implementasi Kota Surabaya"
        "</text>"
    )
    risk_cols = [
        ("Infrastruktur", ["Modifikasi Smart Scale 9 TPS3R,", "survei 4G &amp; pasokan daya."], i_wrench, OCEAN),
        ("Stakeholder", ["Koordinasi API/CSV jembatan", "timbang pengelola TPA Benowo."], i_users, OCHRE),
        ("SDM &amp; Kader", ["Pendampingan kader RW &amp; petugas", "agar input &le; 3 klik minim galat."], i_grad, EMERALD),
        ("Privasi (UU PDP)", ["Cloud Jakarta, audit hibrida &amp;", "enkripsi data UU No. 27/2022."], i_shield, INDIGO),
    ]
    col_w = 852 / 4
    for idx, (rtitle, rlines, rico, rcol) in enumerate(risk_cols):
        cx0 = 14 + idx * col_w
        if idx > 0:
            elems.append(f"<line x1='{cx0:.1f}' y1='524' x2='{cx0:.1f}' y2='598' stroke='#E4C396' stroke-width='1.1' stroke-dasharray='4 3'/>")
        elems.append(f"<text x='{cx0 + 14:.1f}' y='542' font-family='Outfit' font-size='12.5' font-weight='700' fill='{INK}'>{rtitle}</text>")
        elems.append(f"<g transform='translate({cx0 + col_w - 20:.1f},537)' stroke='{rcol}' fill='none' stroke-width='1.5' stroke-linecap='round' stroke-linejoin='round'>{rico}</g>")
        for lidx, rline in enumerate(rlines):
            elems.append(
                f"<text x='{cx0 + 14:.1f}' y='{562 + lidx * 15.5:.1f}' font-family=\"'Segoe UI', sans-serif\" font-size='11.2' font-weight='500' fill='{BODY}'>{rline}</text>"
            )

    svg = f"<svg viewBox='0 0 {W} {H}' width='{W}' height='{H}' xmlns='http://www.w3.org/2000/svg'>{marker_defs()}{''.join(elems)}</svg>"
    return wrap_doc(W, H, "", svg)


# ---------------------------------------------------------------------------
# 2. g2-dfd.png (940x580 CSS px @ scale=3 -> 2820x1740 px)
# ---------------------------------------------------------------------------
def build_g2_html() -> str:
    W, H = 940, 580

    def dfd_entity(x: float, y: float, w: float, h: float, lines: list[str], *, border: str = OCEAN, solid: bool = False, ico: str = "") -> str:
        fill = ANCHOR_BG if solid else "#FFFFFF"
        tcol = "#FFFFFF" if solid else INK
        icol = "#A7F3D0" if solid else border
        out = [f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='8' fill='{fill}' stroke='{border}' stroke-width='1.5'/>"]
        lh = 14.5
        y_shift = -7.0 if ico and h < 92 else 0.0
        sy = y + h / 2 + y_shift - ((len(lines) - 1) * lh) / 2 + 4
        for idx, line in enumerate(lines):
            out.append(
                f"<text x='{x + w / 2:.1f}' y='{sy + idx * lh:.1f}' text-anchor='middle' font-family='Outfit' "
                f"font-size='11.8' font-weight='700' fill='{tcol}'>{line}</text>"
            )
        if ico:
            out.append(f"<g transform='translate({x + w - 14},{y + h - 13})' stroke='{icol}' fill='none' stroke-width='1.4' stroke-linecap='round' stroke-linejoin='round' opacity='0.88'>{ico}</g>")
        return "".join(out)

    def dfd_process(x: float, y: float, w: float, h: float, pid: str, lines: list[str], *, border: str = OCEAN, ico: str = "") -> str:
        out = [
            f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='9' fill='#FFFFFF' stroke='{border}' stroke-width='1.5'/>",
            f"<rect x='{x + 8}' y='{y + 8}' width='32' height='18' rx='5' fill='{ANCHOR_BG}'/>",
            f"<text x='{x + 24}' y='{y + 20.8}' text-anchor='middle' font-family='Outfit' font-size='10.8' font-weight='800' fill='#FFFFFF'>{pid}</text>",
        ]
        lh = 15.0
        body_cy = y + 26 + (h - 26) / 2 - (4 if ico and h < 95 else 0)
        sy = body_cy - ((len(lines) - 1) * lh) / 2 + 3
        for idx, line in enumerate(lines):
            out.append(
                f"<text x='{x + w / 2:.1f}' y='{sy + idx * lh:.1f}' text-anchor='middle' font-family='Outfit' "
                f"font-size='12' font-weight='700' fill='{INK}'>{line}</text>"
            )
        if ico:
            out.append(f"<g transform='translate({x + w - 15},{y + h - 14})' stroke='{border}' fill='none' stroke-width='1.4' stroke-linecap='round' stroke-linejoin='round' opacity='0.85'>{ico}</g>")
        return "".join(out)

    def dfd_store(x: float, y: float, w: float, h: float, did: str, lines: list[str], *, border: str = EMERALD, tint: str = EMERALD_TINT, txt_col: str = EMERALD_TXT) -> str:
        id_w = 30
        out = [
            f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='6' fill='#FFFFFF' stroke='{border}' stroke-width='1.4'/>",
            f"<path d='M{x + 6} {y} H{x + id_w} V{y + h} H{x + 6} A6 6 0 0 1 {x} {y + h - 6} V{y + 6} A6 6 0 0 1 {x + 6} {y} Z' fill='{tint}' stroke='{border}' stroke-width='1.3'/>",
            f"<text x='{x + id_w / 2}' y='{y + h / 2 + 4.5}' text-anchor='middle' font-family='Outfit' font-size='12.2' font-weight='800' fill='{txt_col}'>{did}</text>",
        ]
        tx = x + id_w + (w - id_w) / 2
        lh = 14.5
        sy = y + h / 2 - ((len(lines) - 1) * lh) / 2 + 4
        for idx, line in enumerate(lines):
            out.append(
                f"<text x='{tx:.1f}' y='{sy + idx * lh:.1f}' text-anchor='middle' font-family=\"'Segoe UI', sans-serif\" "
                f"font-size='11.4' font-weight='600' fill='{INK}'>{line}</text>"
            )
        return "".join(out)

    def dfd_flow(
        pts: list[tuple[float, float]],
        labels: list[str],
        lx: float,
        ly: float,
        *,
        alert: bool = False,
        above: bool = True,
    ) -> str:
        d = "M" + " L".join(f"{px:.1f} {py:.1f}" for px, py in pts)
        col = CRIMSON if alert else CONN
        mk = "arrCrimson" if alert else "arrSlate"
        sw = 1.9 if alert else 1.4
        tcol = CRIMSON_TXT if alert else BODY
        if above:
            # Place crisp text cleanly above the horizontal arrow shaft so 100% of shaft & arrowhead are visible!
            fw = "700" if alert else "600"
            txt = "".join(
                f"<text x='{lx:.1f}' y='{ly - (len(labels) - 1 - idx) * 11.5:.1f}' text-anchor='middle' "
                f"font-family=\"'Segoe UI', sans-serif\" font-size='10.1' font-weight='{fw}' fill='{tcol}'>{line}</text>"
                for idx, line in enumerate(labels)
            )
            return svg_arrow(d, color=col, sw=sw, end_mk=mk) + txt
        bg = CRIMSON_TINT if alert else "#FFFFFF"
        return (
            svg_arrow(d, color=col, sw=sw, end_mk=mk)
            + svg_halo_label(lx, ly, labels, color=tcol, size=10.1, bold=alert, bg=bg)
        )

    i_chip = "<rect x='-5' y='-5' width='10' height='10' rx='1.5'/><path d='M-7-2h2m-2 4h2M5-2h2M5 2h2M-2-7v2M2-7v2M-2 5v2M2 5v2'/>"
    i_user = "<circle cx='0' cy='-3' r='2.8'/><path d='M-5.5 6.5c.5-2.6 2.3-4 5.5-4s5 1.4 5.5 4'/>"
    i_truck = "<path d='M-7 5H7M-6 2V-3H1.5v5M1.5 0H5l1.5 2.5V2H1.5'/><circle cx='-3.5' cy='4' r='1.4'/><circle cx='4' cy='4' r='1.4'/>"
    i_cloud = "<path d='M-4.5 4.5h8.5a2.8 2.8 0 0 0 .5-5.5A3.8 3.8 0 0 0-3-1.8a3 3 0 0 0-1.5 6.3Z'/>"
    i_shield = "<path d='M0-6.5 5-4.2v3.8C5 2.8 2.8 5.2 0 6.5-2.8 5.2-5 2.8-5-.4V-4.2L0-6.5Z'/><path d='m-1.8.2 1.3 1.3 2.5-2.6'/>"
    i_bldg = "<rect x='-5.5' y='-5.5' width='6.5' height='11' rx='1'/><path d='M1-1.5h4v7H1M-3-2.5h1.5M-3 .5h1.5'/>"
    i_gov = "<path d='M-6.5-1.5 0-5.5 6.5-1.5Z'/><path d='M-4-1.5v5.5M0-1.5v5.5M4-1.5v5.5M-6.5 4.5h13'/>"
    i_scale = "<path d='M-5.5 1.5h11v4h-11zM-4 1.5l1.2-3h5.6l1.2 3'/>"
    i_bell = "<path d='M-4 2.5c0-2.5 1.3-4 4-4s4 1.5 4 4l1.2 1.5h-10.4L-4 2.5Z'/><path d='M-1.2 5a1.2 1.2 0 0 0 2.4 0'/>"
    i_award = "<circle cx='0' cy='-1.5' r='3.5'/><path d='M-2 2 -2.8 6.2 0 4.8 2.8 6.2 2 2'/>"
    i_msg = "<path d='M-5.5-4.5h11v7H-1.5L-4.5 5V2.5h-1Z'/>"
    i_up = "<path d='M0 4.5v-8M-2.8-1L0-3.5 2.8-1M-5 5h10'/>"

    elems = []

    # Compact Sleek Top Legend Bar (y=8..40, w=920)
    elems.append(
        f"<rect x='10' y='8' width='920' height='32' rx='7' fill='#FAFDFB' stroke='{BORDER_SOFT}' stroke-width='1.2'/>"
        f"<text x='22' y='28' font-family='Outfit' font-size='11' font-weight='800' fill='{ANCHOR_BG}'>NOTASI GANE &amp; SARSON:</text>"
        f"<rect x='176' y='15' width='18' height='18' rx='4' fill='#FFFFFF' stroke='{OCEAN}' stroke-width='1.4'/>"
        f"<text x='201' y='28' font-family=\"'Segoe UI', sans-serif\" font-size='11' font-weight='600' fill='{BODY}'>Entitas Eksternal</text>"
        f"<rect x='304' y='15' width='22' height='18' rx='4' fill='#FFFFFF' stroke='{EMERALD}' stroke-width='1.4'/>"
        f"<rect x='306' y='17' width='10' height='7' rx='2' fill='{ANCHOR_BG}'/>"
        f"<text x='333' y='28' font-family=\"'Segoe UI', sans-serif\" font-size='11' font-weight='600' fill='{BODY}'>Proses (1.0&ndash;6.0)</text>"
        f"<rect x='436' y='15' width='24' height='18' rx='4' fill='#FFFFFF' stroke='{INDIGO}' stroke-width='1.4'/>"
        f"<rect x='436' y='15' width='10' height='18' rx='2' fill='{INDIGO_TINT}' stroke='{INDIGO}' stroke-width='1.2'/>"
        f"<text x='467' y='28' font-family=\"'Segoe UI', sans-serif\" font-size='11' font-weight='600' fill='{BODY}'>Data Store (D1&ndash;D4)</text>"
        f"<line x1='584' y1='24' x2='616' y2='24' stroke='{CONN}' stroke-width='1.6' marker-end='url(#arrSlate)'/>"
        f"<text x='624' y='28' font-family=\"'Segoe UI', sans-serif\" font-size='11' font-weight='600' fill='{BODY}'>Aliran Data</text>"
        f"<line x1='706' y1='24' x2='738' y2='24' stroke='{CRIMSON}' stroke-width='2' marker-end='url(#arrCrimson)'/>"
        f"<text x='746' y='28' font-family=\"'Segoe UI', sans-serif\" font-size='11' font-weight='700' fill='{CRIMSON_TXT}'>Peringatan Dini (DLH)</text>"
    )

    # Columns inside x=10..930 (920px usable):
    # LE: 10..118 (108) | G1: 118..214 (96) | LP: 214..326 (112) | G2: 326..400 (74)
    # DS: 400..514 (114) | G3: 514..612 (98) | RP: 612..724 (112) | G4: 724..822 (98) | RE: 822..930 (108)

    # Left Entities
    elems.append(dfd_entity(10, 56, 108, 76, ["Smart Scale", "TPS3R", "(ESP32+HX711)"], border=OCEAN, ico=i_chip))
    elems.append(dfd_entity(10, 146, 108, 76, ["Petugas TPS /", "TPS3R"], border=OCEAN, ico=i_user))
    elems.append(dfd_entity(10, 238, 108, 78, ["Operator", "Jembatan", "Timbang TPA"], border=OCEAN, ico=i_truck))
    elems.append(dfd_entity(10, 480, 108, 78, ["SIPSN KLH"], border=INDIGO, ico=i_cloud))

    # Left Processes
    elems.append(dfd_process(214, 56, 112, 260, "1.0", ["Terima &amp;", "Validasi", "Tonase"], border=OCEAN, ico=i_scale))
    elems.append(dfd_process(214, 474, 112, 86, "6.0", ["Integrasi", "SIPSN"], border=SLATE, ico=i_up))

    # Center Data Stores
    elems.append(dfd_store(400, 56, 114, 214, "D2", ["Laporan", "Kepatuhan", "&amp; Aduan"], border=EMERALD, tint=EMERALD_TINT, txt_col=EMERALD_TXT))
    elems.append(dfd_store(400, 286, 114, 84, "D3", ["Akun &amp;", "Poin"], border=INDIGO, tint=INDIGO_TINT, txt_col=INDIGO_TXT))
    elems.append(dfd_store(400, 386, 114, 90, "D1", ["Data", "Tonase"], border=OCEAN, tint=OCEAN_TINT, txt_col=OCEAN_TXT))
    elems.append(dfd_store(400, 490, 114, 76, "D4", ["Ambang &amp;", "Parameter"], border=OCHRE, tint=OCHRE_TINT, txt_col=OCHRE_TXT))

    # Right Processes
    elems.append(dfd_process(612, 56, 112, 96, "5.0", ["Kelola Aduan", "Publik"], border=EMERALD, ico=i_msg))
    elems.append(dfd_process(612, 168, 112, 108, "3.0", ["Verifikasi", "Pemilahan"], border=EMERALD, ico=i_shield))
    elems.append(dfd_process(612, 292, 112, 134, "4.0", ["Hitung KPI", "&amp; Insentif"], border=INDIGO, ico=i_award))
    elems.append(dfd_process(612, 442, 112, 124, "2.0", ["Dasbor,", "Peringatan", "&amp; Aturan"], border=OCHRE, ico=i_bell))

    # Right Entities
    elems.append(dfd_entity(822, 56, 108, 76, ["Warga", "Surabaya"], border=EMERALD, ico=i_user))
    elems.append(dfd_entity(822, 148, 108, 76, ["Petugas", "Verifikator", "DLH"], border=EMERALD, ico=i_shield))
    elems.append(dfd_entity(822, 240, 108, 128, ["Horeka, RW &amp;", "Bank Sampah"], border=EMERALD, ico=i_bldg))
    elems.append(dfd_entity(822, 384, 108, 182, ["Pimpinan DLH /", "Pemkot", "Surabaya"], border=ANCHOR_BG, solid=True, ico=i_gov))

    # All 27 Orthogonal Flows (Unbroken horizontal shafts + clean above-line labels -> 100% visible arrowheads!)
    # G1 & G2
    elems.append(dfd_flow([(118, 96), (211, 96)], ["telemetri bobot"], 166, 90))
    elems.append(dfd_flow([(118, 166), (211, 166)], ["tonase + foto"], 166, 160))
    elems.append(dfd_flow([(214, 206), (121, 206)], ["hasil validasi"], 166, 200))
    elems.append(dfd_flow([(118, 280), (211, 280)], ["tonase per rit"], 166, 274))
    elems.append(dfd_flow([(326, 304), (363, 304), (363, 404), (397, 404)], ["tonase", "tervalidasi"], 363, 354, above=False))
    elems.append(dfd_flow([(400, 456), (363, 456), (363, 518), (329, 518)], ["tonase", "harian"], 363, 488, above=False))
    elems.append(dfd_flow([(214, 522), (121, 522)], ["data tonase harian"], 166, 516))

    # G3 (DS <-> RP)
    elems.append(dfd_flow([(612, 104), (517, 104)], ["data aduan"], 563, 98))
    elems.append(dfd_flow([(612, 218), (517, 218)], ["laporan terverifikasi"], 563, 212))
    elems.append(dfd_flow([(514, 256), (563, 256), (563, 308), (609, 308)], ["status", "kepatuhan"], 563, 282, above=False))
    elems.append(dfd_flow([(612, 342), (517, 342)], ["KPI &amp; poin"], 563, 336))
    elems.append(dfd_flow([(514, 368), (609, 368)], ["poin berjalan"], 563, 362))
    elems.append(dfd_flow([(514, 412), (609, 412)], ["tonase kelurahan"], 563, 406))
    elems.append(dfd_flow([(514, 458), (609, 458)], ["tonase harian"], 563, 452))
    elems.append(dfd_flow([(514, 508), (609, 508)], ["ambang batas"], 563, 502))
    elems.append(dfd_flow([(612, 550), (517, 550)], ["parameter simpan"], 563, 544))

    # G4 (RP <-> RE)
    elems.append(dfd_flow([(822, 80), (727, 80)], ["aduan + foto"], 773, 74))
    elems.append(dfd_flow([(724, 114), (819, 114)], ["status aduan"], 773, 108))
    elems.append(dfd_flow([(822, 166), (805, 166), (805, 142), (727, 142)], ["tindak lanjut"], 766, 136))
    elems.append(dfd_flow([(822, 208), (727, 208)], ["setujui / tolak"], 773, 202))
    elems.append(dfd_flow([(822, 258), (727, 258)], ["laporan + foto"], 773, 252))
    elems.append(dfd_flow([(724, 290), (819, 290)], ["status verifikasi"], 773, 284))
    elems.append(dfd_flow([(724, 328), (819, 328)], ["saldo poin"], 773, 322))
    elems.append(dfd_flow([(724, 360), (819, 360)], ["rekap KPI"], 773, 354))
    elems.append(dfd_flow([(822, 412), (727, 412)], ["aturan poin"], 773, 406))
    elems.append(dfd_flow([(724, 480), (819, 480)], ["dasbor &amp; peringatan"], 773, 473, alert=True))
    elems.append(dfd_flow([(822, 538), (727, 538)], ["ambang &amp; parameter"], 773, 532))

    svg = f"<svg viewBox='0 0 {W} {H}' width='{W}' height='{H}' xmlns='http://www.w3.org/2000/svg'>{marker_defs()}{''.join(elems)}</svg>"
    return wrap_doc(W, H, "", svg)


# ---------------------------------------------------------------------------
# 3. g3-flowchart.png (880x560 CSS px @ scale=3 -> 2640x1680 px)
# ---------------------------------------------------------------------------
def build_g3_html() -> str:
    W, H = 880, 560

    i_in = "<path d='M0-5.5v8m-3-3L0 2.5l3-3M-5.5 4.5v2h11v-2'/>"
    i_check = "<circle cx='0' cy='0' r='6.5'/><path d='m-2.5 0 1.8 1.8 3.4-3.5'/>"
    i_save = "<path d='M-5.5-6.5H3.5l2.5 2.5v10.5h-11.5Z'/><path d='M-2.5-6.5v3.5h5v-3.5M-2.5 6.5v-4.5h5v4.5'/>"
    i_trend = "<path d='M-6.5 4.5h13M-5 2l3.2-3.5 2.5 2 3.8-4.5M2-4h2.5v2.5'/>"
    i_calc = "<rect x='-5.5' y='-6.5' width='11' height='13' rx='1.8'/><path d='M-2.8-3.5h5.6M-2.8 0h1.5M0 0h2.8M-2.8 3h1.5M0 3h2.8'/>"
    i_crit = "<polygon points='-2.8,-6.5 2.8,-6.5 6.5,-2.8 6.5,2.8 2.8,6.5 -2.8,6.5 -6.5,2.8 -6.5,-2.8'/><path d='M0-3v3.5M0 3h.01'/>"
    i_eye = "<path d='M-7 0s2.5-4.5 7-4.5S7 0 7 0 4.5 4.5 0 4.5-7 0-7 0Z'/><circle cx='0' cy='0' r='2'/>"
    i_bell = "<path d='M-4.5 2c0-2.6 1.5-4.5 4.5-4.5s4.5 1.9 4.5 4.5l1.3 1.8h-11.6L-4.5 2Z'/><path d='M-1.3 5.2a1.3 1.3 0 0 0 2.6 0'/>"
    i_x = "<circle cx='0' cy='0' r='6'/><path d='m-2-2 4 4m0-4-4 4'/>"
    i_warn = "<path d='M0-6 6.5 5.5h-13L0-6Z'/><path d='M0-1.5v3M0 3.8h.01'/>"
    i_log = "<rect x='-5' y='-6' width='10' height='12' rx='1.5'/><path d='M-2.5-2.5h5M-2.5.5h5M-2.5 3.5h3'/>"

    elems = []

    # Row 1 (Left -> Right): Start Anchor -> Step 1 -> Step 2 -> Step 3
    elems.append(svg_anchor(12, 16, 118, 108, ["Data tonase", "masuk"], ["Smart Scale,", "TPS, &amp; TPA"], ico=i_in))
    elems.append(svg_card(162, 16, 206, 108, "Validasi rentang?", ["Cek kelengkapan field", "serta batas kewajaran", "tonase sensor."], border=OCEAN, step_num="1", ico=i_check))
    elems.append(svg_card(408, 16, 206, 108, "Simpan &amp; proyeksi", ["Perbarui tonase berjalan", "dan hitung proyeksi harian."], border=EMERALD, step_num="2", ico=i_save))
    elems.append(svg_card(644, 16, 224, 108, "Melebihi rata-rata 30 hari?", ["Bandingkan proyeksi", "harian terhadap baseline", "30 hari terakhir."], border=OCHRE, step_num="3", ico=i_trend))

    # Row 1 Outcome Branches (y=152..198)
    # 1 -> Tidak -> Ditolak
    elems.append(
        f"<rect x='162' y='152' width='206' height='46' rx='8' fill='#FFFFFF' stroke='{CRIMSON}' stroke-width='1.5'/>"
        + svg_chip(172, 165, "Ditolak", CRIMSON_TINT, CRIMSON, CRIMSON_TXT)
        + f"<text x='242' y='179' font-family=\"'Segoe UI', sans-serif\" font-size='11.2' font-weight='600' fill='{BODY}'>Gagal validasi</text>"
        + f"<g transform='translate(350,175)' stroke='{CRIMSON}' fill='none' stroke-width='1.5'>{i_x}</g>"
    )
    # 3 -> Ya -> Waspada
    elems.append(
        f"<rect x='644' y='152' width='174' height='46' rx='8' fill='#FFFFFF' stroke='{OCHRE}' stroke-width='1.5'/>"
        + svg_chip(654, 165, "Waspada", OCHRE_TINT, OCHRE, OCHRE_TXT)
        + f"<text x='726' y='179' font-family=\"'Segoe UI', sans-serif\" font-size='11.2' font-weight='600' fill='{BODY}'>Naik status</text>"
        + f"<g transform='translate(803,175)' stroke='{OCHRE}' fill='none' stroke-width='1.5'>{i_warn}</g>"
    )

    # Row 2 (Right -> Left): Step 4 -> Step 5 -> Step 6 -> End Anchor
    elems.append(svg_card(644, 236, 224, 108, "Hitung proyeksi residu", ["Proyeksi residu =", "proyeksi masuk &minus; 1.000 t", "kapasitas TPA."], border=EMERALD, step_num="4", ico=i_calc))
    elems.append(svg_card(408, 236, 206, 108, "Melebihi ambang KRITIS?", ["Uji apakah proyeksi", "residu melampaui batas", "aman TPA Benowo."], border=CRIMSON, step_num="5", ico=i_crit))
    elems.append(svg_card(162, 236, 206, 108, "Mode pengamatan aktif?", ["Cek apakah sistem dalam", "kalibrasi awal 1&ndash;2 bulan", "sebelum kirim alert."], border=INDIGO, step_num="6", ico=i_eye))
    elems.append(svg_anchor(12, 236, 118, 108, ["Peringatan", "ke DLH"], ["Dasbor &amp;", "Bot Telegram"], ico=i_bell))

    # Row 2 Outcome Branches (y=372..418)
    # 5 -> Ya -> Kritis
    elems.append(
        f"<rect x='408' y='372' width='206' height='46' rx='8' fill='#FFFFFF' stroke='{CRIMSON}' stroke-width='1.5'/>"
        + svg_chip(418, 385, "Kritis", CRIMSON_TINT, CRIMSON, CRIMSON_TXT)
        + f"<text x='480' y='399' font-family=\"'Segoe UI', sans-serif\" font-size='11.2' font-weight='600' fill='{BODY}'>Status naik Kritis</text>"
        + f"<g transform='translate(596,395)' stroke='{CRIMSON}' fill='none' stroke-width='1.5'>{i_crit}</g>"
    )
    # 6 -> Ya -> Audit Log
    elems.append(
        f"<rect x='162' y='372' width='206' height='46' rx='8' fill='#FFFFFF' stroke='{INDIGO}' stroke-width='1.5'/>"
        + svg_chip(172, 385, "Audit Log", INDIGO_TINT, INDIGO, INDIGO_TXT)
        + f"<text x='254' y='399' font-family=\"'Segoe UI', sans-serif\" font-size='11.2' font-weight='600' fill='{BODY}'>Hanya dicatat</text>"
        + f"<g transform='translate(350,395)' stroke='{INDIGO}' fill='none' stroke-width='1.5'>{i_log}</g>"
    )

    # Arrows + Crisp Unbroken Inline Labels (labels beside/above shafts, matching GDGOC Fig 3.1/4.2!)
    # Start -> 1
    elems.append(svg_arrow("M130 70 H159", color=CONN, end_mk="arrSlate"))
    # 1 -> Tidak -> Ditolak
    elems.append(svg_arrow("M265 124 V149", color=CRIMSON, end_mk="arrCrimson"))
    elems.append(f"<text x='273' y='140' font-family=\"'Segoe UI', sans-serif\" font-size='10.5' font-weight='700' fill='{CRIMSON_TXT}'>Tidak</text>")
    # 1 -> Ya -> 2
    elems.append(svg_arrow("M368 70 H405", color=EMERALD, end_mk="arrEmerald"))
    elems.append(f"<text x='387' y='62' text-anchor='middle' font-family=\"'Segoe UI', sans-serif\" font-size='10.5' font-weight='700' fill='{EMERALD_TXT}'>Ya</text>")
    # 2 -> 3
    elems.append(svg_arrow("M614 70 H641", color=CONN, end_mk="arrSlate"))
    # 3 -> Ya -> Waspada -> 4
    elems.append(svg_arrow("M731 124 V149", color=OCHRE, end_mk="arrOchre"))
    elems.append(f"<text x='739' y='140' font-family=\"'Segoe UI', sans-serif\" font-size='10.5' font-weight='700' fill='{OCHRE_TXT}'>Ya</text>")
    elems.append(svg_arrow("M731 198 V233", color=OCHRE, end_mk="arrOchre"))
    # 3 -> Tidak bypass corridor (x=845) -> 4
    elems.append(svg_arrow("M845 124 V233", color=CONN, end_mk="arrSlate"))
    elems.append(f"<text x='851' y='179' font-family=\"'Segoe UI', sans-serif\" font-size='10.5' font-weight='700' fill='{BODY}'>Tidak</text>")
    # 4 -> 5
    elems.append(svg_arrow("M644 290 H617", color=CONN, end_mk="arrSlate"))
    # 5 -> Tidak -> 6
    elems.append(svg_arrow("M408 290 H371", color=CONN, end_mk="arrSlate"))
    elems.append(f"<text x='389' y='282' text-anchor='middle' font-family=\"'Segoe UI', sans-serif\" font-size='10.5' font-weight='700' fill='{BODY}'>Tidak</text>")
    # 5 -> Ya -> Kritis -> merges left & up to 6
    elems.append(svg_arrow("M511 344 V369", color=CRIMSON, end_mk="arrCrimson"))
    elems.append(f"<text x='519' y='360' font-family=\"'Segoe UI', sans-serif\" font-size='10.5' font-weight='700' fill='{CRIMSON_TXT}'>Ya</text>")
    elems.append(svg_arrow("M408 395 H388 V318 H371", color=CRIMSON, end_mk="arrCrimson"))
    # 6 -> Ya -> Audit Log
    elems.append(svg_arrow("M265 344 V369", color=INDIGO, end_mk="arrIndigo"))
    elems.append(f"<text x='273' y='360' font-family=\"'Segoe UI', sans-serif\" font-size='10.5' font-weight='700' fill='{INDIGO_TXT}'>Ya</text>")
    # 6 -> Tidak -> End Anchor
    elems.append(svg_arrow("M162 290 H133", color=EMERALD, sw=1.7, end_mk="arrEmerald"))
    elems.append(f"<text x='147' y='282' text-anchor='middle' font-family=\"'Segoe UI', sans-serif\" font-size='10.5' font-weight='700' fill='{EMERALD_TXT}'>Tidak</text>")

    # Bottom Guardrail Strip (GDGOC Fig 4.2 aesthetic: y=444..544)
    elems.append(
        f"<rect x='12' y='444' width='856' height='100' rx='10' fill='{OCHRE_TINT}' stroke='{OCHRE}' stroke-width='1.5' stroke-dasharray='5 4'/>"
        f"<text x='28' y='471' font-family='Outfit' font-size='13.5' font-weight='700' fill='{INK}'>"
        "Proses Harian Terpisah &middot; Rekonsiliasi Hulu vs TPA Benowo"
        "</text>"
        + svg_chip(464, 456, "Toleransi \u00b15%", CRIMSON_TINT, CRIMSON, CRIMSON_TXT)
        + f"<text x='28' y='498' font-family=\"'Segoe UI', sans-serif\" font-size='11.8' font-weight='500' fill='{BODY}'>"
        "Bandingkan akumulasi tonase harian seluruh TPS3R/TPS hulu terhadap rit timbang masuk TPA Benowo."
        "</text>"
        + f"<text x='28' y='518' font-family=\"'Segoe UI', sans-serif\" font-size='11.8' font-weight='500' fill='{BODY}'>"
        "Selisih di atas ambang toleransi otomatis ditandai sebagai anomali validasi untuk ditindaklanjuti DLH."
        "</text>"
        + f"<g transform='translate(838,494)' stroke='{OCHRE}' fill='none' stroke-width='1.7' stroke-linecap='round' stroke-linejoin='round'>"
        "<circle cx='0' cy='0' r='14' fill='#FFFFFF' stroke='#C67A19' stroke-width='1.4'/>"
        "<path d='M-5-2.5h10m-2.5-2.5 2.5 2.5-2.5 2.5M5 2.5H-5m2.5-2.5-2.5 2.5 2.5 2.5'/></g>"
    )

    svg = f"<svg viewBox='0 0 {W} {H}' width='{W}' height='{H}' xmlns='http://www.w3.org/2000/svg'>{marker_defs()}{''.join(elems)}</svg>"
    return wrap_doc(W, H, "", svg)


# ---------------------------------------------------------------------------
# 4. g4-wokwi.png (920x490 CSS px @ scale=3 -> 2760x1470 px)
# ---------------------------------------------------------------------------
def build_g4_html() -> str:
    W, H = 920, 490
    img_path = HERE / "iot3d-web-rakit.png"
    b64_img = base64.b64encode(img_path.read_bytes()).decode("ascii")
    img_uri = f"data:image/png;base64,{b64_img}"

    # Left Panel SVG (316 x 392 inside 336px wide panel) — Web Three.js 3D Smart Scale
    left_svg = f"""
    <svg viewBox='0 0 316 392' width='316' height='392' xmlns='http://www.w3.org/2000/svg'>
      <rect x='2' y='2' width='312' height='388' rx='8' fill='#FAFDFB' stroke='#D3E5DC' stroke-width='1.2'/>
      <image href='{img_uri}' x='14' y='74' width='288' height='244' preserveAspectRatio='xMidYMid meet'/>

      <!-- Callout 1: Kontainer Pilah TPS3R -> (126, 172) -->
      <path d='M74 44 V134 L126 172' fill='none' stroke='{EMERALD}' stroke-width='1.4' stroke-dasharray='3.5 2.5'/>
      <circle cx='126' cy='172' r='3.5' fill='{EMERALD}' stroke='#FFFFFF' stroke-width='1.2'/>
      <rect x='8' y='14' width='136' height='28' rx='6' fill='#FFFFFF' stroke='{EMERALD}' stroke-width='1.3'/>
      <text x='76' y='32' text-anchor='middle' font-family='Outfit' font-size='10.6' font-weight='700' fill='{INK}'>Kontainer Pilah TPS3R</text>

      <!-- Callout 2: Panel Surya + Antena 4G -> (216, 108) -->
      <path d='M234 44 V82 L216 108' fill='none' stroke='{OCEAN}' stroke-width='1.4' stroke-dasharray='3.5 2.5'/>
      <circle cx='216' cy='108' r='3.5' fill='{OCEAN}' stroke='#FFFFFF' stroke-width='1.2'/>
      <rect x='158' y='14' width='150' height='28' rx='6' fill='#FFFFFF' stroke='{OCEAN}' stroke-width='1.3'/>
      <text x='233' y='32' text-anchor='middle' font-family='Outfit' font-size='10.6' font-weight='700' fill='{INK}'>Panel Surya + Antena 4G</text>

      <!-- Callout 3: Dek Timbang + 4 Load Cell -> (108, 224) -->
      <path d='M78 346 V266 L108 224' fill='none' stroke='{OCHRE}' stroke-width='1.4' stroke-dasharray='3.5 2.5'/>
      <circle cx='108' cy='224' r='3.5' fill='{OCHRE}' stroke='#FFFFFF' stroke-width='1.2'/>
      <rect x='6' y='346' width='152' height='28' rx='6' fill='#FFFFFF' stroke='{OCHRE}' stroke-width='1.3'/>
      <text x='82' y='364' text-anchor='middle' font-family='Outfit' font-size='9.8' font-weight='700' fill='{INK}'>Dek Timbang + Load Cell</text>

      <!-- Callout 4: Konsol IP65 OLED -> (210, 160) -->
      <path d='M237 346 V200 L210 160' fill='none' stroke='{INDIGO}' stroke-width='1.4' stroke-dasharray='3.5 2.5'/>
      <circle cx='210' cy='160' r='3.5' fill='{INDIGO}' stroke='#FFFFFF' stroke-width='1.2'/>
      <rect x='164' y='346' width='146' height='28' rx='6' fill='#FFFFFF' stroke='{INDIGO}' stroke-width='1.3'/>
      <text x='237' y='364' text-anchor='middle' font-family='Outfit' font-size='9.8' font-weight='700' fill='{INK}'>Konsol IP65 &middot; OLED 0x3C</text>
    </svg>
    """

    # Right Panel SVG (544 x 418)
    SW, SH = 544, 418
    # Geometry: Left 2..120 (118) | GapL 120..202 (82) | ESP32 202..342 (140) | GapR 342..424 (82) | Right 424..542 (118)
    esp_x, esp_y, esp_w, esp_h = 202, 4, 140, 358
    esp_cx = esp_x + esp_w / 2

    def wire_bus(x1: float, y: float, x2: float, color: str, label: str) -> str:
        mx = (x1 + x2) / 2
        return (
            f"<line x1='{x1}' y1='{y}' x2='{x2}' y2='{y}' stroke='{color}' stroke-width='2' stroke-linecap='round'/>"
            f"<circle cx='{x1}' cy='{y}' r='3' fill='{color}' stroke='#FFFFFF' stroke-width='1'/>"
            f"<circle cx='{x2}' cy='{y}' r='3' fill='{color}' stroke='#FFFFFF' stroke-width='1'/>"
            + f"<text x='{mx:.1f}' y='{y - 7:.1f}' text-anchor='middle' font-family=\"'Segoe UI', sans-serif\" font-size='9.8' font-weight='700' fill='{INK}'>{label}</text>"
        )

    fw_steps = [
        ("1", "Baca HX711", OCHRE),
        ("2", "Pilih Kategori", EMERALD),
        ("3", "Tampil OLED", OCEAN),
        ("4", "Publish MQTT", INDIGO),
    ]
    fw_svg = []
    for idx, (num, txt, col) in enumerate(fw_steps):
        fy = esp_y + 188 + idx * 33
        fw_svg.append(
            f"<rect x='{esp_x + 12}' y='{fy}' width='{esp_w - 24}' height='26' rx='6' fill='#FFFFFF' stroke='{BORDER_SOFT}' stroke-width='1.1'/>"
            f"<circle cx='{esp_x + 25}' cy='{fy + 13}' r='7.5' fill='{col}'/>"
            f"<text x='{esp_x + 25}' y='{fy + 16.5}' text-anchor='middle' font-family='Outfit' font-size='9.5' font-weight='800' fill='#FFFFFF'>{num}</text>"
            f"<text x='{esp_x + 38}' y='{fy + 17}' font-family=\"'Segoe UI', sans-serif\" font-size='10.6' font-weight='600' fill='{INK}'>{txt}</text>"
        )

    esp_svg = (
        f"<rect x='{esp_x}' y='{esp_y}' width='{esp_w}' height='{esp_h}' rx='9' fill='#FFFFFF' stroke='{ANCHOR_BG}' stroke-width='1.6'/>"
        f"<path d='M{esp_x + 9} {esp_y} H{esp_x + esp_w - 9} A9 9 0 0 1 {esp_x + esp_w} {esp_y + 9} V{esp_y + 42} H{esp_x} V{esp_y + 9} A9 9 0 0 1 {esp_x + 9} {esp_y} Z' fill='{ANCHOR_BG}'/>"
        f"<text x='{esp_cx}' y='{esp_y + 19}' text-anchor='middle' font-family='Outfit' font-size='13' font-weight='700' fill='#FFFFFF'>ESP32 DevKit v1</text>"
        f"<text x='{esp_cx}' y='{esp_y + 34}' text-anchor='middle' font-family=\"'Segoe UI', sans-serif\" font-size='10' font-weight='500' fill='#A7F3D0'>Wi-Fi Virtual &middot; HiveMQ</text>"
        f"<rect x='{esp_x + 14}' y='{esp_y + 54}' width='{esp_w - 28}' height='56' rx='6' fill='#F1F5F9' stroke='{SLATE}' stroke-width='1.2'/>"
        f"<text x='{esp_cx}' y='{esp_y + 78}' text-anchor='middle' font-family='Outfit' font-size='11.2' font-weight='800' fill='{INK}'>ESP-WROOM-32</text>"
        f"<text x='{esp_cx}' y='{esp_y + 95}' text-anchor='middle' font-family=\"'Segoe UI', sans-serif\" font-size='10' font-weight='600' fill='{MUTED}'>MCU &middot; Wi-Fi + BLE</text>"
        f"<rect x='{esp_x + 14}' y='{esp_y + 122}' width='{esp_w - 28}' height='36' rx='6' fill='{INDIGO_TINT}' stroke='{INDIGO}' stroke-width='1.2'/>"
        f"<text x='{esp_cx}' y='{esp_y + 138}' text-anchor='middle' font-family='Outfit' font-size='10.2' font-weight='700' fill='{INDIGO_TXT}'>MQTT TLS / TCP</text>"
        f"<text x='{esp_cx}' y='{esp_y + 151}' text-anchor='middle' font-family=\"'Segoe UI', sans-serif\" font-size='9.5' font-weight='500' fill='{MUTED}'>broker.hivemq.com</text>"
        f"<text x='{esp_cx}' y='{esp_y + 178}' text-anchor='middle' font-family='Outfit' font-size='10' font-weight='800' fill='{ANCHOR_BG}' letter-spacing='0.04em'>ALUR FIRMWARE</text>"
        + "".join(fw_svg)
        + f"<rect x='{esp_cx - 22}' y='{esp_y + esp_h - 18}' width='44' height='18' rx='4' fill='#E2E8F0' stroke='{SLATE}' stroke-width='1.2'/>"
        + f"<text x='{esp_cx}' y='{esp_y + esp_h - 5}' text-anchor='middle' font-family='Outfit' font-size='9.5' font-weight='800' fill='{INK}'>USB</text>"
    )

    # OLED SSD1306 (Top-Left)
    oled_svg = (
        f"<rect x='2' y='4' width='118' height='108' rx='8' fill='#FFFFFF' stroke='{OCEAN}' stroke-width='1.5'/>"
        f"<text x='61' y='23' text-anchor='middle' font-family='Outfit' font-size='12' font-weight='700' fill='{INK}'>OLED SSD1306</text>"
        f"<text x='61' y='38' text-anchor='middle' font-family=\"'Segoe UI', sans-serif\" font-size='10' font-weight='600' fill='{MUTED}'>I2C &middot; 0x3C</text>"
        f"<rect x='10' y='46' width='102' height='56' rx='6' fill='#071A14' stroke='{OCEAN}' stroke-width='1.2'/>"
        f"<text x='61' y='62' text-anchor='middle' font-family='Outfit' font-size='8.4' font-weight='700' fill='#5EEAD4'>SIGAP &middot; READY</text>"
        f"<text x='61' y='83' text-anchor='middle' font-family='Outfit' font-size='16' font-weight='800' fill='#FFFFFF'>240 kg</text>"
        f"<text x='61' y='96' text-anchor='middle' font-family='Outfit' font-size='8.4' font-weight='700' fill='#6EE7B7'>ORGANIK &middot; OK</text>"
        + wire_bus(120, 42, esp_x, OCEAN, "SDA \u00b7 GPIO 21")
        + wire_bus(120, 84, esp_x, OCHRE, "SCL \u00b7 GPIO 22")
    )

    # 4 Tombol INPUT_PULLUP (Bottom-Left)
    btns = [
        ("Organik", EMERALD, "GPIO 25", 168),
        ("Anorganik", OCHRE, "GPIO 26", 214),
        ("Residu", SLATE, "GPIO 27", 260),
        ("Kirim", OCEAN, "GPIO 14", 306),
    ]
    btn_items = []
    for name, col, pin_lbl, cy in btns:
        btn_items.append(
            f"<rect x='10' y='{cy - 17}' width='102' height='34' rx='6' fill='#FFFFFF' stroke='{col}' stroke-width='1.3'/>"
            f"<circle cx='24' cy='{cy}' r='6' fill='{col}'/>"
            f"<text x='36' y='{cy + 4}' font-family='Outfit' font-size='11' font-weight='700' fill='{INK}'>{name}</text>"
            + wire_bus(112, cy, esp_x, col, pin_lbl)
        )
    btn_svg = (
        f"<rect x='2' y='124' width='118' height='238' rx='8' fill='#FAFDFB' stroke='{BORDER_SOFT}' stroke-width='1.3' stroke-dasharray='4 3'/>"
        f"<text x='61' y='142' text-anchor='middle' font-family='Outfit' font-size='10.2' font-weight='800' fill='{ANCHOR_BG}'>4 TOMBOL</text>"
        + "".join(btn_items)
        + f"<text x='61' y='351' text-anchor='middle' font-family=\"'Segoe UI', sans-serif\" font-size='9.8' font-weight='600' fill='{MUTED}'>Aktif LOW ke GND</text>"
    )

    # HX711 + Load Cell 5 kg (Top-Right)
    rx0 = 424
    hx_svg = (
        f"<rect x='{rx0}' y='4' width='118' height='170' rx='8' fill='#FFFFFF' stroke='{OCHRE}' stroke-width='1.5'/>"
        f"<text x='{rx0 + 59}' y='23' text-anchor='middle' font-family='Outfit' font-size='11.8' font-weight='700' fill='{INK}'>HX711 + Load Cell</text>"
        f"<text x='{rx0 + 59}' y='38' text-anchor='middle' font-family=\"'Segoe UI', sans-serif\" font-size='10' font-weight='600' fill='{MUTED}'>ADC 24-bit &middot; 5 kg</text>"
        f"<rect x='{rx0 + 10}' y='48' width='98' height='46' rx='6' fill='{OCHRE_TINT}' stroke='{OCHRE}' stroke-width='1.2'/>"
        f"<text x='{rx0 + 59}' y='68' text-anchor='middle' font-family='Outfit' font-size='11.5' font-weight='800' fill='{OCHRE_TXT}'>HX711</text>"
        f"<text x='{rx0 + 59}' y='84' text-anchor='middle' font-family=\"'Segoe UI', sans-serif\" font-size='9.8' font-weight='600' fill='{BODY}'>Penguat jembatan</text>"
        f"<line x1='{rx0 + 59}' y1='94' x2='{rx0 + 59}' y2='110' stroke='{OCHRE}' stroke-width='1.8'/>"
        f"<rect x='{rx0 + 10}' y='110' width='98' height='52' rx='6' fill='#FFFFFF' stroke='{SLATE}' stroke-width='1.2'/>"
        f"<rect x='{rx0 + 24}' y='119' width='70' height='14' rx='3' fill='#E2E8F0' stroke='{SLATE}' stroke-width='1'/>"
        f"<text x='{rx0 + 59}' y='148' text-anchor='middle' font-family='Outfit' font-size='10.8' font-weight='700' fill='{INK}'>Load Cell 5 kg</text>"
        f"<text x='{rx0 + 59}' y='159' text-anchor='middle' font-family=\"'Segoe UI', sans-serif\" font-size='9.2' font-weight='600' fill='{OCHRE_TXT}'>Skala 1:100 kg</text>"
        + wire_bus(esp_x + esp_w, 42, rx0, OCHRE, "DT \u00b7 GPIO 16")
        + wire_bus(esp_x + esp_w, 84, rx0, OCEAN, "SCK \u00b7 GPIO 4")
    )

    # Indikator Transmisi: Resistor 220 Ohm + LED Hijau (Bottom-Right)
    led_svg = (
        f"<rect x='{rx0}' y='190' width='118' height='172' rx='8' fill='#FFFFFF' stroke='{EMERALD}' stroke-width='1.5'/>"
        f"<text x='{rx0 + 59}' y='210' text-anchor='middle' font-family='Outfit' font-size='11.8' font-weight='700' fill='{INK}'>Indikator MQTT</text>"
        f"<text x='{rx0 + 59}' y='225' text-anchor='middle' font-family=\"'Segoe UI', sans-serif\" font-size='9.8' font-weight='600' fill='{MUTED}'>Aktif HIGH</text>"
        f"<rect x='{rx0 + 10}' y='234' width='98' height='44' rx='6' fill='{EMERALD_TINT}' stroke='{EMERALD}' stroke-width='1.2'/>"
        f"<line x1='{rx0 + 26}' y1='250' x2='{rx0 + 92}' y2='250' stroke='{SLATE}' stroke-width='1.6'/>"
        f"<rect x='{rx0 + 40}' y='243' width='38' height='14' rx='3' fill='#FFFBEB' stroke='{SLATE}' stroke-width='1.2'/>"
        f"<rect x='{rx0 + 47}' y='243' width='4' height='14' fill='{CRIMSON}'/>"
        f"<rect x='{rx0 + 56}' y='243' width='4' height='14' fill='{CRIMSON}'/>"
        f"<rect x='{rx0 + 65}' y='243' width='4' height='14' fill='{OCHRE}'/>"
        f"<text x='{rx0 + 59}' y='271' text-anchor='middle' font-family='Outfit' font-size='10.6' font-weight='700' fill='{INK}'>Resistor 220 &#937;</text>"
        f"<line x1='{rx0 + 59}' y1='278' x2='{rx0 + 59}' y2='296' stroke='{EMERALD}' stroke-width='1.8'/>"
        f"<rect x='{rx0 + 10}' y='296' width='98' height='56' rx='6' fill='#FFFFFF' stroke='{EMERALD}' stroke-width='1.2'/>"
        f"<circle cx='{rx0 + 32}' cy='319' r='10' fill='{EMERALD_TINT}' stroke='{EMERALD}' stroke-width='1.2'/>"
        f"<circle cx='{rx0 + 32}' cy='319' r='5' fill='#22C55E'/>"
        f"<text x='{rx0 + 72}' y='317' text-anchor='middle' font-family='Outfit' font-size='11' font-weight='700' fill='{INK}'>LED Hijau</text>"
        f"<text x='{rx0 + 72}' y='331' text-anchor='middle' font-family=\"'Segoe UI', sans-serif\" font-size='9.5' font-weight='600' fill='{MUTED}'>Status MQTT</text>"
        f"<text x='{rx0 + 59}' y='345' text-anchor='middle' font-family=\"'Segoe UI', sans-serif\" font-size='9.4' font-weight='600' fill='{EMERALD_TXT}'>Katoda &rarr; GND</text>"
        + wire_bus(esp_x + esp_w, 256, rx0, EMERALD, "TX \u00b7 GPIO 2")
    )

    # Bottom Indonesian Power Note (zero Wokwi pin jargon!)
    rail_svg = (
        f"<rect x='2' y='374' width='540' height='40' rx='8' fill='{OCHRE_TINT}' stroke='{OCHRE}' stroke-width='1.3' stroke-dasharray='5 3'/>"
        + svg_chip(12, 384, "3V3", CRIMSON_TINT, CRIMSON, CRIMSON_TXT)
        + svg_chip(72, 384, "GND", SLATE_TINT, SLATE, INK)
        + f"<text x='138' y='398' font-family=\"'Segoe UI', sans-serif\" font-size='10.8' font-weight='600' fill='{BODY}'>"
        "Catu Daya Bersama: 3V3 &amp; GND paralel ke OLED, HX711, tombol, dan LED."
        "</text>"
    )

    body = f"""
    <div class='dual'>
      <section class='panel' style='border-color:{EMERALD};'>
        <div class='phead'>
          <span class='ptitle'>(a) Model 3D Purwarupa Smart Scale</span>
        </div>
        <div class='pbody'>{left_svg}</div>
        <div class='pfoot'>Skala Emulasi 1:100 &middot; Casing IP65 Outdoor &middot; ADC 24-bit</div>
      </section>
      <section class='panel' style='border-color:{OCEAN};'>
        <div class='phead'>
          <span class='ptitle'>(b) Skema Emulasi Wokwi (ESP32 + HX711 + Load Cell)</span>
          <span class='pmeta'>Wi-Fi Virtual &middot; HiveMQ</span>
        </div>
        <div class='pbody'>
          <svg viewBox='0 0 {SW} {SH}' width='{SW}' height='{SH}' xmlns='http://www.w3.org/2000/svg'>
            {esp_svg}{oled_svg}{btn_svg}{hx_svg}{led_svg}{rail_svg}
          </svg>
        </div>
      </section>
    </div>
    """

    extra_css = f"""
    .canvas {{ padding: 10px 12px; }}
    .dual {{
      display: grid;
      grid-template-columns: 332px 1fr;
      gap: 12px;
      width: 100%;
      height: 100%;
    }}
    .panel {{
      background: #FFFFFF;
      border: 1.5px solid {BORDER_SOFT};
      border-radius: 10px;
      display: flex;
      flex-direction: column;
      overflow: hidden;
    }}
    .phead {{
      padding: 10px 12px 6px 12px;
      border-bottom: 1px solid #E8EFEC;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
    }}
    .ptitle {{
      font-family: 'Outfit', sans-serif;
      font-size: 13px;
      font-weight: 700;
      color: {INK};
      white-space: nowrap;
    }}
    .pmeta {{
      font-family: 'Segoe UI', sans-serif;
      font-size: 10.8px;
      font-weight: 600;
      color: {MUTED};
      white-space: nowrap;
    }}
    .pbody {{
      flex: 1;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 6px 8px;
      min-height: 0;
    }}
    .pfoot {{
      padding: 4px 10px 9px 10px;
      text-align: center;
      font-family: 'Segoe UI', sans-serif;
      font-size: 10.6px;
      font-weight: 600;
      color: {EMERALD_TXT};
    }}
    """
    return wrap_doc(W, H, extra_css, body)


def render_all() -> None:
    specs = [
        ("g1-arsitektur.png", build_g1_html(), 880, 620, 3),
        ("g2-dfd.png", build_g2_html(), 940, 580, 3),
        ("g3-flowchart.png", build_g3_html(), 880, 560, 3),
        ("g4-wokwi.png", build_g4_html(), 920, 490, 3),
    ]
    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            for filename, html, vw, vh, scale in specs:
                page = browser.new_page(
                    viewport={"width": vw, "height": vh},
                    device_scale_factor=scale,
                )
                page.set_content(html, wait_until="load")
                page.evaluate("() => document.fonts.ready")
                outfit_ok = page.evaluate("() => document.fonts.check('700 14px Outfit')")
                page.wait_for_timeout(120)
                out_path = HERE / filename
                page.screenshot(path=str(out_path), omit_background=False)
                page.close()
                im = Image.open(out_path)
                print(
                    f"[ok] {filename}: {im.size[0]}x{im.size[1]} ({im.mode}, "
                    f"{out_path.stat().st_size:,} bytes, outfit={outfit_ok})"
                )
        finally:
            browser.close()


if __name__ == "__main__":
    render_all()
