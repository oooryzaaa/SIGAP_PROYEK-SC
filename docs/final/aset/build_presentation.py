"""Bangun docs/final/Sampah Plastik Presentasi.pdf (13 slide 16:9 widescreen) — v7
Menyatukan:
1. Tema asli PPT kelompok (#1B5677 ocean-denim, #9BBBC8 powder-sky, lampu sorot,
   tekstur risograph grain, dan seluruh aset PNG transparan ilustrasi tim),
2. Elemen desain autentik Proposal SIGAP (sampul.png: medali orbital TPA Benowo +
   node Wi-Fi IoT + truk 3D menembus bingkai + peta GeoJSON 31 kecamatan Surabaya +
   cincin potret gradien; header-band & footer-band: pita ombak sutra 3 lapis
   Gold -> Lime -> Turquoise -> Forest Teal, 4 garis ombak mini, siluet Sura-Baya/
   Tugu/Suramadu, dan daun melayang nomor halaman),
3. Gramatika visual modern non-slop terinspirasi 5 referensi desain (kartu pastel
   lembut tanpa garis tebal kaku dengan ilustrasi vektor Scene.js asli di dalamnya,
   ilustrasi/3D yang menembus tepi kartu, bar arsiran diagonal, daftar editorial
   bernomor lega, panel samping kontras dengan kartu putih melayang, ZERO pink).
"""
from __future__ import annotations

import base64
import io
import json
import math
import random
import re
from pathlib import Path

import fitz
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
FINAL_DIR = HERE.parent
ROOT_DIR = FINAL_DIR.parents[1]
FRONT_ASSETS = ROOT_DIR / "prototype" / "frontend" / "assets"
FONT_PATH = ROOT_DIR / "demo-video" / "public" / "fonts" / "Outfit-var.woff2"
GEOJSON_PATH = FRONT_ASSETS / "surabaya-kecamatan.geojson"
OUT_PDF = FINAL_DIR / "Sampah Plastik Presentasi.pdf"


def b64_uri(path: Path, mime: str) -> str:
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{data}"


def make_grain_uri(size: int = 160) -> str:
    rng = random.Random(2026)
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = img.load()
    for y in range(size):
        for x in range(size):
            r = rng.random()
            if r < 0.14:
                px[x, y] = (255, 255, 255, rng.randint(13, 25))
            elif r < 0.28:
                px[x, y] = (8, 28, 42, rng.randint(14, 28))
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def load_assets() -> dict[str, str]:
    pa = HERE / "ppt-assets"
    return {
        "font_outfit": b64_uri(FONT_PATH, "font/woff2"),
        "grain_png": make_grain_uri(),
        "logo_its": b64_uri(HERE / "logo-its.png", "image/png"),
        "logo_sigap": b64_uri(HERE / "logo-kecil.png", "image/png"),
        "truk_3d": b64_uri(HERE / "truk-sampah-3d.png", "image/png"),
        "hp_3d_pwa": b64_uri(FRONT_ASSETS / "hp-3d-pwa.png", "image/png"),
        "foto_oryza": b64_uri(HERE / "foto-oryza.png", "image/png"),
        "foto_arya": b64_uri(HERE / "foto-arya.png", "image/png"),
        "foto_fika": b64_uri(HERE / "foto-fika.png", "image/png"),
        "g1_arsitektur": b64_uri(HERE / "g1-arsitektur.png", "image/png"),
        "iot_rakit": b64_uri(HERE / "iot3d-web-rakit.png", "image/png"),
        "iot_bongkar": b64_uri(HERE / "iot3d-web-bongkar.png", "image/png"),
        "g5_pwa": b64_uri(pa / "g5-pwa-nobg.png", "image/png"),
        "g6_ringkasan": b64_uri(pa / "g6-ringkasan-nobg.png", "image/png"),
        "g8_gabung": b64_uri(pa / "g8-gabung-nobg.png", "image/png"),
        "g9_atur": b64_uri(pa / "g9-atur-nobg.png", "image/png"),
        "bag_bottles": b64_uri(pa / "bag_bottles.png", "image/png"),
        "earth_hand": b64_uri(pa / "earth_hand.png", "image/png"),
        "lightbulb_leaf": b64_uri(pa / "lightbulb_leaf.png", "image/png"),
        "water_earth": b64_uri(pa / "water_earth.png", "image/png"),
        "butterfly_yellow": b64_uri(pa / "butterfly_yellow.png", "image/png"),
        "green_leaves": b64_uri(pa / "green_leaves.png", "image/png"),
        "yellow_bin": b64_uri(pa / "yellow_bin.png", "image/png"),
        "foto_tpa": b64_uri(FRONT_ASSETS / "surabaya" / "tpa-benowo.png", "image/png"),
        "foto_kota": b64_uri(FRONT_ASSETS / "surabaya" / "kota.png", "image/png"),
        "sura_baya": b64_uri(FRONT_ASSETS / "surabaya" / "sura-baya-cutout.png", "image/png"),
        "sura_baya_svg": (HERE / "sura-baya-siluet.svg").read_text(encoding="utf-8"),
        "foto_truck": b64_uri(FRONT_ASSETS / "footage" / "poster-49208.jpg", "image/jpeg"),
        "foto_landfill": b64_uri(FRONT_ASSETS / "footage" / "poster-49209.jpg", "image/jpeg"),
    }


# ==============================================================================
# PROPOSAL SIGAP AUTHENTIC DESIGN MOTIFS (from render_chrome.py)
# ==============================================================================
def polar_arc(cx: float, cy: float, r: float, deg_start: float, deg_end: float) -> str:
    a1, a2 = math.radians(deg_start), math.radians(deg_end)
    x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
    x2, y2 = cx + r * math.cos(a2), cy + r * math.sin(a2)
    large = 1 if abs(deg_end - deg_start) > 180 else 0
    sweep = 1 if deg_end > deg_start else 0
    return f"M {x1:.2f} {y1:.2f} A {r:.2f} {r:.2f} 0 {large} {sweep} {x2:.2f} {y2:.2f}"


def surabaya_map_svg(
    x0: float, y0: float, width: float, height: float, dark: bool = True
) -> str:
    """Peta asli 31 kecamatan Kota Surabaya (GeoJSON) + busur telemetri ke Benowo."""
    data = json.loads(GEOJSON_PATH.read_text(encoding="utf-8"))
    cos_lat = math.cos(math.radians(-7.265))
    lons, lats = [], []

    def collect(coords):
        if isinstance(coords[0], (int, float)):
            lons.append(coords[0])
            lats.append(coords[1])
        else:
            for c in coords:
                collect(c)

    for feat in data["features"]:
        collect(feat["geometry"]["coordinates"])

    min_lon, max_lon = min(lons), max(lons)
    min_lat, max_lat = min(lats), max(lats)
    span_x = (max_lon - min_lon) * cos_lat
    span_y = max_lat - min_lat
    sc = min(width / span_x, height / span_y)
    ox = x0 + (width - span_x * sc) / 2.0
    oy = y0 + (height - span_y * sc) / 2.0

    def proj(lon: float, lat: float) -> tuple[float, float]:
        return ox + (lon - min_lon) * cos_lat * sc, oy + (max_lat - lat) * sc

    def ring_to_d(ring) -> str:
        pts = [proj(p[0], p[1]) for p in ring]
        out = [pts[0]]
        for pt in pts[1:]:
            if math.hypot(pt[0] - out[-1][0], pt[1] - out[-1][1]) >= 1.5:
                out.append(pt)
        if len(out) < 3:
            out = pts
        return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in out) + "Z"

    paths = []
    benowo_pt = (x0 + width * 0.22, y0 + height * 0.28)
    node_pts: list[tuple[float, float]] = []
    hl = {"Sukolilo", "Gubeng", "Rungkut", "Wonokromo", "Krembangan", "Tambaksari", "Pakal", "Jambangan"}

    for feat in data["features"]:
        name = feat["properties"].get("kecamatan", "")
        geom = feat["geometry"]
        polys = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
        d_parts, xs_f, ys_f = [], [], []
        for poly in polys:
            for ring in poly:
                d_parts.append(ring_to_d(ring))
                for p in ring:
                    px, py = proj(p[0], p[1])
                    xs_f.append(px)
                    ys_f.append(py)
        cx, cy = sum(xs_f) / len(xs_f), sum(ys_f) / len(ys_f)
        is_b = name.lower() == "benowo"
        if is_b:
            benowo_pt = (cx, cy)
        elif name in hl:
            node_pts.append((cx, cy))
        if dark:
            fill = "rgba(120,207,52,0.16)" if is_b else "rgba(250,247,232,0.045)"
            stroke = "rgba(155,227,87,0.45)" if is_b else "rgba(181,213,232,0.14)"
        else:
            fill = "rgba(20,108,67,0.12)" if is_b else "rgba(8,58,89,0.04)"
            stroke = "rgba(20,108,67,0.34)" if is_b else "rgba(8,58,89,0.12)"
        paths.append(
            f'<path d="{"".join(d_parts)}" fill="{fill}" stroke="{stroke}" stroke-width="{"1.5" if is_b else "0.9"}" stroke-linejoin="round"/>'
        )

    links = []
    for idx, (nx, ny) in enumerate(node_pts):
        mx = (nx + benowo_pt[0]) / 2.0
        my = (ny + benowo_pt[1]) / 2.0 - 18
        col = ["#4CC9D6", "#9BE357", "#F7C95C", "#78CF34"][idx % 4]
        links.append(
            f'<path d="M{nx:.1f} {ny:.1f} Q{mx:.1f} {my:.1f} {benowo_pt[0]:.1f} {benowo_pt[1]:.1f}" '
            f'fill="none" stroke="rgba(155,227,87,0.22)" stroke-width="1.2" stroke-dasharray="3 5"/>'
            f'<circle cx="{nx:.1f}" cy="{ny:.1f}" r="3.4" fill="{col}" opacity="0.72"/>'
        )
    links.append(
        f'<circle cx="{benowo_pt[0]:.1f}" cy="{benowo_pt[1]:.1f}" r="12" fill="#F2A822" opacity="0.26"/>'
        f'<circle cx="{benowo_pt[0]:.1f}" cy="{benowo_pt[1]:.1f}" r="4.5" fill="#78CF34" stroke="#FAF7E8" stroke-width="1.8"/>'
    )
    return "".join(paths) + "".join(links)


def sura_baya_path_d(svg_text: str) -> str:
    m = re.search(r'd="([^"]+)"', svg_text)
    return m.group(1) if m else ""


def proposal_silk_wave_svg(uid: str, height: int = 40, dark_bg: bool = True) -> str:
    """Pita gelombang sutra 3-lapis Proposal SIGAP (Gold -> Lime -> Coastal Turquoise -> Forest Teal)."""
    base_stop = "#08342C" if dark_bg else "#104B45"
    return f"""
    <svg class="prop-silk-wave" viewBox="0 0 600 54" preserveAspectRatio="none" style="height:{height}px" aria-hidden="true">
      <defs>
        <linearGradient id="swG_{uid}" x1="0%" y1="0%" x2="100%" y2="0%">
          <stop offset="0%" stop-color="#F7C95C" stop-opacity="0.78"/>
          <stop offset="38%" stop-color="#9BE357" stop-opacity="0.90"/>
          <stop offset="76%" stop-color="#35C2CA" stop-opacity="0.88"/>
          <stop offset="100%" stop-color="#1AA4B8" stop-opacity="0.90"/>
        </linearGradient>
        <linearGradient id="swT_{uid}" x1="0%" y1="0%" x2="100%" y2="0%">
          <stop offset="0%" stop-color="#22A884"/>
          <stop offset="52%" stop-color="#158894"/>
          <stop offset="100%" stop-color="#11677A"/>
        </linearGradient>
        <linearGradient id="swD_{uid}" x1="0%" y1="0%" x2="100%" y2="0%">
          <stop offset="0%" stop-color="#125D4D"/>
          <stop offset="52%" stop-color="{base_stop}"/>
          <stop offset="100%" stop-color="#06252B"/>
        </linearGradient>
      </defs>
      <path d="M0 24 C105 4, 210 38, 330 18 C445 -2, 525 32, 600 12 L600 54 L0 54 Z" fill="url(#swG_{uid})"/>
      <path d="M0 32 C115 14, 220 44, 340 26 C455 10, 530 38, 600 22 L600 54 L0 54 Z" fill="url(#swT_{uid})"/>
      <path d="M0 40 C125 24, 230 48, 350 34 C460 22, 535 44, 600 32 L600 54 L0 54 Z" fill="url(#swD_{uid})"/>
      <path d="M0 40.5 C125 24.5, 230 48.5, 350 34.5 C460 22.5, 535 44.5, 600 32.5" fill="none" stroke="rgba(247,201,92,0.62)" stroke-width="1.3"/>
    </svg>"""


def proposal_header_ribbon_svg(uid: str, dark: bool) -> str:
    """Aksen pita sutra lembut kanan-atas dari header-band.png Proposal SIGAP."""
    op = "0.26" if dark else "0.34"
    return f"""
    <svg class="prop-hdr-ribbon" viewBox="0 0 540 96" preserveAspectRatio="none" aria-hidden="true">
      <defs>
        <linearGradient id="hrG_{uid}" x1="0%" y1="0%" x2="100%" y2="0%">
          <stop offset="0%" stop-color="#F7C95C" stop-opacity="0"/>
          <stop offset="40%" stop-color="#9BE357" stop-opacity="{op}"/>
          <stop offset="100%" stop-color="#1AA4B8" stop-opacity="{op}"/>
        </linearGradient>
        <linearGradient id="hrT_{uid}" x1="0%" y1="0%" x2="100%" y2="0%">
          <stop offset="0%" stop-color="#1AA4B8" stop-opacity="0"/>
          <stop offset="55%" stop-color="#14784B" stop-opacity="{op}"/>
          <stop offset="100%" stop-color="#08342C" stop-opacity="{op}"/>
        </linearGradient>
      </defs>
      <path d="M40 0 L540 0 L540 76 C440 82, 355 46, 250 62 C165 74, 110 24, 40 0 Z" fill="url(#hrG_{uid})"/>
      <path d="M135 0 L540 0 L540 60 C445 66, 370 36, 275 48 C205 56, 175 18, 135 0 Z" fill="url(#hrT_{uid})"/>
      <path d="M160 0 C220 26, 272 52, 345 44 C426 35, 482 58, 540 52" fill="none" stroke="rgba(247,201,92,0.45)" stroke-width="1.4"/>
    </svg>"""


def proposal_footer_chrome(num: int, dark: bool) -> str:
    """Footer beridentitas Proposal SIGAP: 4 garis ombak mini kiri + daun melayang nomor halaman kanan!"""
    wave_cols = (
        ["rgba(76,201,214,0.82)", "rgba(155,227,87,0.88)", "rgba(247,201,92,0.85)", "rgba(181,213,232,0.75)"]
        if dark
        else ["rgba(26,164,184,0.82)", "rgba(20,108,67,0.85)", "rgba(217,130,43,0.82)", "rgba(8,58,89,0.68)"]
    )
    mini_waves = "".join(
        f'<path d="M2 {y} C8 {y-3.5} 14 {y+3.5} 20 {y} C26 {y-3.5} 32 {y+3.5} 38 {y}" '
        f'fill="none" stroke="{c}" stroke-width="1.65" stroke-linecap="round"/>'
        for y, c in zip([3, 7.5, 12, 16.5], wave_cols)
    )
    leaf_fill = "#FAF7E8" if dark else "#FFFFFF"
    leaf_stroke = "#78CF34" if dark else "#146C43"
    txt_col = "#08342C"
    return f"""
    <footer class="slide-footer">
      <div class="foot-left-grp">
        <svg class="mini-waves-svg" width="40" height="20" viewBox="0 0 40 20" aria-hidden="true">{mini_waves}</svg>
        <span class="foot-brand">SIGAP Sampah</span>
        <span class="foot-dot">·</span>
        <span>Smart City 2026 · Kelompok 7 TI FTEIC ITS</span>
      </div>
      <div class="foot-leaf-badge" aria-label="Halaman {num} dari 13">
        <svg class="leaf-svg" viewBox="0 0 110 34" width="88" height="27" aria-hidden="true">
          <path d="M3 22 Q9 19 15 16" fill="none" stroke="#78CF34" stroke-width="2.2" stroke-linecap="round"/>
          <path d="M13 18 C12 5, 28 1, 52 3 C68 4, 78 7, 84 3 C81 16, 73 29, 50 31 C28 33, 15 27, 13 18 Z"
                fill="{leaf_fill}" stroke="{leaf_stroke}" stroke-width="1.8" stroke-linejoin="round"/>
          <g transform="translate(96, 17) scale(0.32) rotate(-10)">
            <path d="M-24 6 C-25 -10, -10 -16, 10 -14 C24 -12, 32 -9, 36 -13 C33 0, 26 14, 8 17 C-10 20, -22 15, -24 6 Z" fill="#78CF34"/>
          </g>
          <text x="48" y="18.5" text-anchor="middle" dominant-baseline="central"
                font-family="Outfit, sans-serif" font-size="11.5" font-weight="800" fill="{txt_col}">{num:02d} / 13</text>
        </svg>
      </div>
    </footer>"""


# ==============================================================================
# SCENE.JS BESPOKE VECTOR ILLUSTRATIONS (Ported cleanly from prototype/frontend/js/scene.js)
# Used INSIDE soft pastel cards (Ref 1 Lisha / Ref 2 Quixel) & breaking OUT (Ref 3/4)
# ==============================================================================
def svg_tugu() -> str:
    return """<svg viewBox="0 0 96 116" class="card-illus" aria-hidden="true">
      <ellipse cx="48" cy="108" rx="34" ry="5" fill="#0B3553" opacity="0.12"/>
      <rect x="20" y="100" width="56" height="7" rx="2" fill="#B7CBD6"/>
      <rect x="27" y="93" width="42" height="7" rx="2" fill="#D4E3EB"/>
      <path d="M37 93 L43 18 L48 6 L53 18 L59 93 Z" fill="#FFFFFF" stroke="#106384" stroke-width="1.2"/>
      <path d="M48 6 L53 18 L59 93 H48 Z" fill="#D7E9F2"/>
      <path d="M43 88 L46 21 M53 88 L50 21" stroke="#78A7BF" stroke-width="1.1"/>
      <path d="M39 76 H57 M40 62 H56 M41 48 H55" stroke="#78A7BF" stroke-width="1.4"/>
      <circle cx="76" cy="24" r="10" fill="#F2A822" opacity="0.30"/>
      <path d="M12 34 H32 C35 34 37 32 37 29.5 C37 27 34.5 25 32 25.5 C31 22 27 20 23 21 C20 16 14 15 10 19 C6 19 4 23 5 28 C5 32 8 34 12 34 Z" fill="#FFFFFF" opacity="0.88"/>
    </svg>"""


def svg_truck() -> str:
    return """<svg viewBox="0 0 112 72" class="card-illus" aria-hidden="true">
      <ellipse cx="56" cy="63" rx="44" ry="5.5" fill="#0B3553" opacity="0.14"/>
      <g transform="translate(12 18) scale(1.1)">
        <rect width="52" height="30" rx="7" fill="#146C43"/>
        <path d="M54 8h16l10 12v10H54z" fill="#78CF34"/>
        <path d="M4 5h44M4 25h44" stroke="#fff" stroke-opacity=".26" stroke-width="2"/>
        <path d="M14 5v20M27 5v20M40 5v20" stroke="#08342C" stroke-opacity=".18" stroke-width="1.5"/>
        <rect x="77" y="21" width="3.5" height="5" rx="1" fill="#F7C95C"/>
        <path d="M59 12h9l6 8H59z" fill="#DFF4F7"/>
        <path d="M14 9c12 0 20 6 22 14-12 1-21-5-22-14z" fill="#9BE357"/>
        <circle cx="14" cy="31" r="7" fill="#0B3553"/><circle cx="14" cy="31" r="2.7" fill="#FAF7E8"/>
        <circle cx="40" cy="31" r="7" fill="#0B3553"/><circle cx="40" cy="31" r="2.7" fill="#FAF7E8"/>
        <circle cx="68" cy="31" r="7" fill="#0B3553"/><circle cx="68" cy="31" r="2.7" fill="#FAF7E8"/>
      </g>
    </svg>"""


def svg_bins() -> str:
    return """<svg viewBox="0 0 110 74" class="card-illus" aria-hidden="true">
      <ellipse cx="55" cy="65" rx="46" ry="5" fill="#0B3553" opacity="0.13"/>
      <g transform="translate(24 63) scale(1.05)">
        <path d="M-11-30h22l-3 30h-16z" fill="#5FAE20"/><path d="M2-30h9l-3 30H2z" fill="#08342C" opacity=".15"/>
        <rect x="-13" y="-36" width="26" height="7" rx="3" fill="#0E4D36"/><rect x="-4" y="-40" width="8" height="5" rx="2" fill="#0E4D36"/>
        <path d="M-6-12q0-12 12-12 0 12-12 12z" fill="#FFFFFF"/>
      </g>
      <g transform="translate(55 63) scale(1.05)">
        <path d="M-11-30h22l-3 30h-16z" fill="#F2A822"/><path d="M2-30h9l-3 30H2z" fill="#08342C" opacity=".14"/>
        <rect x="-13" y="-36" width="26" height="7" rx="3" fill="#0B3553"/><rect x="-4" y="-40" width="8" height="5" rx="2" fill="#0B3553"/>
        <path d="M-3-24h6v4q3 2 3 5v7h-12v-7q0-3 3-5z" fill="#FFFFFF"/>
      </g>
      <g transform="translate(86 63) scale(1.05)">
        <path d="M-11-30h22l-3 30h-16z" fill="#5E7B8C"/><path d="M2-30h9l-3 30H2z" fill="#08342C" opacity=".16"/>
        <rect x="-13" y="-36" width="26" height="7" rx="3" fill="#0B3553"/><rect x="-4" y="-40" width="8" height="5" rx="2" fill="#0B3553"/>
        <circle cy="-16" r="5.5" fill="#FFFFFF"/>
      </g>
    </svg>"""


def svg_weighbridge() -> str:
    return """<svg viewBox="0 0 190 92" class="card-illus" aria-hidden="true">
      <g transform="translate(86 82) scale(0.95)">
        <ellipse cx="6" cy="2" rx="84" ry="5" fill="#0B3553" opacity="0.12"/>
        <path d="M-62-5h8V0h-8zM36-5h8V0h-8z" fill="#7D96A3"/>
        <rect x="-70" y="-10" width="122" height="6" rx="2" fill="#08342C"/>
        <path d="M-70 0-84 0-70-10zM52 0h14L52-10z" fill="#C4D6DF"/>
        <g transform="translate(-52 -48)">
          <rect width="52" height="30" rx="7" fill="#146C43"/>
          <path d="M54 8h16l10 12v10H54z" fill="#78CF34"/>
          <path d="M59 12h9l6 8H59z" fill="#DFF4F7"/>
          <path d="M14 8c12 0 20 6 22 15-12 1-21-5-22-15z" fill="#9BE357"/>
          <circle cx="14" cy="31" r="7" fill="#0B3553"/><circle cx="14" cy="31" r="2.6" fill="#fff"/>
          <circle cx="40" cy="31" r="7" fill="#0B3553"/><circle cx="40" cy="31" r="2.6" fill="#fff"/>
          <circle cx="68" cy="31" r="7" fill="#0B3553"/><circle cx="68" cy="31" r="2.6" fill="#fff"/>
        </g>
        <path d="M62 0v-44h30V0z" fill="#FFFFFF" stroke="#B7CBD6" stroke-width="1.2"/>
        <path d="M58-44h38l-4-9H62z" fill="#146C43"/>
        <path d="M68-36h18v14H68z" fill="#7FB7C4"/>
      </g>
    </svg>"""


def svg_heap_excavator() -> str:
    return """<svg viewBox="0 0 180 106" class="card-illus" aria-hidden="true">
      <g transform="translate(88 96) scale(0.84)">
        <ellipse cx="0" cy="2" rx="92" ry="6" fill="#0B3553" opacity="0.14"/>
        <path d="M-92 0Q-58-24-44-46-26-42-14-74 4-88 18-70 34-74 44-46 68-38 92 0Z" fill="#9E8266"/>
        <path d="M18-70Q34-74 44-46 68-38 92 0H10Q40-36 18-70Z" fill="#7D644C"/>
        <rect x="-44" y="-28" width="8" height="8" rx="2" fill="#C4511E" transform="rotate(20 -40 -24)"/>
        <rect x="-12" y="-52" width="8" height="8" rx="2" fill="#F2A822" transform="rotate(40 -8 -48)"/>
        <rect x="20" y="-36" width="8" height="8" rx="2" fill="#4CC9D6" transform="rotate(-15 24 -32)"/>
        <rect x="-4" y="-22" width="8" height="8" rx="2" fill="#78CF34" transform="rotate(12 0 -18)"/>
        <rect x="46" y="-20" width="8" height="8" rx="2" fill="#FAF7E8" transform="rotate(35 50 -16)"/>
        <g transform="translate(4 -64) scale(0.88)">
          <rect x="-30" y="-12" width="52" height="12" rx="6" fill="#0B3553"/>
          <path d="M-22-6h36" stroke="#89A4B5" stroke-width="3" stroke-dasharray="4 5"/>
          <path d="M-26-30h34v18h-34z" fill="#F2A822"/>
          <path d="M-8-46h18v34H-8z" fill="#F7C95C"/>
          <path d="M-4-42h10v12H-4z" fill="#DFF4F7"/>
          <path d="M8-30 34-56l20 22" fill="none" stroke="#D9822B" stroke-width="7" stroke-linejoin="round"/>
          <path d="M46-36h18l-4 15q-12 2-14-15z" fill="#0B3553"/>
        </g>
      </g>
    </svg>"""


def svg_officer() -> str:
    return """<svg viewBox="0 0 112 88" class="card-illus" aria-hidden="true">
      <g transform="translate(52 78) scale(1.06)">
        <ellipse cx="4" cy="2" rx="44" ry="5" fill="#0B3553" opacity="0.14"/>
        <g transform="translate(-26 0)">
          <path d="M-7 0h5l2-18h-8zM3 0h5V-18H0z" fill="#0B3553"/>
          <path d="M-10-40q10-6 20 0l-2 24H-8z" fill="#F2A822"/>
          <path d="M-5-39-3-17M5-39 3-17" stroke="#FFFFFF" stroke-width="2"/>
          <circle cy="-49" r="8" fill="#DDA677"/>
          <path d="M-10-51q1-12 10-12t10 12z" fill="#146C43"/>
        </g>
        <path d="M-17-34 2-24" stroke="#DDA677" stroke-width="5" stroke-linecap="round"/>
        <path d="M-2-26h12" stroke="#0B3553" stroke-width="4"/>
        <path d="M4-30h38l-5 22H9z" fill="#146C43"/>
        <path d="M7-30q4-13 13-6 7-12 15 0 6-2 6 6z" fill="#9E8266"/>
        <circle cx="13" cy="-34" r="4" fill="#9BE357"/>
        <circle cx="29" cy="-36" r="3.5" fill="#F7C95C"/>
        <circle cx="23" cy="-7" r="7" fill="#0B3553"/>
        <circle cx="23" cy="-7" r="2.6" fill="#FFFFFF"/>
      </g>
    </svg>"""


def svg_smart_scale() -> str:
    return """<svg viewBox="0 0 98 104" class="card-illus" aria-hidden="true">
      <g transform="translate(46 92) scale(1.06)">
        <ellipse cx="3" cy="3" rx="36" ry="5" fill="#0B3553" opacity="0.14"/>
        <path d="M-26-5h6V0h-6zM12-5h6V0h-6z" fill="#89A2AE"/>
        <rect x="-31" y="-11" width="55" height="7" rx="3" fill="#FFFFFF" stroke="#146C43" stroke-width="1.6"/>
        <path d="M-20-11q-7-20 9-24l-3-6h14l-3 6q16 4 9 24z" fill="#E6D8B8"/>
        <path d="M-13-35h16" stroke="#8C6D46" stroke-width="2.4"/>
        <path d="M23-4h6v-48h-6z" fill="#89A2AE"/>
        <rect x="14" y="-68" width="26" height="18" rx="4" fill="#08342C"/>
        <rect x="18" y="-64" width="18" height="9" rx="2" fill="#9BE357"/>
        <path d="M36-68v-11" stroke="#08342C" stroke-width="2.2"/>
        <circle cx="36" cy="-80" r="3.4" fill="#F2A822"/>
        <path d="M28 -83 A11 11 0 0 1 44 -83" fill="none" stroke="#1AA4B8" stroke-width="1.8" stroke-linecap="round"/>
      </g>
    </svg>"""


def svg_turbine() -> str:
    return """<svg viewBox="0 0 92 108" class="card-illus" aria-hidden="true">
      <g transform="translate(46 38) scale(0.86)">
        <ellipse cy="75" rx="20" ry="4" fill="#0B3553" opacity="0.14"/>
        <path d="M-3.5 0h7l5 74h-17z" fill="#FFFFFF" stroke="#9BBBC8" stroke-width="1"/>
        <path d="M0 0h3.5l5 74H0z" fill="#D4E6EE"/>
        <path d="M0 0C-7-12-5-30 0-42 4-28 6-12 0 0z" fill="#146C43"/>
        <path transform="rotate(120)" d="M0 0C-7-12-5-30 0-42 4-28 6-12 0 0z" fill="#1AA4B8"/>
        <path transform="rotate(240)" d="M0 0C-7-12-5-30 0-42 4-28 6-12 0 0z" fill="#78CF34"/>
        <circle r="5.5" fill="#08342C"/>
        <circle r="2.2" fill="#F7C95C"/>
      </g>
    </svg>"""


def svg_house() -> str:
    return """<svg viewBox="0 0 96 86" class="card-illus" aria-hidden="true">
      <g transform="translate(20 20) scale(1.22)">
        <ellipse cx="22" cy="48" rx="28" ry="4" fill="#0B3553" opacity="0.13"/>
        <path d="M0 18 22 0l22 18v28H0z" fill="#FFFFFF" stroke="#C5D9E3" stroke-width="1"/>
        <path d="M-5 19 22-4l27 23-4 4L22 4-1 23z" fill="#146C43"/>
        <path d="M8 24h9v9H8zM27 24h9v9h-9z" fill="#6EC2CE"/>
        <path d="M18 46V34h9v12z" fill="#B06B26"/>
        <path d="M32 3h6v10l-6-5z" fill="#0E4D36"/>
        <path d="M12.5 24v9M8 28.5h9M31.5 24v9M27 28.5h9" stroke="#FFFFFF" stroke-width="1.2"/>
        <circle cx="25" cy="40" r="1.1" fill="#F7C95C"/>
      </g>
    </svg>"""


def svg_sura_baya_mini() -> str:
    return """<svg viewBox="0 0 110 156" class="card-illus" aria-hidden="true">
      <g transform="translate(55 148) scale(0.92)">
        <ellipse cy="1.5" rx="42" ry="5" fill="#08342C" opacity=".18"/>
        <path d="M-38 0H38V-5H-38Z" fill="#FFFFFF"/><path d="M0 0H38V-5H0Z" fill="#D4E2DC"/>
        <path d="M-32-5H32V-22H-32Z" fill="#FFFFFF"/><path d="M0-5H32V-22H0Z" fill="#D4E2DC"/>
        <rect x="-19" y="-19" width="38" height="7" rx="1.5" fill="#08342C"/>
        <path d="M-35-22H35V-26H-35Z" fill="#FFFFFF"/>
        <g fill="#146C43">
          <path d="M-7-28C-11-56-3-84-6-114C-8-130-3-141 0-148C3-138 1-125 4-109C7-83 0-56 5-28Z"/>
          <path d="M-24-28C-31-50-36-74-29-97C-25-109-27-118-23-124C-19-116-21-104-23-92C-28-70-23-48-16-28Z"/>
          <path d="M11-28C17-58 24-86 22-116C21-126 24-133 22-140C17-132 18-120 17-108C18-82 11-56 6-28Z"/>
        </g>
        <path d="M24-116C18-107 10-102 0-101C-15-99-27-90-27-79C-27-72-21-70-12-74C-16-75-20-76-21-79C-18-82-13-84-8-81C-12-76-15-71-14-67C-17-66-21-68-23-71C-18-63-7-66 4-77C13-87 19-99 25-112Z" fill="#5D9CB6"/>
        <path d="M-26-42C-9-33 14-33 23-47C30-62 25-80 12-87C7-89 2-89-1-92C-5-96-9-96-11-94C-8-91-4-88 2-85L-3-81C-7-82-9-85-10-86C-10-83-6-79 0-78C5-77 10-79 12-78C15-73 16-62 12-52C7-42-8-39-26-42Z" fill="#3B873A"/>
        <path d="M-20-41C-5-38 8-42 13-52C17-62 16-73 11-79C8-81 4-81 1-79C7-74 9-64 6-54C2-45-9-41-20-41Z" fill="#A6DB6C"/>
      </g>
    </svg>"""


# ==============================================================================
# ORIGINAL PPT MOTIFS (Hanging Lamp & Risograph Halftone)
# ==============================================================================
def hanging_lamp_svg(uid: str) -> str:
    return f"""
    <svg class="lamp-svg" viewBox="0 0 460 390" fill="none" aria-hidden="true">
      <defs>
        <linearGradient id="beam_{uid}" x1="230" y1="54" x2="230" y2="390" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stop-color="#FAF7E8" stop-opacity="0.34"/>
          <stop offset="55%" stop-color="#FAF7E8" stop-opacity="0.13"/>
          <stop offset="100%" stop-color="#FAF7E8" stop-opacity="0"/>
        </linearGradient>
      </defs>
      <polygon points="182,58 278,58 450,385 10,385" fill="url(#beam_{uid})"/>
      <line x1="230" y1="0" x2="230" y2="10" stroke="#092538" stroke-width="4"/>
      <ellipse cx="230" cy="60" rx="18" ry="11" fill="#FAF7E8"/>
      <path d="M126 54 L224 4 C228 2 232 2 236 4 L334 54 C338 56 336 60 330 60 L130 60 C124 60 122 56 126 54 Z" fill="#0B2E46" stroke="#072133" stroke-width="2"/>
      <line x1="127" y1="58" x2="333" y2="58" stroke="#072133" stroke-width="3"/>
    </svg>"""


def halftone_corner_svg(uid: str, dark: bool) -> str:
    dot_color = "#0C3752" if dark else "#7DA5B8"
    arc_color = "#256C91" if dark else "#88AFC0"
    return f"""
    <svg class="riso-corner" viewBox="0 0 420 420" fill="none" aria-hidden="true">
      <defs>
        <pattern id="dots_{uid}" width="12" height="12" patternUnits="userSpaceOnUse">
          <circle cx="3" cy="3" r="1.6" fill="{dot_color}" opacity="0.45"/>
        </pattern>
      </defs>
      <circle cx="330" cy="330" r="240" fill="{arc_color}" opacity="0.30"/>
      <circle cx="330" cy="330" r="210" fill="url(#dots_{uid})"/>
    </svg>"""


def slide_wrap(
    num: int,
    theme: str,
    title: str,
    body_html: str,
    a: dict[str, str],
    subtitle: str = "",
    lamp: bool = False,
    title_cls: str = "",
    extra_bg: str = "",
) -> str:
    is_dark = theme == "dark"
    cls = "theme-dark" if is_dark else "theme-light"
    corner = halftone_corner_svg(f"s{num}", dark=is_dark)
    hdr_ribbon = proposal_header_ribbon_svg(f"s{num}", dark=is_dark)
    lamp_html = hanging_lamp_svg(f"s{num}") if lamp else ""
    sub_html = f'<p class="slide-sub">{subtitle}</p>' if subtitle else ""
    sigap_cls = "hd-sigap hd-sigap-light" if is_dark else "hd-sigap hd-sigap-dark"
    return f"""
    <section class="slide {cls}">
      <div class="grain-layer" aria-hidden="true"></div>
      {corner}
      {hdr_ribbon}
      {extra_bg}
      {lamp_html}
      <div class="slide-inner">
        <header class="slide-header {'s2-header' if lamp else ''}">
          <div class="title-block">
            <h1 class="slide-h1 {title_cls}">{title}</h1>
            {sub_html}
          </div>
          <div class="brand-lockup">
            <img src="{a['logo_its']}" alt="Logo ITS" class="hd-its" />
            <span class="hd-sep"></span>
            <img src="{a['logo_sigap']}" alt="Logo SIGAP" class="{sigap_cls}" />
          </div>
        </header>
        <main class="slide-main">
          {body_html}
        </main>
        {proposal_footer_chrome(num, dark=is_dark)}
      </div>
    </section>"""


def build_html(a: dict[str, str]) -> str:
    sb_d = sura_baya_path_d(a["sura_baya_svg"])
    sby_map_cover = surabaya_map_svg(480, 70, 760, 560, dark=True)
    sby_map_team = surabaya_map_svg(610, 95, 620, 500, dark=True)

    # Proposal Cover Medallion orbital arcs (exact sampul.png signature, ZERO pink!)
    mx, my, mr = 250, 232, 146
    c_arc_forest = polar_arc(mx, my, mr + 30, -148, -56)
    c_arc_turq = polar_arc(mx, my, mr + 30, -50, -8)
    c_arc_lime = polar_arc(mx, my, mr + 16, -162, -22)
    c_arc_gold = polar_arc(mx, my, mr + 30, 0, 48)
    c_arc_amber = polar_arc(mx, my, mr + 17, 16, 98)
    c_arc_outer = polar_arc(mx, my, mr + 44, 118, 226)

    # ------------------------------------------------------------------ SLIDE 1 (DARK + LAMP + SAMPUL.PNG MEDALLION & SILK WAVE!)
    s1 = f"""
    <section class="slide theme-dark cover-slide">
      <div class="grain-layer" aria-hidden="true"></div>
      <svg class="cover-bg-svg" viewBox="0 0 1280 720" fill="none" aria-hidden="true">
        <defs>
          <pattern id="coverdots" width="11" height="11" patternUnits="userSpaceOnUse">
            <circle cx="3" cy="3" r="1.6" fill="#0B334B" opacity="0.58"/>
          </pattern>
          <linearGradient id="cvWaveG" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stop-color="#F7C95C" stop-opacity="0.88"/>
            <stop offset="35%" stop-color="#9BE357" stop-opacity="0.92"/>
            <stop offset="72%" stop-color="#35C2CA" stop-opacity="0.90"/>
            <stop offset="100%" stop-color="#1E8FA8" stop-opacity="0.92"/>
          </linearGradient>
          <linearGradient id="cvWaveT" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stop-color="#22A884"/>
            <stop offset="50%" stop-color="#158894"/>
            <stop offset="100%" stop-color="#11677A"/>
          </linearGradient>
          <linearGradient id="cvWaveD" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stop-color="#0B4440"/>
            <stop offset="55%" stop-color="#08322E"/>
            <stop offset="100%" stop-color="#051E22"/>
          </linearGradient>
          <clipPath id="cvDeepClip">
            <path d="M0 648 C185 612, 355 668, 560 646 C770 624, 920 676, 1115 636 C1195 620, 1245 618, 1280 626 L1280 720 L0 720 Z"/>
          </clipPath>
        </defs>
        <path d="M770 720 C820 440, 995 250, 1280 205 L1280 720 Z" fill="#23698F" opacity="0.56"/>
        <circle cx="1010" cy="450" r="245" fill="url(#coverdots)"/>
        <g opacity="0.90">{sby_map_cover}</g>

        <!-- Proposal 3-Layer Sinuous Multi-Hue Silk Wave at Cover Bottom -->
        <path d="M0 624 C190 584, 365 650, 575 618 C780 586, 955 654, 1140 604 C1205 588, 1248 586, 1280 594 L1280 720 L0 720 Z" fill="url(#cvWaveG)"/>
        <path d="M0 636 C188 598, 360 658, 568 632 C775 606, 938 666, 1128 620 C1200 604, 1246 602, 1280 610 L1280 720 L0 720 Z" fill="url(#cvWaveT)"/>
        <path d="M0 648 C185 612, 355 668, 560 646 C770 624, 920 676, 1115 636 C1195 620, 1245 618, 1280 626 L1280 720 L0 720 Z" fill="url(#cvWaveD)"/>
        <path d="M0 649 C185 613, 355 669, 560 647 C770 625, 920 677, 1115 637 C1195 621, 1245 619, 1280 627" fill="none" stroke="rgba(247,201,92,0.58)" stroke-width="1.8"/>
        <g clip-path="url(#cvDeepClip)" opacity="0.22">
          <g transform="translate(520 715) scale(0.54)" fill="#9BEED6"><path fill-rule="evenodd" d="{sb_d}"/></g>
        </g>
      </svg>
      {proposal_header_ribbon_svg("s1", dark=True)}
      {hanging_lamp_svg("s1")}
      <img src="{a['bag_bottles']}" alt="" aria-hidden="true" class="cover-bag-bg" />

      <div class="slide-inner cover-inner">
        <header class="cover-top">
          <div class="cover-logos">
            <img src="{a['logo_its']}" alt="Logo ITS" class="cover-its" />
            <span class="cover-sep"></span>
            <img src="{a['logo_sigap']}" alt="Logo SIGAP" class="cover-sigap" />
          </div>
        </header>

        <div class="cover-grid">
          <div class="cover-left">
            <h1 class="cover-h1">SIGAP<br/>Sampah</h1>
            <p class="cover-sub">
              Sistem Pemantauan Tonase dan Peringatan Dini Kapasitas TPA Benowo
              Berbasis IoT Hibrida di Kota Surabaya
            </p>
            <div class="cover-pillar">
              <span class="pillar-grad-bar"></span>
              <span>Pilar Smart Environment · Kota Surabaya</span>
            </div>
            <div class="cover-pill">Kelompok 7 · TI FTEIC ITS</div>
          </div>

          <div class="cover-right">
            <!-- Proposal sampul.png Hero Circular Orbital TPA Medallion + Wi-Fi Node + 3D Truck Breakout -->
            <svg class="cover-medallion-svg" viewBox="0 0 510 470" aria-label="Medali TPA Benowo dan Truk 3D SIGAP">
              <defs>
                <clipPath id="cvPortalClip"><circle cx="{mx}" cy="{my}" r="{mr}"/></clipPath>
                <filter id="cvMedSh" x="-20%" y="-20%" width="145%" height="145%">
                  <feDropShadow dx="0" dy="14" stdDeviation="16" flood-color="#051824" flood-opacity="0.46"/>
                </filter>
                <filter id="cvMiniSh" x="-30%" y="-30%" width="160%" height="160%">
                  <feDropShadow dx="0" dy="8" stdDeviation="8" flood-color="#051824" flood-opacity="0.38"/>
                </filter>
                <radialGradient id="cvVig" cx="50%" cy="45%" r="55%">
                  <stop offset="65%" stop-color="#08342C" stop-opacity="0"/>
                  <stop offset="100%" stop-color="#08342C" stop-opacity="0.36"/>
                </radialGradient>
              </defs>

              <!-- Multi-Hue Concentric Orbital Arcs (sampul.png signature) -->
              <circle cx="{mx}" cy="{my}" r="{mr + 44}" fill="none" stroke="rgba(76,201,214,0.28)" stroke-width="1.5"/>
              <path d="{c_arc_outer}" fill="none" stroke="rgba(155,227,87,0.58)" stroke-width="2.6" stroke-linecap="round"/>
              <path d="{c_arc_forest}" fill="none" stroke="#08342C" stroke-width="14" stroke-linecap="butt"/>
              <path d="{c_arc_turq}" fill="none" stroke="#1AA4B8" stroke-width="14" stroke-linecap="butt"/>
              <path d="{c_arc_gold}" fill="none" stroke="#F2A822" stroke-width="8" stroke-linecap="round"/>
              <path d="{c_arc_lime}" fill="none" stroke="#9BE357" stroke-width="8.5" stroke-linecap="round"/>
              <path d="{c_arc_amber}" fill="none" stroke="#D97724" stroke-width="6.5" stroke-linecap="round"/>

              <!-- Dotted IoT Telemetry Arc & Floating Wi-Fi Sensor Node -->
              <path d="M366 104 Q414 66 474 58" fill="none" stroke="#9BE357" stroke-width="2" stroke-dasharray="4 6" opacity="0.86"/>
              <circle cx="366" cy="104" r="7.5" fill="#FAF7E8" stroke="#08342C" stroke-width="2.4"/>
              <circle cx="366" cy="104" r="3" fill="#F2A822"/>
              <g transform="translate(432 68)" filter="url(#cvMiniSh)">
                <circle cx="0" cy="0" r="22" fill="#FAF7E8" stroke="#1AA4B8" stroke-width="2.2"/>
                <circle cx="0" cy="0" r="17" fill="#E3F5F4"/>
                <path d="M-10 -2 A13 13 0 0 1 10 -2" fill="none" stroke="#08342C" stroke-width="2.3" stroke-linecap="round"/>
                <path d="M-6.5 2 A8.5 8.5 0 0 1 6.5 2" fill="none" stroke="#1AA4B8" stroke-width="2.3" stroke-linecap="round"/>
                <path d="M-3.5 5.5 A4.5 4.5 0 0 1 3.5 5.5" fill="none" stroke="#5FAE20" stroke-width="2.2" stroke-linecap="round"/>
                <circle cx="0" cy="9" r="2.6" fill="#08342C"/>
              </g>

              <!-- Circular TPA Benowo Portal Photo -->
              <g filter="url(#cvMedSh)">
                <circle cx="{mx}" cy="{my}" r="{mr + 8}" fill="#FAF7E8"/>
                <g clip-path="url(#cvPortalClip)">
                  <image href="{a['foto_tpa']}" x="{mx - mr - 60}" y="{my - mr - 10}" width="{mr*2 + 120}" height="{mr*2 + 76}" preserveAspectRatio="xMidYMin slice"/>
                  <circle cx="{mx}" cy="{my}" r="{mr}" fill="url(#cvVig)"/>
                </g>
              </g>

              <!-- Motion Arcs + 3D SIGAP Garbage Truck Breaking Out In Front -->
              <g filter="url(#cvMedSh)">
                <path d="M62 356 Q180 398 364 334" fill="none" stroke="rgba(76,201,214,0.48)" stroke-width="7" stroke-linecap="round"/>
                <path d="M44 374 Q174 416 382 346" fill="none" stroke="rgba(247,201,92,0.72)" stroke-width="3.6" stroke-linecap="round"/>
                <image href="{a['truk_3d']}" x="6" y="156" width="448" height="304" preserveAspectRatio="xMidYMid meet"/>
              </g>
            </svg>
          </div>
        </div>

        <footer class="slide-footer cover-footer">
          <div class="foot-left-grp">
            <span>Departemen Teknologi Informasi · Fakultas Teknologi Elektro dan Informatika Cerdas (FTEIC) · ITS · 2026</span>
          </div>
          <div class="foot-leaf-badge">
            <svg class="leaf-svg" viewBox="0 0 110 34" width="88" height="27" aria-hidden="true">
              <path d="M3 22 Q9 19 15 16" fill="none" stroke="#78CF34" stroke-width="2.2" stroke-linecap="round"/>
              <path d="M13 18 C12 5, 28 1, 52 3 C68 4, 78 7, 84 3 C81 16, 73 29, 50 31 C28 33, 15 27, 13 18 Z"
                    fill="#FAF7E8" stroke="#78CF34" stroke-width="1.8" stroke-linejoin="round"/>
              <g transform="translate(96, 17) scale(0.32) rotate(-10)">
                <path d="M-24 6 C-25 -10, -10 -16, 10 -14 C24 -12, 32 -9, 36 -13 C33 0, 26 14, 8 17 C-10 20, -22 15, -24 6 Z" fill="#78CF34"/>
              </g>
              <text x="48" y="18.5" text-anchor="middle" dominant-baseline="central" font-family="Outfit, sans-serif" font-size="11.5" font-weight="800" fill="#08342C">01 / 13</text>
            </svg>
          </div>
        </footer>
      </div>
    </section>"""

    # ------------------------------------------------------------------ SLIDE 2 (DARK + LAMP — SAMPUL.PNG GRADIENT PORTRAIT RINGS + SURABAYA MAP!)
    members = [
        ("Oryza Qiara Ramadhani", "5027241084", "Kelas A", "Analisis Kebijakan & Riset", a["foto_oryza"], "linear-gradient(135deg,#08342C,#1AA4B8,#78CF34)"),
        ("Arya Bisma Putra Refman", "5027241036", "Kelas C", "Arsitektur Sistem & IoT", a["foto_arya"], "linear-gradient(135deg,#1AA4B8,#146C43,#F2A822)"),
        ("Fika Arka Nuriyah", "5027241071", "Kelas C", "Desain Layanan & Data", a["foto_fika"], "linear-gradient(135deg,#78CF34,#F2A822,#D97724)"),
    ]
    member_pills = "".join(
        f"""
        <div class="member-pill-card">
          <div class="member-ring" style="background:{ring};">
            <div class="member-ring-in"><img src="{img}" alt="{name}" /></div>
          </div>
          <div class="member-info">
            <div class="member-name">{name}</div>
            <div class="member-meta">NRP {nrp} ({kls})</div>
          </div>
          <span class="member-role">{role}</span>
        </div>"""
        for name, nrp, kls, role, img, ring in members
    )
    s2_bg = f'<svg class="s2-map-bg" viewBox="0 0 1280 720" fill="none" aria-hidden="true">{sby_map_team}</svg>'
    s2_body = f"""
      <div class="s2-grid">
        <div class="s2-left">
          {member_pills}
        </div>
        <aside class="s2-aside-art">
          <img src="{a['earth_hand']}" alt="Ilustrasi Bumi dan Daur Ulang" class="s2-earth-art" />
          <div class="s2-art-meta">
            <span>Smart Environment</span>
            <span>IoT Hibrida &amp; PWA</span>
            <span>TI FTEIC ITS</span>
          </div>
        </aside>
      </div>"""
    s2 = slide_wrap(2, "dark", "Identitas Kelompok", s2_body, a, lamp=True, extra_bg=s2_bg)

    # ------------------------------------------------------------------ SLIDE 3 (LIGHT — REF 1 LISHA ILLUSTRATED PASTEL CARDS + REF 5 DAN CONTRASTING SIDEBAR!)
    s3_body = f"""
      <img src="{a['lightbulb_leaf']}" alt="" aria-hidden="true" class="s3-bulb-art" />
      <div class="s3-bento">
        <div class="s3-main-col">
          <!-- Ref 1 Lisha: 3 Soft Borderless Pastel Cards with REAL Scene.js Illustrations inside right! -->
          <div class="s3-stats-row">
            <div class="soft-card pastel-ice s3-stat-tile">
              <div class="st-copy">
                <div class="st-tag tag-ice">Populasi Surabaya</div>
                <div class="st-val">3,00 Jt</div>
                <div class="st-sub">8.980 jiwa/km² (BPS, 2026)</div>
              </div>
              <div class="st-art st-art-tall">{svg_tugu()}</div>
            </div>

            <div class="soft-card pastel-sand s3-stat-tile">
              <div class="st-copy">
                <div class="st-tag tag-sand">Masuk TPA Benowo</div>
                <div class="st-val st-val-rust">1.624 t/h</div>
                <div class="st-sub">+5,7% dr 1.537 t/h (2024)</div>
              </div>
              <div class="st-art st-art-wide">{svg_truck()}</div>
            </div>

            <div class="soft-card pastel-mint s3-stat-tile">
              <div class="st-copy">
                <div class="st-tag tag-mint">Pengurangan Hulu</div>
                <div class="st-val st-val-em">7,43%</div>
                <div class="st-sub">vs target 35,29% Perwali 64/2018</div>
              </div>
              <div class="st-art st-art-wide">{svg_bins()}</div>
            </div>
          </div>

          <div class="soft-card s3-sankey-box">
            <div class="s3-sk-head">
              <strong>Aliran Harian TPA Benowo (Data Resmi 2025)</strong>
              <span>Rumah tangga 85,2% · organik ~60% (sisa makanan 55,5%)</span>
            </div>
            <svg viewBox="0 0 780 232" class="sankey-svg" aria-label="Sankey aliran harian TPA Benowo">
              <path d="M 216 18 C 348 18, 396 10, 510 10 L 510 120 C 396 120, 348 132, 216 132 Z" fill="#146C43" opacity="0.93"/>
              <path d="M 216 132 C 348 132, 396 142, 510 142 L 510 218 C 396 218, 348 212, 216 212 Z" fill="#C4511E" opacity="0.91"/>

              <text x="364" y="62" text-anchor="middle" fill="#FAF7E8" font-size="14" font-weight="800">61,6% Terolah PSEL</text>
              <text x="364" y="81" text-anchor="middle" fill="#DDF1B6" font-size="11.5" font-weight="600">Batas kapasitas olah aktif</text>
              <text x="364" y="176" text-anchor="middle" fill="#FAF7E8" font-size="14" font-weight="800">38,4% Melampaui</text>
              <text x="364" y="195" text-anchor="middle" fill="#FCEAD4" font-size="11.5" font-weight="600">Menumpuk di landfill</text>

              <rect x="2" y="18" width="214" height="194" rx="18" fill="#08342C"/>
              <text x="20" y="52" fill="#9BE357" font-size="10.8" font-weight="800">MASUK TPA BENOWO</text>
              <text x="20" y="102" fill="#FAF7E8" font-size="40" font-weight="800">1.624</text>
              <text x="20" y="128" fill="#B5D5E8" font-size="14" font-weight="700">ton / hari</text>
              <text x="20" y="162" fill="#D7EFE7" font-size="11" font-weight="500">1.623,95 t/h (DLH, 2025)</text>
              <text x="20" y="185" fill="#9BE357" font-size="11" font-weight="600">Satu-satunya TPA aktif</text>

              <rect x="510" y="10" width="268" height="110" rx="16" fill="#E0F4E4"/>
              <text x="528" y="38" fill="#146C43" font-size="11" font-weight="800">KAPASITAS GASIFIKASI</text>
              <text x="528" y="75" fill="#08342C" font-size="28" font-weight="800">1.000 <tspan font-size="13.5" font-weight="600">t/h (61,6%)</tspan></text>
              <text x="528" y="100" fill="#2A5448" font-size="11" font-weight="600">BOT PT Sumber Organik 2012–2032</text>

              <rect x="510" y="142" width="268" height="76" rx="16" fill="#F8EED8"/>
              <text x="528" y="168" fill="#B04518" font-size="11" font-weight="800">TERTIMBUN RESIDU</text>
              <text x="528" y="201" fill="#7A2B0A" font-size="26" font-weight="800">±624 <tspan font-size="13" font-weight="600">t/h (38,4%)</tspan></text>
            </svg>
          </div>
        </div>

        <!-- Ref 5 Dan: Contrasting Deep Forest-Teal Sidebar with Rounded Photo + Floating Clean White Cards! -->
        <aside class="dan-forest-panel">
          <div class="dan-photo-frame">
            <img src="{a['foto_tpa']}" alt="Foto Lapangan Zona Landfill TPA Benowo Surabaya" />
            <div class="fp-cap">Foto Lapangan · Zona Landfill TPA Benowo</div>
          </div>
          <div class="dan-nested-stack">
            <div class="dan-white-strip">
              <div class="dan-strip-head">
                <strong>TPA Tunggal Kota Surabaya</strong>
                <span class="dan-chip chip-em">BOT 2032</span>
              </div>
              <p>Satu-satunya TPA aktif Surabaya; gangguan lokasi ini langsung berdampak se-kota.</p>
            </div>
            <div class="dan-white-strip">
              <div class="dan-strip-head">
                <strong>Kebakaran Blok 1B</strong>
                <span class="dan-chip chip-rust">19 Jul 2026</span>
              </div>
              <p>Area ±900 m² terbakar (18.49–23.58 WIB, 8 damkar) akibat akumulasi residu harian.</p>
            </div>
          </div>
          {proposal_silk_wave_svg("s3", height=32, dark_bg=True)}
        </aside>
      </div>"""
    s3 = slide_wrap(
        3,
        "light",
        "Profil Surabaya &amp; Urgensi Krisis TPA Benowo",
        s3_body,
        a,
        subtitle="Kesenjangan beban sampah harian terhadap kapasitas olah memicu penumpukan residu landfill.",
    )

    # ------------------------------------------------------------------ SLIDE 4 (DARK — REF 2 QUIXEL ILLUSTRATED PUDDLE CARDS + HATCHED BARS + REF 5 PHOTO PANEL!)
    s4_body = f"""
      <div class="s4-bento">
        <div class="s4-left">
          <div class="soft-card apkl-wrap">
            <table class="apkl-table">
              <thead>
                <tr>
                  <th style="width:9%;text-align:center;">No</th>
                  <th style="width:45%;">Isu Kandidat Kota Surabaya</th>
                  <th style="width:16%;">APKL /20</th>
                  <th style="width:16%;">USG /15</th>
                  <th style="width:14%;text-align:center;">Status</th>
                </tr>
              </thead>
              <tbody>
                <tr class="row-win">
                  <td style="text-align:center;"><span class="rank-pill rank-em">1</span></td>
                  <td>
                    <div class="tbl-title">Timbulan sampah &amp; tekanan TPA Benowo</div>
                    <div class="tbl-sub">1.623,95 t/h masuk vs 1.000 t/h gasifikasi (±624 t/h residu)</div>
                  </td>
                  <td><span class="sb-num">19</span><div class="sb-track"><div class="sb-fill bar-hatch-em" style="width:95%;"></div></div></td>
                  <td><span class="sb-num">15</span><div class="sb-track"><div class="sb-fill bar-hatch-em" style="width:100%;"></div></div></td>
                  <td style="text-align:center;"><span class="status-tag st-em">Prioritas #1</span></td>
                </tr>
                <tr class="row-mid">
                  <td style="text-align:center;"><span class="rank-pill">2</span></td>
                  <td>
                    <div class="tbl-title">Kemiskinan &amp; kumuh pesisir Kenjeran-Bulak</div>
                    <div class="tbl-sub">Penataan kawasan pesisir dan kesejahteraan utara Surabaya</div>
                  </td>
                  <td><span class="sb-num">17</span><div class="sb-track"><div class="sb-fill bar-hatch-ocean" style="width:85%;"></div></div></td>
                  <td><span class="sb-num">12</span><div class="sb-track"><div class="sb-fill bar-hatch-ocean" style="width:80%;"></div></div></td>
                  <td style="text-align:center;"><span class="status-tag">Layak</span></td>
                </tr>
                <tr class="row-low">
                  <td style="text-align:center;"><span class="rank-pill">3</span></td>
                  <td>
                    <div class="tbl-title">Genangan air perkotaan &amp; keterbatasan RTH</div>
                    <div class="tbl-sub">Kapasitas drainase puncak hujan &amp; ruang terbuka hijau</div>
                  </td>
                  <td><span class="sb-num">16</span><div class="sb-track"><div class="sb-fill bar-hatch-navy" style="width:80%;"></div></div></td>
                  <td><span class="sb-num">11</span><div class="sb-track"><div class="sb-fill bar-hatch-navy" style="width:73.3%;"></div></div></td>
                  <td style="text-align:center;"><span class="status-tag">Layak</span></td>
                </tr>
              </tbody>
            </table>
          </div>

          <!-- Ref 2 Quixel: Tactile Cards with Organic Pastel Accent Puddle + REAL Scene.js Illustration -->
          <div class="s4-score-pair">
            <div class="soft-card s4-quixel-card">
              <div class="q-puddle puddle-ice"></div>
              <div class="q-illus-box q-illus-wb">{svg_weighbridge()}</div>
              <div class="s4-q-head">
                <div>
                  <span class="s4-q-kicker">Penyaringan APKL</span>
                  <div class="s4-big-sc">19<span>/20</span></div>
                </div>
              </div>
              <p class="s4-sp-desc">Skor tertinggi pada uji Aktual, Problematik, Kekhalayakan, dan kelayakan intervensi kota.</p>
              <div class="s4-chips-row">
                <div class="s4-chip"><b>5</b><span>Aktual</span></div>
                <div class="s4-chip"><b>5</b><span>Probl.</span></div>
                <div class="s4-chip"><b>5</b><span>Khalayak</span></div>
                <div class="s4-chip"><b>4</b><span>Layak</span></div>
              </div>
            </div>

            <div class="soft-card s4-quixel-card">
              <div class="q-puddle puddle-lime"></div>
              <div class="q-illus-box q-illus-exc">{svg_heap_excavator()}</div>
              <div class="s4-q-head">
                <div>
                  <span class="s4-q-kicker">Pemeringkatan USG</span>
                  <div class="s4-big-sc st-val-em">15<span>/15</span></div>
                </div>
              </div>
              <p class="s4-sp-desc">Nilai sempurna pada urgensi, keseriusan dampak, dan laju pertumbuhan beban TPA.</p>
              <div class="s4-chips-row s4-chips-3">
                <div class="s4-chip s4-chip-em"><b>5</b><span>Urgency</span></div>
                <div class="s4-chip s4-chip-em"><b>5</b><span>Serious</span></div>
                <div class="s4-chip s4-chip-em"><b>5</b><span>Growth</span></div>
              </div>
            </div>
          </div>
        </div>

        <aside class="soft-card s4-right-panel">
          <div class="s4-photo-inset">
            <img src="{a['foto_landfill']}" alt="Footage Udara Bongkar Muat Truk Sampah di Landfill" />
            <div class="fp-cap">Footage Lapangan · Zona Timbunan Landfill</div>
          </div>
          <div class="s4-verdict">
            <div class="s4-v-badge">#01 · Prioritas Utama</div>
            <h3>Fokus Intervensi Surabaya</h3>
            <p>Nilai sempurna USG (15/15) mengonfirmasi risiko paling mendesak karena Surabaya hanya bertumpu pada satu TPA aktif hingga 2032.</p>
          </div>
          {proposal_silk_wave_svg("s4", height=32, dark_bg=False)}
        </aside>
      </div>"""
    s4 = slide_wrap(
        4,
        "dark",
        "Prioritas Isu (APKL &amp; USG)",
        s4_body,
        a,
        subtitle="Penyaringan objektif tiga isu strategis Kota Surabaya menempatkan krisis TPA Benowo pada peringkat pertama.",
    )

    # ------------------------------------------------------------------ SLIDE 5 (LIGHT — REF 1 EDITORIAL SHEETS + REF 3/4 BREAKING-OUT ILLUSTRATIONS!)
    s5_body = f"""
      <div class="s5-stage">
        <div class="s5-sheets">
          <div class="soft-card s5-sheet">
            <div class="s5-breakout s5-break-exc">{svg_heap_excavator()}</div>
            <div class="s5-sheet-bar bar-forest">
              <div>
                <strong>Sisi Hilir · Kapasitas &amp; Evaluasi</strong>
                <span>TPA Benowo · Gasifikasi &amp; Landfill</span>
              </div>
            </div>
            <div class="ed-list">
              <div class="ed-row">
                <span class="ed-num ed-num-cyan">01</span>
                <div><strong>Belum berbasis data harian</strong><p>Evaluasi kapasitas TPA masih mengandalkan rekapitulasi lambat dan proyeksi tahunan, bukan tonase aktual harian.</p></div>
              </div>
              <div class="ed-row">
                <span class="ed-num ed-num-cyan">02</span>
                <div><strong>Ketergantungan BOT tunggal</strong><p>Pengolahan aktif bertumpu pada satu fasilitas gasifikasi 1.000 ton/hari (kontrak PT Sumber Organik 2012–2032).</p></div>
              </div>
              <div class="ed-row">
                <span class="ed-num ed-num-cyan">03</span>
                <div><strong>Transisi kapasitas baru berjalan</strong><p>Pirolisis baru uji coba Januari 2026; PSEL Pakal (2.000 t/h) direncanakan konstruksi akhir 2026.</p></div>
              </div>
            </div>
          </div>

          <div class="soft-card s5-sheet">
            <div class="s5-breakout s5-break-off">{svg_officer()}</div>
            <div class="s5-sheet-bar bar-emerald">
              <div>
                <strong>Sisi Hulu · Pemilahan &amp; Kepatuhan</strong>
                <span>TPS3R, TPS &amp; Rumah Tangga</span>
              </div>
            </div>
            <div class="ed-list">
              <div class="ed-row">
                <span class="ed-num ed-num-em">01</span>
                <div><strong>Celah sanksi Perda No. 5/2014</strong><p>Pasal 15 mewajibkan pemilahan, tetapi Pasal 41 &amp; 43 belum menyasar kelalaian memilah di sumber.</p></div>
              </div>
              <div class="ed-row">
                <span class="ed-num ed-num-em">02</span>
                <div><strong>Kepatuhan belum terpantau</strong><p>Pendekatan regulatif semata belum efektif mengubah perilaku pemilahan masyarakat (Andina, 2019).</p></div>
              </div>
              <div class="ed-row">
                <span class="ed-num ed-num-em">03</span>
                <div><strong>KPI belum berbasis tonase</strong><p>Evaluasi program masih menghitung jumlah sosialisasi, bukan tonase sampah yang dicegah masuk ke TPA.</p></div>
              </div>
            </div>
          </div>
        </div>

        <div class="s5-art-col">
          <img src="{a['water_earth']}" alt="" aria-hidden="true" class="s5-water-earth" />
        </div>
      </div>

      <div class="s5-synth">
        <span class="s5-synth-lbl">Kebutuhan Fundamental Hasil Validasi Silang</span>
        <strong>Data Tonase Aktual Harian Hulu-Hilir yang Cepat, Akurat, dan Terverifikasi</strong>
        {proposal_silk_wave_svg("s5", height=28, dark_bg=True)}
      </div>"""
    s5 = slide_wrap(
        5,
        "light",
        "Analisis Akar Masalah",
        s5_body,
        a,
        subtitle="Validasi silang Iceberg Model, Fishbone Diagram, dan 5 Whys (Modul 1.4) di sisi hilir dan hulu.",
    )

    # ------------------------------------------------------------------ SLIDE 6 (LIGHT — AIRY MENDELOW WITH SURA-BAYA + REF 4 FLOATING BADGE ROWS!)
    s6_body = f"""
      <img src="{a['sura_baya']}" alt="" aria-hidden="true" class="s6-surabaya-art" />
      <div class="s6-split">
        <div class="soft-card s6-mendelow">
          <div class="s6-card-title">Matriks Stakeholder Mendelow (Power × Interest)</div>
          <div class="mendelow-box">
            <div class="m-y">
              <span>POWER (KEKUASAAN)</span>
              <svg width="10" height="32" viewBox="0 0 10 32" aria-hidden="true">
                <line x1="5" y1="30" x2="5" y2="5" stroke="#08342C" stroke-width="1.6"/>
                <polyline points="2,9 5,4 8,9" fill="none" stroke="#08342C" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
              </svg>
            </div>
            <div class="m-quads">
              <div class="mq mq-sand">
                <div class="mq-t">KEEP SATISFIED</div>
                <ul>
                  <li>DPRD Kota Surabaya (Dominant)</li>
                  <li>KLH / BPLH (Dominant)</li>
                  <li>Pelaku usaha Horeka (Dormant)</li>
                  <li>Media lokal (Dormant)</li>
                </ul>
              </div>
              <div class="mq mq-hero-mint">
                <div class="mq-sb-illus">{svg_sura_baya_mini()}</div>
                <div class="mq-t">MANAGE CLOSELY · INTI</div>
                <ul>
                  <li><strong>Pemkot Surabaya:</strong> Wali Kota &amp; Bappeda</li>
                  <li><strong>DLH Kota Surabaya</strong> (Definitive)</li>
                  <li><strong>PT Sumber Organik</strong> (Definitive)</li>
                </ul>
              </div>
              <div class="mq mq-cream">
                <div class="mq-t">MONITOR</div>
                <ul>
                  <li>Akademisi &amp; Peneliti (Discretionary)</li>
                </ul>
              </div>
              <div class="mq mq-ice">
                <div class="mq-t">KEEP INFORMED</div>
                <ul>
                  <li>Rumah tangga warga (Discretionary)</li>
                  <li>Pengelola TPS3R &amp; Bank Sampah</li>
                  <li>Warga sekitar TPA Benowo</li>
                  <li>Walhi Jatim (Dependent)</li>
                </ul>
              </div>
            </div>
            <div class="m-x">
              <span>INTEREST (KEPENTINGAN)</span>
              <span class="m-x-dir">Rendah
                <svg width="46" height="10" viewBox="0 0 46 10" style="vertical-align:middle;margin:0 4px;" aria-hidden="true">
                  <line x1="1" y1="5" x2="41" y2="5" stroke="#08342C" stroke-width="1.6"/>
                  <polyline points="37,2 42,5 37,8" fill="none" stroke="#08342C" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
                Tinggi
              </span>
            </div>
          </div>
        </div>

        <div class="soft-card s6-pilar-sheet">
          <div class="s5-sheet-bar bar-forest">
            <div>
              <strong>Pemetaan 4 Pilar Smart City Surabaya</strong>
              <span>Penyelarasan Strategis SIGAP Sampah</span>
            </div>
          </div>
          <div class="s6-badge-list">
            <div class="s6-b-row s6-b-hero">
              <span class="sq-badge sq-em">01</span>
              <div><strong>Pilar Utama · Smart Environment</strong><p>Menekan akumulasi residu TPA &amp; memitigasi risiko kebakaran landfill.</p></div>
            </div>
            <div class="s6-b-row">
              <span class="sq-badge sq-forest">02</span>
              <div><strong>Pilar Pendukung</strong><p><strong>Smart Governance</strong>, <strong>Smart Society</strong>, dan <strong>Smart Economy</strong>.</p></div>
            </div>
            <div class="s6-b-row">
              <span class="sq-badge sq-slate">03</span>
              <div><strong>Pilar Tidak Relevan</strong><p>Smart Branding dan Smart Living (di luar lingkup teknis tonase).</p></div>
            </div>
            <div class="s6-b-row">
              <span class="sq-badge sq-cyan">04</span>
              <div><strong>Domain Intervensi</strong><p>Infrastruktur tata kelola limbah kota &amp; mitigasi kerentanan ekologis.</p></div>
            </div>
            <div class="s6-b-row">
              <span class="sq-badge sq-amber">05</span>
              <div><strong>Potensi Cross-Pilar</strong><p>Integrasi regulasi sanksi/insentif (Governance) bersama ekonomi sirkular komunal (Society &amp; Economy).</p></div>
            </div>
          </div>
        </div>
      </div>"""
    s6 = slide_wrap(
        6,
        "light",
        "Pemetaan Stakeholder &amp; 4 Pilar Smart City",
        s6_body,
        a,
        subtitle="Penyelarasan peran pemangku kepentingan utama bersama empat pilar Smart City Kota Surabaya.",
    )

    # ------------------------------------------------------------------ SLIDE 7 (DARK — REF 2 HATCHED BARS + REF 4 SOLID EMERALD HERO WITH 3D IOT BREAKOUT!)
    ahp_rows = [
        ("Kinerja", "0,32", 100, "bar-hatch-em"),
        ("Biaya", "0,24", 75, "bar-hatch-cyan"),
        ("Kemudahan", "0,14", 44, "bar-hatch-ocean"),
        ("Reliabilitas", "0,14", 44, "bar-hatch-ocean"),
        ("Keamanan", "0,08", 25, "bar-hatch-amber"),
        ("Interoperabilitas", "0,08", 25, "bar-hatch-slate"),
    ]
    ahp_html = "".join(
        f"""
        <div class="q-bar-row">
          <span class="q-lbl">{lbl}</span>
          <div class="q-track"><div class="q-fill {cls}" style="width:{pct}%;"></div></div>
          <b class="q-val">{val}</b>
        </div>"""
        for lbl, val, pct, cls in ahp_rows
    )
    s7_body = f"""
      <img src="{a['butterfly_yellow']}" alt="" aria-hidden="true" class="s7-butterfly-art" />
      <div class="s7-top">
        <div class="soft-card s7-chart-card">
          <div class="s7-card-head">Skor Weighted Decision Matrix (Skala Penuh 0–5,00)</div>
          <svg viewBox="0 0 580 240" class="wdm-svg" aria-label="Grafik skor WDM skala penuh 0 sampai 5">
            <line x1="175" y1="12" x2="175" y2="188" stroke="#9BBBC8" stroke-width="1.6"/>
            <line x1="248" y1="12" x2="248" y2="188" stroke="#DDE7EC" stroke-dasharray="4 4"/>
            <line x1="321" y1="12" x2="321" y2="188" stroke="#DDE7EC" stroke-dasharray="4 4"/>
            <line x1="394" y1="12" x2="394" y2="188" stroke="#DDE7EC" stroke-dasharray="4 4"/>
            <line x1="467" y1="12" x2="467" y2="188" stroke="#DDE7EC" stroke-dasharray="4 4"/>
            <line x1="540" y1="12" x2="540" y2="188" stroke="#DDE7EC" stroke-dasharray="4 4"/>
            <text x="175" y="208" text-anchor="middle" fill="#3B5B6B" font-size="11.5" font-weight="600">0,0</text>
            <text x="248" y="208" text-anchor="middle" fill="#3B5B6B" font-size="11.5" font-weight="600">1,0</text>
            <text x="321" y="208" text-anchor="middle" fill="#3B5B6B" font-size="11.5" font-weight="600">2,0</text>
            <text x="394" y="208" text-anchor="middle" fill="#3B5B6B" font-size="11.5" font-weight="600">3,0</text>
            <text x="467" y="208" text-anchor="middle" fill="#3B5B6B" font-size="11.5" font-weight="600">4,0</text>
            <text x="540" y="208" text-anchor="middle" fill="#3B5B6B" font-size="11.5" font-weight="600">5,0</text>

            <text x="162" y="45" text-anchor="end" fill="#08342C" font-size="13.5" font-weight="800">Paket C (IoT Hibrida)</text>
            <rect x="175" y="21" width="365" height="38" rx="19" fill="#E6F0F4"/>
            <rect x="175" y="21" width="274.5" height="38" rx="19" fill="#146C43"/>
            <text x="460" y="45" fill="#146C43" font-size="15.5" font-weight="800">3,76</text>

            <text x="162" y="103" text-anchor="end" fill="#1B3B4B" font-size="13" font-weight="700">Paket A (Manual Penuh)</text>
            <rect x="175" y="79" width="365" height="38" rx="19" fill="#E6F0F4"/>
            <rect x="175" y="79" width="261.3" height="38" rx="19" fill="#1AA4B8"/>
            <text x="446" y="103" fill="#0B3553" font-size="14" font-weight="700">3,58</text>

            <text x="162" y="161" text-anchor="end" fill="#1B3B4B" font-size="13" font-weight="700">Paket B (IoT Semua TPS)</text>
            <rect x="175" y="137" width="365" height="38" rx="19" fill="#E6F0F4"/>
            <rect x="175" y="137" width="249.7" height="38" rx="19" fill="#637E8E"/>
            <text x="434" y="161" fill="#324B5A" font-size="14" font-weight="700">3,42</text>

            <text x="357" y="232" text-anchor="middle" fill="#2A4A5E" font-size="11" font-weight="600">
              Uji sensitivitas: Paket C tetap unggul kecuali bobot Biaya <tspan font-family="Segoe UI, sans-serif">≥</tspan>1,5× atau Kinerja <tspan font-family="Segoe UI, sans-serif">≤</tspan>0,5×
            </text>
          </svg>
        </div>

        <div class="soft-card s7-ahp-sheet">
          <div class="s7-ahp-head">
            <strong>Bobot Kriteria AHP</strong>
            <span>CR = 0,014 · Konsisten</span>
          </div>
          <div class="q-bars-list">
            {ahp_html}
          </div>
        </div>
      </div>

      <!-- Ref 4 E-Learning: Vibrant Proposal Emerald Hero Banner with 3D Smart Scale BREAKING OUT! -->
      <div class="s7-bottom-asym">
        <div class="s7-hero-win">
          <div class="s7-win-score">3,76<span>Terpilih #1</span></div>
          <div class="s7-win-copy">
            <strong>Paket C: IoT Hibrida (Rekomendasi Utama)</strong>
            <p>Smart scale otomatis di 9 TPS3R aktif, integrasi jembatan timbang TPA Benowo, PWA di TPS kecil, &amp; Cloud Indonesia.</p>
          </div>
          <img src="{a['iot_rakit']}" alt="Smart Scale 3D SIGAP" class="s7-iot-breakout" />
        </div>
        <div class="soft-card s7-alt-card">
          <div class="s7-alt-top"><strong>Paket A: Manual Penuh</strong><span class="alt-pill alt-cyan">3,58 · #2</span></div>
          <p>Biaya awal paling rendah, namun rentan kesalahan manusia (human error) dan sulit diverifikasi objektif.</p>
        </div>
        <div class="soft-card s7-alt-card">
          <div class="s7-alt-top"><strong>Paket B: IoT Semua TPS</strong><span class="alt-pill alt-slate">3,42 · #3</span></div>
          <p>Akurasi merata, tetapi beban belanja APBD &amp; pemeliharaan infrastruktur self-hosted/DevOps sangat tinggi.</p>
        </div>
      </div>"""
    s7 = slide_wrap(
        7,
        "dark",
        "Mengapa IoT Hibrida (Paket C) Terpilih?",
        s7_body,
        a,
        subtitle="Analisis multikriteria AHP &amp; WDM menyeimbangkan akurasi tonase di titik utama dengan efisiensi APBD.",
    )

    # ------------------------------------------------------------------ SLIDE 8 (DARK — ELEVATED G1 ARCHITECTURE + REF 1 EDITORIAL 01..04 + PROPOSAL RIBBON ALERTS!)
    s8_body = f"""
      <div class="s8-split">
        <div class="soft-card s8-img-card">
          <img src="{a['g1_arsitektur']}" alt="Diagram Arsitektur Sistem Empat Lapis SIGAP" class="s8-img" />
        </div>
        <div class="s8-right">
          <div class="soft-card s8-sheet">
            <div class="s5-sheet-bar bar-forest">
              <div>
                <strong>4 Lapisan Sistem SIGAP</strong>
                <span>Alur End-to-End Lapangan ke DLH</span>
              </div>
            </div>
            <div class="ed-list ed-list-compact">
              <div class="ed-row">
                <span class="ed-num ed-num-em">01</span>
                <div><strong>Perangkat Lapangan</strong><p>Smart scale (ESP32 + HX711 + Load Cell) di 9 TPS3R, jembatan timbang TPA, &amp; ponsel Android petugas.</p></div>
              </div>
              <div class="ed-row">
                <span class="ed-num ed-num-cyan">02</span>
                <div><strong>Jaringan Komunikasi</strong><p>4G LTE memakai MQTT ringan + ring buffer offline untuk IoT dan HTTPS/REST untuk PWA.</p></div>
              </div>
              <div class="ed-row">
                <span class="ed-num ed-num-ocean">03</span>
                <div><strong>Platform Cloud Indonesia</strong><p>PostgreSQL/TimescaleDB, MQTT Broker, enkripsi AES-256 &amp; TLS UU PDP, SLA 99,5%.</p></div>
              </div>
              <div class="ed-row">
                <span class="ed-num ed-num-em">04</span>
                <div><strong>Lapisan Aplikasi</strong><p>PWA Petugas (&lt; 30 MB, <span class="sym">≤</span> 3 klik), Dasbor DLH (<span class="sym">≤</span> 5 menit latensi), Portal Aduan &amp; API SIPSN.</p></div>
              </div>
            </div>
          </div>

          <div class="s8-alerts-bar">
            <div class="s8-al-item">
              <span class="al-tag al-waspada">WASPADA</span>
              <p>Proyeksi masuk &gt; rata-rata 30 hari (1.624 t/h).</p>
            </div>
            <div class="s8-al-sep"></div>
            <div class="s8-al-item">
              <span class="al-tag al-kritis">KRITIS</span>
              <p>Proyeksi residu (masuk − 1.000 t) &gt; ambang DLH.</p>
            </div>
            {proposal_silk_wave_svg("s8", height=20, dark_bg=True)}
          </div>
        </div>
      </div>"""
    s8 = slide_wrap(8, "dark", "Arsitektur Sistem 4 Lapis &amp; Alur Kerja", s8_body, a)

    # ------------------------------------------------------------------ SLIDE 9 (DARK — UNCLIPPED FLOATING WEB 3D SMART SCALE + SILKY FLOATING CALLOUT PILLS!)
    s9_body = f"""
      <div class="s9-nobg-stage">
        <div class="s9-model-col">
          <div class="s9-model-wrap">
            <img src="{a['iot_rakit']}" alt="Smart Scale 3D Web Tampak Terakit" class="s9-iot-png" />
          </div>
          <div class="s9-model-cap">
            <strong>Tampak Terakit (Operasi TPS3R)</strong>
            <span>Bin pilah terukur real-time · OLED 0x3C · 4 tombol kategori/kirim</span>
          </div>
        </div>

        <div class="s9-model-col">
          <div class="s9-model-wrap">
            <img src="{a['iot_bongkar']}" alt="Smart Scale 3D Web Tampak Terbongkar" class="s9-iot-png" />
            <div class="iot-tag" style="top:12px;right:8px;">Panel Surya + Antena 4G</div>
            <div class="iot-tag" style="top:56px;left:6px;">Bin Pilah + Logo SIGAP</div>
            <div class="iot-tag" style="top:138px;right:-4px;">ESP32 + HX711 24-bit</div>
            <div class="iot-tag" style="bottom:48px;left:2px;">Dek Timbang + 4 Load Cell</div>
          </div>
          <div class="s9-model-cap">
            <strong>Tampak Terbongkar (Komponen Internal)</strong>
            <span>Arsitektur modular memudahkan kalibrasi dan perawatan lapangan</span>
          </div>
        </div>
      </div>

      <div class="soft-card s9-specs">
        <div class="s9-spec-col">
          <span class="ed-num ed-num-em">01</span>
          <div><strong>Sensor &amp; Kontrol</strong><p>Load cell platform + ADC 24-bit HX711 + ESP32 + OLED SSD1306 (0x3C) + 4 tombol kategori/kirim.</p></div>
        </div>
        <div class="s9-spec-col s9-spec-div">
          <span class="ed-num ed-num-cyan">02</span>
          <div><strong>Ketahanan Lapangan</strong><p>Casing IP65 tahan air dan debu, panel surya, modem 4G LTE, dan baterai cadangan TPS3R luar ruang.</p></div>
        </div>
        <div class="s9-spec-col s9-spec-div">
          <span class="ed-num ed-num-ocean">03</span>
          <div><strong>Keandalan &amp; Skala 1:100</strong><p>Heartbeat 15 detik, ring buffer lokal saat koneksi putus, MQTT HiveMQ, skala 1:100 (5 kg = 500 kg).</p></div>
        </div>
      </div>"""
    s9 = slide_wrap(
        9,
        "dark",
        "Desain Perangkat IoT",
        s9_body,
        a,
        subtitle="Model 3D Smart Scale SIGAP versi web tampak terakit dan terbongkar beserta spesifikasi teknis lapangan.",
    )

    # ------------------------------------------------------------------ SLIDE 10 (DARK — FLOATING HALO-FREE DEVICES + AIRY REF 1 EDITORIAL SHEET!)
    s10_body = f"""
      <div class="s10-grid">
        <div class="s10-nobg-col">
          <div class="sc-float-head">
            <strong>PWA Petugas Lapangan</strong>
            <span>&lt; 30 MB · <span class="sym">≤</span> 3 Klik</span>
          </div>
          <div class="s10-img-wrap">
            <img src="{a['g5_pwa']}" alt="PWA Petugas 3-Klik" class="s10-pwa float-device" />
          </div>
          <p class="sc-cap">Ikon bak Organik/Anorganik/Residu, foto bukti wajib, &amp; validasi otomatis (Tercatat: 180,0 kg · Valid).</p>
        </div>

        <div class="s10-nobg-col">
          <div class="sc-float-head">
            <strong>Dasbor Eksekutif DLH Surabaya</strong>
            <span>Latensi <span class="sym">≤</span> 5 Menit</span>
          </div>
          <div class="s10-right-inner">
            <div class="s10-dash-wrap">
              <img src="{a['g6_ringkasan']}" alt="Ringkasan, Peta 31 Kecamatan, dan Smart Scale 3D" class="s10-dash float-device" />
            </div>
            <div class="soft-card s10-notes-sheet">
              <div class="ed-list ed-list-compact">
                <div class="ed-row">
                  <span class="ed-num ed-num-em">01</span>
                  <div><strong>Ringkasan Eksekutif</strong><p>Menampilkan 1.790 ton masuk vs 1.000 ton kapasitas (790 ton residu, status KRITIS).</p></div>
                </div>
                <div class="ed-row">
                  <span class="ed-num ed-num-cyan">02</span>
                  <div><strong>Peta 31 Kecamatan</strong><p>Choropleth beban wilayah dan status 21 titik aktif TPS3R/TPS Surabaya.</p></div>
                </div>
                <div class="ed-row">
                  <span class="ed-num ed-num-ocean">03</span>
                  <div><strong>Smart Scale 3D</strong><p>Model 3D interaktif menampilkan pembacaan langsung dari emulasi Wokwi.</p></div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>"""
    s10 = slide_wrap(
        10,
        "dark",
        "Showcase Prototipe I: Lapangan, Beranda &amp; Peta",
        s10_body,
        a,
        subtitle="Alur pencatatan cepat di TPS terhubung langsung ke dasbor pemantauan kota milik DLH.",
        title_cls="h1-showcase",
    )

    # ------------------------------------------------------------------ SLIDE 11 (DARK — FLOATING HALO-FREE DEVICES + AIRY REF 1 EDITORIAL SHEET!)
    s11_body = f"""
      <div class="s11-grid">
        <div class="s11-nobg-col">
          <div class="sc-float-head">
            <strong>Rekonsiliasi 30 Hari &amp; Simulasi What-If</strong>
            <span>Audit Hulu-Hilir</span>
          </div>
          <div class="s11-left-inner">
            <div class="s11-img-box">
              <img src="{a['g8_gabung']}" alt="Rekonsiliasi 30 hari dan Simulasi What-If" class="s11-img-tall float-device" />
            </div>
            <div class="soft-card s10-notes-sheet">
              <div class="ed-list">
                <div class="ed-row">
                  <span class="ed-num ed-num-amber">01</span>
                  <div><strong>Rekonsiliasi <span class="sym">±</span>5%</strong><p>29/30 hari cocok; anomali <strong>−12,0% (−185 ton)</strong> pada 29 Nov otomatis ditandai.</p></div>
                </div>
                <div class="ed-row">
                  <span class="ed-num ed-num-em">02</span>
                  <div><strong>Simulasi What-If</strong><p>Target Perwali <strong>35,29%</strong> menurunkan residu ke <strong>51 ton/hari</strong>; titik impas butuh <strong>38,4%</strong>.</p></div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div class="s11-nobg-col">
          <div class="sc-float-head">
            <strong>Pengaturan, SIPSN &amp; Portal Layanan</strong>
            <span>UU PDP · Permen LHK 6/2022</span>
          </div>
          <div class="s11-right-inner">
            <div class="s11-img-box-wide">
              <img src="{a['g9_atur']}" alt="Pengaturan, KPI 21 Kelurahan, dan Aduan Warga TPA" class="s11-img-sq float-device" />
            </div>
            <div class="soft-card s11-foot-bar">
              <div><strong>01 · Ambang &amp; SIPSN:</strong> Kalibrasi ambang KRITIS, mode pengamatan, &amp; unduh JSON SIPSN.</div>
              <span class="s11-f-sep"></span>
              <div><strong>02 · Portal Layanan:</strong> KPI 21 kelurahan (79,5% terpilah), poin insentif, &amp; aduan warga TPA.</div>
            </div>
          </div>
        </div>
      </div>"""
    s11 = slide_wrap(
        11,
        "dark",
        "Showcase Prototipe II: Rekonsiliasi, What-If &amp; Layanan",
        s11_body,
        a,
        subtitle="Audit selisih harian, proyeksi kebijakan pengurangan di hulu, dan portal transparansi publik.",
        title_cls="h1-showcase",
    )

    # ------------------------------------------------------------------ SLIDE 12 (LIGHT — REF 4 TIMELINE + REF 1 LISHA 4 ILLUSTRATED PASTEL RISK CARDS + REAL PHOTOS!)
    s12_body = f"""
      <img src="{a['green_leaves']}" alt="" aria-hidden="true" class="s12-leaves-art" />
      <div class="s12-top">
        <div class="soft-card s12-tl-sheet">
          <div class="s5-sheet-bar bar-emerald">
            <div>
              <strong>Roadmap Implementasi Bertahap (9 Bulan)</strong>
              <span>3 Fase Peluncuran Terukur</span>
            </div>
          </div>
          <div class="tl-list">
            <div class="tl-row">
              <div class="tl-dot sq-em">01</div>
              <div class="tl-body">
                <div class="tl-head"><strong>Bulan 1–3 · Pengembangan</strong><span>Survei &amp; Pilot Lab</span></div>
                <p>Survei 9 TPS3R &amp; jembatan timbang TPA, PKS DLH-PT Sumber Organik, perakitan 1–2 smart scale pilot, &amp; uji lab.</p>
              </div>
            </div>
            <div class="tl-row">
              <div class="tl-dot sq-cyan">02</div>
              <div class="tl-body">
                <div class="tl-head"><strong>Bulan 4–7 · Implementasi</strong><span>Kalibrasi &amp; Ekspansi</span></div>
                <p>Pilot mode pengamatan (Bln 4), kalibrasi ambang WASPADA/KRITIS bersama DLH (Bln 5), kader, &amp; perluasan 9 TPS3R.</p>
              </div>
            </div>
            <div class="tl-row">
              <div class="tl-dot sq-forest">03</div>
              <div class="tl-body">
                <div class="tl-head"><strong>Bulan 8–9 · Evaluasi &amp; SIPSN</strong><span>Skala Kota</span></div>
                <p>Audit akurasi rekonsiliasi, uptime (<span class="sym">≥</span> 99,5%), alarm palsu (Bln 8), evaluasi KPI &amp; integrasi SIPSN kota (Bln 9).</p>
              </div>
            </div>
          </div>
        </div>

        <!-- Ref 1 Lisha: 4 Soft Borderless Pastel Risk Cards with REAL Scene.js Vector Illustrations! -->
        <div class="s12-risks-grid">
          <div class="soft-card pastel-ice rk-tile">
            <div class="rk-copy">
              <span class="rk-tag tag-ice">Risiko Integrasi</span>
              <strong>Akses Jembatan Timbang</strong>
              <p>PKS awal DLH-PT Sumber Organik + cadangan ekspor CSV atau input PWA per rit.</p>
            </div>
            <div class="rk-art rk-art-wb">{svg_weighbridge()}</div>
          </div>

          <div class="soft-card pastel-mint rk-tile">
            <div class="rk-copy">
              <span class="rk-tag tag-mint">Risiko Adopsi</span>
              <strong>Literasi Petugas Lansia</strong>
              <p>PWA &lt; 30 MB maksimal 3 klik tombol besar + 1 kader pendamping tiap kelurahan.</p>
            </div>
            <div class="rk-art rk-art-off">{svg_officer()}</div>
          </div>

          <div class="soft-card pastel-sand rk-tile">
            <div class="rk-copy">
              <span class="rk-tag tag-sand">Risiko Data</span>
              <strong>Kesalahan Input Manual</strong>
              <p>Foto bukti wajib + validasi rentang wajar otomatis + rekonsiliasi harian ke TPA.</p>
            </div>
            <div class="rk-art rk-art-bins">{svg_bins()}</div>
          </div>

          <div class="soft-card pastel-aqua rk-tile">
            <div class="rk-copy">
              <span class="rk-tag tag-aqua">Risiko Alarm</span>
              <strong>Salah Kalibrasi KRITIS</strong>
              <p>Mode pengamatan 1–2 bulan bersama DLH sebelum notifikasi eskalasi aktif.</p>
            </div>
            <div class="rk-art rk-art-iot">{svg_smart_scale()}</div>
          </div>
        </div>
      </div>

      <div class="s12-footage-strip">
        <div class="field-photo-card s12-photo">
          <img src="{a['foto_truck']}" alt="Footage Udara Armada Pengumpul Bak Terpilah" />
          <div class="fp-cap">Footage Lapangan · Pengangkutan Bak Terpilah ke Armada Truk Kota</div>
        </div>
        <div class="field-photo-card s12-photo">
          <img src="{a['foto_kota']}" alt="Cakupan Wilayah Kota Surabaya 31 Kecamatan" />
          <div class="fp-cap">Target Layanan · 31 Kecamatan, 9 TPS3R Aktif &amp; Jembatan Timbang TPA Surabaya</div>
        </div>
      </div>"""
    s12 = slide_wrap(
        12,
        "light",
        "Roadmap Implementasi &amp; Mitigasi Risiko",
        s12_body,
        a,
        subtitle="Rencana peluncuran bertahap selama 9 bulan disertai pengendalian risiko teknis dan operasional.",
    )

    # ------------------------------------------------------------------ SLIDE 13 (LIGHT — REF 1 ILLUSTRATED PASTEL IMPACT CARDS + PROPOSAL HERO CLOSING WITH 3D PHONE!)
    s13_body = f"""
      <img src="{a['butterfly_yellow']}" alt="" aria-hidden="true" class="s13-butterfly-art" />
      <img src="{a['yellow_bin']}" alt="" aria-hidden="true" class="s13-bin-art" />

      <!-- Ref 1 Lisha: 4 Soft Borderless Pastel Cards with LARGE Bespoke Scene.js Illustrations! -->
      <div class="s13-cards">
        <div class="soft-card pastel-ice s13-card">
          <div class="s13-top-row">
            <div>
              <span class="s13-cat tag-ice">Pemerintah (DLH)</span>
              <div class="s13-kpi">≤ 5 mnt<span>latensi dasbor</span></div>
            </div>
            <div class="s13-illus">{svg_tugu()}</div>
          </div>
          <p class="s13-lead">Keputusan kapasitas TPA berbasis data harian aktual &amp; peringatan dini.</p>
          <div class="s13-lines">
            <div>Instrumen teknis penegakan Perda No. 5/2014 terhadap kelalaian memilah.</div>
            <div>Ekspor JSON terstruktur ke SIPSN tanpa input ganda petugas.</div>
          </div>
        </div>

        <div class="soft-card pastel-mint s13-card">
          <div class="s13-top-row">
            <div>
              <span class="s13-cat tag-mint">Lingkungan</span>
              <div class="s13-kpi s13-kpi-em">±624 t/h<span>residu terpantau</span></div>
            </div>
            <div class="s13-illus">{svg_turbine()}</div>
          </div>
          <p class="s13-lead">Akumulasi residu harian terpantau dan ditekan sebelum eskalasi landfill.</p>
          <div class="s13-lines">
            <div>Menekan risiko pencemaran lindi, emisi metana, dan kebakaran landfill.</div>
            <div>Pemilahan organik (~60%, sisa makanan 55,5%) terukur di sumber.</div>
          </div>
        </div>

        <div class="soft-card pastel-sand s13-card">
          <div class="s13-top-row">
            <div>
              <span class="s13-cat tag-sand">Masyarakat</span>
              <div class="s13-kpi s13-kpi-rust">21 Kel.<span>KPI transparan</span></div>
            </div>
            <div class="s13-illus s13-illus-house">{svg_house()}</div>
          </div>
          <p class="s13-lead">Warga memilah aktif sekaligus mengawasi kawasan TPA Benowo.</p>
          <div class="s13-lines">
            <div>Kanal pengaduan bau/asap sekitar TPA terlacak status tiketnya.</div>
            <div>Poin insentif terukur bagi RW, Bank Sampah, &amp; pelaku Horeka.</div>
          </div>
        </div>

        <div class="soft-card pastel-aqua s13-card">
          <div class="s13-top-row">
            <div>
              <span class="s13-cat tag-aqua">Teknologi</span>
              <div class="s13-kpi s13-kpi-em">9 TPS3R<span>IoT hibrida</span></div>
            </div>
            <div class="s13-illus">{svg_smart_scale()}</div>
          </div>
          <p class="s13-lead">Arsitektur IoT hibrida hemat APBD antara titik besar &amp; titik kecil.</p>
          <div class="s13-lines">
            <div>Otomatisasi terarah di 9 TPS3R utama + jembatan timbang TPA.</div>
            <div>Pola peringatan dini tren 30 hari siap direplikasi ke kota lain.</div>
          </div>
        </div>
      </div>

      <!-- Proposal Footer-Band Deep Forest-Teal Closing Banner + Multi-Hue Silk Wave + 3D Phone Breakout! -->
      <div class="s13-closing">
        <div class="s13-bg-clip" aria-hidden="true">
          <svg class="s13-siluet-svg" viewBox="0 0 180 180">
            <g transform="translate(90 175) scale(0.95)" fill="#9BEED6" fill-opacity="0.18"><path fill-rule="evenodd" d="{sb_d}"/></g>
          </svg>
          {proposal_silk_wave_svg("s13", height=42, dark_bg=True)}
        </div>
        <div class="s13-c-left">
          <img src="{a['logo_its']}" alt="Logo ITS" class="s13-its" />
          <span class="s13-sep"></span>
          <img src="{a['logo_sigap']}" alt="Logo SIGAP" class="s13-sigap" />
          <div>
            <div class="s13-tagline">“Sampah Terpantau, Surabaya Lega”</div>
            <div class="s13-meta">Kelompok 7 · Departemen Teknologi Informasi · FTEIC ITS · 2026</div>
          </div>
        </div>
        <div class="s13-c-right-wrap">
          <img src="{a['hp_3d_pwa']}" alt="3D PWA SIGAP" class="s13-phone-breakout" />
          <div class="s13-c-right">
            <span class="s13-demo-lbl">Prototipe Interaktif Daring</span>
            <strong>aryarefman.github.io/sigap-demo</strong>
          </div>
        </div>
      </div>"""
    s13 = slide_wrap(
        13,
        "light",
        "Dampak &amp; Penutup",
        s13_body,
        a,
        title_cls="s13-title",
    )

    css = f"""
    @font-face {{
      font-family: 'Outfit';
      src: url('{a["font_outfit"]}') format('woff2');
      font-weight: 100 900;
      font-style: normal;
      font-display: swap;
    }}
    @page {{
      size: 13.333333in 7.5in;
      margin: 0;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{
      width: 1280px;
      font-family: 'Outfit', 'Segoe UI', sans-serif;
      color: #0F232E;
      -webkit-font-smoothing: antialiased;
    }}
    .sym {{ font-family: 'Segoe UI', system-ui, sans-serif; font-weight: 700; }}
    .slide {{
      width: 1280px; height: 720px; position: relative; overflow: hidden;
      page-break-after: always; break-after: page;
    }}
    .slide:last-child {{ page-break-after: auto; break-after: auto; }}

    /* === ORIGINAL PPT CANVAS + PROPOSAL ACCENTS (ZERO PINK!) === */
    .theme-dark {{ background: #1B5677; color: #FAF7E8; }}
    .theme-light {{ background: #9BBBC8; color: #083A59; }}
    .grain-layer {{
      position: absolute; inset: 0; width: 100%; height: 100%;
      background-image: url('{a["grain_png"]}');
      background-repeat: repeat; background-size: 160px 160px;
      pointer-events: none; z-index: 1;
    }}
    .riso-corner {{
      position: absolute; right: 0; bottom: 0; width: 390px; height: 390px;
      pointer-events: none; z-index: 1;
    }}
    .prop-hdr-ribbon {{
      position: absolute; right: 0; top: 0; width: 520px; height: 92px;
      pointer-events: none; z-index: 1;
    }}
    .prop-silk-wave {{
      position: absolute; left: 0; right: 0; bottom: 0; width: 100%;
      pointer-events: none; z-index: 1;
    }}
    .lamp-svg {{
      position: absolute; left: 165px; top: 0; width: 450px; height: 385px;
      pointer-events: none; z-index: 2;
    }}
    .s2-header {{ margin-top: 66px; }}
    .s2-header .brand-lockup {{ position: relative; top: -66px; }}
    .h1-showcase {{ font-size: 34px; }}
    .slide-inner {{
      position: relative; z-index: 3; height: 100%;
      padding: 26px 46px 14px; display: flex; flex-direction: column;
    }}

    /* === SHARED CHROME === */
    .slide-header {{
      display: flex; justify-content: space-between; align-items: flex-start;
      gap: 20px; margin-bottom: 14px;
    }}
    .title-block {{ max-width: 1040px; }}
    .slide-h1 {{
      font-size: 40px; font-weight: 800; line-height: 1.06; letter-spacing: -0.02em;
    }}
    .theme-dark .slide-h1 {{ color: #FAF7E8; text-shadow: 0 4px 0 #0C3752; }}
    .theme-light .slide-h1 {{ color: #083A59; }}
    .slide-sub {{ margin-top: 4px; font-size: 13.5px; font-weight: 500; line-height: 1.32; }}
    .theme-dark .slide-sub {{ color: #D9EDF7; }}
    .theme-light .slide-sub {{ color: #0E2F44; }}
    .brand-lockup {{ display: flex; align-items: center; gap: 10px; flex-shrink: 0; padding-top: 3px; }}
    .hd-its {{ height: 36px; width: auto; display: block; }}
    .hd-sep {{ width: 1.5px; height: 24px; }}
    .theme-dark .hd-sep {{ background: rgba(250,247,232,0.35); }}
    .theme-light .hd-sep {{ background: rgba(8,58,89,0.28); }}
    .hd-sigap {{ height: 32px; width: auto; display: block; }}
    .hd-sigap-light {{ filter: brightness(0) invert(1); }}
    .hd-sigap-dark {{ filter: brightness(0) saturate(100%) invert(16%) sepia(38%) saturate(1200%) hue-rotate(174deg) brightness(92%); }}
    .slide-main {{
      position: relative; flex: 1; display: flex; flex-direction: column;
      justify-content: flex-start; gap: 13px; min-height: 0;
    }}

    /* === PROPOSAL FOOTER CHROME (4 Mini-Waves + Floating Leaf Page Badge) === */
    .slide-footer {{
      margin-top: 9px; padding-top: 6px; display: flex; justify-content: space-between;
      align-items: center; font-size: 11px; font-weight: 600;
    }}
    .theme-dark .slide-footer {{ border-top: 1px solid rgba(250,247,232,0.18); color: #D5ECF7; }}
    .theme-light .slide-footer {{ border-top: 1px solid rgba(8,58,89,0.16); color: #0E2F44; }}
    .foot-left-grp {{ display: flex; align-items: center; gap: 8px; }}
    .mini-waves-svg {{ display: block; flex-shrink: 0; }}
    .foot-brand {{ font-weight: 800; }}
    .foot-dot {{ opacity: 0.6; }}
    .foot-leaf-badge {{ display: flex; align-items: center; flex-shrink: 0; }}
    .leaf-svg {{ display: block; filter: drop-shadow(0 3px 6px rgba(4,20,30,0.22)); }}

    /* === SOFT AIRY NON-SLOP CARD SYSTEM (REF 1 LISHA + REF 2 QUIXEL + REF 4 + REF 5 DAN) === */
    .soft-card {{
      position: relative; overflow: hidden;
      background: #FCFBF5; color: #0F232E;
      border-radius: 22px;
      border: 1px solid rgba(255,255,255,0.72);
    }}
    .theme-light .soft-card {{ box-shadow: 0 14px 30px -10px rgba(8, 42, 64, 0.22), 0 2px 6px rgba(8, 42, 64, 0.08); }}
    .theme-dark .soft-card {{ box-shadow: 0 18px 36px -10px rgba(4, 18, 30, 0.44), 0 2px 6px rgba(4, 18, 30, 0.18); }}

    /* Ref 1 Lisha Soft Pastel Tints — STRICTLY PPT + PROPOSAL HUES (ZERO PINK!) */
    .pastel-ice  {{ background: #DFF0F7; }}
    .pastel-mint {{ background: #E1F4E6; }}
    .pastel-sand {{ background: #F8EED9; }}
    .pastel-aqua {{ background: #D9F2EE; }}
    .tag-ice  {{ color: #0E5C7E; }}
    .tag-mint {{ color: #146C43; }}
    .tag-sand {{ color: #A65214; }}
    .tag-aqua {{ color: #0D6B68; }}
    .card-illus {{ width: 100%; height: 100%; display: block; }}

    .field-photo-card {{
      position: relative; border-radius: 20px; overflow: hidden;
      box-shadow: 0 14px 28px -10px rgba(8, 42, 64, 0.30);
      background: #08273B; min-height: 0;
    }}
    .field-photo-card img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
    .fp-cap {{
      position: absolute; left: 0; right: 0; bottom: 0; padding: 7px 14px;
      background: linear-gradient(180deg, rgba(6,28,44,0) 0%, rgba(6,28,44,0.82) 48%, rgba(6,28,44,0.94) 100%);
      color: #FAF7E8; font-size: 10.6px; font-weight: 700; line-height: 1.25;
    }}

    /* === REF 1 BORDERLESS AIRY EDITORIAL NUMBERED LIST === */
    .ed-list {{
      display: flex; flex-direction: column; flex: 1; justify-content: space-evenly;
      padding: 6px 22px 12px;
    }}
    .ed-list-compact {{ padding: 4px 18px 8px; }}
    .ed-row {{
      display: flex; align-items: flex-start; gap: 14px;
      padding: 11px 0;
      border-bottom: 1px solid rgba(11, 53, 83, 0.09);
    }}
    .ed-list-compact .ed-row {{ padding: 8.5px 0; gap: 12px; }}
    .ed-row:last-child {{ border-bottom: none; }}
    .ed-num {{
      font-size: 27px; font-weight: 800; line-height: 1; letter-spacing: -0.03em;
      font-variant-numeric: tabular-nums; flex-shrink: 0; width: 35px; margin-top: 1px;
    }}
    .ed-num-cyan  {{ color: #56B5C6; }}
    .ed-num-em    {{ color: #4EA97B; }}
    .ed-num-ocean {{ color: #6B9BB8; }}
    .ed-num-amber {{ color: #D9822B; }}
    .ed-row > div > strong {{ display: block; font-size: 13.8px; font-weight: 800; color: #08342C; margin-bottom: 2px; }}
    .ed-row p {{ font-size: 11.8px; line-height: 1.43; color: #24404E; }}

    /* === SLIDE 1 COVER === */
    .cover-slide .lamp-svg {{ left: 140px; }}
    .cover-bg-svg {{ position: absolute; inset: 0; width: 100%; height: 100%; z-index: 1; pointer-events: none; }}
    .cover-inner {{ padding: 28px 52px 14px; justify-content: space-between; }}
    .cover-top {{ display: flex; justify-content: flex-start; align-items: center; }}
    .cover-logos {{ display: flex; align-items: center; gap: 14px; }}
    .cover-its {{ height: 44px; width: auto; display: block; }}
    .cover-sep {{ width: 1.5px; height: 28px; background: rgba(250,247,232,0.35); }}
    .cover-sigap {{ height: 40px; width: auto; display: block; filter: brightness(0) invert(1); }}
    .cover-grid {{ display: grid; grid-template-columns: 1.04fr 0.96fr; align-items: center; gap: 16px; margin-top: -12px; }}
    .cover-h1 {{
      font-size: 82px; font-weight: 800; line-height: 0.96; letter-spacing: -0.025em;
      color: #FAF7E8; text-shadow: 0 5px 0 #0C3752; margin-bottom: 16px;
    }}
    .cover-sub {{ font-size: 19px; font-weight: 500; line-height: 1.42; color: #EAF5FA; max-width: 540px; margin-bottom: 16px; }}
    .cover-pillar {{
      display: flex; align-items: center; gap: 10px;
      font-size: 14.5px; font-weight: 700; color: #DDF1B6; margin-bottom: 20px;
    }}
    .pillar-grad-bar {{
      width: 36px; height: 4px; border-radius: 3px;
      background: linear-gradient(90deg, #1AA4B8, #78CF34, #F2A822);
    }}
    .cover-pill {{
      display: inline-block; background: #FCFBF5; color: #08342C;
      font-size: 16.5px; font-weight: 800; padding: 11px 26px;
      border-radius: 999px; box-shadow: 0 12px 26px rgba(4, 18, 30, 0.36);
    }}
    .cover-right {{ position: relative; display: flex; justify-content: center; align-items: center; }}
    .cover-medallion-svg {{ width: 510px; max-width: 100%; height: auto; display: block; overflow: visible; }}
    .cover-bag-bg {{
      position: absolute; right: -8px; bottom: 26px; width: 230px; height: auto;
      opacity: 0.52; pointer-events: none; z-index: 2;
      filter: drop-shadow(0 10px 18px rgba(6,26,42,0.32));
    }}
    .cover-footer {{ border-top: none !important; color: #E8F8F2 !important; padding-top: 2px; }}

    /* === SLIDE 2 TEAM === */
    .s2-map-bg {{ position: absolute; inset: 0; width: 100%; height: 100%; z-index: 1; pointer-events: none; }}
    .s2-grid {{ display: grid; grid-template-columns: 1.52fr 0.88fr; gap: 30px; flex: 1; align-items: center; }}
    .s2-left {{ display: flex; flex-direction: column; gap: 18px; }}
    .member-pill-card {{
      background: #FCFBF5; color: #0F232E; border-radius: 999px;
      padding: 10px 22px 10px 12px; display: flex; align-items: center; gap: 18px;
      box-shadow: 0 16px 34px -10px rgba(4, 18, 30, 0.44);
    }}
    .member-ring {{
      width: 92px; height: 92px; border-radius: 50%; padding: 4px; flex-shrink: 0;
      box-shadow: 0 8px 18px rgba(8, 52, 44, 0.24);
    }}
    .member-ring-in {{
      width: 100%; height: 100%; border-radius: 50%; background: #FFFFFF; padding: 3px; overflow: hidden;
    }}
    .member-ring-in img {{ width: 100%; height: 100%; border-radius: 50%; object-fit: cover; object-position: center 20%; display: block; }}
    .member-info {{ flex: 1; min-width: 0; }}
    .member-name {{ font-size: 20px; font-weight: 800; color: #08342C; line-height: 1.2; }}
    .member-meta {{ font-size: 14px; font-weight: 600; color: #2B5956; margin-top: 3px; font-variant-numeric: tabular-nums; }}
    .member-role {{
      flex-shrink: 0; background: #E1F4E6; color: #146C43; font-size: 11.5px; font-weight: 800;
      padding: 6px 14px; border-radius: 999px;
    }}
    .s2-aside-art {{ display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 16px; }}
    .s2-earth-art {{ width: 330px; max-width: 100%; height: auto; display: block; filter: drop-shadow(0 16px 26px rgba(4,20,32,0.44)); }}
    .s2-art-meta {{
      background: #FCFBF5; color: #08342C; border-radius: 999px;
      padding: 10px 22px; box-shadow: 0 14px 28px rgba(4,18,30,0.34);
      display: flex; align-items: center; gap: 12px; font-size: 12.2px; font-weight: 800;
    }}
    .s2-art-meta span:not(:last-child)::after {{ content: "·"; margin-left: 12px; color: #1AA4B8; font-weight: 800; }}

    /* === SLIDE 3 REF 1 LISHA ILLUSTRATED PASTELS + REF 5 DAN SIDEBAR === */
    .s3-bulb-art {{
      position: absolute; top: -64px; right: 185px; width: 62px; height: auto;
      pointer-events: none; z-index: 4; filter: drop-shadow(0 5px 10px rgba(8,58,89,0.22));
    }}
    .s3-bento {{ display: grid; grid-template-columns: 1.98fr 1fr; gap: 16px; flex: 1; min-height: 0; }}
    .s3-main-col {{ display: flex; flex-direction: column; gap: 14px; min-height: 0; }}
    .s3-stats-row {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; flex-shrink: 0; }}
    .s3-stat-tile {{
      padding: 15px 14px 14px 18px; display: flex; align-items: center; justify-content: space-between;
      gap: 6px; min-height: 118px;
    }}
    .st-copy {{ position: relative; z-index: 2; flex: 1; min-width: 0; }}
    .st-tag {{ font-size: 11.2px; font-weight: 800; letter-spacing: 0.01em; margin-bottom: 4px; }}
    .st-val {{ font-size: 29px; font-weight: 800; color: #08342C; line-height: 1.04; font-variant-numeric: tabular-nums; }}
    .st-val-rust {{ color: #B44318; }}
    .st-val-em {{ color: #146C43; }}
    .st-sub {{ font-size: 10.6px; color: #2D4E5E; font-weight: 600; margin-top: 5px; line-height: 1.3; }}
    .st-art {{ flex-shrink: 0; display: flex; align-items: center; justify-content: center; }}
    .st-art-tall {{ width: 70px; height: 88px; margin-right: -4px; }}
    .st-art-wide {{ width: 88px; height: 64px; margin-right: -6px; }}
    .s3-sankey-box {{
      flex: 1; min-height: 0; padding: 16px 20px 12px;
      display: flex; flex-direction: column; justify-content: space-between;
    }}
    .s3-sk-head {{
      display: flex; justify-content: space-between; align-items: baseline;
      font-size: 11.2px; color: #2D4E5E; margin-bottom: 6px;
    }}
    .s3-sk-head strong {{ font-size: 14.8px; font-weight: 800; color: #08342C; }}
    .sankey-svg {{ width: 100%; height: auto; display: block; margin: auto 0; }}

    /* Ref 5 Dan Contrasting Forest-Teal Panel with Nested Floating White Strips */
    .dan-forest-panel {{
      position: relative; overflow: hidden;
      background: #08342C; color: #FAF7E8;
      border-radius: 24px; padding: 12px 12px 34px;
      box-shadow: 0 18px 34px -10px rgba(6, 32, 40, 0.34);
      display: flex; flex-direction: column; gap: 12px; min-height: 0;
    }}
    .dan-photo-frame {{
      position: relative; height: 44%; flex-shrink: 0; border-radius: 16px; overflow: hidden;
      box-shadow: 0 8px 18px rgba(0,0,0,0.28);
    }}
    .dan-photo-frame img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
    .dan-nested-stack {{
      position: relative; z-index: 2; flex: 1; display: flex; flex-direction: column; gap: 10px;
      justify-content: center;
    }}
    .dan-white-strip {{
      background: #FCFBF5; color: #0F232E; border-radius: 16px; padding: 12px 14px;
      box-shadow: 0 8px 18px rgba(4, 20, 18, 0.24);
    }}
    .dan-strip-head {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 4px; }}
    .dan-strip-head strong {{ font-size: 13px; font-weight: 800; color: #08342C; }}
    .dan-chip {{ font-size: 10px; font-weight: 800; padding: 3px 8px; border-radius: 999px; white-space: nowrap; }}
    .chip-em {{ background: #E1F4E6; color: #146C43; }}
    .chip-rust {{ background: #F8EED9; color: #B44318; }}
    .dan-white-strip p {{ font-size: 11.2px; line-height: 1.4; color: #264250; }}

    /* === SLIDE 4 REF 2 QUIXEL ILLUSTRATED PUDDLE CARDS + HATCHED BARS === */
    .s4-bento {{ display: grid; grid-template-columns: 1.88fr 1fr; gap: 16px; flex: 1; min-height: 0; }}
    .s4-left {{ display: flex; flex-direction: column; gap: 14px; min-height: 0; }}
    .apkl-wrap {{ padding: 0; }}
    .apkl-table {{ width: 100%; border-collapse: collapse; }}
    .apkl-table thead th {{ background: #08342C; color: #FAF7E8; font-size: 12px; font-weight: 800; padding: 12px 14px; text-align: left; }}
    .apkl-table tbody td {{ padding: 14px 14px; border-top: 1px solid rgba(11,53,83,0.08); vertical-align: middle; }}
    .row-win td {{ background: #FCFBF5; }}
    .row-mid td {{ background: #EEF6FA; }}
    .row-low td {{ background: #E5F1F7; }}
    .rank-pill {{
      display: inline-flex; align-items: center; justify-content: center;
      width: 32px; height: 32px; border-radius: 10px; background: #1B5677;
      color: #FAF7E8; font-weight: 800; font-size: 14px;
    }}
    .rank-em {{ background: #146C43; }}
    .tbl-title {{ font-size: 14px; font-weight: 800; color: #08342C; margin-bottom: 2px; }}
    .tbl-sub {{ font-size: 11px; color: #355464; }}
    .sb-num {{ display: block; font-size: 16px; font-weight: 800; color: #08342C; margin-bottom: 5px; font-variant-numeric: tabular-nums; }}
    .sb-track {{ height: 9px; width: 100%; background: rgba(11,53,83,0.11); border-radius: 99px; overflow: hidden; }}
    .sb-fill {{ height: 100%; border-radius: 99px; }}
    .status-tag {{ display: inline-block; padding: 5px 11px; border-radius: 999px; font-size: 11px; font-weight: 700; background: rgba(27,86,119,0.12); color: #0B3553; }}
    .st-em {{ background: #146C43; color: #FAF7E8; }}

    .s4-score-pair {{ display: grid; grid-template-columns: 1.12fr 1fr; gap: 14px; flex: 1; min-height: 0; }}
    .s4-quixel-card {{ padding: 16px 18px 14px; display: flex; flex-direction: column; justify-content: flex-start; }}
    .q-puddle {{
      position: absolute; right: -22px; top: -22px; width: 170px; height: 118px;
      border-radius: 42% 58% 46% 54% / 58% 42% 58% 42%; pointer-events: none; z-index: 0;
    }}
    .puddle-ice {{ background: #CDE6F3; }}
    .puddle-lime {{ background: #DDF1B6; }}
    .q-illus-box {{ position: absolute; z-index: 1; pointer-events: none; }}
    .q-illus-wb {{ right: 8px; top: 8px; width: 144px; height: 74px; }}
    .q-illus-exc {{ right: 8px; top: 2px; width: 138px; height: 82px; }}
    .s4-q-head {{ position: relative; z-index: 2; }}
    .s4-q-kicker {{ display: block; font-size: 12.2px; font-weight: 800; color: #2A5468; }}
    .s4-big-sc {{ font-size: 32px; font-weight: 800; color: #08342C; line-height: 1.05; font-variant-numeric: tabular-nums; margin-top: 2px; }}
    .s4-big-sc span {{ font-size: 15px; font-weight: 700; color: #547282; }}
    .s4-sp-desc {{ position: relative; z-index: 2; font-size: 12px; line-height: 1.44; color: #24404E; max-width: 72%; margin: 12px 0 auto; }}
    .s4-chips-row {{ position: relative; z-index: 2; display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin-top: 12px; }}
    .s4-chips-3 {{ grid-template-columns: repeat(3, 1fr); }}
    .s4-chip {{
      background: #EDF5F9; border-radius: 12px; padding: 7px 4px; text-align: center;
    }}
    .s4-chip-em {{ background: #E3F4E7; }}
    .s4-chip b {{ display: block; font-size: 17px; font-weight: 800; color: #146C43; line-height: 1.05; }}
    .s4-chip span {{ font-size: 10px; font-weight: 700; color: #2B4E60; }}

    .s4-right-panel {{ padding: 12px 12px 34px; display: flex; flex-direction: column; gap: 12px; min-height: 0; }}
    .s4-photo-inset {{ position: relative; height: 50%; flex-shrink: 0; border-radius: 16px; overflow: hidden; }}
    .s4-photo-inset img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
    .s4-verdict {{ position: relative; z-index: 2; flex: 1; padding: 4px 10px; display: flex; flex-direction: column; justify-content: center; gap: 6px; }}
    .s4-v-badge {{
      align-self: flex-start; background: #E1F4E6; color: #146C43; font-size: 11.5px; font-weight: 800;
      padding: 5px 12px; border-radius: 999px;
    }}
    .s4-verdict h3 {{ font-size: 18px; font-weight: 800; color: #08342C; }}
    .s4-verdict p {{ font-size: 12px; line-height: 1.46; color: #24404E; }}

    /* === SLIDE 5 REF 1 EDITORIAL + REF 3/4 BREAKING-OUT ILLUSTRATIONS === */
    .s5-stage {{ display: grid; grid-template-columns: 1.78fr 0.40fr; gap: 16px; flex: 1; min-height: 0; align-items: stretch; padding-top: 12px; }}
    .s5-sheets {{ display: grid; grid-template-columns: 1fr 1fr; gap: 18px; min-height: 0; }}
    .s5-sheet {{ display: flex; flex-direction: column; min-height: 0; overflow: visible !important; }}
    .s5-breakout {{ position: absolute; z-index: 5; pointer-events: none; filter: drop-shadow(0 6px 10px rgba(8,42,64,0.22)); }}
    .s5-break-exc {{ right: 10px; top: -26px; width: 116px; height: 70px; }}
    .s5-break-off {{ right: 14px; top: -28px; width: 90px; height: 72px; }}
    .s5-sheet-bar {{
      padding: 13px 20px; color: #FAF7E8; flex-shrink: 0; border-radius: 22px 22px 0 0;
    }}
    .bar-forest {{ background: linear-gradient(120deg, #08342C 0%, #105552 100%); }}
    .bar-emerald {{ background: linear-gradient(120deg, #146C43 0%, #248F58 100%); }}
    .s5-sheet-bar strong {{ display: block; font-size: 15.2px; font-weight: 800; }}
    .s5-sheet-bar span {{ display: block; font-size: 11px; font-weight: 600; opacity: 0.85; margin-top: 1px; }}
    .s5-art-col {{ display: flex; align-items: flex-end; justify-content: center; height: 100%; }}
    .s5-water-earth {{
      width: 220px; max-width: 100%; max-height: 365px; margin-bottom: -10px;
      object-fit: contain; display: block; filter: drop-shadow(0 10px 18px rgba(8,58,89,0.24));
    }}
    .s5-synth {{
      position: relative; overflow: hidden;
      background: #08342C; color: #FAF7E8; border-radius: 20px;
      box-shadow: 0 14px 28px -8px rgba(6, 32, 40, 0.34);
      padding: 14px 28px 24px; text-align: center; display: flex; flex-direction: column; gap: 3px;
    }}
    .s5-synth-lbl {{ position: relative; z-index: 2; font-size: 11.5px; font-weight: 700; color: #9BE357; }}
    .s5-synth strong {{ position: relative; z-index: 2; font-size: 17.5px; font-weight: 800; color: #FAF7E8; }}

    /* === SLIDE 6 AIRY MENDELOW + REF 4 FLOATING BADGE ROWS === */
    .s6-surabaya-art {{
      position: absolute; top: -74px; right: 188px; height: 70px; width: auto;
      pointer-events: none; z-index: 4; filter: drop-shadow(0 6px 12px rgba(8,58,89,0.24));
    }}
    .s6-split {{ display: grid; grid-template-columns: 1.18fr 1fr; gap: 18px; flex: 1; min-height: 0; }}
    .s6-mendelow {{ padding: 16px 18px; display: flex; flex-direction: column; }}
    .s6-card-title {{ font-size: 15px; font-weight: 800; color: #08342C; margin-bottom: 10px; }}
    .mendelow-box {{ flex: 1; display: grid; grid-template-columns: 26px 1fr; grid-template-rows: 1fr 26px; gap: 8px; }}
    .m-y {{
      background: #DFF0F7; border-radius: 10px; display: flex; align-items: center; justify-content: center;
      gap: 6px; writing-mode: vertical-rl; transform: rotate(180deg);
      font-size: 10px; font-weight: 800; color: #08342C; letter-spacing: 0.05em;
    }}
    .m-y svg {{ transform: rotate(180deg); }}
    .m-quads {{ display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: 1fr 1fr; gap: 10px; }}
    .mq {{ position: relative; overflow: hidden; border-radius: 16px; padding: 12px 14px; display: flex; flex-direction: column; }}
    .mq-sand {{ background: #F8EED9; }}
    .mq-cream {{ background: #F4F5EC; }}
    .mq-ice {{ background: #DFF0F7; }}
    .mq-hero-mint {{ background: #DDF3E4; box-shadow: inset 0 0 0 2px rgba(20,108,67,0.34); }}
    .mq-sb-illus {{ position: absolute; right: 4px; bottom: -2px; width: 64px; height: 90px; opacity: 0.85; pointer-events: none; }}
    .mq-t {{
      position: relative; z-index: 2; font-size: 11.6px; font-weight: 800; color: #08342C; margin-bottom: 6px;
      padding-bottom: 5px; border-bottom: 1px solid rgba(8,52,44,0.12);
    }}
    .mq-hero-mint .mq-t {{ color: #146C43; }}
    .mq ul {{ position: relative; z-index: 2; list-style: none; display: flex; flex-direction: column; gap: 5px; font-size: 11.4px; line-height: 1.32; color: #183240; }}
    .mq-hero-mint ul {{ max-width: 78%; }}
    .m-x {{
      grid-column: 2; background: #DFF0F7; border-radius: 10px; padding: 0 14px;
      display: flex; justify-content: space-between; align-items: center;
      font-size: 10.2px; font-weight: 800; color: #08342C;
    }}
    .s6-pilar-sheet {{ display: flex; flex-direction: column; min-height: 0; }}
    .s6-badge-list {{ flex: 1; padding: 10px 16px; display: flex; flex-direction: column; justify-content: space-evenly; gap: 4px; }}
    .s6-b-row {{
      display: flex; align-items: center; gap: 14px; padding: 9px 10px;
      border-bottom: 1px solid rgba(11,53,83,0.08);
    }}
    .s6-b-row:last-child {{ border-bottom: none; }}
    .s6-b-hero {{
      background: #E1F4E6; border-radius: 15px; border-bottom: none;
      box-shadow: 0 8px 18px -8px rgba(20, 108, 67, 0.28);
    }}
    .sq-badge {{
      width: 38px; height: 38px; border-radius: 12px; flex-shrink: 0;
      display: flex; align-items: center; justify-content: center;
      font-size: 14px; font-weight: 800; color: #FAF7E8; font-variant-numeric: tabular-nums;
    }}
    .sq-em {{ background: #146C43; }}
    .sq-forest {{ background: #08342C; }}
    .sq-cyan {{ background: #1AA4B8; }}
    .sq-amber {{ background: #D9822B; }}
    .sq-slate {{ background: #637E8E; }}
    .s6-b-row > div > strong {{ display: block; font-size: 13.2px; font-weight: 800; color: #08342C; margin-bottom: 2px; }}
    .s6-b-row p {{ font-size: 11.4px; line-height: 1.36; color: #24404E; }}

    /* === SLIDE 7 REF 2 HATCHED BARS + REF 4 EMERALD HERO WITH 3D IOT BREAKOUT === */
    .s7-butterfly-art {{
      position: absolute; top: -70px; right: 192px; width: 76px; height: auto;
      pointer-events: none; z-index: 4; filter: drop-shadow(0 6px 12px rgba(4,18,30,0.34));
    }}
    .s7-top {{ display: grid; grid-template-columns: 1.18fr 1fr; gap: 18px; flex: 1; min-height: 0; }}
    .s7-chart-card {{ padding: 16px 20px 12px; display: flex; flex-direction: column; }}
    .s7-card-head {{ font-size: 15px; font-weight: 800; color: #08342C; }}
    .wdm-svg {{ width: 100%; height: auto; display: block; margin: auto 0; }}
    .s7-ahp-sheet {{ padding: 16px 22px; display: flex; flex-direction: column; justify-content: space-between; }}
    .s7-ahp-head {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; padding-bottom: 8px; border-bottom: 1px solid rgba(11,53,83,0.10); }}
    .s7-ahp-head strong {{ font-size: 16px; font-weight: 800; color: #08342C; }}
    .s7-ahp-head > span {{ font-size: 11px; font-weight: 800; background: #E1F4E6; color: #146C43; padding: 4px 11px; border-radius: 999px; }}
    .q-bars-list {{ flex: 1; display: flex; flex-direction: column; justify-content: space-evenly; gap: 6px; }}
    .q-bar-row {{ display: grid; grid-template-columns: 122px 1fr 44px; align-items: center; gap: 12px; }}
    .q-lbl {{ font-size: 12.8px; font-weight: 700; color: #08342C; }}
    .q-track {{ height: 14px; background: #E6F0F4; border-radius: 99px; overflow: hidden; }}
    .q-fill {{ height: 100%; border-radius: 99px; }}
    .bar-hatch-em {{ background: repeating-linear-gradient(-45deg, #146C43, #146C43 6px, #1F8C58 6px, #1F8C58 12px); }}
    .bar-hatch-cyan {{ background: repeating-linear-gradient(-45deg, #1AA4B8, #1AA4B8 6px, #32BCD0 6px, #32BCD0 12px); }}
    .bar-hatch-ocean {{ background: repeating-linear-gradient(-45deg, #1B6CA8, #1B6CA8 6px, #2E84C4 6px, #2E84C4 12px); }}
    .bar-hatch-navy {{ background: repeating-linear-gradient(-45deg, #0B3553, #0B3553 6px, #1B5677 6px, #1B5677 12px); }}
    .bar-hatch-amber {{ background: repeating-linear-gradient(-45deg, #D9822B, #D9822B 6px, #EC9C44 6px, #EC9C44 12px); }}
    .bar-hatch-slate {{ background: #6C8798; }}
    .q-val {{ text-align: right; font-size: 14.5px; font-weight: 800; color: #08342C; font-variant-numeric: tabular-nums; }}

    .s7-bottom-asym {{ display: grid; grid-template-columns: 1.72fr 0.78fr 0.78fr; gap: 14px; flex-shrink: 0; padding-top: 8px; }}
    .s7-hero-win {{
      position: relative; overflow: visible;
      background: linear-gradient(125deg, #146C43 0%, #0D5748 100%);
      color: #FAF7E8; border-radius: 22px;
      box-shadow: 0 18px 34px -10px rgba(4, 18, 30, 0.46);
      padding: 15px 168px 15px 18px; display: flex; align-items: center; gap: 16px;
    }}
    .s7-win-score {{
      position: relative; z-index: 2; flex-shrink: 0;
      background: #FCFBF5; color: #146C43; border-radius: 16px;
      padding: 9px 14px; text-align: center; font-size: 25px; font-weight: 800; line-height: 1.05;
      box-shadow: 0 8px 18px rgba(4, 24, 18, 0.25);
    }}
    .s7-win-score span {{ display: block; font-size: 9.8px; font-weight: 800; color: #08342C; margin-top: 2px; }}
    .s7-win-copy {{ position: relative; z-index: 2; }}
    .s7-win-copy strong {{ display: block; font-size: 14.5px; font-weight: 800; color: #FAF7E8; margin-bottom: 3px; }}
    .s7-win-copy p {{ font-size: 11.2px; line-height: 1.4; color: #E2F6EC; }}
    .s7-iot-breakout {{
      position: absolute; right: 2px; bottom: 5px; height: 116px; width: auto; z-index: 4;
      pointer-events: none; filter: drop-shadow(0 12px 18px rgba(4, 18, 28, 0.48));
    }}
    .s7-alt-card {{ padding: 14px 16px; display: flex; flex-direction: column; justify-content: center; gap: 6px; }}
    .s7-alt-top {{ display: flex; justify-content: space-between; align-items: center; gap: 6px; }}
    .s7-alt-top strong {{ font-size: 13.2px; font-weight: 800; color: #08342C; }}
    .alt-pill {{ font-size: 10.5px; font-weight: 800; padding: 3px 8px; border-radius: 999px; white-space: nowrap; }}
    .alt-cyan {{ background: #DFF0F7; color: #0E5C7E; }}
    .alt-slate {{ background: #E9F0F3; color: #4A6372; }}
    .s7-alt-card p {{ font-size: 11.2px; line-height: 1.4; color: #24404E; }}

    /* === SLIDE 8 ARSITEKTUR === */
    .s8-split {{ display: grid; grid-template-columns: 1.58fr 1fr; gap: 16px; flex: 1; min-height: 0; }}
    .s8-img-card {{ background: #FFFFFF; padding: 10px; display: flex; align-items: center; justify-content: center; min-height: 0; }}
    .s8-img {{ max-width: 100%; max-height: 100%; object-fit: contain; display: block; }}
    .s8-right {{ display: flex; flex-direction: column; gap: 13px; min-height: 0; }}
    .s8-sheet {{ flex: 1; display: flex; flex-direction: column; min-height: 0; }}
    .s8-alerts-bar {{
      position: relative; overflow: hidden;
      background: #08342C; color: #FAF7E8; border-radius: 20px;
      box-shadow: 0 16px 30px -10px rgba(4, 18, 30, 0.42);
      padding: 12px 16px 20px; display: flex; align-items: center; gap: 12px; flex-shrink: 0;
    }}
    .s8-al-item {{ position: relative; z-index: 2; flex: 1; }}
    .s8-al-item p {{ font-size: 10.8px; line-height: 1.34; color: #D7EFE7; margin-top: 4px; }}
    .s8-al-sep {{ position: relative; z-index: 2; width: 1px; height: 42px; background: rgba(155,227,87,0.28); flex-shrink: 0; }}
    .al-tag {{ display: inline-block; padding: 2px 9px; border-radius: 999px; font-size: 10.2px; font-weight: 800; }}
    .al-waspada {{ background: #F2A822; color: #08342C; }}
    .al-kritis {{ background: #D96B27; color: #FAF7E8; }}

    /* === SLIDE 9 IOT === */
    .s9-nobg-stage {{ display: grid; grid-template-columns: 1fr 1.08fr; gap: 24px; flex: 1; min-height: 0; align-items: stretch; }}
    .s9-model-col {{ display: flex; flex-direction: column; align-items: center; justify-content: space-between; min-height: 0; position: relative; }}
    .s9-model-wrap {{ position: relative; flex: 1; width: 100%; min-height: 0; display: flex; align-items: center; justify-content: center; }}
    .s9-iot-png {{ max-width: 90%; max-height: 315px; width: auto; height: auto; object-fit: contain; display: block; filter: drop-shadow(0 18px 28px rgba(4,20,32,0.46)); }}
    .iot-tag {{
      position: absolute; background: #FCFBF5; color: #08342C; font-size: 11px; font-weight: 800;
      padding: 6px 13px; border-radius: 999px;
      box-shadow: 0 10px 22px rgba(4, 18, 30, 0.36); white-space: nowrap; z-index: 4;
    }}
    .s9-model-cap {{ margin-top: 4px; text-align: center; display: flex; flex-direction: column; gap: 2px; flex-shrink: 0; }}
    .s9-model-cap strong {{ font-size: 13.5px; font-weight: 800; color: #FAF7E8; }}
    .s9-model-cap span {{ font-size: 11.2px; font-weight: 500; color: #D2E8F4; }}
    .s9-specs {{ padding: 15px 20px; display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px; flex-shrink: 0; }}
    .s9-spec-col {{ display: flex; align-items: flex-start; gap: 11px; }}
    .s9-spec-div {{ border-left: 1px solid rgba(11,53,83,0.10); padding-left: 16px; }}
    .s9-spec-col strong {{ display: block; font-size: 13.4px; font-weight: 800; color: #08342C; margin-bottom: 2px; }}
    .s9-spec-col p {{ font-size: 11.4px; line-height: 1.38; color: #24404E; }}

    /* === SLIDES 10 & 11 SHOWCASE === */
    .s10-grid {{ display: grid; grid-template-columns: 0.33fr 0.67fr; gap: 20px; flex: 1; min-height: 0; }}
    .s10-nobg-col, .s11-nobg-col {{ display: flex; flex-direction: column; min-height: 0; }}
    .sc-float-head {{
      display: flex; justify-content: space-between; align-items: center;
      padding-bottom: 7px; border-bottom: 1px solid rgba(250,247,232,0.22);
      margin-bottom: 10px; flex-shrink: 0; gap: 10px;
    }}
    .sc-float-head strong {{ font-size: 14.5px; font-weight: 800; color: #FAF7E8; }}
    .sc-float-head span {{ font-size: 11px; font-weight: 800; background: #DDF1B6; color: #08342C; padding: 3px 11px; border-radius: 999px; white-space: nowrap; }}
    .float-device {{ filter: drop-shadow(0 16px 26px rgba(4,20,32,0.48)); }}
    .s10-img-wrap {{ flex: 1; min-height: 0; display: flex; align-items: center; justify-content: center; }}
    .s10-pwa {{ max-width: 100%; max-height: 100%; object-fit: contain; display: block; }}
    .sc-cap {{
      margin-top: 10px; background: #FCFBF5; border-radius: 16px;
      padding: 9px 14px; font-size: 11px; line-height: 1.4; color: #1D3745;
      box-shadow: 0 12px 24px -8px rgba(4, 18, 30, 0.38);
    }}
    .s10-right-inner {{ flex: 1; min-height: 0; display: grid; grid-template-columns: 1.68fr 1fr; gap: 14px; align-items: stretch; }}
    .s10-dash-wrap {{ min-height: 0; display: flex; align-items: center; justify-content: center; }}
    .s10-dash {{ max-width: 100%; max-height: 100%; object-fit: contain; display: block; }}
    .s10-notes-sheet {{ display: flex; flex-direction: column; min-height: 0; }}
    .s11-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; flex: 1; min-height: 0; }}
    .s11-left-inner {{ flex: 1; min-height: 0; display: grid; grid-template-columns: 1.5fr 1fr; gap: 14px; align-items: stretch; }}
    .s11-img-box, .s11-img-box-wide {{ min-height: 0; flex: 1; display: flex; align-items: center; justify-content: center; }}
    .s11-img-tall, .s11-img-sq {{ max-width: 100%; max-height: 100%; object-fit: contain; display: block; }}
    .s11-right-inner {{ flex: 1; min-height: 0; display: flex; flex-direction: column; gap: 10px; }}
    .s11-foot-bar {{
      padding: 11px 16px; display: flex; align-items: center; gap: 14px; flex-shrink: 0;
      font-size: 10.8px; line-height: 1.38; color: #1D3745;
    }}
    .s11-foot-bar strong {{ color: #08342C; }}
    .s11-f-sep {{ width: 1px; height: 32px; background: rgba(11,53,83,0.14); flex-shrink: 0; }}

    /* === SLIDE 12 TIMELINE + REF 1 ILLUSTRATED PASTEL RISK CARDS + FIELD PHOTOS === */
    .s12-leaves-art {{
      position: absolute; top: -72px; right: 196px; width: 62px; height: auto;
      transform: rotate(90deg); pointer-events: none; z-index: 4;
      filter: drop-shadow(0 5px 10px rgba(8,58,89,0.22));
    }}
    .s12-top {{ display: grid; grid-template-columns: 1.08fr 1.12fr; gap: 16px; flex: 0 0 auto; }}
    .s12-tl-sheet {{ display: flex; flex-direction: column; }}
    .tl-list {{ padding: 11px 18px 13px; display: flex; flex-direction: column; gap: 10px; }}
    .tl-row {{ display: flex; align-items: flex-start; gap: 13px; padding-bottom: 10px; border-bottom: 1px solid rgba(11,53,83,0.09); }}
    .tl-row:last-child {{ border-bottom: none; padding-bottom: 0; }}
    .tl-dot {{
      width: 34px; height: 34px; border-radius: 11px; color: #FAF7E8;
      font-size: 13px; font-weight: 800; display: flex; align-items: center; justify-content: center; flex-shrink: 0;
    }}
    .tl-body {{ flex: 1; }}
    .tl-head {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 2px; }}
    .tl-head strong {{ font-size: 13.6px; font-weight: 800; color: #08342C; }}
    .tl-head span {{ font-size: 10.5px; font-weight: 700; color: #146C43; }}
    .tl-body p {{ font-size: 11.2px; line-height: 1.38; color: #24404E; }}

    .s12-risks-grid {{ display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: 1fr 1fr; gap: 12px; }}
    .rk-tile {{ padding: 14px 15px 12px; display: flex; flex-direction: column; justify-content: flex-start; }}
    .rk-copy {{ position: relative; z-index: 2; max-width: 72%; }}
    .rk-tag {{ display: block; font-size: 10.2px; font-weight: 800; letter-spacing: 0.02em; margin-bottom: 3px; }}
    .rk-tile strong {{ display: block; font-size: 13.2px; font-weight: 800; color: #08342C; line-height: 1.22; margin-bottom: 5px; }}
    .rk-tile p {{ font-size: 11px; line-height: 1.38; color: #24404E; }}
    .rk-art {{ position: absolute; right: 4px; bottom: 4px; z-index: 1; pointer-events: none; opacity: 0.94; }}
    .rk-art-wb {{ width: 96px; height: 50px; }}
    .rk-art-off {{ width: 78px; height: 64px; }}
    .rk-art-bins {{ width: 76px; height: 54px; }}
    .rk-art-iot {{ width: 66px; height: 70px; }}
    .s12-footage-strip {{ flex: 1; min-height: 122px; display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }}
    .s12-photo {{ height: 100%; }}

    /* === SLIDE 13 REF 1 ILLUSTRATED PASTEL IMPACT CARDS + PROPOSAL HERO CLOSING === */
    .s13-butterfly-art {{
      position: absolute; top: -66px; right: 195px; width: 74px; height: auto;
      pointer-events: none; z-index: 4; filter: drop-shadow(0 5px 10px rgba(8,58,89,0.22));
    }}
    .s13-bin-art {{
      position: absolute; top: -78px; left: 448px; width: 48px; height: auto;
      pointer-events: none; z-index: 4; filter: drop-shadow(0 5px 10px rgba(8,58,89,0.22));
    }}
    .s13-title {{ font-size: 46px; }}
    .s13-cards {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 15px; flex: 0 0 auto; }}
    .s13-card {{ padding: 16px 16px 14px; display: flex; flex-direction: column; gap: 8px; }}
    .s13-top-row {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 6px; padding-bottom: 8px; border-bottom: 1px solid rgba(8,52,44,0.10); }}
    .s13-cat {{ display: block; font-size: 12px; font-weight: 800; margin-bottom: 5px; }}
    .s13-kpi {{ font-size: 27px; font-weight: 800; color: #08342C; line-height: 1.02; letter-spacing: -0.02em; font-variant-numeric: tabular-nums; }}
    .s13-kpi-em {{ color: #146C43; }}
    .s13-kpi-rust {{ color: #B44318; }}
    .s13-kpi span {{ display: block; font-size: 11px; font-weight: 600; color: #365666; letter-spacing: 0; margin-top: 3px; }}
    .s13-illus {{ width: 64px; height: 74px; flex-shrink: 0; margin: -4px -4px -6px 0; }}
    .s13-illus-house {{ width: 72px; height: 68px; }}
    .s13-lead {{ font-size: 12px; font-weight: 700; line-height: 1.38; color: #08342C; }}
    .s13-lines {{ display: flex; flex-direction: column; gap: 0; }}
    .s13-lines div {{
      font-size: 11.4px; line-height: 1.4; color: #24404E;
      padding: 7px 0 5px; border-top: 1px solid rgba(8,52,44,0.09);
    }}

    .s13-closing {{
      position: relative; overflow: visible; flex: 1; min-height: 146px;
      background: linear-gradient(125deg, #08342C 0%, #0D4B46 58%, #105D5A 100%);
      color: #FAF7E8; border-radius: 24px;
      box-shadow: 0 18px 34px -10px rgba(6, 32, 40, 0.36);
      padding: 20px 30px 30px; display: flex; justify-content: space-between; align-items: center; gap: 24px;
    }}
    .s13-bg-clip {{
      position: absolute; inset: 0; border-radius: 24px; overflow: hidden; pointer-events: none; z-index: 1;
    }}
    .s13-siluet-svg {{ position: absolute; right: 390px; bottom: 0; width: 124px; height: 124px; }}
    .s13-c-left {{ position: relative; z-index: 2; display: flex; align-items: center; gap: 18px; }}
    .s13-its {{ height: 54px; width: auto; display: block; }}
    .s13-sep {{ width: 1.5px; height: 38px; background: rgba(250,247,232,0.28); }}
    .s13-sigap {{ height: 48px; width: auto; display: block; filter: brightness(0) invert(1); }}
    .s13-tagline {{ font-size: 27px; font-weight: 800; color: #FAF7E8; line-height: 1.15; }}
    .s13-meta {{ font-size: 12.8px; color: #CBECE4; margin-top: 5px; font-weight: 500; }}
    .s13-c-right-wrap {{ position: relative; z-index: 3; display: flex; align-items: center; gap: 14px; flex-shrink: 0; }}
    .s13-phone-breakout {{
      height: 174px; width: auto; margin-top: -46px; margin-bottom: -14px;
      filter: drop-shadow(0 14px 20px rgba(3, 16, 18, 0.48)); pointer-events: none;
    }}
    .s13-c-right {{
      background: #FCFBF5; color: #08342C; border-radius: 16px;
      padding: 12px 20px; text-align: right;
      box-shadow: 0 12px 24px rgba(4, 18, 22, 0.30);
    }}
    .s13-demo-lbl {{ display: block; font-size: 10.6px; font-weight: 800; color: #146C43; margin-bottom: 2px; }}
    .s13-c-right strong {{ font-size: 16px; font-weight: 800; color: #08342C; }}
    """

    slides = "\n".join([s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13])
    return f"""<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <title>SIGAP Sampah: Presentasi Smart City 2026</title>
  <style>{css}</style>
</head>
<body>
  {slides}
</body>
</html>"""


def main() -> None:
    assets = load_assets()
    html = build_html(assets)

    tmp_html = OUT_PDF.with_suffix(".tmp.html")
    raw_pdf = OUT_PDF.with_suffix(".raw.pdf")
    tmp_html.write_text(html, encoding="utf-8")
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1280, "height": 720})
            page.goto(tmp_html.as_uri(), wait_until="load")
            page.evaluate("() => document.fonts.ready")
            page.pdf(
                path=str(raw_pdf),
                width="13.333333in",
                height="7.5in",
                print_background=True,
                margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
                prefer_css_page_size=True,
            )
            browser.close()
    finally:
        tmp_html.unlink(missing_ok=True)

    doc = fitz.open(str(raw_pdf))
    doc.set_metadata({
        "title": "SIGAP Sampah: Presentasi Proyek Smart City 2026",
        "subject": "Sistem Pemantauan Tonase dan Peringatan Dini Kapasitas TPA Benowo Berbasis IoT Hibrida",
        "author": "Kelompok 7 · Departemen Teknologi Informasi · FTEIC ITS",
    })
    doc.save(str(OUT_PDF), garbage=4, deflate=True)
    page_count = len(doc)
    rect = doc[0].rect
    doc.close()
    raw_pdf.unlink(missing_ok=True)

    size_mb = OUT_PDF.stat().st_size / (1024 * 1024)
    print(f"OK: {OUT_PDF} | pages={page_count} | size={rect.width:.1f}x{rect.height:.1f}pt | {size_mb:.2f} MB")


if __name__ == "__main__":
    main()
