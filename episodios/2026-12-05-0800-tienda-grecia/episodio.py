#!/usr/bin/env python3
"""¿Qué pasaría si abres una TIENDA DEPORTIVA en la Antigua Grecia? — 08:00 del 2026-12-05 (estilo vector + cómic, motor v2)."""
import math, os, sys, subprocess
import numpy as np
from PIL import Image, ImageDraw
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "motor"))
from vc import *
import vc as _vc
Lienzo = _vc.D

FPS = 30
OUT = sys.argv[1] if len(sys.argv) > 1 else "video_raw.mp4"
VOZ_DIR = os.path.join(HERE, "voz")
VOZ_F = sorted(f for f in os.listdir(VOZ_DIR) if f.endswith("_f.wav"))
VOZ = [wavfile.read(f"{VOZ_DIR}/{f}")[1].astype(np.float32) / 32768 for f in VOZ_F]
SR = 44100; LEAD = 0.1
DURS = [len(v) / SR + LEAD + 0.12 for v in VOZ]
DURS[0] += 0.3; DURS[4] += 0.2; DURS[5] += 0.2; DURS[11] += 0.2; DURS[12] += 0.7
STARTS = np.cumsum([0] + DURS).tolist(); TOTAL = STARTS[-1]
ENV = []
for v in VOZ:
    hop = SR // 60
    e = np.array([np.sqrt(np.mean(v[i:i + hop] ** 2)) for i in range(0, len(v), hop)])
    e = e / (np.percentile(e, 95) + 1e-6); ENV.append(np.convolve(e, np.ones(3) / 3, mode="same"))
def boca(k, t):
    i = int((t - LEAD) * 60)
    return float(np.clip(ENV[k][i] * 1.15 - 0.12, 0, 1)) if 0 <= i < len(ENV[k]) else 0.0

# quién habla en cada frase (etiqueta con el nombre junto al subtítulo)
QUIEN = ["", "", "N", "K", "N", "", "", "N", "", "K", "", "", "N"]
NOMBRE = {"N": ("NICO", TURQ), "K": ("KOSTAS", (60, 90, 170))}

CHUNKS = [
    [("¿Qué pasaría si", []), ("abres una tienda", []), ("DEPORTIVA", ["DEPORTIVA"]), ("en la Antigua GRECIA?", ["GRECIA?"])],
    [("Nico cruza el portal", ["portal"]), ("y cae en los", []), ("JUEGOS OLÍMPICOS", ["JUEGOS", "OLÍMPICOS"]), ("¡del año 400", ["400"]), ("antes de Cristo!", [])],
    [("¡Nico Sport,", ["Sport,"]), ("abierto!", []), ("¡TENIS,", ["¡TENIS,"]), ("camisetas", []), ("y shorts!", [])],
    [("¿Ropa?", ["¿Ropa?"]), ("¡Pero si aquí", []), ("competimos", []), ("SIN NADA!", ["SIN", "NADA!"])],
    [("¿¡Sin NADA!?", ["NADA!?"])],
    [("Dato real:", ["real:"]), ("los atletas", []), ("competían DESNUDOS", ["DESNUDOS"]), ("hasta \"gimnasio\"", ["\"gimnasio\""]), ("viene del griego", []), ("gymnós: ¡desnudo!", ["gymnós:"])],
    [("Y se untaban", []), ("ACEITE DE OLIVA", ["ACEITE", "OLIVA"]), ("que luego se raspaban", []), ("con una ESPÁTULA", ["ESPÁTULA"])],
    [("Bueno…", []), ("¡al menos pruébate", []), ("los TENIS!", ["TENIS!"])],
    [("En la carrera", []), ("todos RESBALAN", ["RESBALAN"]), ("con su aceite…", []), ("menos KOSTAS", ["KOSTAS"])],
    [("¡Por ZEUS!", ["ZEUS!"]), ("¡Son cosa", []), ("de DIOSES!", ["DIOSES!"])],
    [("Ahora toda Grecia", ["Grecia"]), ("quiere tenis…", []), ("pero SOLO tenis", ["SOLO"])],
    [("Nico vendió", []), ("MIL pares", ["MIL"]), ("de tenis…", []), ("y CERO camisetas", ["CERO"])],
    [("¿Qué negocio llevo", ["negocio"]), ("a otra época?", ["época?"]), ("¡Coméntalo!", ["¡Coméntalo!"]), ("Nos vemos en otro", []), ("mundo hipotético", ["hipotético"])],
]
CAPS = []
for k, (ch, v) in enumerate(zip(CHUNKS, VOZ)):
    dv = len(v) / SR; s0 = STARTS[k] + LEAD
    lens = np.array([len(c[0]) + 4 for c in ch], float); cum = np.concatenate([[0], np.cumsum(lens) / lens.sum()])
    for m, (txt, hl) in enumerate(ch):
        st = STARTS[k] if m == 0 else s0 + cum[m] * dv
        en = STARTS[k + 1] if m == len(ch) - 1 else s0 + cum[m + 1] * dv
        CAPS.append((st, en, txt, hl, k))

def caption(img, T, y=1660):
    for s, e, txt, hl, k in CAPS:
        if s <= T < e:
            words = txt.split(); size = 96
            while True:
                f = font(size); sp = f.getlength(" ")
                tot = sum(f.getlength(w) for w in words) + sp * (len(words) - 1)
                if tot <= W - 90 or size < 54: break
                size -= 6
            kk = 0.65 + 0.35 * eob((T - s) / 0.14)
            f = font(size * kk); sp = f.getlength(" ")
            tot = sum(f.getlength(w) for w in words) + sp * (len(words) - 1)
            d = ImageDraw.Draw(img); x = W / 2 - tot / 2
            for w in words:
                d.text((x, y), w, font=f, fill=(255, 214, 10) if w in hl else (255, 255, 255), anchor="lm", stroke_width=int(11 * kk), stroke_fill=INK)
                x += f.getlength(w) + sp
            q = QUIEN[k]
            if q in NOMBRE:
                nm, col = NOMBRE[q]; fn = font(40); wn = fn.getlength(nm) + 44
                d.rounded_rectangle([W / 2 - wn / 2, y - 130, W / 2 + wn / 2, y - 74], radius=18, fill=col, outline=INK, width=5)
                d.text((W / 2, y - 102), nm, font=fn, fill=(255, 255, 255), anchor="mm", stroke_width=4, stroke_fill=INK)
            return

def portal(dr, x, y, r, t, o=1.0):
    R = r * o
    if R < 4: return
    dr.ell(x, y, R, R * 1.18, (40, 16, 70), nolin=True)
    for k in range(7):
        rr = R * (1 - k * 0.12); a0 = (t * (160 + 30 * k) * (1 if k % 2 else -1)) % 360
        X, Y = dr.cam.p(x, y); rx, ry = dr.cam.s(rr), dr.cam.s(rr * 1.18)
        dr.d.arc([X - rx, Y - ry, X + rx, Y + ry], a0, a0 + 240, fill=(90, 230, 255) if k % 2 == 0 else (190, 110, 255), width=max(3, int(dr.cam.s(R * 0.05))))
        dr.dn.arc([X - rx, Y - ry, X + rx, Y + ry], a0, a0 + 240, fill=255, width=max(3, int(dr.cam.s(R * 0.05))) + 4)

def burst(img, txt, x, y, size, t, col=(255, 222, 40), ang=-6):
    k = eob(t / 0.22) if t < 0.22 else 1.0
    if k <= 0.02: return
    fz = font(size * k)
    lay = Image.new("RGBA", (int(fz.getlength(txt) + 140), int(size * k * 1.7)), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((70, 16), txt, font=fz, fill=col + (255,), stroke_width=int(15 * k), stroke_fill=INK)
    lay = lay.rotate(ang, resample=Image.BICUBIC, expand=True)
    img.paste(lay, (int(x - lay.width / 2), int(y - lay.height / 2)), lay)

def cartel(img, t, l1, l2, y=470):
    k = eob(t / 0.3); d = ImageDraw.Draw(img)
    d.rounded_rectangle([140, y, 940, y + 170], radius=30, fill=(236, 214, 160), outline=INK, width=8)
    d.text((540, y + 55), l1, font=font(70 * k + 1, F_SERIF), fill=(90, 50, 30), anchor="mm")
    d.text((540, y + 125), l2, font=font(48 * k + 1), fill=(200, 50, 40), anchor="mm")

def badge(img, T):
    d = ImageDraw.Draw(img); fz = font(36); txt = "¿QUÉ PASARÍA SI…?"
    d.rounded_rectangle([36, 110, 36 + fz.getlength(txt) + 44, 170], radius=16, fill=TURQ, outline=INK, width=5)
    d.text((58, 140), txt, font=fz, fill=(255, 255, 255), anchor="lm")

def tarjeta_nombre(img, t, nombre, sub, col=(200, 50, 50)):
    k = eob(t / 0.3)
    lay = Image.new("RGBA", (W, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    off = (1 - k) * -W
    d.polygon([(off, 80), (off + W, 20), (off + W, 300), (off, 360)], fill=col + (255,), outline=INK, width=10)
    d.text((off + 70, 120), nombre, font=font(92), fill=(255, 255, 255), stroke_width=8, stroke_fill=INK)
    d.text((off + 76, 236), sub, font=font(46), fill=(255, 222, 60), stroke_width=6, stroke_fill=INK)
    img.paste(lay, (0, 260), lay)

def ficha(img, t, txt, y, col=(255, 214, 10), fg=INK, size=72):
    k = eob(t / 0.3); d = ImageDraw.Draw(img)
    if k < 0.02: return
    d.rounded_rectangle([120, y, 960, y + 130], radius=30, fill=col, outline=INK, width=8)
    d.text((540, y + 65), txt, font=font(size * k + 1), fill=fg, anchor="mm")

# ------------------------------------------------------------ OLIMPIA (año 400 a. C.)
CIELO = ((70, 150, 230), (250, 226, 180))
MARMOL, MARMOL_D, MARMOL_L = (236, 230, 216), (196, 188, 172), (250, 248, 240)
ARENA, ARENA_D = (226, 194, 140), (204, 168, 116)
TERRA = (214, 110, 50)

def templo(dr, x, base, w, s=1.0):
    S = lambda v: v * s; h = w * 0.55
    dr.rrect(x - w / 2 - S(30), base - S(40), x + w / 2 + S(30), base, 0, MARMOL_D)
    dr.rrect(x - w / 2 - S(15), base - S(70), x + w / 2 + S(15), base - S(40), 0, MARMOL)
    n = 6
    for k in range(n):
        cx = x - w / 2 + S(30) + k * (w - S(60)) / (n - 1)
        dr.rrect(cx - S(26), base - S(70) - h, cx + S(26), base - S(70), 0, MARMOL, shade=True)
        for j in (-1, 0, 1): dr.line([(cx + j * S(10), base - S(75) - h), (cx + j * S(10), base - S(75))], MARMOL_D, S(4), nolin=True)
    dr.rrect(x - w / 2 - S(10), base - S(110) - h, x + w / 2 + S(10), base - S(70) - h, 0, MARMOL_L)
    for k in range(int(w / S(40))): dr.rrect(x - w / 2 + k * S(40), base - S(100) - h, x - w / 2 + k * S(40) + S(20), base - S(80) - h, 0, (60, 90, 170), nolin=True)
    dr.poly([(x - w / 2 - S(30), base - S(110) - h), (x + w / 2 + S(30), base - S(110) - h), (x, base - S(110) - h - w * 0.22)], MARMOL, shade=True)
    dr.poly([(x - w / 2 + S(40), base - S(125) - h), (x + w / 2 - S(40), base - S(125) - h), (x, base - S(105) - h - w * 0.2)], (200, 120, 80), nolin=True)

def olivo(dr, x, y, s=1.0, t=0):
    S = lambda v: v * s
    dr.poly([(x - S(20), y), (x - S(36), y - S(150)), (x, y - S(260)), (x + S(18), y - S(150)), (x + S(26), y)], (120, 96, 70))
    for k, (dx, dy, r) in enumerate(((0, -300, 120), (-110, -250, 90), (110, -250, 95), (-50, -380, 80), (60, -370, 85))):
        sw = math.sin(t * 1.5 + k) * S(4)
        dr.ell(x + S(dx) + sw, y + S(dy), S(r), S(r * 0.7), (110, 140, 90) if k % 2 else (130, 160, 100), shade=True)

def tribuna(dr, y0, y1, t, x0=-900, x1=2000, seed=1):
    """Talud de pasto con público (Olimpia no tenía gradas de piedra: la gente se sentaba en la ladera)."""
    dr.poly([(x0, y1), (x0, y0), (x1, y0 + 40), (x1, y1)], (150, 170, 100))
    rng = np.random.default_rng(seed)
    cols = [(196, 60, 60), (60, 110, 190), (240, 240, 230), (230, 170, 60), (110, 70, 140)]
    for row in range(3):
        yy = y0 + 40 + row * (y1 - y0 - 60) / 3
        for j in range(int((x1 - x0) / 70)):
            xx = x0 + j * 70 + rng.uniform(-15, 15) + (row % 2) * 35
            hop = 6 * max(0, math.sin(t * 6 + j * 1.7 + row)) if (j + row) % 3 == 0 else 0
            dr.rrect(xx - 22, yy - 30 - hop, xx + 22, yy + 20, 14, cols[int(rng.integers(5))], nolin=True)
            dr.ell(xx, yy - 50 - hop, 20, 20, (226, 180, 140) if j % 2 else (196, 140, 100), nolin=True)

def olimpia(dr, t, gy=1300, pista=False, temple=True):
    cielo_degradado(dr, -900, gy, CIELO[0], CIELO[1])
    dr.ell(860, 420, 120, 120, (255, 240, 200), nolin=True)
    for k in range(3):
        xx = (k * 520 + t * 18) % 2400 - 700
        for dx, dy, r in ((0, 0, 70), (70, -20, 60), (130, 10, 55), (-60, 10, 50)): dr.ell(xx + dx, 300 + k * 110 + dy, r, r * 0.65, (252, 248, 244), nolin=True)
    colinas_capas(dr, gy - 330, [(170, 186, 210), (140, 168, 140), (116, 150, 104)], t, seed=5, amp=70)
    if temple: templo(dr, 560, gy - 230, 760, 0.9)
    for xx in (-260, 1340, 1600): olivo(dr, xx, gy - 200, 1.0, t)
    tribuna(dr, gy - 220, gy - 40, t)
    dr.rrect(-900, gy - 40, 2000, 2800, 0, ARENA)
    for k in range(12):
        yy = gy + k * k * 9 + k * 40
        dr.line([(-900, yy), (2000, yy + 6)], ARENA_D, 4 + k, nolin=True)
    if pista:
        for k in range(5): dr.line([(-900, gy + 120 + k * 170), (2000, gy + 120 + k * 170)], (246, 230, 200), 8, nolin=True)

def tenis(dr, x, y, s=1.0, col=TURQ, face=1):
    S = lambda v: v * s; F = lambda dx: x + face * S(dx)
    dr.poly([(F(-70), y), (F(-70), y - S(70)), (F(-20), y - S(80)), (F(10), y - S(50)), (F(70), y - S(34)), (F(84), y)], col)
    dr.rrect(min(F(-74), F(88)), y - S(14), max(F(-74), F(88)), y + S(6), S(6), (250, 250, 250))
    dr.ell(F(60), y - S(20), S(20), S(14), (250, 250, 250))
    for k in range(3): dr.line([(F(-30 + k * 16), y - S(66) + k * S(6)), (F(-8 + k * 16), y - S(60) + k * S(6))], (250, 250, 250), S(5), nolin=True)
    dr.poly([(F(-40), y - S(30)), (F(0), y - S(50)), (F(30), y - S(30)), (F(0), y - S(36))], (250, 250, 250), nolin=True)

def camiseta(dr, x, y, s=1.0, col=TURQ):
    S = lambda v: v * s
    dr.poly([(x - S(60), y - S(100)), (x - S(110), y - S(70)), (x - S(90), y - S(30)), (x - S(60), y - S(45)), (x - S(60), y + S(70)), (x + S(60), y + S(70)), (x + S(60), y - S(45)), (x + S(90), y - S(30)), (x + S(110), y - S(70)), (x + S(60), y - S(100)), (x + S(25), y - S(100)), (x, y - S(80)), (x - S(25), y - S(100))], col, shade=True)
    dr.text(x, y - S(10), "N", S(56), (250, 250, 250), f=F_BLACK)

def tienda(dr, x, gy, s=1.0, t=0, telarana=False):
    S = lambda v: v * s
    dr.rrect(x - S(430), gy - S(520), x + S(430), gy, S(10), (170, 120, 76), shade=True)   # mostrador
    for k in range(8): dr.line([(x - S(430) + k * S(122), gy - S(520)), (x - S(430) + k * S(122), gy)], (140, 96, 60), S(8), nolin=True)
    for sx in (-1, 1): dr.rrect(x + sx * S(410) - S(20), gy - S(1100), x + sx * S(410) + S(20), gy - S(500), 0, MARMOL, shade=True)
    for k in range(8):   # toldo turquesa/blanco
        x0 = x - S(480) + k * S(120)
        dr.poly([(x0, gy - S(1160)), (x0 + S(120), gy - S(1160)), (x0 + S(120), gy - S(1040)), (x0, gy - S(1040))], TURQ if k % 2 == 0 else (250, 248, 240))
        dr.chord(x0 + S(60), gy - S(1040), S(60), S(40), 0, 180, TURQ if k % 2 == 0 else (250, 248, 240))
    dr.rrect(x - S(320), gy - S(1320), x + S(320), gy - S(1190), S(16), MARMOL_L)
    dr.text(x, gy - S(1255), "NICO SPORT", S(78), (40, 60, 120), f=F_BLACK)
    for k in range(3): tenis(dr, x - S(300) + k * S(130), gy - S(540), 0.8 * s, [TURQ, (230, 70, 60), (250, 200, 60)][k])
    for k in range(2): camiseta(dr, x + S(150) + k * S(160), gy - S(700), 0.9 * s, [TURQ, (230, 70, 60)][k])
    dr.rrect(x - S(200), gy - S(420), x + S(200), gy - S(300), S(10), (250, 240, 210))
    dr.text(x, gy - S(360), "¡OFERTA!", S(54), (200, 50, 50), f=F_BLACK)
    if telarana:
        cx, cy = x + S(230), gy - S(780)
        for k in range(6): dr.line([(cx, cy), (cx + math.cos(k) * S(160), cy + math.sin(k) * S(160))], (240, 240, 240), S(3), nolin=True)
        for r in (50, 100, 150):
            pts = [(cx + math.cos(k * 0.5) * S(r), cy + math.sin(k * 0.5) * S(r)) for k in range(14)]
            dr.line(pts, (240, 240, 240), S(3), nolin=True)

def censura(dr, x, y, s, ang=0):
    S = lambda v: v * s
    dr.rrect(x - S(130), y - S(48), x + S(130), y + S(48), S(10), (255, 214, 10))
    dr.text(x, y, "CENSURADO", S(38), INK, f=F_BLACK)

@personaje
def kostas(dr, x, y, s, t, mouth=0.0, expr="smug", arms=(25, 25), run=None, tenis_=False, brillo=True, laurel=False, look=(0, 0), k=0, skin=(214, 158, 112), barba=True, pelo=(40, 30, 26)):
    """Kostas: atleta olímpico musculoso, brillante de aceite de oliva, pelo y barba negros rizados. Sin ropa → sticker CENSURADO."""
    S = lambda v: v * s; bob = S(6) * math.sin(t * 2.4 + k)
    skin_d = tuple(int(c * 0.82) for c in skin)
    def limb(p0, p1, w, col):
        dr.line([p0, p1], col, w); dr.ell(p1[0], p1[1], w / 2, w / 2, col)
    hips = [(x - S(55), y - S(330)), (x + S(55), y - S(330))]
    feet = []
    for j, (hx_, hy_) in enumerate(hips):
        if run is None: ang = (-6 if j == 0 else 6)
        else: ang = 38 * math.sin(run * 2 * math.pi + j * math.pi)
        a = math.radians(ang); kx, ky = hx_ + math.sin(a) * S(170), hy_ + math.cos(a) * S(170)
        b = a - (math.radians(30) * max(0, math.sin(run * 2 * math.pi + j * math.pi)) if run is not None else 0)
        fx, fy = kx + math.sin(b) * S(160), min(y, ky + math.cos(b) * S(160))
        limb((hx_, hy_), (kx, ky), S(78), skin); limb((kx, ky), (fx, fy), S(62), skin)
        if tenis_: tenis(dr, fx + S(20), fy + S(10), 0.9 * s, TURQ)
        else: dr.ell(fx + S(25), fy - S(5), S(50), S(20), skin_d)
        feet.append((fx, fy))
    # torso en V (pecho grande, cintura chica)
    ty = y - S(330) + bob
    dr.poly([(x - S(80), ty), (x - S(190), ty - S(330)), (x - S(150), ty - S(400)), (x + S(150), ty - S(400)), (x + S(190), ty - S(330)), (x + S(80), ty)], skin, shade=True)
    for sx in (-1, 1): dr.chord(x + sx * S(75), ty - S(270), S(75), S(50), 0, 180, skin_d)   # pectorales
    for j in range(3):
        for sx in (-1, 1): dr.rrect(x + sx * S(8) - (S(56) if sx < 0 else 0), ty - S(200) + j * S(55), x + sx * S(8) + (S(56) if sx > 0 else 0), ty - S(160) + j * S(55), S(14), skin_d, nolin=True)
    censura(dr, x, ty + S(10), s)
    hands = []
    for sx, a in ((-1, arms[0]), (1, arms[1])):
        if run is not None: a = 30 + 40 * math.sin(run * 2 * math.pi + (0 if sx < 0 else math.pi))
        shx, shy = x + sx * S(170), ty - S(360)
        ar = math.radians(a); ex, ey = shx + sx * math.sin(ar) * S(150), shy + math.cos(ar) * S(150)
        limb((shx, shy), (ex, ey), S(84), skin)
        hx_, hy_ = ex + sx * math.sin(ar) * S(130), ey + math.cos(ar) * S(130)
        limb((ex, ey), (hx_, hy_), S(70), skin); dr.ell(hx_, hy_, S(44), S(44), skin); hands.append((hx_, hy_))
    hx, hy = x, ty - S(560)
    dr.rrect(hx - S(55), hy + S(60), hx + S(55), hy + S(180), S(20), skin)   # cuello
    for kk in range(9):   # pelo rizado detrás
        a = math.radians(190 + kk * 20)
        dr.ell(hx + math.cos(a) * S(140), hy - S(20) + math.sin(a) * S(140), S(55), S(55), pelo)
    dr.ell(hx, hy, S(150), S(160), skin, shade=True)
    for kk in range(7):   # rizos de la frente
        dr.ell(hx - S(120) + kk * S(40), hy - S(140) + (kk % 2) * S(14), S(40), S(36), pelo)
    if barba:
        dr.chord(hx, hy + S(40), S(150), S(150), 0, 180, pelo)
        dr.ell(hx, hy + S(90), S(70), S(46), skin)
    for sx in (-1, 1): dr.ell(hx + sx * S(150), hy + S(10), S(26), S(38), skin)
    blink = (t % 3.1 + k * 0.7) % 3.1 < 0.12
    for sx in (-1, 1):
        ex, ey = hx + sx * S(55), hy - S(20)
        if blink or expr == "joy": dr.chord(ex, ey + S(10), S(28), S(22), 180, 360, INK)
        else:
            big = 1.35 if expr == "shock" else 1.0
            dr.ell(ex, ey, S(28) * big, S(32) * big, (255, 255, 255))
            dr.ell(ex + look[0] * S(10), ey + look[1] * S(10), S(14), S(17), INK)
            dr.ell(ex + look[0] * S(10) - S(5), ey + look[1] * S(10) - S(6), S(5), S(5), (255, 255, 255), nolin=True)
        tilt = {"smug": 10, "joy": -14, "shock": -20}.get(expr, 0) * sx
        dr.line([(ex - S(40), ey - S(52) + S(tilt) * 0.5), (ex + S(40), ey - S(52) - S(tilt) * 0.5)], pelo, S(18))
    dr.ell(hx, hy + S(40), S(30), S(28), skin_d)
    mo = clamp(mouth)
    if mo > 0.06: dr.ell(hx, hy + S(100), S(36 + 8 * mo), S(8 + 36 * mo), (110, 30, 40))
    elif expr in ("joy", "smug"): dr.chord(hx, hy + S(92), S(40), S(26), 0, 180, (110, 30, 40))
    else: dr.line([(hx - S(30), hy + S(100)), (hx + S(30), hy + S(100))], (110, 30, 40), S(8))
    if laurel:
        for sx in (-1, 1):
            for kk in range(6):
                a = math.radians(200 + kk * 14) if sx < 0 else math.radians(340 - kk * 14)
                dr.ell(hx + math.cos(a) * S(150), hy - S(70) + math.sin(a) * S(100), S(30), S(15), (110, 170, 70) if kk % 2 else (200, 180, 60))
    if brillo:
        for kk, (dx, dy) in enumerate(((-120, -280), (130, -200), (-60, -100), (150, -600), (-180, 40))):
            r = S(16 + 12 * abs(math.sin(t * 5 + kk)))
            px, py = x + S(dx), ty + S(dy)
            dr.poly([(px, py - r), (px + r * 0.25, py - r * 0.25), (px + r, py), (px + r * 0.25, py + r * 0.25), (px, py + r), (px - r * 0.25, py + r * 0.25), (px - r, py), (px - r * 0.25, py - r * 0.25)], (255, 250, 200), nolin=True)
    return dict(head=(hx, hy), hands=hands)

@personaje
def caido(dr, x, y, s, t, k=0, skin=(200, 146, 104)):
    """Atleta resbalado de espaldas, piernas al aire (y su sticker de censura)."""
    S = lambda v: v * s; wob = math.sin(t * 9 + k) * S(10)
    dr.ell(x + S(60), y + S(10), S(260), S(40), (230, 200, 90), nolin=True)   # charco de aceite
    dr.rrect(x - S(180), y - S(150), x + S(140), y - S(20), S(60), skin, shade=True)
    for j in (0, 1):
        dr.line([(x + S(110), y - S(90)), (x + S(220) + j * S(40), y - S(360) + wob)], skin, S(64))
        dr.ell(x + S(230) + j * S(40), y - S(390) + wob, S(40), S(26), tuple(int(c * 0.82) for c in skin))
    dr.line([(x - S(120), y - S(120)), (x - S(200), y - S(330) - wob)], skin, S(56))
    dr.ell(x - S(250), y - S(110), S(100), S(100), skin, shade=True)
    for kk in range(6): dr.ell(x - S(330) + kk * S(4), y - S(160) + kk * S(22), S(30), S(30), (40, 30, 26))
    for sx in (-1, 1): dr.rrect(x - S(270) + sx * S(30) - S(16), y - S(140), x - S(270) + sx * S(30) + S(16), y - S(128), S(4), INK)   # ojos en X
    censura(dr, x + S(100), y - S(110), s * 0.7)

def vasija(dr, x, y, s, t):
    """Ánfora de figuras negras: fondo terracota con corredores en silueta."""
    S = lambda v: v * s
    pts = []
    for k in range(25):
        u = k / 24; yy = y - S(900) + u * S(1300)
        r = S(150) if u < 0.12 else S(150 + 300 * math.sin(math.pi * (u - 0.12) / 0.88) ** 0.8)
        pts.append((x + r, yy))
    pts += [(2 * x - px, py) for px, py in reversed(pts)]
    dr.poly(pts, TERRA, shade=True)
    for sx in (-1, 1): dr.line([(x + sx * S(150), y - S(800)), (x + sx * S(330), y - S(760)), (x + sx * S(300), y - S(560))], INK, S(22))
    for k in range(14): dr.rrect(x - S(400) + k * S(57), y - S(470), x - S(370) + k * S(57), y - S(440), 0, INK, nolin=True)
    dr.rrect(x - S(430), y + S(150), x + S(430), y + S(175), 0, INK, nolin=True)
    for j in range(3):   # corredores en silueta (figuras negras)
        cx = x - S(250) + j * S(250) + math.sin(t * 2) * S(10); cy = y - S(130)
        ph = t * 3 + j
        dr.ell(cx, cy - S(200), S(34), S(34), INK, nolin=True)
        dr.poly([(cx - S(30), cy - S(160)), (cx + S(30), cy - S(160)), (cx + S(14), cy - S(30)), (cx - S(14), cy - S(30))], INK, nolin=True)
        for sg in (-1, 1):
            a = math.radians(40 * math.sin(ph * 2 + (0 if sg < 0 else math.pi)))
            dr.line([(cx, cy - S(40)), (cx + math.sin(a) * S(150), cy + math.cos(a) * S(140))], INK, S(18), nolin=True)
            dr.line([(cx, cy - S(150)), (cx + math.sin(-a) * S(110) + S(20), cy - S(150) + math.cos(a) * S(80))], INK, S(14), nolin=True)

def estrigilo(dr, x, y, s=1.0):
    S = lambda v: v * s
    dr.rrect(x - S(24), y, x + S(24), y + S(170), S(10), (120, 80, 50))
    pts = [(x - S(110) + math.cos(math.radians(a)) * S(110), y - math.sin(math.radians(a)) * S(130)) for a in range(0, 170, 10)]
    dr.line(pts, (200, 176, 110), S(30))

def anfora(dr, x, y, s=1.0, tilt=0.0):
    S = lambda v: v * s
    dr.ell(x, y, S(110), S(150), TERRA, shade=True)
    dr.rrect(x - S(40), y - S(240), x + S(40), y - S(130), S(14), TERRA)
    dr.rrect(x - S(110), y - S(10), x + S(110), y + S(20), 0, INK, nolin=True)
    dr.text(x, y + S(70), "ACEITE", S(30), (250, 240, 210), f=F_BLACK)

SHOTS = []
def shot(fn): SHOTS.append(fn); return fn
def tl(k, frac): return LEAD + len(VOZ[k]) / SR * frac
def NG(dr, x, y, s, t, **kw): return nico(dr, x, y, s, t, traje="griego", **kw)

@shot
def s01(t, D, T):   # gancho: Nico griego con tenis frente a NICO SPORT
    cam = Cam(560, 1430 - t * 18, 1.12 + t * 0.03)
    dr = Lienzo(cam); olimpia(dr, t, gy=1380)
    tienda(dr, 500, 2120, 0.95, t)
    info = NG(dr, 560, 2010, 0.74, t, arms=(95, 30), elbows=(-35, 0), expr="happy", look=(-0.4, -0.3))
    hx, hy = info["hands"][0]; tenis(dr, hx - 30, hy + 20, 1.3, TURQ, face=-1)
    f_ = tinta(dr); img = acabado(f_, T)
    if t > 0.8: burst(img, "¡NICO SPORT!", 540, 460, 130, t - 0.8, col=(120, 240, 220), ang=-7)
    return img, 0

@shot
def s02(t, D, T):   # portal → estadio de Olimpia
    cam = Cam(540, 1200 - t * 20, 0.95 + 0.02 * t)
    dr = Lienzo(cam); olimpia(dr, t, gy=1350)
    o = ease(t / 0.4) * (1 - ease((t - D + 0.6) / 0.4))
    portal(dr, 250, 1500, 210, t, o)
    u = clamp((t - 0.5) / 0.8)
    if t > 0.5: NG(dr, lerp(250, 620, eob(u)), 1960, 0.7, t, arms=(30, 150) if t > 2 else (20, 20), elbows=(0, 30), expr="shock" if t < 1.6 else "happy", look=(0.4, -0.5))
    for k in range(2): kostas(dr, 900 + k * 170, 1830 - k * 20, 0.32, t, k=k, run=t * 1.6 + k * 0.4, brillo=False, skin=[(214, 158, 112), (190, 136, 96)][k], sombra=True)
    f_ = tinta(dr); img = acabado(f_, T)
    if t > 1.2: cartel(img, t - 1.2, "OLIMPIA", "AÑO 400 a. C.", y=330)
    return img, 0

@shot
def s03(t, D, T):   # "¡Nico Sport, abierto! ¡Tenis, camisetas y shorts!"
    cam = Cam(540, 1500, 1.2 + t * 0.03)
    dr = Lienzo(cam); olimpia(dr, t, gy=1380)
    tienda(dr, 500, 2120, 1.0, t)
    info = NG(dr, 560, 2020, 0.68, t, arms=(120, 120), elbows=(-25, -25), expr="happy", mouth=boca(2, t), look=(0.3, 0))
    hx, hy = info["hands"][0]; tenis(dr, hx - 10, hy, 1.1, (230, 70, 60), face=-1)
    hx, hy = info["hands"][1]; camiseta(dr, hx + 10, hy + 20, 0.9, TURQ)
    f_ = tinta(dr); img = acabado(f_, T)
    if t > tl(2, 0.5): burst(img, "¡TENIS!", 300, 470, 120, t - tl(2, 0.5), col=(120, 240, 220), ang=6)
    return img, 0

@shot
def s04(t, D, T):   # Kostas entra brillando
    cam = Cam(540, 1150 - t * 12, 1.4 + t * 0.04)
    dr = Lienzo(cam); olimpia(dr, t, gy=1380)
    kostas(dr, 540, 2000, 0.9, t, mouth=boca(3, t), expr="smug", arms=(25, 140), look=(-0.3, 0))
    f_ = tinta(dr); img = acabado(f_, T)
    tarjeta_nombre(img, t - 0.1, "KOSTAS", "atleta olímpico · brilla mucho", col=(60, 90, 170))
    if t > tl(3, 0.65): burst(img, "¿¡SIN NADA!?", 760, 820, 90, t - tl(3, 0.65), col=(255, 90, 90), ang=8)
    return img, 3

@shot
def s05(t, D, T):   # Nico escandalizado, primer plano
    cam = Cam(540, 1240, 1.9 + t * 0.08)
    dr = Lienzo(cam); olimpia(dr, t, gy=1380); tienda(dr, 500, 2120, 1.0, t)
    NG(dr, 540, 1950, 0.72, t, arms=(165, 165), elbows=(40, 40), expr="shock", mouth=boca(4, t), look=(0, -0.2), sweat=True)
    f_ = tinta(dr); img = acabado(f_, T)
    burst(img, "¡¿QUÉ?!", 540, 470, 140, t, col=(255, 214, 10), ang=-6)
    return img, 5

@shot
def s06(t, D, T):   # dato real: vasija de figuras negras
    cam = Cam(540, 1350, 1.05 + t * 0.02)
    dr = Lienzo(cam, bg=(30, 24, 30))
    dr.rrect(-700, -900, 1800, 2700, 0, (46, 36, 44))
    dr.rrect(-700, 1820, 1800, 2700, 0, (90, 66, 50))
    vasija(dr, 540, 1650, 1.0 + 0.02 * math.sin(t * 3), t)
    f_ = tinta(dr); add_cono(f_, 540, 0, 1900, 140, 900, (255, 230, 170), 0.22); img = acabado(f_, T)
    ficha(img, max(0, t - 0.05), "DATO REAL", 300, col=(255, 214, 10))
    if t > tl(5, 0.55): ficha(img, t - tl(5, 0.55), "GYMNÓS = DESNUDO", 460, col=(250, 240, 210), fg=(170, 40, 40), size=64)
    return img, 0

@shot
def s07(t, D, T):   # aceite de oliva + estrígilo
    cam = Cam(560, 1180, 1.35 + t * 0.04)
    dr = Lienzo(cam); olimpia(dr, t, gy=1380)
    anfora(dr, 160, 1850, 1.0)
    info = kostas(dr, 600, 2000, 0.85, t, expr="smug", arms=(25, 120) if t < tl(6, 0.5) else (25, 150), look=(0.2, -0.3))
    hx, hy = info["hands"][1]
    if t > tl(6, 0.5): estrigilo(dr, hx - 20, hy - 40, 1.0)
    for k in range(5):   # gotas de aceite
        ph = (t * 1.2 + k / 5) % 1
        dr.ell(400 + k * 90, 1100 + ph * 700, 14, 20, (240, 210, 80), nolin=True)
    f_ = tinta(dr); img = acabado(f_, T)
    ficha(img, max(0, t - 0.1), "ACEITE DE OLIVA", 300, col=(200, 220, 120), size=66)
    if t > tl(6, 0.6): ficha(img, t - tl(6, 0.6), "ESTRÍGILO = RASPADOR", 460, col=(250, 240, 210), fg=(60, 90, 170), size=58)
    return img, 0

@shot
def s08(t, D, T):   # Nico se tapa los ojos y ofrece los tenis
    cam = Cam(500, 1250, 1.45 + t * 0.04)
    dr = Lienzo(cam); olimpia(dr, t, gy=1380); tienda(dr, 500, 2120, 1.0, t)
    kostas(dr, 920, 2040, 0.72, t, expr="smug", look=(-0.6, 0), brillo=True)
    info = NG(dr, 380, 2000, 0.7, t, arms=(170, 95), elbows=(-120, -10), expr="nervous", mouth=boca(7, t), look=(0.5, 0))
    hx, hy = info["hands"][1]; tenis(dr, hx + 40, hy + 10, 1.2, TURQ)
    f_ = tinta(dr); img = acabado(f_, T)
    return img, 0

@shot
def s09(t, D, T):   # la carrera: todos resbalan menos Kostas
    cam = Cam(300 + t * 160, 1500, 1.15)
    dr = Lienzo(cam); olimpia(dr, t, gy=1250, pista=True, temple=False)
    for k, x in enumerate((180, 520, 860)):
        caido(dr, x, 2000 + (k % 2) * 60, 0.62, t, k=k, skin=[(200, 146, 104), (226, 176, 130), (176, 120, 86)][k])
    xk = 200 + t * 420
    kostas(dr, xk, 1960, 0.66, t, run=t * 2.2, tenis_=True, expr="joy")
    for k in range(6): dr.line([(xk - 300 - k * 30, 1400 + k * 70), (xk - 520 - k * 30, 1400 + k * 70)], (250, 250, 250), 8, nolin=True)
    f_ = tinta(dr); img = acabado(f_, T)
    burst(img, "¡PLAF!", 260, 1150, 100, t, col=(255, 214, 10), ang=-10)
    if t > tl(8, 0.4): burst(img, "¡FIUUU!", 760, 470, 120, t - tl(8, 0.4), col=(120, 240, 220), ang=6)
    return img, 4

@shot
def s10(t, D, T):   # "¡Por Zeus!" primer plano de Kostas con laurel
    cam = Cam(540, 1080 - t * 10, 1.6 + t * 0.05)
    dr = Lienzo(cam); olimpia(dr, t, gy=1380)
    info = kostas(dr, 540, 2000, 0.9, t, mouth=boca(9, t), expr="joy", arms=(160, 160), laurel=True, tenis_=True)
    f_ = tinta(dr); img = acabado(f_, T)
    burst(img, "¡POR ZEUS!", 540, 450, 130, t, col=(255, 210, 60), ang=-6)
    return img, 3

@shot
def s11(t, D, T):   # fila de atletas con tenis… y nada más
    cam = Cam(620 - t * 50, 1520, 1.2)
    dr = Lienzo(cam); olimpia(dr, t, gy=1350)
    tienda(dr, 180, 2100, 0.85, t)
    for k in range(5):
        kostas(dr, 1400 - k * 230 + max(0, 1.0 - t) * 260, 1980 + (k % 2) * 30, 0.5, t, k=k, tenis_=True, brillo=k % 2 == 0, barba=k % 2 == 1, expr="smug" if k % 2 else "joy",
               skin=[(214, 158, 112), (190, 136, 96), (230, 180, 140), (170, 116, 80), (206, 150, 106)][k], pelo=[(40, 30, 26), (90, 60, 30), (30, 26, 24), (60, 40, 30), (120, 80, 40)][k])
    NG(dr, 200, 1980, 0.55, t, arms=(150, 150), elbows=(30, 30), expr="happy_eyes")
    f_ = tinta(dr); img = acabado(f_, T)
    if t > tl(10, 0.55): ficha(img, t - tl(10, 0.55), "SOLO TENIS ✓", 300, col=(250, 240, 210), fg=(60, 90, 170), size=70)
    return img, 0

@shot
def s12(t, D, T):   # remate: mil tenis, cero camisetas (con telaraña)
    cam = Cam(560, 1450, 1.3 + t * 0.04)
    dr = Lienzo(cam); olimpia(dr, t, gy=1380)
    tienda(dr, 500, 2120, 1.0, t, telarana=True)
    NG(dr, 520, 2030, 0.66, t, arms=(30, 20), elbows=(0, 0), expr="worried" if t > tl(11, 0.6) else "happy", look=(0.4, -0.3))
    f_ = tinta(dr); img = acabado(f_, T)
    d = ImageDraw.Draw(img)
    k1 = eob(clamp(t / 0.3)); d.rounded_rectangle([90, 290, 990, 420], radius=26, fill=(250, 240, 210), outline=INK, width=8)
    d.text((540, 355), "TENIS: 1000 ✓", font=font(70 * k1 + 1), fill=(40, 140, 80), anchor="mm")
    if t > tl(11, 0.6):
        k2 = eob(clamp((t - tl(11, 0.6)) / 0.3)); d.rounded_rectangle([90, 450, 990, 580], radius=26, fill=(250, 240, 210), outline=INK, width=8)
        d.text((540, 515), "CAMISETAS: 0 ✗", font=font(70 * k2 + 1), fill=(200, 50, 50), anchor="mm")
    return img, 0

@shot
def s13(t, D, T):   # cierre con pregunta + portal
    cam = Cam(540, 1380, 1.0)
    dr = Lienzo(cam, bg=(18, 10, 30)); olimpia(dr, t, gy=1380)
    o = 1 - ease((t - D + 1.0) / 0.8)
    portal(dr, 540, 1400, 300, t, o)
    if t < D - 1.2:
        info = NG(dr, 540, 2000, 0.8, t, arms=(95, 20), elbows=(-35, 0), expr="happy", mouth=boca(12, t))
        hx, hy = info["hands"][0]; tenis(dr, hx - 30, hy + 20, 1.2, TURQ, face=-1)
    f_ = tinta(dr); add_glow(f_, *cam.p(540, 1400), 420, (150, 120, 255), 0.5 * o)
    img = acabado(f_, T)
    if t < tl(12, 0.55):
        d = ImageDraw.Draw(img); k = eob(t / 0.3)
        d.rounded_rectangle([110, 300, 970, 510], radius=36, fill=(255, 214, 10), outline=INK, width=8)
        d.text((540, 365), "¿QUÉ NEGOCIO", font=font(68 * k + 1), fill=INK, anchor="mm")
        d.text((540, 450), "LLEVO A OTRA ÉPOCA?", font=font(60 * k + 1), fill=INK, anchor="mm")
    return img, 0
# ------------------------------------------------------------ cuadro
def frame(T):
    i = max(j for j in range(len(SHOTS)) if STARTS[j] <= T) if T < TOTAL else len(SHOTS) - 1
    t = T - STARTS[i]
    res, sh = SHOTS[i](t, DURS[i], T)
    img = res if isinstance(res, Image.Image) else acabado(res, T)
    if sh:
        dx, dy = sh * math.sin(T * 63), sh * math.cos(T * 51)
        img = img.transform(img.size, Image.AFFINE, (1, 0, dx, 0, 1, dy), resample=Image.BILINEAR)
    zk = 1 + 0.04 * (1 - ease(t / 0.25))
    if zk > 1.001 and i > 0:
        w2, h2 = int(W / zk), int(H / zk)
        img = img.crop(((W - w2) // 2, (H - h2) // 2, (W - w2) // 2 + w2, (H - h2) // 2 + h2)).resize((W, H), Image.BILINEAR)
    badge(img, T); caption(img, T)
    return img

# ------------------------------------------------------------ sonido
def make_audio(path):
    from scipy.signal import butter, sosfilt
    sr = SR; n = int(TOTAL * sr) + sr; out = np.zeros(n)
    rng = np.random.default_rng(7)
    def add(s, sig, g=1.0):
        i0 = int(s * sr); i1 = min(n, i0 + len(sig))
        if 0 <= i0 < n: out[i0:i1] += g * sig[:i1 - i0]
    def seg(d): return np.arange(int(d * sr)) / sr
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    noise = rng.standard_normal(n)
    bp = lambda lo, hi: sosfilt(butter(2, [lo, hi], btype="band", fs=sr, output="sos"), noise)
    wh = bp(400, 3500)
    def laud(f0, d=0.7):
        x = seg(d); return np.exp(-x * 5) * (np.sin(2 * np.pi * f0 * x) + 0.5 * np.sin(4 * np.pi * f0 * x) + 0.25 * np.sin(6 * np.pi * f0 * x)) * (1 - np.exp(-x * 500))
    # lira griega en modo frigio (E), 120 bpm + tambor
    e8 = 60 / 120 / 2
    esc = [64, 65, 67, 69, 71, 72, 74, 76]
    mel = [0, 2, 4, 2, 3, 1, 2, None, 4, 5, 4, 3, 2, 1, 0, None]
    bajo = [52, 52, 53, 53, 50, 50, 52, 52]
    k = 0; s = STARTS[1]
    while s < TOTAL - 1.0:
        if k % 4 == 0:
            x = seg(0.3); add(s, 0.16 * np.exp(-x * 10) * np.sin(2 * np.pi * (110 - 30 * x) * x))
        if k % 4 == 2:
            x = seg(0.12); add(s, 0.05 * np.exp(-x * 30) * bp(1500, 5000)[int(s * sr):int(s * sr) + len(x)])
        m = mel[k % len(mel)]
        if m is not None and k % 2 == 0: add(s, 0.045 * laud(hz(esc[m])))
        if k % 4 == 0: add(s, 0.04 * laud(hz(bajo[(k // 4) % len(bajo)]), 1.2))
        k += 1; s += e8
    S_ = STARTS
    for s0 in S_[1:-1]:
        x = seg(0.3); add(s0, 0.2 * wh[int(s0 * sr):int(s0 * sr) + len(x)] * np.sin(np.pi * x / 0.3) ** 2)
    x = seg(1.2); add(S_[1] + 0.2, 0.12 * np.sin(2 * np.pi * (200 + 600 * x) * x) * np.sin(np.pi * x / 1.2))   # portal
    x = seg(0.6); add(0.9, 0.15 * np.exp(-x * 5) * (np.sin(2 * np.pi * 659 * x) + np.sin(2 * np.pi * 988 * x)))
    x = seg(0.5); add(S_[2] + 0.2, 0.12 * np.exp(-x * 6) * (np.sin(2 * np.pi * 1047 * x) + np.sin(2 * np.pi * 1319 * x)))   # ding tienda
    x = seg(0.6); add(S_[3] + 0.1, 0.15 * np.exp(-x * 2) * (np.sin(2 * np.pi * 1319 * x) + np.sin(2 * np.pi * 1760 * x)))   # brillo Kostas
    x = seg(0.7); add(S_[4] + 0.05, 0.16 * np.exp(-x * 3) * np.sin(2 * np.pi * (900 - 500 * x) * x))   # susto
    x = seg(1.5); add(S_[5] + 0.1, 0.12 * np.exp(-x * 1.5) * (np.sin(2 * np.pi * 330 * x) + 0.5 * np.sin(2 * np.pi * 495 * x)))
    for kk in range(4):   # glu-glu del aceite
        x = seg(0.15); add(S_[6] + 0.3 + kk * 0.22, 0.1 * np.exp(-x * 20) * np.sin(2 * np.pi * (300 + 200 * x) * x))
    x = seg(0.4); add(S_[6] + tl(6, 0.55), 0.06 * np.exp(-x * 4) * bp(2500, 7000)[:len(x)])   # raspado
    for kk in range(3):   # plaf
        x = seg(0.3); add(S_[8] + 0.2 + kk * 0.45, 0.2 * np.exp(-x * 12) * bp(80, 600)[:len(x)])
    x = seg(0.8); add(S_[8] + tl(8, 0.4), 0.12 * np.sin(np.pi * x / 0.8) * wh[:len(x)])   # fiuuu
    x = seg(1.4); add(S_[9] + 0.05, 0.1 * np.exp(-x * 1.2) * (np.sin(2 * np.pi * 523 * x) + np.sin(2 * np.pi * 659 * x) + np.sin(2 * np.pi * 784 * x)))   # fanfarria
    x = seg(1.5); add(S_[9] + 0.1, 0.05 * bp(300, 2500)[:len(x)] * np.exp(-x * 1.5))   # aplausos
    x = seg(1.2); add(S_[11] + tl(11, 0.6), 0.12 * np.sin(2 * np.pi * (300 - 150 * x) * x) * np.exp(-x * 2))   # womp
    x = seg(1.0); add(S_[12] + DURS[12] - 0.9, 0.12 * np.sin(2 * np.pi * (300 + 600 * x) * x) * np.sin(np.pi * x))
    out = np.tanh(out * 1.3); out = out / (np.max(np.abs(out)) + 1e-9) * 0.3
    voice = np.zeros(n)
    for k, v in enumerate(VOZ):
        i0 = int((STARTS[k] + LEAD) * sr); i1 = min(n, i0 + len(v)); voice[i0:i1] += v[:i1 - i0] / (np.max(np.abs(v)) + 1e-9)
    voice *= 0.9
    env = np.convolve(np.abs(voice), np.ones(4410) / 4410, mode="same")
    mix = out * (1 - 0.5 * np.clip(env / 0.05, 0, 1)) + voice
    mix = mix[:int(TOTAL * sr)]; tt = np.arange(len(mix)) / sr
    mix *= np.clip((TOTAL - tt) / 0.5, 0, 1); mix = mix / np.max(np.abs(mix)) * 0.95
    wavfile.write(path, sr, (mix * 32767).astype(np.int16))

if __name__ == "__main__":
    if os.environ.get("PREVIEW"):
        ts = [float(x) for x in os.environ["PREVIEW"].split(",")]
        ims = [frame(T).resize((270, 480)) for T in ts]
        sheet = Image.new("RGB", (270 * 6, 480 * ((len(ims) + 5) // 6)))
        for k, im in enumerate(ims): sheet.paste(im, ((k % 6) * 270, (k // 6) * 480))
        sheet.save("sheet_eg.png"); print("TOTAL", round(TOTAL, 2), [round(s, 2) for s in STARTS]); sys.exit()
    if os.environ.get("BIG"):
        for j, T in enumerate(os.environ["BIG"].split(",")): frame(float(T)).save(f"big{j}.png")
        sys.exit()
    make_audio("audio.wav")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", "audio.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-tune", "animation", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    N = int(TOTAL * FPS)
    for k in range(N):
        p.stdin.write(frame(k / FPS).convert("RGB").tobytes())
        if k % 300 == 0: print(f"{k}/{N}", flush=True)
    p.stdin.close(); p.wait(); print("listo", OUT, TOTAL)
