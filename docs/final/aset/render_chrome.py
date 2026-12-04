"""Renderer 300-DPI berbasis Playwright HTML/SVG untuk 4 aset chrome proposal SIGAP Sampah:
1. docs/final/aset/sampul.png       (2480x3508 px = A4 21.0 x 29.7 cm @ 300 DPI)
   - Palet multi-warna Surabaya Smart Environment (Forest Teal, Emerald, Lime, Coastal Turquoise, Sunset Gold, Soft Coral)
   - Pita & gelombang organik melikuk-likuk (sinuous S-curves) di atas, diagonal tengah, dan bawah
   - Truk Sampah 3D DLH Surabaya menembus medali lingkaran TPA Benowo
   - 3 Foto Asli Anggota Kelompok 7 dari folder foto/ (foto-arya.png, foto-fika.png, foto-oryza.png)
   - Siluet foto asli Patung Sura dan Baya + Tugu Pahlawan + Suramadu pada gelombang bawah
2. docs/final/aset/header-band.png  (2480x224  px = 21.0 x 1.90 cm @ 300 DPI)
   - Gelombang melikuk multi-warna (Turquoise, Lime, Amber Glint, Emerald, Deep Forest)
3. docs/final/aset/footer-band.png  (2480x195  px = 21.0 x 1.65 cm @ 300 DPI)
   - Gelombang melikuk multi-warna + siluet foto asli Patung Sura dan Baya
   - Nomor halaman kreatif: DAUN MELAYANG (sculpted floating luminous leaf) di x = 17.90 cm (2114 px)
4. docs/final/aset/watermark.png    (900x900   px transparan RGBA, opasitas ~4.5%)
"""
import base64
import io
import json
import math
import re
from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FRONT = ROOT / "prototype" / "frontend" / "assets"
SBY = FRONT / "surabaya"
GEOJSON_PATH = FRONT / "surabaya-kecamatan.geojson"

OUTFIT_LINK = (
    "<link rel='preconnect' href='https://fonts.googleapis.com'>"
    "<link rel='preconnect' href='https://fonts.gstatic.com' crossorigin>"
    "<link href='https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800;900&display=block' "
    "rel='stylesheet'>"
)


def png_uri(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def enhanced_photo_uri(
    path: Path,
    scale: float = 2.0,
    contrast: float = 1.08,
    color: float = 1.14,
    brightness: float = 1.03,
    sharpness: float = 1.15,
) -> str:
    im = Image.open(path).convert("RGB")
    if scale != 1.0:
        im = im.resize(
            (round(im.width * scale), round(im.height * scale)),
            Image.Resampling.LANCZOS,
        )
    im = im.filter(ImageFilter.UnsharpMask(radius=1.1, percent=65, threshold=2))
    im = ImageEnhance.Contrast(im).enhance(contrast)
    im = ImageEnhance.Color(im).enhance(color)
    im = ImageEnhance.Brightness(im).enhance(brightness)
    im = ImageEnhance.Sharpness(im).enhance(sharpness)
    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def build_surabaya_map_svg(
    x0: float, y0: float, width: float, height: float
) -> tuple[str, tuple[float, float], list[tuple[float, float]]]:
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
            if math.hypot(pt[0] - out[-1][0], pt[1] - out[-1][1]) >= 1.2:
                out.append(pt)
        if len(out) < 3:
            out = pts
        return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in out) + "Z"

    paths = []
    benowo_pt = (x0 + width * 0.22, y0 + height * 0.26)
    node_pts: list[tuple[float, float]] = []
    highlight_nodes = {"Sukolilo", "Gubeng", "Rungkut", "Wonokromo", "Krembangan", "Tambaksari", "Pakal", "Jambangan"}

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
        is_benowo = name.lower() == "benowo"
        if is_benowo:
            benowo_pt = (cx, cy)
        elif name in highlight_nodes:
            node_pts.append((cx, cy))
        fill = "rgba(26,164,184,0.14)" if is_benowo else "rgba(18,118,92,0.055)"
        stroke = "rgba(20,120,75,0.32)" if is_benowo else "rgba(20,120,110,0.14)"
        sw = "1.5" if is_benowo else "0.85"
        paths.append(
            f'<path d="{"".join(d_parts)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>'
        )
    return "\n".join(paths), benowo_pt, node_pts


def polar_arc(cx: float, cy: float, r: float, deg_start: float, deg_end: float) -> str:
    a1, a2 = math.radians(deg_start), math.radians(deg_end)
    x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
    x2, y2 = cx + r * math.cos(a2), cy + r * math.sin(a2)
    large = 1 if abs(deg_end - deg_start) > 180 else 0
    sweep = 1 if deg_end > deg_start else 0
    return f"M {x1:.2f} {y1:.2f} A {r:.2f} {r:.2f} 0 {large} {sweep} {x2:.2f} {y2:.2f}"


def sura_baya_silhouette(fill: str = "rgba(166,240,214,0.22)") -> str:
    """Siluet vektor dari foto asli Patung Sura dan Baya (Taman Suroboyo) dalam viewBox 0..160 0..190."""
    svg_file = HERE / "sura-baya-siluet.svg"
    m = re.search(r'd="([^"]+)"', svg_file.read_text(encoding="utf-8"))
    path_d = m.group(1) if m else ""
    return (
        f'<g transform="translate(80, 184) scale(1.10)" fill="{fill}">'
        f'<path fill-rule="evenodd" d="{path_d}"/>'
        f'</g>'
    )


def tugu_pahlawan_silhouette(fill: str = "rgba(166,240,214,0.18)") -> str:
    return f"""
    <g fill="{fill}">
      <path d="M84 12 L90 2 L96 12 L101 154 L79 154 Z"/>
      <polygon points="72,154 108,154 114,166 66,166"/>
      <polygon points="56,166 124,166 132,178 48,178"/>
      <polygon points="116,178 148,132 180,178"/>
      <path d="M8 178 C12 162 24 158 32 166 C38 156 50 158 54 178 Z" opacity="0.75"/>
      <rect x="4" y="178" width="174" height="10" rx="2"/>
    </g>"""


def suramadu_silhouette(fill: str = "rgba(166,240,214,0.17)") -> str:
    return f"""
    <g fill="{fill}" stroke="{fill}" stroke-linecap="round">
      <path stroke="none" d="M98 18 H108 L112 142 H102 Z"/>
      <path stroke="none" d="M126 18 H136 L140 142 H130 Z"/>
      <rect stroke="none" x="102" y="34" width="32" height="7"/>
      <rect stroke="none" x="104" y="68" width="32" height="7"/>
      <path stroke="none" d="M204 18 H214 L218 142 H208 Z"/>
      <path stroke="none" d="M232 18 H242 L246 142 H236 Z"/>
      <rect stroke="none" x="208" y="34" width="32" height="7"/>
      <rect stroke="none" x="210" y="68" width="32" height="7"/>
      <path stroke="none" d="M0 116 Q90 96 172 95 Q254 96 340 116 L340 124 Q254 105 172 104 Q90 105 0 124 Z"/>
      <rect stroke="none" x="24" y="114" width="6" height="32"/>
      <rect stroke="none" x="52" y="108" width="6" height="38"/>
      <rect stroke="none" x="78" y="103" width="6" height="43"/>
      <rect stroke="none" x="260" y="103" width="6" height="43"/>
      <rect stroke="none" x="286" y="108" width="6" height="38"/>
      <rect stroke="none" x="314" y="114" width="6" height="32"/>
      <g fill="none" stroke-width="1.8" opacity="0.9">
        <line x1="103" y1="26" x2="34" y2="112"/><line x1="104" y1="36" x2="54" y2="107"/>
        <line x1="105" y1="46" x2="72" y2="103"/><line x1="106" y1="56" x2="88" y2="100"/>
        <line x1="133" y1="26" x2="190" y2="96"/><line x1="134" y1="36" x2="174" y2="96"/>
        <line x1="135" y1="46" x2="158" y2="97"/><line x1="136" y1="56" x2="146" y2="98"/>
        <line x1="209" y1="26" x2="152" y2="96"/><line x1="210" y1="36" x2="168" y2="96"/>
        <line x1="211" y1="46" x2="184" y2="97"/><line x1="212" y1="56" x2="196" y2="98"/>
        <line x1="239" y1="26" x2="308" y2="112"/><line x1="238" y1="36" x2="288" y2="107"/>
        <line x1="237" y1="46" x2="270" y2="103"/><line x1="236" y1="56" x2="254" y2="100"/>
      </g>
    </g>"""


def build_cover_html() -> str:
    """Sampul A4 300-DPI penuh warna variatif (Forest Teal, Turquoise, Lime, Sunset Gold, Soft Coral),
    gelombang organik melikuk-likuk, truk sampah 3D menembus medali, dan 3 foto asli anggota Kelompok 7."""
    logo_u = png_uri(FRONT / "logo.png")
    its_u = png_uri(HERE / "logo-its.png")
    truck_u = png_uri(HERE / "truk-sampah-3d.png")
    tugu_u = enhanced_photo_uri(SBY / "tugu-pahlawan.png", scale=2.0, contrast=1.10, color=1.18, brightness=1.04)
    suramadu_u = enhanced_photo_uri(SBY / "suramadu.png", scale=2.0, contrast=1.12, color=1.16, brightness=1.04)
    kapal_u = enhanced_photo_uri(SBY / "kapal-selam.png", scale=2.0, contrast=1.10, color=1.18, brightness=1.04)
    tpa_u = enhanced_photo_uri(SBY / "tpa-benowo.png", scale=2.2, contrast=1.12, color=1.22, brightness=1.05)

    # Real member photos from C:/Users/arya4/SIGAP_PROYEK-SC/foto/ (processed to 560x560 studio squares)
    arya_u = png_uri(HERE / "foto-arya.png")
    fika_u = png_uri(HERE / "foto-fika.png")
    oryza_u = png_uri(HERE / "foto-oryza.png")

    map_paths, benowo_pt, node_pts = build_surabaya_map_svg(250, 390, 940, 670)

    map_links = []
    for idx, (nx, ny) in enumerate(node_pts):
        mx = (nx + benowo_pt[0]) / 2.0
        my = (ny + benowo_pt[1]) / 2.0 - 24
        dot_col = ["#1AA4B8", "#78CF34", "#F2A822", "#14784B"][idx % 4]
        map_links.append(
            f'<path d="M{nx:.1f} {ny:.1f} Q{mx:.1f} {my:.1f} {benowo_pt[0]:.1f} {benowo_pt[1]:.1f}" '
            f'fill="none" stroke="rgba(20,120,110,0.18)" stroke-width="1.25" stroke-dasharray="3 5"/>'
            f'<circle cx="{nx:.1f}" cy="{ny:.1f}" r="3.6" fill="{dot_col}" opacity="0.68"/>'
        )
    map_links.append(
        f'<circle cx="{benowo_pt[0]:.1f}" cy="{benowo_pt[1]:.1f}" r="14" fill="#F2A822" opacity="0.22"/>'
        f'<circle cx="{benowo_pt[0]:.1f}" cy="{benowo_pt[1]:.1f}" r="5.5" fill="#0B3B2E" stroke="#FFFFFF" stroke-width="2" opacity="0.80"/>'
    )

    digits = [
        ("d0", "2", 184, tugu_u, "xMidYMid slice", "rgba(18,110,136,0.12)", 46, -134, 354, 268),
        ("d1", "0", 442, suramadu_u, "xMidYMid slice", "rgba(22,138,140,0.10)", 36, -134, 360, 268),
        ("d2", "2", 700, kapal_u, "xMidYMid slice", "rgba(27,107,54,0.12)", 36, -134, 360, 268),
        ("d3", "6", 958, tpa_u, "xMidYMin slice", "rgba(180,105,30,0.14)", 18, -148, 396, 326),
    ]
    cx_col = 216
    clip_defs, digit_groups = [], []
    for cid, ch, cy, img_u, par, tint, ix, iy_off, iw, ih in digits:
        clip_defs.append(
            f'<clipPath id="{cid}">'
            f'<text x="{cx_col}" y="{cy}" text-anchor="middle" dominant-baseline="central" '
            f'font-family="Outfit, sans-serif" font-weight="900" font-size="356" '
            f'transform="rotate(90 {cx_col} {cy})">{ch}</text></clipPath>'
        )
        digit_groups.append(
            f"""
            <g filter="url(#numShadow)">
              <g clip-path="url(#{cid})">
                <image href="{img_u}" x="{ix}" y="{cy + iy_off}" width="{iw}" height="{ih}" preserveAspectRatio="{par}"/>
                <rect x="30" y="{cy - 140}" width="372" height="280" fill="{tint}"/>
                <rect x="30" y="{cy - 140}" width="372" height="280" fill="url(#digitSheen)"/>
              </g>
              <text x="{cx_col}" y="{cy}" text-anchor="middle" dominant-baseline="central"
                font-family="Outfit, sans-serif" font-weight="900" font-size="356"
                fill="none" stroke="rgba(255,255,255,0.62)" stroke-width="2.5"
                transform="rotate(90 {cx_col} {cy})">{ch}</text>
            </g>"""
        )

    # Multi-tone concentric segmented rings around circular hero medallion (Forest, Turquoise, Lime, Sunset Gold, Coral!)
    mx, my, mr = 852, 824, 232
    arc_forest = polar_arc(mx, my, mr + 52, -146, -54)
    arc_turq = polar_arc(mx, my, mr + 52, -48, -10)
    arc_lime = polar_arc(mx, my, mr + 28, -162, -24)
    arc_gold = polar_arc(mx, my, mr + 52, -2, 42)
    arc_coral = polar_arc(mx, my, mr + 29, 12, 96)
    arc_thin_l = polar_arc(mx, my, mr + 74, 118, 224)

    # Real team portraits with rich harmonious multi-tone rings
    members = [
        ("Arya Bisma Putra Refman", "NRP 5027241036 · Kelas C", arya_u, "linear-gradient(135deg,#0B3B2E,#1AA4B8,#78CF34)"),
        ("Fika Arka Nuriyah", "NRP 5027241071 · Kelas C", fika_u, "linear-gradient(135deg,#1AA4B8,#14784B,#F2A822)"),
        ("Oryza Qiara Ramadhani", "NRP 5027241084 · Kelas A", oryza_u, "linear-gradient(135deg,#78CF34,#F2A822,#E67B47)"),
    ]
    team_html = ""
    for name, meta, photo_u, ring_bg in members:
        team_html += f"""
        <div class="member">
          <div class="ring" style="background:{ring_bg}">
            <div class="ring-inner"><img src="{photo_u}" alt="{name}"/></div>
          </div>
          <div class="m-name">{name}</div>
          <div class="m-meta">{meta}</div>
        </div>"""

    return f"""<!DOCTYPE html>
<html lang="id"><head><meta charset="utf-8">{OUTFIT_LINK}
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  html, body {{
    width: 1240px; height: 1754px; overflow: hidden;
    font-family: 'Outfit', sans-serif;
    background: #F9FCF9;
    -webkit-font-smoothing: antialiased;
  }}
  .canvas {{
    position: relative; width: 1240px; height: 1754px; overflow: hidden;
    background: linear-gradient(150deg, #9ADBE4 0%, #BFEAD8 20%, #DFF5E8 44%, #FBF8EF 70%, #FFFFFF 100%);
  }}
  svg.layer {{ position: absolute; left: 0; top: 0; width: 1240px; height: 1754px; display: block; }}

  .hero-copy {{
    position: absolute; left: 468px; top: 74px; width: 690px; z-index: 10;
  }}
  .kicker {{
    font-size: 17.5px; font-weight: 700; letter-spacing: 0.22em;
    color: #0B4D54; text-transform: uppercase;
    display: flex; align-items: center; gap: 10px;
  }}
  .kicker-dot {{
    width: 9px; height: 9px; border-radius: 50%; background: linear-gradient(135deg,#78CF34,#1AA4B8);
    box-shadow: 0 0 0 3px rgba(26,164,184,0.25);
  }}
  .brand-row {{
    margin-top: 22px; display: flex; align-items: center; gap: 16px;
  }}
  .brand-mark {{
    width: 100px; height: 100px; border-radius: 50%;
    background: radial-gradient(circle, rgba(255,255,255,0.96) 62%, rgba(255,255,255,0.72) 100%);
    box-shadow: 0 12px 28px rgba(11,59,46,0.16), 0 0 0 3px rgba(255,255,255,0.88);
    display: flex; align-items: center; justify-content: center; padding: 8px;
  }}
  .brand-its {{
    width: 88px; height: 88px;
    display: flex; align-items: center; justify-content: center;
  }}
  .brand-its img {{
    width: 100%; height: 100%; object-fit: contain; display: block;
    filter: drop-shadow(0 8px 18px rgba(11, 59, 46, 0.16));
  }}
  .brand-sep {{
    width: 1.5px; height: 44px; border-radius: 1px;
    background: rgba(8,52,44,0.18);
  }}
  .brand-mark img {{ width: 100%; height: 100%; object-fit: contain; display: block; }}
  .title {{
    margin-top: 22px; font-size: 86px; font-weight: 900;
    line-height: 1.02; letter-spacing: -0.025em; color: #08342C;
  }}
  .title span {{
    margin-left: 6px;
    background: linear-gradient(125deg, #0E6B6E 0%, #1B8746 52%, #76C436 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
  }}
  .subtitle {{
    margin-top: 16px; width: 515px;
    font-size: 24px; font-weight: 500; line-height: 1.38;
    color: #13312A; letter-spacing: -0.01em;
  }}
  .pillar {{
    margin-top: 16px; display: inline-flex; align-items: center; gap: 10px;
    font-size: 19px; font-weight: 700; color: #0B5E68;
    letter-spacing: 0.01em;
  }}
  .pillar-bar {{
    width: 40px; height: 4.5px; border-radius: 3px;
    background: linear-gradient(90deg, #1AA4B8, #78CF34, #F2A822);
  }}

  .team-section {{
    position: absolute; left: 66px; top: 1148px; width: 1108px; z-index: 12;
  }}
  .team-head {{ margin-bottom: 20px; }}
  .team-title {{
    font-size: 31px; font-weight: 800; color: #08342C; letter-spacing: -0.02em; line-height: 1.15;
  }}
  .team-inst {{
    font-size: 17.5px; font-weight: 500; color: #3B5F58; margin-top: 3px;
  }}
  .team-grid {{
    display: flex; justify-content: space-between; align-items: flex-start;
    padding: 0 34px;
  }}
  .member {{
    width: 320px; display: flex; flex-direction: column; align-items: center; text-align: center;
  }}
  .ring {{
    width: 144px; height: 144px; border-radius: 50%; padding: 5.5px;
    box-shadow: 0 14px 30px rgba(8,52,44,0.20);
  }}
  .ring-inner {{
    width: 100%; height: 100%; border-radius: 50%; background: #FFFFFF;
    padding: 4px; overflow: hidden;
  }}
  .ring-inner img {{
    width: 100%; height: 100%; border-radius: 50%; object-fit: cover; object-position: center 22%; display: block;
  }}
  .m-name {{
    margin-top: 14px; font-size: 20px; font-weight: 700; color: #08342C;
    letter-spacing: -0.01em; line-height: 1.25;
  }}
  .m-meta {{
    margin-top: 4px; font-size: 15.5px; font-weight: 600; color: #126E60;
  }}

  .foot-left {{
    position: absolute; left: 68px; top: 1624px; z-index: 20; color: #FFFFFF;
  }}
  .foot-left-top {{
    font-size: 19px; font-weight: 700; letter-spacing: 0.14em; color: #FFFFFF;
  }}
  .foot-left-sub {{
    margin-top: 5px; font-size: 15.5px; font-weight: 400; color: rgba(226,247,238,0.90);
  }}
  .foot-pill {{
    position: absolute; right: 54px; top: 1598px; height: 104px; z-index: 20;
    background: #FFFFFF; border-radius: 52px;
    padding: 0 34px 0 22px;
    display: flex; align-items: center; gap: 18px;
    box-shadow: 0 16px 36px rgba(4,24,18,0.36), inset 0 1px 0 rgba(255,255,255,1);
  }}
  .foot-pill img {{ width: 66px; height: 66px; object-fit: contain; display: block; }}
  .pill-sep {{ width: 1.5px; height: 48px; background: #D2E6E0; }}
  .pill-txt {{ display: flex; flex-direction: column; }}
  .pill-main {{
    font-size: 22px; font-weight: 800; color: #08342C; letter-spacing: -0.015em; line-height: 1.15;
  }}
  .pill-sub {{
    margin-top: 3px; font-size: 14px; font-weight: 600; color: #126E60; letter-spacing: 0.03em;
  }}
</style></head>
<body>
<div class="canvas">

  <svg class="layer" viewBox="0 0 1240 1754" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <radialGradient id="sunGlow" cx="84%" cy="15%" r="50%">
        <stop offset="0%" stop-color="#FFF5D6" stop-opacity="0.92"/>
        <stop offset="42%" stop-color="#D2F3F0" stop-opacity="0.48"/>
        <stop offset="100%" stop-color="#EAF8ED" stop-opacity="0"/>
      </radialGradient>
      <radialGradient id="portalGlow" cx="69%" cy="47%" r="36%">
        <stop offset="0%" stop-color="#1AA4B8" stop-opacity="0.16"/>
        <stop offset="55%" stop-color="#78CF34" stop-opacity="0.10"/>
        <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
      </radialGradient>
      <!-- Multi-tone sinuous top ribbons -->
      <linearGradient id="topWaveA" x1="0%" y1="0%" x2="100%" y2="80%">
        <stop offset="0%" stop-color="#0C5D68" stop-opacity="0.88"/>
        <stop offset="50%" stop-color="#1AA4B8" stop-opacity="0.78"/>
        <stop offset="100%" stop-color="#78CF34" stop-opacity="0.72"/>
      </linearGradient>
      <linearGradient id="topWaveB" x1="0%" y1="0%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#F2A822" stop-opacity="0.65"/>
        <stop offset="48%" stop-color="#78CF34" stop-opacity="0.62"/>
        <stop offset="100%" stop-color="#14784B" stop-opacity="0.78"/>
      </linearGradient>
      <linearGradient id="topWaveC" x1="0%" y1="0%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#E67B47" stop-opacity="0.42"/>
        <stop offset="55%" stop-color="#F7C95C" stop-opacity="0.54"/>
        <stop offset="100%" stop-color="#4CC9D6" stop-opacity="0.38"/>
      </linearGradient>
      <!-- Sweeping iridescent Surabaya silk aurora ribbons behind medallion -->
      <linearGradient id="midRibbonA" x1="0%" y1="100%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#E67B47" stop-opacity="0"/>
        <stop offset="22%" stop-color="#F2A822" stop-opacity="0.42"/>
        <stop offset="52%" stop-color="#78CF34" stop-opacity="0.36"/>
        <stop offset="80%" stop-color="#1AA4B8" stop-opacity="0.40"/>
        <stop offset="100%" stop-color="#0E4E5A" stop-opacity="0.16"/>
      </linearGradient>
      <linearGradient id="midRibbonB" x1="0%" y1="100%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#1AA4B8" stop-opacity="0"/>
        <stop offset="30%" stop-color="#4ACBD4" stop-opacity="0.36"/>
        <stop offset="64%" stop-color="#F7C95C" stop-opacity="0.36"/>
        <stop offset="100%" stop-color="#E67B47" stop-opacity="0.22"/>
      </linearGradient>
      <linearGradient id="cloudFade" x1="0%" y1="0%" x2="0%" y2="100%">
        <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
        <stop offset="44%" stop-color="#FFFFFF" stop-opacity="0.80"/>
        <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.98"/>
      </linearGradient>
      <linearGradient id="digitSheen" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.20"/>
        <stop offset="45%" stop-color="#FFFFFF" stop-opacity="0"/>
        <stop offset="100%" stop-color="#07281E" stop-opacity="0.22"/>
      </linearGradient>
      <filter id="numShadow" x="-15%" y="-15%" width="140%" height="140%">
        <feDropShadow dx="0" dy="10" stdDeviation="11" flood-color="#0B3B2E" flood-opacity="0.28"/>
      </filter>
      <filter id="medallionShadow" x="-20%" y="-20%" width="140%" height="140%">
        <feDropShadow dx="0" dy="22" stdDeviation="24" flood-color="#0B3B2E" flood-opacity="0.30"/>
      </filter>
      <filter id="miniShadow" x="-25%" y="-25%" width="150%" height="150%">
        <feDropShadow dx="0" dy="12" stdDeviation="12" flood-color="#0B3B2E" flood-opacity="0.28"/>
      </filter>
      <filter id="softBlur" x="-20%" y="-20%" width="140%" height="140%">
        <feGaussianBlur stdDeviation="24"/>
      </filter>
      <clipPath id="heroPortalClip"><circle cx="{mx}" cy="{my}" r="{mr}"/></clipPath>
      {"".join(clip_defs)}
    </defs>

    <rect x="0" y="0" width="1240" height="1754" fill="url(#sunGlow)"/>
    <rect x="0" y="0" width="1240" height="1754" fill="url(#portalGlow)"/>

    <!-- SINUOUS MELIKUK-LIKUK TOP MULTI-HUE SILK RIBBONS -->
    <path d="M470 -10 C595 72 715 -14 875 56 C1015 118 1130 68 1260 112 L1260 -10 Z" fill="url(#topWaveC)"/>
    <path d="M540 -10 C670 62 790 6 945 70 C1070 122 1165 50 1260 76 L1260 -10 Z" fill="url(#topWaveB)"/>
    <path d="M640 -10 C755 58 885 16 1020 58 C1115 88 1190 36 1260 44 L1260 -10 Z" fill="url(#topWaveA)"/>
    <!-- Delicate golden-white sinuous accent curves tracing top-right -->
    <path d="M510 6 C660 84 800 10 960 76 C1085 128 1175 72 1255 96" fill="none" stroke="rgba(255,255,255,0.65)" stroke-width="2.4"/>
    <path d="M620 0 C760 66 895 24 1035 66 C1130 94 1195 52 1255 62" fill="none" stroke="rgba(247,201,92,0.55)" stroke-width="2"/>

    <g fill="none" stroke="#1AA4B8" opacity="0.14" stroke-width="1.4">
      <circle cx="1185" cy="145" r="145"/>
      <circle cx="1185" cy="145" r="215"/>
      <circle cx="1185" cy="145" r="285" stroke-dasharray="6 9"/>
    </g>

    <!-- 31-Kecamatan Surabaya GeoJSON Map -->
    <g opacity="0.95">
      {map_paths}
      {"".join(map_links)}
    </g>

    <!-- SINUOUS MELIKUK-LIKUK MULTI-TONE SILK RIBBONS SWEEPING BEHIND MEDALLION -->
    <path d="M-40 1265 C180 1125 360 1220 595 1065 C845 900 1020 820 1280 545 L1280 655 C1030 895 835 995 605 1135 C370 1280 175 1195 -40 1320 Z" fill="url(#midRibbonA)"/>
    <path d="M-40 1315 C215 1175 415 1255 660 1095 C895 940 1065 865 1280 630 L1280 725 C1050 935 875 1035 645 1165 C405 1300 205 1245 -40 1365 Z" fill="url(#midRibbonB)"/>
    <path d="M120 1210 C320 1135 510 1175 735 1015 C945 865 1095 795 1280 515" fill="none" stroke="#FFFFFF" stroke-width="3.2" opacity="0.68"/>
    <path d="M40 1295 C265 1185 455 1240 695 1075 C925 915 1095 855 1280 605" fill="none" stroke="#F2A822" stroke-width="2.2" opacity="0.45"/>

    <!-- Soft airy mist behind team row -->
    <ellipse cx="210" cy="1270" rx="280" ry="125" fill="#FFFFFF" opacity="0.76" filter="url(#softBlur)"/>
    <ellipse cx="640" cy="1310" rx="370" ry="140" fill="#FFFFFF" opacity="0.82" filter="url(#softBlur)"/>
    <ellipse cx="1080" cy="1265" rx="300" ry="130" fill="#FFFFFF" opacity="0.78" filter="url(#softBlur)"/>
    <rect x="0" y="1145" width="1240" height="390" fill="url(#cloudFade)"/>

    <!-- Vertical Photo-Masked 2 0 2 6 -->
    {"".join(digit_groups)}

    <!-- Center-Right Hero Circular Portal Medallion & Multi-Hue Concentric Arcs -->
    <g>
      <circle cx="{mx}" cy="{my}" r="{mr + 74}" fill="none" stroke="rgba(26,164,184,0.26)" stroke-width="1.8"/>
      <path d="{arc_thin_l}" fill="none" stroke="rgba(120,207,52,0.52)" stroke-width="3.4" stroke-linecap="round"/>

      <path d="{arc_forest}" fill="none" stroke="#08342C" stroke-width="22" stroke-linecap="butt"/>
      <path d="{arc_turq}" fill="none" stroke="#1AA4B8" stroke-width="22" stroke-linecap="butt"/>
      <path d="{arc_gold}" fill="none" stroke="#F2A822" stroke-width="12" stroke-linecap="round"/>
      <path d="{arc_lime}" fill="none" stroke="#78CF34" stroke-width="13" stroke-linecap="round"/>
      <path d="{arc_coral}" fill="none" stroke="#E67B47" stroke-width="10" stroke-linecap="round"/>

      <!-- Dotted IoT telemetry arc sweeping upper-right -->
      <path d="M1052 572 Q1125 508 1244 494" fill="none" stroke="#0C6B78" stroke-width="2.4" stroke-dasharray="4 7" opacity="0.82"/>
      <circle cx="1052" cy="572" r="11.5" fill="#FFFFFF" stroke="#08342C" stroke-width="3.2"/>
      <circle cx="1052" cy="572" r="4.5" fill="#F2A822"/>

      <g transform="translate(1152, 505)" filter="url(#miniShadow)">
        <circle cx="0" cy="0" r="28" fill="#FFFFFF" stroke="#1AA4B8" stroke-width="2.6"/>
        <circle cx="0" cy="0" r="22" fill="#EAF9F8"/>
        <path d="M-13 -3 A17 17 0 0 1 13 -3" fill="none" stroke="#08342C" stroke-width="2.8" stroke-linecap="round"/>
        <path d="M-8.5 2.5 A11 11 0 0 1 8.5 2.5" fill="none" stroke="#1AA4B8" stroke-width="2.8" stroke-linecap="round"/>
        <path d="M-4.5 7 A6 6 0 0 1 4.5 7" fill="none" stroke="#78CF34" stroke-width="2.6" stroke-linecap="round"/>
        <circle cx="0" cy="11.5" r="3.4" fill="#08342C"/>
        <circle cx="15" cy="-15" r="4.8" fill="#F2A822" stroke="#FFFFFF" stroke-width="1.8"/>
      </g>

      <!-- Main Hero Circular Portal (TPA Benowo Horizon) -->
      <g filter="url(#medallionShadow)">
        <circle cx="{mx}" cy="{my}" r="{mr + 12}" fill="#FFFFFF"/>
        <g clip-path="url(#heroPortalClip)">
          <image href="{tpa_u}" x="{mx - mr - 95}" y="{my - mr - 12}" width="{(mr * 2) + 190}" height="{(mr * 2) + 120}" preserveAspectRatio="xMidYMin slice"/>
          <radialGradient id="vignette" cx="50%" cy="44%" r="56%">
            <stop offset="68%" stop-color="#08342C" stop-opacity="0"/>
            <stop offset="100%" stop-color="#08342C" stop-opacity="0.34"/>
          </radialGradient>
          <circle cx="{mx}" cy="{my}" r="{mr}" fill="url(#vignette)"/>
        </g>
        <circle cx="{mx}" cy="{my}" r="{mr}" fill="none" stroke="rgba(8,52,44,0.14)" stroke-width="2"/>
      </g>

      <!-- Heroic 3D SIGAP DLH Surabaya Garbage Truck breaking out of circular portal -->
      <g filter="url(#medallionShadow)">
        <path d="M505 1020 Q675 1080 965 982" fill="none" stroke="rgba(26,164,184,0.38)" stroke-width="10" stroke-linecap="round"/>
        <path d="M472 1044 Q665 1106 992 998" fill="none" stroke="rgba(247,201,92,0.62)" stroke-width="5" stroke-linecap="round"/>
        <image href="{truck_u}" x="422" y="684" width="648" height="442" preserveAspectRatio="xMidYMid meet"/>
      </g>
    </g>

    <!-- SINUOUS MELIKUK-LIKUK MULTI-HUE BOTTOM WAVE BAND -->
    <g>
      <defs>
        <linearGradient id="wGold" x1="0%" y1="0%" x2="100%" y2="0%">
          <stop offset="0%" stop-color="#F7C95C"/>
          <stop offset="35%" stop-color="#9BE357"/>
          <stop offset="72%" stop-color="#35C2CA"/>
          <stop offset="100%" stop-color="#1E8FA8"/>
        </linearGradient>
        <linearGradient id="wTurq" x1="0%" y1="0%" x2="100%" y2="0%">
          <stop offset="0%" stop-color="#22A884"/>
          <stop offset="48%" stop-color="#158894"/>
          <stop offset="100%" stop-color="#125F74"/>
        </linearGradient>
        <linearGradient id="wDeep" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="#0B4440"/>
          <stop offset="52%" stop-color="#08322E"/>
          <stop offset="100%" stop-color="#051E22"/>
        </linearGradient>
        <clipPath id="deepWaveClip">
          <path d="M0 1538 C165 1478 320 1568 515 1546 C715 1524 855 1586 1055 1536 C1145 1514 1195 1502 1240 1512 L1240 1754 L0 1754 Z"/>
        </clipPath>
      </defs>

      <!-- Layer 1: Sinuous Warm Gold -> Lime -> Turquoise ribbon -->
      <path d="M0 1498 C175 1435 335 1538 535 1492 C735 1446 910 1538 1105 1468 C1168 1446 1210 1442 1240 1450 L1240 1754 L0 1754 Z" fill="url(#wGold)"/>
      <!-- Layer 2: Sinuous Emerald -> Coastal Turquoise wave -->
      <path d="M0 1518 C170 1458 328 1554 525 1522 C725 1490 880 1566 1075 1506 C1155 1482 1205 1476 1240 1484 L1240 1754 L0 1754 Z" fill="url(#wTurq)"/>
      <!-- Layer 3: Sinuous Deep Forest Teal wave -->
      <path d="M0 1538 C165 1478 320 1568 515 1546 C715 1524 855 1586 1055 1536 C1145 1514 1195 1502 1240 1512 L1240 1754 L0 1754 Z" fill="url(#wDeep)"/>
      <!-- Crisp luminous golden-mint sinuous crest thread -->
      <path d="M0 1540 C165 1480 320 1570 515 1548 C715 1526 855 1588 1055 1538 C1145 1516 1195 1504 1240 1514" fill="none" stroke="rgba(247,201,92,0.52)" stroke-width="2.4"/>

      <!-- Translucent Surabaya Landmark Silhouettes inside sinuous deep wave -->
      <g clip-path="url(#deepWaveClip)">
        <g transform="translate(424, 1552) scale(1.06)">
          {sura_baya_silhouette("rgba(155,238,214,0.22)")}
        </g>
        <g transform="translate(572, 1560) scale(0.92)">
          {tugu_pahlawan_silhouette("rgba(155,238,214,0.16)")}
        </g>
        <g transform="translate(710, 1558) scale(1.12)">
          {suramadu_silhouette("rgba(155,238,214,0.15)")}
        </g>
      </g>
    </g>
  </svg>

  <div class="hero-copy">
    <div class="kicker"><span class="kicker-dot"></span>SMART CITY 2026 · PROPOSAL PROYEK</div>
    <div class="brand-row">
      <div class="brand-mark"><img src="{logo_u}" alt="Logo SIGAP Sampah"/></div>
      <div class="brand-sep"></div>
      <div class="brand-its"><img src="{its_u}" alt="Logo ITS"/></div>
    </div>
    <h1 class="title">SIGAP <span>Sampah</span></h1>
    <p class="subtitle">Sistem Pemantauan Tonase dan<br>Peringatan Dini Kapasitas TPA Benowo<br>Berbasis IoT Hibrida di Kota Surabaya</p>
    <div class="pillar"><span class="pillar-bar"></span>Pilar Smart Environment · Kota Surabaya</div>
  </div>

  <div class="team-section">
    <div class="team-head">
      <div class="team-title">Kelompok 7</div>
      <div class="team-inst">Institut Teknologi Sepuluh Nopember</div>
    </div>
    <div class="team-grid">{team_html}</div>
  </div>

  <div class="foot-left">
    <div class="foot-left-top">SIGAP SAMPAH · SMART CITY 2026</div>
    <div class="foot-left-sub">Departemen Teknologi Informasi · FTEIC ITS</div>
  </div>
  <div class="foot-pill">
    <img src="{its_u}" alt="Logo ITS"/>
    <div class="pill-sep"></div>
    <div class="pill-txt">
      <div class="pill-main">ITS Surabaya · Kelompok 7</div>
      <div class="pill-sub">Departemen Teknologi Informasi</div>
    </div>
  </div>

</div>
</body></html>"""


def build_header_html() -> str:
    """Header full-bleed 2480x224 px (21.0 x 1.90 cm @ 300 DPI) dengan gelombang melikuk multi-warna."""
    logo_u = png_uri(FRONT / "logo.png")
    its_u = png_uri(HERE / "logo-its.png")
    return f"""<!DOCTYPE html>
<html lang="id"><head><meta charset="utf-8">{OUTFIT_LINK}
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  html, body {{
    width: 1240px; height: 112px; overflow: hidden;
    background: transparent; font-family: 'Outfit', sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
  .wrap {{ position: relative; width: 1240px; height: 112px; overflow: hidden; }}
  svg.bg {{ position: absolute; left: 0; top: 0; width: 1240px; height: 112px; display: block; }}
  .left {{
    position: absolute; left: 130px; top: 20px; height: 58px;
    display: flex; align-items: center; gap: 13px;
  }}
  .left img {{ width: 52px; height: 52px; object-fit: contain; }}
  .brand {{
    font-size: 22.5px; font-weight: 800; color: #08342C; letter-spacing: -0.02em; line-height: 1.1;
  }}
  .brand span {{ color: #15805C; }}
  .sub {{
    margin-top: 2px; font-size: 12.2px; font-weight: 500; color: #4A6A62; letter-spacing: 0.005em;
  }}
  .right-label {{
    position: absolute; right: 124px; top: 27px;
    font-size: 12px; font-weight: 700; letter-spacing: 0.20em;
    color: #F2FDF8; text-transform: uppercase;
  }}
  .badge {{
    position: absolute; right: 54px; top: 12px;
    width: 52px; height: 52px; border-radius: 0;
    background: transparent;
    border: 0;
    box-shadow: none;
    display: flex; align-items: center; justify-content: center; padding: 0;
  }}
  .badge img {{
    width: 100%; height: 100%; object-fit: contain; display: block;
    filter: drop-shadow(0 3px 8px rgba(2, 16, 14, 0.52));
  }}
</style></head>
<body>
<div class="wrap">
  <svg class="bg" viewBox="0 0 1240 112" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <linearGradient id="hGold" x1="0%" y1="0%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#F7C95C" stop-opacity="0.34"/>
        <stop offset="42%" stop-color="#9BE357" stop-opacity="0.72"/>
        <stop offset="100%" stop-color="#4CC9D6" stop-opacity="0.82"/>
      </linearGradient>
      <linearGradient id="hTurq" x1="0%" y1="0%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#78CF34" stop-opacity="0.82"/>
        <stop offset="48%" stop-color="#1AA4B8"/>
        <stop offset="100%" stop-color="#106978"/>
      </linearGradient>
      <linearGradient id="hDeep" x1="0%" y1="0%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#136A58"/>
        <stop offset="52%" stop-color="#0B4742"/>
        <stop offset="100%" stop-color="#06282B"/>
      </linearGradient>
      <linearGradient id="seamLine" x1="0%" y1="0%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#4CC9D6" stop-opacity="0.25"/>
        <stop offset="22%" stop-color="#78CF34" stop-opacity="0.75"/>
        <stop offset="55%" stop-color="#1AA4B8" stop-opacity="0.85"/>
        <stop offset="82%" stop-color="#F2A822" stop-opacity="0.75"/>
        <stop offset="100%" stop-color="#08342C" stop-opacity="0.25"/>
      </linearGradient>
    </defs>

    <!-- SINUOUS MELIKUK-LIKUK MULTI-TONE HEADER WAVE RIBBONS -->
    <path d="M510 0 L1240 0 L1240 94 C1120 100 1020 68 905 84 C795 98 690 42 585 20 C550 12 530 4 510 0 Z" fill="url(#hGold)"/>
    <path d="M610 0 L1240 0 L1240 84 C1130 92 1035 58 920 72 C815 84 725 32 610 0 Z" fill="url(#hTurq)"/>
    <path d="M705 0 L1240 0 L1240 74 C1138 80 1052 48 940 60 C845 70 778 24 705 0 Z" fill="url(#hDeep)"/>
    <!-- Delicate luminous golden-mint sinuous highlight curve -->
    <path d="M730 0 C802 28 860 66 948 56 C1054 44 1140 74 1240 68" fill="none" stroke="rgba(247,201,92,0.55)" stroke-width="1.6"/>

    <!-- Flowing sinuous hairline across bottom seam -->
    <path d="M0 103 C220 94 420 108 660 100 C900 92 1080 106 1240 101" fill="none" stroke="url(#seamLine)" stroke-width="1.8"/>
  </svg>

  <div class="left">
    <img src="{logo_u}" alt="SIGAP"/>
    <div>
      <div class="brand">SIGAP <span>Sampah</span></div>
      <div class="sub">Pemantauan Tonase &amp; Peringatan Dini TPA Benowo</div>
    </div>
  </div>

  <div class="right-label">PROPOSAL SMART CITY</div>
  <div class="badge"><img src="{its_u}" alt="Logo ITS"/></div>
</div>
</body></html>"""


def build_footer_html() -> str:
    """Footer full-bleed 2480x195 px (21.0 x 1.65 cm @ 300 DPI) dengan:
    - Gelombang melikuk multi-warna (Lime, Coastal Turquoise, Sunset Gold glint, Deep Forest Teal)
    - Siluet foto asli Patung Sura dan Baya
    - DAUN MELAYANG KREATIF di x = 2114 px (17.90 cm), y = 114 px untuk nomor halaman Word!
    """
    mini_waves = []
    for yy, col in [
        (54, "rgba(26,164,184,0.58)"),
        (84, "rgba(120,207,52,0.68)"),
        (114, "rgba(242,168,34,0.62)"),
        (144, "rgba(18,120,92,0.52)"),
    ]:
        mini_waves.append(
            f'<path d="M44 {yy} C64 {yy - 14} 84 {yy + 14} 104 {yy} C124 {yy - 14} 144 {yy + 14} 166 {yy}" '
            f'fill="none" stroke="{col}" stroke-width="3.4" stroke-linecap="round"/>'
        )

    return f"""<!DOCTYPE html>
<html lang="id"><head><meta charset="utf-8">{OUTFIT_LINK}
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  html, body {{
    width: 2480px; height: 195px; overflow: hidden;
    background: transparent; font-family: 'Outfit', sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
</style></head>
<body>
<svg width="2480" height="195" viewBox="0 0 2480 195" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="fGold" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#F7C95C" stop-opacity="0.48"/>
      <stop offset="38%" stop-color="#9BE357" stop-opacity="0.88"/>
      <stop offset="76%" stop-color="#48CAD2" stop-opacity="0.88"/>
      <stop offset="100%" stop-color="#1FA2B8" stop-opacity="0.92"/>
    </linearGradient>
    <linearGradient id="fTurq" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#78CF34"/>
      <stop offset="42%" stop-color="#1AA4B8"/>
      <stop offset="100%" stop-color="#11677A"/>
    </linearGradient>
    <linearGradient id="fDeep" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#125D4D"/>
      <stop offset="48%" stop-color="#0B403E"/>
      <stop offset="100%" stop-color="#06252B"/>
    </linearGradient>
    <linearGradient id="leafFill" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF"/>
      <stop offset="68%" stop-color="#F5FDF1"/>
      <stop offset="100%" stop-color="#DCF5D2"/>
    </linearGradient>
    <linearGradient id="leafRim" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#78CF34"/>
      <stop offset="55%" stop-color="#2BB594"/>
      <stop offset="100%" stop-color="#F2A822"/>
    </linearGradient>
    <clipPath id="footerDeepClip">
      <path d="M710 195 C845 96 1015 36 1215 62 C1415 88 1615 30 1855 56 C2065 78 2285 32 2480 46 L2480 195 Z"/>
    </clipPath>
    <filter id="leafFloatShadow" x="-30%" y="-30%" width="160%" height="180%">
      <feDropShadow dx="0" dy="14" stdDeviation="11" flood-color="#031518" flood-opacity="0.58"/>
    </filter>
  </defs>

  <!-- Subtle sinuous hairline on left white zone -->
  <path d="M0 24 C240 16 480 30 760 20" fill="none" stroke="#CBE9E2" stroke-width="2.2"/>

  <!-- Far-left 4 multi-hue sinuous mini wave lines -->
  {"".join(mini_waves)}

  <!-- Vertical rotated ITS 2026 -->
  <text x="198" y="106" text-anchor="middle" dominant-baseline="central"
    font-family="Outfit, sans-serif" font-weight="700" font-size="25" letter-spacing="3.5"
    fill="#4D7570" transform="rotate(-90 198 106)">ITS 2026</text>

  <!-- Left label -->
  <text x="242" y="114" dominant-baseline="central"
    font-family="Outfit, sans-serif" font-weight="700" font-size="37" letter-spacing="-0.4"
    fill="#08342C">Kelompok 7 <tspan fill="#1AA4B8" font-weight="800">·</tspan> <tspan fill="#157A54" font-weight="600">TI FTEIC</tspan></text>

  <!-- SINUOUS MELIKUK-LIKUK 3-LAYER MULTI-COLOR FOOTER WAVE -->
  <path d="M600 195 C750 84 940 8 1170 36 C1390 64 1610 4 1860 32 C2085 58 2295 8 2480 22 L2480 195 Z" fill="url(#fGold)"/>
  <path d="M655 195 C800 92 980 22 1195 50 C1405 76 1615 18 1860 44 C2075 68 2290 20 2480 34 L2480 195 Z" fill="url(#fTurq)"/>
  <path d="M710 195 C845 96 1015 36 1215 62 C1415 88 1615 30 1855 56 C2065 78 2285 32 2480 46 L2480 195 Z" fill="url(#fDeep)"/>
  <!-- Golden-mint sinuous crest highlight -->
  <path d="M716 195 C850 98 1018 38 1215 64 C1415 90 1615 32 1855 58 C2065 80 2285 34 2480 48"
    fill="none" stroke="rgba(247,201,92,0.52)" stroke-width="2.8"/>

  <!-- Translucent real-photo Patung Sura dan Baya silhouette inside deep wave -->
  <g clip-path="url(#footerDeepClip)">
    <g transform="translate(1802, 54) scale(0.78)">
      {sura_baya_silhouette("rgba(158,240,220,0.25)")}
    </g>
  </g>

  <!-- Centered white tracked label -->
  <text x="1425" y="126" text-anchor="middle" dominant-baseline="central"
    font-family="Outfit, sans-serif" font-weight="600" font-size="30" letter-spacing="5.8"
    fill="#EAF9F4">SIGAP SAMPAH · KOTA SURABAYA</text>

  <!-- CREATIVE FLOATING BOTANICAL LEAF FOR PAGE NUMBER (centered dead-on at x = 2114 px, y = 114 px!) -->
  <g>
    <!-- Hovering shadow ellipse under the sleek floating leaf (centered at x=2114, y=118) -->
    <ellipse cx="2114" cy="158" rx="46" ry="5.5" fill="#021114" opacity="0.44"/>

    <!-- Refined, Minimalist Floating Leaf for Page Number (~64% size, ZERO wind lines/embellishments) -->
    <g transform="translate(2114, 118)" filter="url(#leafFloatShadow)">
      <!-- Delicate short stem -->
      <path d="M-74 17 Q-62 12 -52 7" fill="none" stroke="#88D946" stroke-width="4" stroke-linecap="round"/>
      <!-- Canonical botanical leaf silhouette (clean bright center for dark page digit) -->
      <path d="M-56 10 C-58 -22 -24 -36 16 -32 C44 -29 62 -22 72 -30 C66 -2 52 26 14 32 C-24 38 -52 28 -56 10 Z"
            fill="url(#leafFill)" stroke="#78CF34" stroke-width="3.2" stroke-linejoin="round"/>
      <!-- Subtle lower midrib vein tucked below center so page number stays crystal clear -->
      <path d="M-48 11 Q6 20 60 -19" fill="none" stroke="rgba(26,164,184,0.20)" stroke-width="2.2" stroke-linecap="round"/>
    </g>

    <!-- Single Matching Companion Leaf (EXACT SAME leaf species/silhouette, smaller & simple!) -->
    <g transform="translate(2224, 116) scale(0.36) rotate(-8)">
      <path d="M-74 17 Q-62 12 -52 7" fill="none" stroke="#88D946" stroke-width="5.5" stroke-linecap="round"/>
      <path d="M-56 10 C-58 -22 -24 -36 16 -32 C44 -29 62 -22 72 -30 C66 -2 52 26 14 32 C-24 38 -52 28 -56 10 Z"
            fill="#88D946" opacity="0.92"/>
      <path d="M-48 11 Q6 20 60 -19" fill="none" stroke="#08342C" stroke-width="4" stroke-linecap="round" opacity="0.45"/>
    </g>
  </g>
</svg>
</body></html>"""


def build_watermark_html() -> str:
    im = Image.open(FRONT / "logo.png").convert("RGBA")
    r, g, b, a = im.split()
    mono = Image.new("RGBA", im.size, (11, 59, 46, 255))
    mono.putalpha(a)
    buf = io.BytesIO()
    mono.save(buf, format="PNG")
    mono_uri = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")

    return f"""<!DOCTYPE html>
<html lang="id"><head><meta charset="utf-8">
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  html, body {{ width: 450px; height: 450px; overflow: hidden; background: transparent; }}
  .wm {{ position: relative; width: 450px; height: 450px; display: flex; align-items: center; justify-content: center; }}
  .wm img {{ width: 348px; height: 348px; object-fit: contain; opacity: 0.045; }}
  svg {{ position: absolute; inset: 0; width: 450px; height: 450px; }}
</style></head>
<body>
<div class="wm">
  <svg viewBox="0 0 450 450" xmlns="http://www.w3.org/2000/svg">
    <circle cx="225" cy="225" r="206" fill="none" stroke="#1AA4B8" stroke-width="2" stroke-dasharray="10 8" opacity="0.042"/>
    <circle cx="225" cy="225" r="192" fill="none" stroke="#1B6B36" stroke-width="1.2" opacity="0.036"/>
  </svg>
  <img src="{mono_uri}" alt="Watermark SIGAP"/>
</div>
</body></html>"""


def render_all() -> None:
    specs = [
        ("sampul.png", build_cover_html(), 1240, 1754, 2, False),
        ("header-band.png", build_header_html(), 1240, 112, 2, True),
        ("footer-band.png", build_footer_html(), 2480, 195, 1, True),
        ("watermark.png", build_watermark_html(), 450, 450, 2, True),
    ]
    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            for filename, html, vw, vh, scale, transparent in specs:
                page = browser.new_page(viewport={"width": vw, "height": vh}, device_scale_factor=scale)
                page.set_content(html, wait_until="networkidle")
                page.evaluate("() => document.fonts.ready")
                page.wait_for_timeout(180)
                out_path = HERE / filename
                page.screenshot(path=str(out_path), omit_background=transparent)
                page.close()
                im = Image.open(out_path)
                print(f"[ok] {filename}: {im.size[0]}x{im.size[1]} ({im.mode}, {out_path.stat().st_size:,} bytes)")
        finally:
            browser.close()


if __name__ == "__main__":
    render_all()
