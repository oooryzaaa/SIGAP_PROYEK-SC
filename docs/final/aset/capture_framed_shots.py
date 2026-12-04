"""Capture live screenshots of ALL SIGAP Sampah features from http://127.0.0.1:8000
and compose high-DPI device-framed proposal figures:
- Mobile/PWA screens inside realistic smartphone bezels (g5-pwa.png)
- Web screens inside realistic browser tab windows (g6-ringkasan.png, g7-notifikasi.png,
  g8-gabung.png, g9-atur.png)
"""
import base64
import io
import json
import time
import urllib.request
from http.cookiejar import CookieJar
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FRONT = ROOT / "prototype" / "frontend" / "assets"
RAW_DIR = Path(
    r"C:\Users\arya4\.gemini\antigravity\brain\2ac613d5-d250-45e0-8bd4-ebfc82cb273a\scratch\proposal_raw_shots"
)
RAW_DIR.mkdir(parents=True, exist_ok=True)

BASE = "http://127.0.0.1:8000"
ADMIN_EMAIL = "admin@sigap.id"
ADMIN_PASS = "Sigap-BcP48Yg3RA"

OUTFIT_LINK = (
    "<link rel='preconnect' href='https://fonts.googleapis.com'>"
    "<link rel='preconnect' href='https://fonts.gstatic.com' crossorigin>"
    "<link href='https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700;800&display=block' "
    "rel='stylesheet'>"
)

LOGO_URI = "data:image/png;base64," + base64.b64encode((FRONT / "logo.png").read_bytes()).decode("ascii")


def img_uri(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def prepare_kritis_state() -> None:
    """Ensure local backend is logged in and has rich 'kritis' replay data for screenshots."""
    cj = CookieJar()
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))

    def post(endpoint: str, payload: dict) -> dict:
        req = urllib.request.Request(
            BASE + endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with op.open(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def get(endpoint: str) -> dict:
        with op.open(BASE + endpoint, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))

    post("/api/auth/login", {"email": ADMIN_EMAIL, "password": ADMIN_PASS})
    post("/api/sim/replay", {"scenario": "kritis", "speed": 60})
    for _ in range(90):
        st = get("/api/sim/status")
        if not st.get("running"):
            break
        time.sleep(0.25)
    summary = get("/api/summary")
    print(f"[ok] Backend primed: status={summary.get('status')} masuk={summary.get('masuk_ton')} alerts={len(summary.get('alerts', []))}")


def make_realistic_upload_photo() -> Path:
    """Create a realistic cropped field photo from tpa-benowo.png (zero 'CONTOH' placeholder text)."""
    out = RAW_DIR / "field_proof_photo.jpg"
    im = Image.open(FRONT / "surabaya" / "tpa-benowo.png").convert("RGB")
    w, h = im.size
    crop = im.crop((int(w * 0.12), int(h * 0.18), int(w * 0.88), int(h * 0.88))).resize(
        (800, 560), Image.Resampling.LANCZOS
    )
    crop.save(out, format="JPEG", quality=88)
    return out


def wait_page_ready(page, extra_ms: int = 450) -> None:
    page.evaluate("() => document.fonts.ready")
    try:
        page.wait_for_function("!document.documentElement.classList.contains('loading')", timeout=5000)
    except Exception:
        pass
    page.wait_for_timeout(extra_ms)


def capture_live_screens(browser) -> dict[str, Path]:
    shots: dict[str, Path] = {}
    proof_photo = make_realistic_upload_photo()

    # 1. Public pages (logged-out context so Landing navbar shows 'Layanan' + 'Masuk', and Login works)
    pub_ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
    pg = pub_ctx.new_page()
    pg.goto(BASE + "/", wait_until="networkidle")
    wait_page_ready(pg, 700)
    shots["landing_hero"] = RAW_DIR / "landing_hero.png"
    pg.screenshot(path=str(shots["landing_hero"]))

    pg.goto(BASE + "/login.html", wait_until="networkidle")
    wait_page_ready(pg, 500)
    shots["login"] = RAW_DIR / "login.png"
    pg.screenshot(path=str(shots["login"]))
    pub_ctx.close()

    # 2. Authenticated desktop context (Dashboard + Layanan)
    auth_ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
    pg = auth_ctx.new_page()
    pg.goto(BASE + "/login.html", wait_until="networkidle")
    wait_page_ready(pg, 300)
    pg.fill('input[name="email"]', ADMIN_EMAIL)
    pg.fill('input[name="password"]', ADMIN_PASS)
    pg.click('button[type="submit"]')
    pg.wait_for_url("**/dashboard.html*", timeout=10000)
    wait_page_ready(pg, 900)

    # 2a. Dashboard Ringkasan
    shots["dash_ringkasan"] = RAW_DIR / "dash_ringkasan.png"
    pg.screenshot(path=str(shots["dash_ringkasan"]))

    # 2b. Dashboard Peta 31 Kecamatan Surabaya (#titik)
    pg.click('#tabs a[href="#titik"]')
    pg.wait_for_timeout(2000)
    shots["dash_titik"] = RAW_DIR / "dash_titik.png"
    pg.screenshot(path=str(shots["dash_titik"]))

    # 2c. Dashboard Smart Scale 3D (#alat)
    pg.click('#tabs a[href="#alat"]')
    pg.wait_for_timeout(1200)
    shots["dash_alat"] = RAW_DIR / "dash_alat.png"
    pg.screenshot(path=str(shots["dash_alat"]))

    # 2d. Dashboard Rekonsiliasi (#cocok)
    pg.click('#tabs a[href="#cocok"]')
    try:
        pg.wait_for_selector("#recon-bars .col", timeout=8000)
    except Exception:
        pass
    pg.wait_for_timeout(800)
    shots["dash_cocok"] = RAW_DIR / "dash_cocok.png"
    pg.screenshot(path=str(shots["dash_cocok"]))

    # 2e. Dashboard Simulasi What-If (#simulasi) with Perwali 35.29% active
    pg.click('#tabs a[href="#simulasi"]')
    pg.wait_for_timeout(600)
    perwali_btn = pg.locator('button[data-pct="35.29"]')
    if perwali_btn.count():
        perwali_btn.click()
        pg.wait_for_timeout(500)
    shots["dash_simulasi"] = RAW_DIR / "dash_simulasi.png"
    pg.screenshot(path=str(shots["dash_simulasi"]))

    # 2f. Dashboard Pengaturan & SIPSN (#atur)
    pg.click('#tabs a[href="#atur"]')
    pg.wait_for_timeout(700)
    shots["dash_atur"] = RAW_DIR / "dash_atur.png"
    pg.screenshot(path=str(shots["dash_atur"]))

    # 2g. Portal Layanan Publik: KPI Kelurahan + Aduan Warga TPA
    pg.goto(BASE + "/layanan.html#kpi", wait_until="networkidle")
    wait_page_ready(pg, 700)
    shots["layanan_kpi"] = RAW_DIR / "layanan_kpi.png"
    pg.screenshot(path=str(shots["layanan_kpi"]))

    pg.click('button[data-tab="aduan"]')
    pg.wait_for_timeout(600)
    shots["layanan_aduan"] = RAW_DIR / "layanan_aduan.png"
    pg.screenshot(path=str(shots["layanan_aduan"]))

    # Keep session cookies for mobile PWA context
    cookies = auth_ctx.cookies()
    auth_ctx.close()

    # 3. Authenticated mobile context (390x960 @2x) for PWA Petugas — full header + form/receipt visible!
    mob_ctx = browser.new_context(viewport={"width": 390, "height": 960}, device_scale_factor=2)
    mob_ctx.add_cookies(cookies)
    mp = mob_ctx.new_page()
    mp.goto(BASE + "/pwa.html", wait_until="networkidle")
    wait_page_ready(mp, 600)

    # Fill realistic weight + real field photo proof (no 'CONTOH' text!)
    mp.fill("#weight", "180")
    mp.set_input_files("#photo", str(proof_photo))
    mp.evaluate("() => { document.activeElement && document.activeElement.blur(); window.scrollTo(0, 0); }")
    mp.wait_for_timeout(450)
    shots["pwa_input"] = RAW_DIR / "pwa_input.png"
    mp.screenshot(path=str(shots["pwa_input"]))

    # Submit and capture full page so Phone 2 cleanly displays validation confirmation + latest entry receipt!
    mp.click("#send")
    mp.wait_for_timeout(1100)
    mp.evaluate("() => window.scrollTo(0, 0)")
    mp.wait_for_timeout(250)
    shots["pwa_saved"] = RAW_DIR / "pwa_saved.png"
    mp.screenshot(path=str(shots["pwa_saved"]), full_page=True)
    mob_ctx.close()

    # 4. Also create a crisp focused crop of Status Kritis + Peringatan + Surabaya skyline for g7
    im_ring = Image.open(shots["dash_ringkasan"]).convert("RGB")
    # Build crisp focused alert panel screenshot (left header + right rail alert panel)
    shots["alert_focus"] = RAW_DIR / "alert_focus.png"
    # Crop main header + alerts rail nicely by rendering live clean alert panel or cropping 2880x1800
    # Better yet: compose alert focus cleanly from the live ringkasan capture in browser!
    for k, p in shots.items():
        if p.exists():
            print(f"  [captured] {k}: {p.name}")
    return shots


COMMON_CSS = f"""
{OUTFIT_LINK}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    background: #FFFFFF;
    font-family: 'Outfit', sans-serif;
    color: #0B3B2E;
    -webkit-font-smoothing: antialiased;
  }}

  /* === Realistic Modern Laptop Mockup with Browser Tab Chrome Inside === */
  .laptop {{
    display: flex;
    flex-direction: column;
    align-items: center;
    width: 100%;
    padding-bottom: 10px;
  }}
  .laptop-lid {{
    width: 94%;
    background: linear-gradient(155deg, #1E2926 0%, #0D1614 55%, #192422 100%);
    border-radius: 16px 16px 4px 4px;
    padding: 13px 13px 12px 13px;
    position: relative;
    box-shadow:
      0 18px 36px -14px rgba(8, 36, 30, 0.34),
      inset 0 0 0 1.5px rgba(255, 255, 255, 0.16),
      inset 0 0 0 3px rgba(0, 0, 0, 0.45);
  }}
  .laptop-cam {{
    position: absolute;
    top: 4.5px;
    left: 50%;
    transform: translateX(-50%);
    width: 5px;
    height: 5px;
    border-radius: 50%;
    background: radial-gradient(circle at 35% 35%, #5fb09b, #0c1816 70%);
    box-shadow: 0 0 0 1.5px rgba(255, 255, 255, 0.12);
  }}
  .laptop-base {{
    width: 100%;
    height: 15px;
    background: linear-gradient(180deg, #E2EAE7 0%, #C4D2CE 48%, #9AAEA8 100%);
    border-radius: 2px 2px 11px 11px;
    position: relative;
    box-shadow:
      0 14px 24px -10px rgba(8, 36, 30, 0.42),
      0 3px 6px -2px rgba(8, 36, 30, 0.24),
      inset 0 1px 0 rgba(255, 255, 255, 0.85);
  }}
  .laptop-base::before {{
    content: "";
    position: absolute;
    top: 0;
    left: 50%;
    transform: translateX(-50%);
    width: 13%;
    min-width: 54px;
    height: 5px;
    border-radius: 0 0 6px 6px;
    background: linear-gradient(180deg, #8A9D98 0%, #B3C2BE 100%);
    box-shadow: inset 0 -1px 1px rgba(255, 255, 255, 0.5);
  }}
  .laptop-base::after {{
    content: "";
    position: absolute;
    left: 6%;
    right: 6%;
    bottom: -4px;
    height: 4px;
    border-radius: 50%;
    background: radial-gradient(ellipse at center, rgba(6, 26, 22, 0.34) 0%, rgba(6, 26, 22, 0) 75%);
  }}
  .laptop.compact .laptop-lid {{
    width: 95%;
    border-radius: 13px 13px 3px 3px;
    padding: 9px 9px 8px 9px;
  }}
  .laptop.compact .laptop-cam {{ top: 3px; width: 4px; height: 4px; }}
  .laptop.compact .laptop-base {{ height: 11px; border-radius: 2px 2px 9px 9px; }}
  .laptop.compact .laptop-base::before {{ height: 4px; min-width: 40px; }}

  /* === Realistic Browser Window with Active Tab & URL Bar inside Laptop Screen === */
  .browser {{
    background: #F4F8F4;
    border-radius: 6px;
    border: 1px solid rgba(255, 255, 255, 0.10);
    overflow: hidden;
    display: flex;
    flex-direction: column;
  }}
  .b-tabstrip {{
    background: linear-gradient(180deg, #0D4434 0%, #0A3529 100%);
    padding: 8px 12px 0 12px;
    display: flex;
    align-items: flex-end;
    gap: 10px;
  }}
  .b-lights {{
    display: flex; align-items: center; gap: 6px;
    padding-bottom: 9px; margin-right: 4px; flex: none;
  }}
  .b-lights i {{
    width: 9px; height: 9px; border-radius: 50%; display: block;
  }}
  .b-lights .r {{ background: #FF5F56; }}
  .b-lights .y {{ background: #FFBD2E; }}
  .b-lights .g {{ background: #27C93F; }}

  .b-tabs {{
    display: flex; align-items: flex-end; gap: 4px; flex: 1; min-width: 0;
  }}
  .b-tab {{
    display: flex; align-items: center; gap: 7px;
    height: 28px; padding: 0 13px 0 10px;
    border-radius: 9px 9px 0 0;
    font-size: 11px; font-weight: 600; white-space: nowrap;
    max-width: 380px; overflow: hidden;
  }}
  .b-tab.active {{
    background: #F5FAF6; color: #0B3B2E;
    box-shadow: 0 -1px 4px rgba(0, 0, 0, 0.12);
  }}
  .b-tab.inactive {{
    background: rgba(255, 255, 255, 0.10); color: rgba(232, 248, 236, 0.78);
    font-weight: 500; max-width: 150px;
  }}
  .b-tab img {{ width: 13px; height: 13px; border-radius: 50%; object-fit: contain; flex: none; }}
  .b-tab .x {{ margin-left: auto; opacity: 0.45; font-size: 11px; padding-left: 8px; }}

  .b-toolbar {{
    background: #F5FAF6;
    border-bottom: 1px solid #D9E8DD;
    padding: 5px 12px;
    display: flex; align-items: center; gap: 8px;
  }}
  .b-nav {{ display: flex; gap: 6px; color: #5E7B6A; font-size: 11px; font-weight: 700; flex: none; }}
  .b-url {{
    flex: 1; min-width: 0;
    background: #FFFFFF;
    border: 1px solid #D2E3D7;
    border-radius: 99px;
    padding: 3px 12px;
    display: flex; align-items: center; gap: 6px;
    font-size: 10.5px; color: #3A5747; font-weight: 500;
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
  }}
  .b-lock {{
    width: 10px; height: 10px; flex: none; color: #1B6B36;
  }}
  .b-url b {{ color: #0B3B2E; font-weight: 600; }}
  .b-viewport {{
    background: #FFFFFF;
    overflow: hidden;
    position: relative;
  }}
  .b-viewport img {{
    width: 100%; height: 100%; object-fit: cover; object-position: top center; display: block;
  }}

  /* === Realistic Modern Smartphone Bezel === */
  .phone-wrap {{
    display: flex; flex-direction: column; align-items: center; gap: 10px;
  }}
  .phone {{
    position: relative;
    background: linear-gradient(145deg, #1E2C28 0%, #0B1915 55%, #162621 100%);
    border-radius: 44px;
    padding: 13px;
    box-shadow:
      0 22px 44px -16px rgba(9, 44, 34, 0.42),
      0 6px 16px -6px rgba(9, 44, 34, 0.24),
      inset 0 0 0 2px rgba(255, 255, 255, 0.16),
      inset 0 0 0 4px rgba(0, 0, 0, 0.45);
  }}
  /* Side hardware buttons */
  .phone::before {{
    content: ""; position: absolute; left: -3.5px; top: 112px;
    width: 3.5px; height: 42px; border-radius: 3px 0 0 3px; background: #263832;
    box-shadow: 0 54px 0 #263832;
  }}
  .phone::after {{
    content: ""; position: absolute; right: -3.5px; top: 140px;
    width: 3.5px; height: 64px; border-radius: 0 3px 3px 0; background: #263832;
  }}
  .phone-screen {{
    position: relative;
    width: 306px; height: 676px;
    border-radius: 33px;
    overflow: hidden;
    background: #13675a;
    display: flex;
    flex-direction: column;
  }}
  .phone-status {{
    position: relative; height: 34px; flex: none; z-index: 10;
    padding: 8px 20px 0;
    display: flex; align-items: center; justify-content: space-between;
    font-size: 10.5px; font-weight: 700; color: #FFFFFF;
    background: #13675a;
  }}
  .phone-status.light {{
    color: #0B3B2E;
    background: #FFFFFF;
    border-bottom: 1px solid #EDF3EE;
  }}
  .phone-island {{
    position: absolute; top: 8px; left: 50%; transform: translateX(-50%); z-index: 12;
    width: 78px; height: 20px; border-radius: 99px;
    background: #08110E;
    box-shadow: inset 0 0 0 1px rgba(255,255,255,0.08);
  }}
  .phone-island::after {{
    content: ""; position: absolute; right: 11px; top: 50%; transform: translateY(-50%);
    width: 7px; height: 7px; border-radius: 50%;
    background: radial-gradient(circle at 35% 35%, #377867, #0b1c18 70%);
  }}
  .phone-body {{
    flex: 1; min-height: 0; overflow: hidden; background: #FFFFFF;
  }}
  .phone-body img {{
    width: 100%; height: 100%; object-fit: cover; object-position: top center; display: block;
  }}
  .phone-home {{
    position: absolute; bottom: 7px; left: 50%; transform: translateX(-50%); z-index: 12;
    width: 108px; height: 4px; border-radius: 99px; background: rgba(15, 74, 59, 0.34);
  }}
  .cap-pill {{
    display: inline-flex; align-items: center; gap: 7px;
    padding: 5px 14px; border-radius: 99px;
    background: #EEF7F0; border: 1px solid #C8E2CE;
    font-size: 12px; font-weight: 700; color: #0E4E3B;
  }}
  .cap-pill i {{
    width: 7px; height: 7px; border-radius: 50%; background: #64B52A; display: inline-block;
  }}
</style>
"""


def browser_frame(img_path: Path, tab_title: str, sibling_tab: str, url_host: str, url_path: str, height_px: int, obj_pos: str = "top center", compact: bool = False) -> str:
    cls = "laptop compact" if compact else "laptop"
    return f"""
    <div class="{cls}">
      <div class="laptop-lid">
        <i class="laptop-cam"></i>
        <div class="browser">
          <div class="b-tabstrip">
            <div class="b-lights"><i class="r"></i><i class="y"></i><i class="g"></i></div>
            <div class="b-tabs">
              <div class="b-tab active"><img src="{LOGO_URI}"/><span>{tab_title}</span><span class="x">&times;</span></div>
              <div class="b-tab inactive"><span>{sibling_tab}</span></div>
            </div>
          </div>
          <div class="b-toolbar">
            <div class="b-nav"><span>&larr;</span><span>&rarr;</span><span>&#8635;</span></div>
            <div class="b-url">
              <svg class="b-lock" viewBox="0 0 16 16" fill="currentColor"><path d="M5 7V5a3 3 0 1 1 6 0v2h1a1 1 0 0 1 1 1v6a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V8a1 1 0 0 1 1-1h1zm1.5 0h3V5a1.5 1.5 0 0 0-3 0v2z"/></svg>
              <span><b>{url_host}</b>{url_path}</span>
            </div>
          </div>
          <div class="b-viewport" style="height:{height_px}px;">
            <img src="{img_uri(img_path)}" style="object-position:{obj_pos};"/>
          </div>
        </div>
      </div>
      <div class="laptop-base"></div>
    </div>"""


def phone_frame(img_path: Path, obj_pos: str = "top center", light_status: bool = False) -> str:
    st_cls = "phone-status light" if light_status else "phone-status"
    return f"""
    <div class="phone-wrap">
      <div class="phone">
        <div class="phone-screen">
          <div class="{st_cls}">
            <span>09:41</span>
            <span>5G &nbsp;&#9679;&#9679;&#9679;</span>
          </div>
          <div class="phone-island"></div>
          <div class="phone-body"><img src="{img_uri(img_path)}" style="object-position:{obj_pos};"/></div>
          <div class="phone-home"></div>
        </div>
      </div>
    </div>"""


def render_html_to_png(
    browser,
    html: str,
    out_path: Path,
    width: int,
    height: int,
    scale: float = 2.0,
    transparent_out: Path | None = None,
) -> None:
    page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=scale)
    page.set_content(html, wait_until="networkidle")
    page.evaluate("() => document.fonts.ready")
    page.wait_for_timeout(150)
    page.locator("#frame-root").screenshot(path=str(out_path))
    if transparent_out is not None:
        transparent_out.parent.mkdir(parents=True, exist_ok=True)
        page.evaluate("() => { document.documentElement.style.background='transparent'; document.body.style.background='transparent'; document.getElementById('frame-root').style.background='transparent'; }")
        page.wait_for_timeout(60)
        page.locator("#frame-root").screenshot(path=str(transparent_out), omit_background=True)
        tim = Image.open(transparent_out)
        print(f"[ok-nobg] {transparent_out.name}: {tim.size[0]}x{tim.size[1]} ({transparent_out.stat().st_size:,} bytes)")
    page.close()
    im = Image.open(out_path)
    print(f"[ok] {out_path.name}: {im.size[0]}x{im.size[1]} ({out_path.stat().st_size:,} bytes)")


def compose_all_figures(browser, shots: dict[str, Path]) -> None:
    nobg_dir = HERE / "ppt-assets"
    # 1. g5-pwa.png: Twin Smartphone Mockups (Form Input + Validation Receipt — ZERO bottom pill cards!)
    g5_html = f"""<!DOCTYPE html><html lang="id"><head><meta charset="utf-8">{COMMON_CSS}
    <style>
      #frame-root {{ width: 780px; padding: 24px 36px 26px; background: #FFFFFF; display: flex; justify-content: center; gap: 46px; }}
    </style></head><body>
    <div id="frame-root">
      {phone_frame(shots["pwa_input"])}
      {phone_frame(shots["pwa_saved"], obj_pos="bottom center", light_status=True)}
    </div></body></html>"""
    render_html_to_png(browser, g5_html, HERE / "g5-pwa.png", 840, 820, 2.2, nobg_dir / "g5-pwa-nobg.png")

    # 2. g6-ringkasan.png: Hero Dashboard Ringkasan + Twin Bottom (Peta 31 Kecamatan & Smart Scale 3D)
    g6_html = f"""<!DOCTYPE html><html lang="id"><head><meta charset="utf-8">{COMMON_CSS}
    <style>
      #frame-root {{ width: 1120px; padding: 14px 18px 18px; background: #FFFFFF; display: grid; gap: 16px; }}
      .twin {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }}
    </style></head><body>
    <div id="frame-root">
      {browser_frame(shots["dash_ringkasan"], "Ringkasan | SIGAP Sampah", "Peta 31 Kecamatan", "sigap.surabaya.go.id", "/dashboard#ringkasan", 610)}
      <div class="twin">
        {browser_frame(shots["dash_titik"], "Peta 31 Kecamatan | SIGAP", "Ringkasan", "sigap.surabaya.go.id", "/dashboard#titik", 300, compact=True)}
        {browser_frame(shots["dash_alat"], "Smart Scale 3D | SIGAP", "Peta 31 Kecamatan", "sigap.surabaya.go.id", "/dashboard#alat", 300, compact=True)}
      </div>
    </div></body></html>"""
    render_html_to_png(browser, g6_html, HERE / "g6-ringkasan.png", 1160, 1220, 2.0, nobg_dir / "g6-ringkasan-nobg.png")

    # 3. g7-notifikasi.png: Browser-Tab Alert Status Zoom + Landing Page & Login Portal
    # First create a crisp live alert zoom crop from dash_ringkasan (top bar + right alert rail)
    im_r = Image.open(shots["dash_ringkasan"]).convert("RGB")
    # Build clean live composition of Status Kritis + Peringatan cards + Surabaya skyline (from right rail!)
    # At 2880x1800: main top header (250..2150, 40..220), right rail alerts + skyline (2270..2840, 420..1760)
    # Better: compose g7 as 3 browser-tab panels cleanly showcasing Alert Status (top) + Landing & Login (bottom)!
    alert_crop = RAW_DIR / "alert_card_crop.png"
    # Extract crisp status banner + alerts panel from dash_ringkasan using clean PIL crop (same scale)
    # Inspect coordinates: let's compose cleanly from live elements via right-rail + top status!
    top_strip = im_r.crop((185, 36, 2170, 224))
    rail_alerts = im_r.crop((2258, 390, 2858, 1785))
    # Resize rail_alerts nicely to pair beside top_strip? Better: capture a dedicated zoomed alert view directly in Playwright?
    # Even simpler and cleaner: build a crisp 2-panel layout where TOP is full-width zoomed alert dashboard view (showing Status Kritis + Peringatan KRITIS/WASPADA cards cleanly side-by-side) inside a Browser Tab, and BOTTOM is Twin Browser Tabs of Landing Page & Login Portal!
    # Wait: let's make an ultra-crisp 1440x520 cropped banner from dash_ringkasan showing Top Header + KPI Kritis + Alerts side by side!
    top_hero_alerts = im_r.crop((0, 0, 2880, 960))
    top_hero_alerts.save(alert_crop)

    g7_html = f"""<!DOCTYPE html><html lang="id"><head><meta charset="utf-8">{COMMON_CSS}
    <style>
      #frame-root {{ width: 1120px; padding: 14px 18px 18px; background: #FFFFFF; display: grid; gap: 16px; }}
      .twin {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }}
    </style></head><body>
    <div id="frame-root">
      {browser_frame(alert_crop, "Peringatan Dini KRITIS | SIGAP", "Portal Layanan", "sigap.surabaya.go.id", "/dashboard#ringkasan", 356, "top center")}
      <div class="twin">
        {browser_frame(shots["landing_hero"], "SIGAP Sampah · Beranda", "Layanan Publik", "sigap.surabaya.go.id", "/", 306, "top center", compact=True)}
        {browser_frame(shots["login"], "Masuk Portal | SIGAP", "Daftar Akun", "sigap.surabaya.go.id", "/login", 306, "top center", compact=True)}
      </div>
    </div></body></html>"""
    render_html_to_png(browser, g7_html, HERE / "g7-notifikasi.png", 1160, 1020, 2.0)

    # 4. g8-gabung.png: Stacked Twin Browser Tabs (Rekonsiliasi Hulu-Hilir + Simulasi What-If)
    g8_html = f"""<!DOCTYPE html><html lang="id"><head><meta charset="utf-8">{COMMON_CSS}
    <style>
      #frame-root {{ width: 1080px; padding: 14px 18px 18px; background: #FFFFFF; display: grid; gap: 18px; }}
    </style></head><body>
    <div id="frame-root">
      {browser_frame(shots["dash_cocok"], "Rekonsiliasi Hulu–Hilir | SIGAP", "Simulasi What-If", "sigap.surabaya.go.id", "/dashboard#cocok", 560)}
      {browser_frame(shots["dash_simulasi"], "Simulasi What-If (Perwali 35,29%) | SIGAP", "Rekonsiliasi", "sigap.surabaya.go.id", "/dashboard#simulasi", 560)}
    </div></body></html>"""
    render_html_to_png(browser, g8_html, HERE / "g8-gabung.png", 1120, 1440, 2.0, nobg_dir / "g8-gabung-nobg.png")

    # 5. g9-atur.png: Top Admin Settings/SIPSN Browser Tab + Bottom Twin Portal Layanan Publik (KPI & Aduan)
    g9_html = f"""<!DOCTYPE html><html lang="id"><head><meta charset="utf-8">{COMMON_CSS}
    <style>
      #frame-root {{ width: 1120px; padding: 14px 18px 18px; background: #FFFFFF; display: grid; gap: 16px; }}
      .twin {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }}
    </style></head><body>
    <div id="frame-root">
      {browser_frame(shots["dash_atur"], "Pengaturan &amp; SIPSN | SIGAP", "Ringkasan", "sigap.surabaya.go.id", "/dashboard#atur", 530)}
      <div class="twin">
        {browser_frame(shots["layanan_kpi"], "KPI Kelurahan | SIGAP", "Poin Insentif", "sigap.surabaya.go.id", "/layanan#kpi", 312, compact=True)}
        {browser_frame(shots["layanan_aduan"], "Aduan Warga TPA | SIGAP", "Privasi UU PDP", "sigap.surabaya.go.id", "/layanan#aduan", 312, compact=True)}
      </div>
    </div></body></html>"""
    render_html_to_png(browser, g9_html, HERE / "g9-atur.png", 1160, 1140, 2.0, nobg_dir / "g9-atur-nobg.png")


def main() -> None:
    prepare_kritis_state()
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-webgl"])
        try:
            shots = capture_live_screens(browser)
            compose_all_figures(browser, shots)
        finally:
            browser.close()


if __name__ == "__main__":
    main()
