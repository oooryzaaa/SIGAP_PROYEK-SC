"""Membuat aset gambar proposal (sampul, diagram, komposisi tangkapan layar).
Tangkapan layar mentah dibaca dari folder SHOTS (argumen pertama)."""
import base64
import sys
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FRONT = ROOT / "prototype" / "frontend" / "assets"


def uri(path):
    return "data:image/png;base64," + base64.b64encode(Path(path).read_bytes()).decode()


FONT = ("<link href='https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=block' "
        "rel='stylesheet'><style>*{margin:0;padding:0;box-sizing:border-box}body{font-family:Poppins,sans-serif;color:#22331f}</style>")


def silhouette(kind):
    hijab = ('<path d="M50 14c-19 0-27 15-27 32 0 16-6 25-10 31h74c-4-6-10-15-10-31 0-17-8-32-27-32z" fill="#7a9b70"/>'
             '<ellipse cx="50" cy="46" rx="15" ry="18" fill="#c9d8c2"/>') if kind == "f" else (
             '<circle cx="50" cy="42" r="19" fill="#c9d8c2"/><path d="M30 40c0-27 40-27 40 0-8-10-30-10-40 0z" fill="#7a9b70"/>')
    return (f'<svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="50" fill="#eef5e8"/>'
            f'<path d="M17 100c2-22 15-31 33-31s31 9 33 31z" fill="#7a9b70"/>{hijab}</svg>')


def cover_html():
    team = [("Arya Bisma Putra Refman", "5027241036", "C", "m"),
            ("Fika Arka Nuriyah", "5027241071", "C", "f"),
            ("Oryza Qiara Ramadhani", "5027241084", "A", "f")]
    cards = "".join(
        f"<div class=p><div class=av>{silhouette(k)}</div><b>{n}</b><span>NRP {r} · Kelas {c}</span></div>"
        for n, r, c, k in team)
    return FONT + f"""<style>
    body{{width:794px;height:1123px;overflow:hidden;position:relative;background:#fbfdf8}}
    svg{{display:block;width:100%;height:100%}}
    .bg{{position:absolute;left:0;top:0;width:794px;height:1123px}}
    .a{{position:absolute}}
    .logo{{left:60px;top:48px;display:flex;gap:14px;align-items:center}}
    .logo img{{width:62px}} .logo b{{font-size:21px;color:#1b6b36;display:block;line-height:1.2}}
    .logo span{{font-size:11px;letter-spacing:.22em;color:#5b7355}}
    h1{{left:60px;top:150px;font-size:68px;line-height:1.02;color:#0f4a3b;font-weight:800;letter-spacing:-.025em}}
    h1 em{{font-style:normal;color:#5fae20;display:block}}
    h2{{left:60px;top:312px;width:480px;font-size:20px;font-weight:500;line-height:1.45;color:#22331f}}
    .rule{{left:60px;top:296px;width:90px;height:6px;border-radius:3px;background:#96d435}}
    .photo{{right:-70px;top:420px;width:500px;height:370px;border-radius:200px 0 0 200px;overflow:hidden;
      border:12px solid #fff;box-shadow:0 0 0 10px #c6e79c,0 30px 50px -20px rgba(15,74,59,.5)}}
    .photo img{{width:100%;height:100%;object-fit:cover}}
    .cap{{right:20px;top:806px;font-size:9px;color:#5b7355}}
    .pill{{left:60px;width:218px;padding:12px 18px;border-radius:16px;background:#fff;box-shadow:0 12px 26px -16px rgba(32,92,30,.6)}}
    .pill b{{display:block;font-size:24px;color:#1b6b36;line-height:1.2}} .pill span{{font-size:11px;color:#5b7355}}
    .team{{left:40px;top:838px;width:714px;display:flex;justify-content:space-between}}
    .p{{width:230px;text-align:center}} .av{{width:82px;height:82px;margin:0 auto 8px;border-radius:50%;border:4px solid #fff;
      box-shadow:0 0 0 2px #96d435}} .p b{{display:block;font-size:12.5px;color:#0f4a3b}} .p span{{font-size:10.5px;color:#5b7355}}
    .by{{left:60px;top:806px;font-size:13px;font-weight:700;color:#1b6b36}}
    .foot{{left:0;bottom:24px;width:794px;text-align:center;color:#fff;font-size:11.5px;line-height:1.7;font-weight:500;letter-spacing:.03em}}
    </style>
    <svg class=bg viewBox="0 0 794 1123" preserveAspectRatio="none">
      <path d="M794 0H430c40 70 130 60 180 120s90 110 184 112z" fill="#e4f5c4"/>
      <path d="M794 0H560c20 50 100 50 136 90s50 70 98 76z" fill="#addf80"/>
      <path d="M0 990c150-40 280 10 420 0s260-50 374-20v153H0z" fill="#addf80"/>
      <path d="M0 1018c170-34 300 16 450 4s240-36 344-14v115H0z" fill="#5fae20"/>
      <path d="M0 1044c190-24 330 18 470 8s230-24 324-8v79H0z" fill="#0f4a3b"/>
    </svg>
    <div class="a logo"><img src="{uri(FRONT/'logo.png')}"><div><b>SIGAP Sampah</b><span>PROPOSAL PROYEK SMART CITY</span></div></div>
    <h1 class=a>SIGAP<em>Sampah</em></h1><div class="a rule"></div>
    <h2 class=a>Sistem Pemantauan Tonase dan Peringatan Dini Kapasitas TPA Benowo Berbasis IoT Hibrida di Kota Surabaya</h2>
    <div class="a photo"><img src="{uri(FRONT/'surabaya'/'tpa-benowo.png')}"></div>
    <div class="a cap">Foto TPA Benowo: Kementerian ESDM RI (domain publik)</div>
    <div class="a pill" style="top:466px"><b>Smart scale</b><span>ESP32 + HX711 di titik TPS3R</span></div>
    <div class="a pill" style="top:556px"><b>PWA petugas</b><span>Input manual dengan foto bukti</span></div>
    <div class="a pill" style="top:646px"><b>Dasbor DLH</b><span>Peringatan WASPADA dan KRITIS</span></div>
    <div class="a by">Disusun Oleh: Kelompok 7</div>
    <div class="a team">{cards}</div>
    <div class="a foot">DEPARTEMEN TEKNOLOGI INFORMASI · FAKULTAS TEKNOLOGI ELEKTRO DAN INFORMATIKA CERDAS<br>
    INSTITUT TEKNOLOGI SEPULUH NOPEMBER · SURABAYA 2026</div>"""


def flow_html():
    return FONT + """<style>body{width:900px;height:1090px}text{font-family:Poppins;font-size:17px;fill:#173b0c}
    .b{fill:#f3f7f0;stroke:#1b6b36;stroke-width:2}.d{fill:#e4f5c4;stroke:#1b6b36;stroke-width:2}
    .t{fill:#0f4a3b}.w{fill:#fff;font-weight:600}.l{font-size:14px;font-weight:600}
    path.f{fill:none;stroke:#1b6b36;stroke-width:2.4;marker-end:url(#m)}</style>
    <svg width=900 height=1090><defs><marker id=m viewBox="0 0 10 10" refX=9 refY=5 markerWidth=7 markerHeight=7 orient=auto>
    <path d="M0 0L10 5L0 10z" fill="#1b6b36"/></marker></defs><g id=g></g></svg>
    <script>
    const g=document.getElementById('g');let s='';
    const txt=(x,y,l,c='')=>l.split('|').forEach((t,i,a)=>s+=`<text class="${c}" x="${x}" y="${y+(i-(a.length-1)/2)*21+6}" text-anchor="middle">${t}</text>`);
    const box=(x,y,l,w=330,h=62,c='b',tc='')=>{s+=`<rect class="${c}" x="${x-w/2}" y="${y-h/2}" width="${w}" height="${h}" rx="${c==='t'?h/2:10}"/>`;txt(x,y,l,tc)};
    const dia=(x,y,l,w=300,h=104)=>{s+=`<path class="d" d="M${x} ${y-h/2}L${x+w/2} ${y}L${x} ${y+h/2}L${x-w/2} ${y}z"/>`;txt(x,y,l)};
    const a=d=>s+=`<path class="f" d="${d}"/>`;
    box(330,34,'Data tonase masuk',280,50,'t','w');
    a('M330 59V92'); dia(330,146,'Lengkap dan dalam|rentang wajar?');
    a('M480 146H570'); txt(520,132,'Tidak','l'); box(705,146,'Ditolak atau ditandai',270);
    a('M330 198V232'); txt(358,214,'Ya','l'); box(330,264,'Simpan data dan perbarui|tonase hari berjalan');
    a('M330 295V324'); box(330,356,'Hitung proyeksi tonase harian');
    a('M330 387V416'); dia(330,470,'Melebihi rata-rata|30 hari?');
    a('M480 470H570'); txt(520,456,'Ya','l'); box(705,470,'Status WASPADA',270);
    a('M330 522V558'); txt(360,540,'Tidak','l'); a('M705 501V540H340');
    box(330,590,'Proyeksi residu = proyeksi tonase|masuk dikurangi 1.000 ton');
    a('M330 621V650'); dia(330,704,'Residu melebihi|ambang KRITIS?');
    a('M480 704H570'); txt(520,690,'Ya','l'); box(705,704,'Status KRITIS',270);
    a('M330 756V808'); txt(360,778,'Tidak','l'); a('M705 735V780H340');
    dia(330,862,'Ada peringatan dan mode|pengamatan aktif?',340);
    a('M500 862H570'); txt(530,848,'Ya','l'); box(705,862,'Peringatan hanya dicatat',270);
    a('M330 914V950'); txt(360,932,'Tidak','l'); box(330,982,'Peringatan (bila ada)|dikirim ke DLH');
    s+='<rect x="520" y="940" width="370" height="130" rx="12" fill="none" stroke="#5fae20" stroke-width="2" stroke-dasharray="8 6"/>';
    txt(705,1005,'Proses harian terpisah:|rekonsiliasi total tonase hulu|dengan tonase TPA, tandai selisih|yang melebihi toleransi');
    g.innerHTML=s;</script>"""


def circuit_html():
    """Skema dari prototype/firmware/wokwi/diagram.json (bukan foto perangkat fisik)."""
    return FONT + """<style>body{width:960px;height:600px}text{font-family:Poppins;font-size:15px;fill:#22331f}
    .h{font-weight:700;font-size:17px;fill:#0f4a3b}.p{font-size:13px}.c{fill:#f3f7f0;stroke:#1b6b36;stroke-width:2}
    path{fill:none;stroke-width:3}</style><svg width=960 height=600><g id=g></g></svg><script>
    let s='';const t=(x,y,v,c='',an='middle')=>s+=`<text class="${c}" x="${x}" y="${y}" text-anchor="${an}">${v}</text>`;
    const box=(x,y,w,h,n,sub)=>{s+=`<rect class="c" x="${x}" y="${y}" width="${w}" height="${h}" rx="12"/>`;t(x+w/2,y+26,n,'h');if(sub)t(x+w/2,y+48,sub,'p')};
    const wire=(x1,y,x2,c,l)=>{s+=`<path stroke="${c}" d="M${x1} ${y}H${x2}"/>`;t((x1+x2)/2,y-6,l,'p')};
    box(390,40,180,520,'ESP32 DevKit','Wi-Fi virtual Wokwi');
    box(40,40,200,130,'OLED SSD1306','I2C 0x3C');
    wire(240,100,390,'#0097a7','SDA : GPIO 21');wire(240,142,390,'#e67e22','SCL : GPIO 22');
    const b=[['ORGANIK','#2e9e44',25],['ANORGANIK','#d4a900',26],['RESIDU','#7a828a',27],['KIRIM','#1565c0',14]];
    b.forEach(([n,c,p],i)=>{const y=220+i*90;s+=`<rect class="c" x="40" y="${y}" width="200" height="56" rx="12"/><circle cx="70" cy="${y+28}" r="14" fill="${c}"/>`;
      t(96,y+34,'Tombol '+n,'p','start');wire(240,y+28,390,c,'GPIO '+p)});
    box(720,40,200,150,'HX711','ADC load cell');t(820,120,'Load cell 5 kg','p');t(820,142,'(wokwi-hx711)','p');
    wire(570,100,720,'#2e9e44','DT : GPIO 16');wire(570,142,720,'#1565c0','SCK : GPIO 4');
    box(720,300,200,90,'Resistor 220 &#937;','');box(720,450,200,90,'LED MQTT','hijau');
    wire(570,345,720,'#2e9e44','GPIO 2');s+='<path stroke="#2e9e44" d="M820 390V450"/>';
    t(480,585,'Catu 3V3 dan GND bersama untuk HX711, OLED, tombol, dan LED','p');
    document.getElementById('g').innerHTML=s;</script>"""


def side_by_side(paths, out, gap=40, height=None):
    ims = [Image.open(p).convert("RGB") for p in paths]
    h = height or min(i.height for i in ims)
    ims = [i.resize((round(i.width * h / i.height), h)) for i in ims]
    c = Image.new("RGB", (sum(i.width for i in ims) + gap * (len(ims) - 1), h), "white")
    x = 0
    for i in ims:
        c.paste(i, (x, 0))
        ImageDraw.Draw(c).rectangle([x, 0, x + i.width - 1, h - 1], outline=(190, 215, 175), width=3)
        x += i.width + gap
    c.save(out)


def stack(paths, out, gap=40):
    ims = [Image.open(p).convert("RGB") for p in paths]
    w = max(i.width for i in ims)
    c = Image.new("RGB", (w, sum(i.height for i in ims) + gap * (len(ims) - 1)), "white")
    y = 0
    for i in ims:
        c.paste(i, (0, y))
        y += i.height + gap
    c.save(out)


def wave_png(out):
    w, h = 2480, 170
    c = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    import math
    for base, amp, phase, col in [(50, 28, 0.0, (173, 223, 128, 255)), (84, 24, 1.3, (95, 174, 32, 255)), (118, 18, 2.4, (15, 74, 59, 255))]:
        pts = [(x, base + amp * math.sin(x / w * 7 + phase)) for x in range(0, w + 8, 8)]
        d.polygon(pts + [(w, h), (0, h)], fill=col)
    c.save(out)


def compose_g7(src_path, out_path):
    """Komposisi vertikal Status Kritis dan panel Peringatan (KRITIS & WASPADA)
    dari tangkapan layar penuh g6-ringkasan.png pada skala 1:1 yang tajam."""
    im = Image.open(src_path).convert("RGB")
    px = im.load()

    pad, gap, inner_w = 24, 22, 1124  # 36 + 512 + 28 + 512 + 36

    # 1. Bilah judul & badge Status Kritis (skala 1:1)
    top_h = 180
    top_card = Image.new("RGB", (inner_w, top_h), (255, 255, 255))
    left_crop = im.crop((260, 119, 675, 256))     # 'Kamis, 3 Desember' + 'Ringkasan'
    right_crop = im.crop((1820, 134, 2026, 222))  # pill '● Kritis'
    top_card.paste(left_crop, (36, (top_h - left_crop.height) // 2))
    top_card.paste(right_crop, (inner_w - 36 - right_crop.width, (top_h - right_crop.height) // 2))

    # 2. Panel Peringatan (gradien hijau tua asli + kartu KRITIS & WASPADA berdampingan)
    y_src = 481  # teks 'Peringatan' di y=513 -> padding atas 32 px; kartu KRITIS di y=568 -> y=87 px
    bot_h = 413  # 87 + 290 + 36
    bot_panel = Image.new("RGB", (inner_w, bot_h))
    bp_draw = ImageDraw.Draw(bot_panel)
    for row in range(bot_h):
        bp_draw.line([(0, row), (inner_w, row)], fill=px[2100, y_src + row])

    head_crop = im.crop((2126, 505, 2340, 558))
    bot_panel.paste(head_crop, (36, 505 - y_src))

    kritis_crop = im.crop((2126, 568, 2638, 858))
    bot_panel.paste(kritis_crop, (36, 568 - y_src))

    waspada_crop = im.crop((2126, 878, 2638, 1088))
    ww, wh = waspada_crop.size
    sc = 4
    w_mask = Image.new("L", (ww * sc, wh * sc), 0)
    ImageDraw.Draw(w_mask).rounded_rectangle([0, 0, ww * sc - 1, wh * sc - 1], radius=36 * sc, fill=255)
    w_mask = w_mask.resize((ww, wh), Image.Resampling.LANCZOS)
    bot_panel.paste(waspada_crop, (36 + 512 + 28, 568 - y_src), w_mask)

    def rounded_paste(canvas, panel, pos, radius, border_color=None, border_width=3):
        pw, ph = panel.size
        m = Image.new("L", (pw * sc, ph * sc), 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, pw * sc - 1, ph * sc - 1], radius=radius * sc, fill=255)
        m = m.resize((pw, ph), Image.Resampling.LANCZOS)
        canvas.paste(panel, pos, m)
        if border_color:
            x0, y0 = pos
            ImageDraw.Draw(canvas).rounded_rectangle(
                [x0, y0, x0 + pw - 1, y0 + ph - 1], radius=radius, outline=border_color, width=border_width
            )

    canvas = Image.new("RGB", (pad * 2 + inner_w, pad * 2 + top_h + gap + bot_h), (255, 255, 255))
    rounded_paste(canvas, top_card, (pad, pad), radius=24, border_color=(198, 218, 188), border_width=3)
    rounded_paste(canvas, bot_panel, (pad, pad + top_h + gap), radius=24)
    canvas.save(out_path)


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "--g7-only":
        compose_g7(HERE / "g6-ringkasan.png", HERE / "g7-notifikasi.png")
    else:
        SHOTS = Path(sys.argv[1])
        with sync_playwright() as p:
            br = p.chromium.launch()

            def render(html, name, w, h, scale):
                pg = br.new_page(viewport={"width": w, "height": h}, device_scale_factor=scale)
                pg.set_content(html, wait_until="networkidle")
                pg.evaluate("document.fonts.ready")
                pg.screenshot(path=str(HERE / name))
                pg.close()

            render(cover_html(), "sampul.png", 794, 1123, 3)
            render(flow_html(), "g3-flowchart.png", 900, 1090, 2)
            render(circuit_html(), "g4-wokwi.png", 960, 600, 2)
            br.close()

        wave_png(HERE / "footer-wave.png")
        Image.open(FRONT / "logo.png").resize((200, 200)).save(HERE / "logo-kecil.png")
        side_by_side([SHOTS / "pwa1.png", SHOTS / "pwa2.png"], HERE / "g5-pwa.png", gap=60, height=1900)
        compose_g7(HERE / "g6-ringkasan.png", HERE / "g7-notifikasi.png")
        stack([HERE / "g8-cocok.png", HERE / "g8-simulasi.png"], HERE / "g8-gabung.png")
