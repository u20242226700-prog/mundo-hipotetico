#!/usr/bin/env python3
"""¿Qué pasaría si abres una BARBERÍA moderna en la Edad Media? — 08:00 del 2026-12-03 (estilo vector + cómic, motor v2)."""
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
DURS[0] += 0.4; DURS[1] += 0.2; DURS[6] += 0.2; DURS[8] += 0.2; DURS[10] += 0.3; DURS[11] += 0.8
STARTS = np.cumsum([0] + DURS).tolist(); TOTAL = STARTS[-1]
ENV = []
for v in VOZ:
    hop = SR // 60
    e = np.array([np.sqrt(np.mean(v[i:i + hop] ** 2)) for i in range(0, len(v), hop)])
    e = e / (np.percentile(e, 95) + 1e-6); ENV.append(np.convolve(e, np.ones(3) / 3, mode="same"))
def boca(k, t):
    i = int((t - LEAD) * 60)
    return float(np.clip(ENV[k][i] * 1.15 - 0.12, 0, 1)) if 0 <= i < len(ENV[k]) else 0.0

# quién habla en cada frase (etiqueta con el nombre junto al subtítulo; lección @bastiankra.ia)
QUIEN = ["", "", "N", "B", "N", "", "", "", "B", "", "", "N"]
NOMBRE = {"N": ("NICO", TURQ), "B": ("SIR BRUNO", (200, 50, 50))}

CHUNKS = [
    [("¿Qué pasaría si", []), ("abres una", []), ("BARBERÍA", ["BARBERÍA"]), ("en la Edad Media?", ["Media?"])],
    [("Nico cruza el portal", ["portal"]), ("y aparece en", []), ("un CASTILLO", ["CASTILLO"]), ("en el año 1300", ["1300"])],
    [("¡Barbería Nico,", ["Nico,"]), ("abierta!", []), ("¡Cortes DEGRADADOS", ["DEGRADADOS"]), ("a la moda!", [])],
    [("¡Barbero!", ["¡Barbero!"]), ("Sácame esta MUELA…", ["MUELA…"]), ("¡y de paso", []), ("una SANGRÍA!", ["SANGRÍA!"])],
    [("¿¡Una qué!?", ["qué!?"]), ("¡Yo solo", []), ("corto PELO!", ["PELO!"])],
    [("Dato real:", ["real:"]), ("los barberos", []), ("también sacaban", []), ("MUELAS", ["MUELAS"]), ("y hacían SANGRÍAS", ["SANGRÍAS"])],
    [("Por eso el poste", []), ("es ROJO", ["ROJO"]), ("y BLANCO:", ["BLANCO:"]), ("¡sangre y vendas!", ["vendas!"])],
    [("Nico mejor le hace", []), ("un DEGRADADO…", ["DEGRADADO…"]), ("y Bruno se olvida", []), ("de la muela", ["muela"])],
    [("¡Por mis barbas!", ["barbas!"]), ("¡Me veo…", []), ("GUAPÍSIMO!", ["GUAPÍSIMO!"])],
    [("Ahora TODO el castillo", ["TODO"]), ("quiere degradado:", []), ("los guardias, el REY…", ["REY…"]), ("¡hasta el CABALLO!", ["CABALLO!"])],
    [("Y cuando llega", []), ("el ejército ENEMIGO…", ["ENEMIGO…"]), ("no ataca:", []), ("¡hace FILA", ["FILA"]), ("para pedir TURNO!", ["TURNO!"])],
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

# ------------------------------------------------------------ CASTILLO (Edad Media, año 1300)
CIELO = ((96, 150, 220), (250, 214, 170))
PIEDRA, PIEDRA_D, PIEDRA_L = (150, 146, 156), (112, 108, 124), (184, 180, 188)

def torre(dr, x, base, w, h, s=1.0, techo=(60, 70, 140), flag=(200, 50, 50), t=0):
    dr.rrect(x - w / 2, base - h, x + w / 2, base, 0, PIEDRA, shade=True)
    dr.rrect(x + w * 0.15, base - h, x + w / 2, base, 0, PIEDRA_D, nolin=True)
    for k in range(int(h / 60)):
        yy = base - 30 - k * 60
        for j in range(3): dr.rrect(x - w / 2 + 8 + j * w / 3 + (k % 2) * 20, yy - 20, x - w / 2 + j * w / 3 + w / 3 - 8 + (k % 2) * 20, yy + 18, 4, PIEDRA_L if (j + k) % 3 else PIEDRA, nolin=True)
    dr.rrect(x - 14 * s, base - h * 0.6, x + 14 * s, base - h * 0.6 + 60 * s, 12 * s, (40, 34, 46))
    dr.poly([(x - w / 2 - 20, base - h), (x + w / 2 + 20, base - h), (x, base - h - w * 1.1)], techo)
    dr.poly([(x, base - h), (x + w / 2 + 20, base - h), (x, base - h - w * 1.1)], tuple(int(c * 0.78) for c in techo), nolin=True)
    fy = base - h - w * 1.1
    dr.line([(x, fy), (x, fy - 90 * s)], (60, 50, 40), 6 * s)
    wv = math.sin(t * 5 + x) * 12 * s
    dr.poly([(x, fy - 90 * s), (x + 80 * s, fy - 75 * s + wv), (x, fy - 55 * s)], flag)

def muralla(dr, y0, y1, x0=-700, x1=1800):
    dr.rrect(x0, y0, x1, y1, 0, PIEDRA, shade=True)
    for k in range(int((y1 - y0) / 70) + 1):
        yy = y0 + 35 + k * 70
        for j in range(int((x1 - x0) / 150) + 1):
            xx = x0 + j * 150 + (k % 2) * 75
            dr.rrect(xx + 6, yy - 28, xx + 144, yy + 28, 6, PIEDRA_L if (j + k) % 4 == 0 else PIEDRA_D if (j + k) % 4 == 2 else PIEDRA, nolin=True)
    for j in range(int((x1 - x0) / 140) + 1):   # almenas
        xx = x0 + j * 140
        dr.rrect(xx, y0 - 80, xx + 80, y0 + 2, 0, PIEDRA, shade=True)

def patio(dr, t, gy=1300, cielo_=CIELO, sol=True, puerta=False):
    cielo_degradado(dr, -900, gy, cielo_[0], cielo_[1])
    if sol: dr.ell(220, 520, 110, 110, (255, 236, 190), nolin=True)
    for k in range(4):   # nubes
        xx = (k * 420 + t * 20) % 2400 - 700
        for dx, dy, r in ((0, 0, 70), (70, -20, 60), (130, 10, 55), (-60, 10, 50)): dr.ell(xx + dx, 260 + k * 90 + dy, r, r * 0.7, (252, 248, 244), nolin=True)
    colinas_capas(dr, gy - 260, [(150, 170, 200), (120, 150, 130), (96, 128, 100)], t, seed=3, amp=60)
    torre(dr, -120, gy - 120, 230, 700, 1.0, t=t)
    torre(dr, 1220, gy - 120, 230, 760, 1.0, techo=(140, 50, 60), flag=(60, 70, 160), t=t)
    muralla(dr, gy - 520, gy - 40)
    if puerta:
        dr.chord(540, gy - 40, 220, 330, 180, 360, (40, 30, 36))
        dr.rrect(320, gy - 360, 760, gy - 40, 0, (40, 30, 36), nolin=True)
        for k in range(6): dr.line([(360 + k * 75, gy - 360), (360 + k * 75, gy - 40)], (90, 80, 90), 12)
    dr.rrect(-700, gy - 40, 1800, 2700, 0, (178, 160, 136))
    for k in range(10):   # empedrado
        yy = gy + k * k * 10 + k * 40
        for j in range(16):
            xx = -700 + j * 170 + (k % 2) * 85
            dr.ell(xx, yy, 70 + k * 6, 18 + k * 4, (196, 178, 152) if (j + k) % 2 else (164, 146, 124), nolin=True)

def poste(dr, x, y, h, t, s=1.0):
    """Poste de barbería rojo y blanco que gira (franjas diagonales que suben)."""
    S = lambda v: v * s; w = S(70)
    dr.rrect(x - w / 2 - S(12), y - h - S(50), x + w / 2 + S(12), y - h, S(16), (200, 170, 70))
    dr.rrect(x - w / 2 - S(12), y, x + w / 2 + S(12), y + S(50), S(16), (200, 170, 70))
    dr.rrect(x - w / 2, y - h, x + w / 2, y, S(10), (250, 248, 244), shade=True)
    ph = (t * 1.2) % 1
    for k in range(-2, int(h / S(110)) + 3):
        y0 = y - (k + ph) * S(110)
        pts = [(x - w / 2, y0), (x + w / 2, y0 - S(55)), (x + w / 2, y0 - S(90)), (x - w / 2, y0 - S(35))]
        pts = [(px, min(y, max(y - h, py))) for px, py in pts]
        if abs(pts[0][1] - pts[2][1]) > 2: dr.poly(pts, (210, 40, 46) if k % 2 == 0 else (250, 248, 244), nolin=True)
    dr.ell(x, y - h - S(70), S(26), S(26), (200, 170, 70))

def tienda(dr, x, gy, s=1.0, t=0):
    S = lambda v: v * s
    dr.rrect(x - S(420), gy - S(700), x + S(420), gy, 0, (150, 100, 60), shade=True)
    for k in range(9): dr.line([(x - S(420) + k * S(105), gy - S(700)), (x - S(420) + k * S(105), gy)], (120, 80, 48), S(8), nolin=True)
    for k in range(8):   # toldo a rayas turquesa/blanco
        x0 = x - S(470) + k * S(118)
        dr.poly([(x0, gy - S(760)), (x0 + S(118), gy - S(760)), (x0 + S(118), gy - S(640)), (x0, gy - S(640))], TURQ if k % 2 == 0 else (250, 248, 240))
        dr.chord(x0 + S(59), gy - S(640), S(59), S(40), 0, 180, TURQ if k % 2 == 0 else (250, 248, 240))
    dr.rrect(x - S(330), gy - S(900), x + S(330), gy - S(780), S(16), (250, 240, 210))
    dr.text(x, gy - S(840), "BARBERÍA NICO", S(70), (60, 40, 30), f=F_BLACK)
    dr.rrect(x - S(250), gy - S(600), x + S(250), gy - S(300), S(10), (250, 240, 210))
    dr.text(x, gy - S(510), "DEGRADADOS", S(54), (200, 50, 50), f=F_BLACK)
    dr.text(x, gy - S(400), "1 MONEDA", S(46), (60, 40, 30), f=F_BLACK)
    poste(dr, x + S(520), gy - S(60), S(520), t, s)

def tijeras(dr, x, y, s=1.0, t=0, abre=None):
    S = lambda v: v * s; a = 0.35 * (abs(math.sin(t * 12)) if abre is None else abre)
    for sg in (-1, 1):
        ang = sg * a
        ex, ey = x + math.sin(ang) * S(40), y - math.cos(ang) * S(150)
        dr.poly([(x, y), (ex - S(10), ey), (ex + S(10), ey)], (200, 206, 220))
        hx_, hy_ = x - math.sin(ang) * S(60), y + math.cos(ang) * S(60)
        dr.ell(hx_, hy_, S(26), S(26), TURQ); dr.ell(hx_, hy_, S(12), S(12), (250, 248, 244), nolin=True)
    dr.ell(x, y, S(8), S(8), INK)

def maquinilla(dr, x, y, s=1.0, t=0):
    S = lambda v: v * s; j = math.sin(t * 90) * S(3)
    dr.rrect(x - S(36) + j, y - S(130), x + S(36) + j, y + S(60), S(26), (40, 44, 56), shade=True)
    dr.rrect(x - S(40) + j, y - S(160), x + S(40) + j, y - S(122), S(6), (200, 206, 220))
    dr.ell(x + j, y - S(30), S(12), S(12), TURQ)

def mechones(dr, t, x, y, n=10, s=1.0, col=(110, 70, 40)):
    for k in range(n):
        ph = (t * 0.9 + k / n) % 1
        xx = x + math.sin(k * 2.3) * 220 * s + math.sin(t * 3 + k) * 30
        yy = y + ph * 700 * s
        a = t * 4 + k
        dr.line([(xx, yy), (xx + math.cos(a) * 30 * s, yy + math.sin(a) * 18 * s)], col, 9 * s, nolin=True)

@personaje
def bruno(dr, x, y, s, t, mouth=0.0, expr="angry", pelo="largo", arms=(20, 20), look=(0, 0), hinchado=True, sentado=False, eyes_closed=False):
    """Sir Bruno: caballero grandote con cota de malla, sobreveste roja con escudo amarillo, bigote naranja enorme."""
    S = lambda v: v * s; skin = (240, 192, 160); bob = S(5) * math.sin(t * 2.2)
    malla, malla_d = (150, 156, 170), (120, 126, 140)
    if not sentado:
        for sx in (-1, 1):
            dr.rrect(x + sx * S(70) - S(44), y - S(300), x + sx * S(70) + S(44), y - S(40), S(30), malla)
            dr.rrect(x + sx * S(70) - S(56), y - S(70), x + sx * S(70) + S(62) * (1 if sx > 0 else 0.6), y, S(18), (80, 56, 40))
    dr.rrect(x - S(190), y - S(640) + bob, x + S(190), y - S(250), S(90), malla, shade=True)
    for k in range(7): dr.line([(x - S(170), y - S(600) + k * S(50) + bob), (x + S(170), y - S(600) + k * S(50) + bob)], malla_d, S(4), nolin=True)
    dr.poly([(x - S(150), y - S(600) + bob), (x + S(150), y - S(600) + bob), (x + S(170), y - S(220)), (x - S(170), y - S(220))], (196, 46, 50))
    dr.poly([(x - S(70), y - S(520) + bob), (x + S(70), y - S(520) + bob), (x + S(70), y - S(420)), (x, y - S(350)), (x - S(70), y - S(420))], (246, 200, 60))
    dr.ell(x, y - S(450), S(26), S(26), (196, 46, 50), nolin=True)
    dr.rrect(x - S(176), y - S(300), x + S(176), y - S(260), S(8), (90, 60, 40))
    hands = []
    for sx, a in ((-1, arms[0]), (1, arms[1])):
        shx, shy = x + sx * S(170), y - S(570) + bob
        ar = math.radians(a); hx_, hy_ = shx + sx * math.sin(ar) * S(250), shy + math.cos(ar) * S(250)
        dr.line([(shx, shy), (hx_, hy_)], malla, S(80)); dr.ell(hx_, hy_, S(42), S(42), (90, 70, 56)); hands.append((hx_, hy_))
    hx, hy = x, y - S(820) + bob
    pc = (120, 74, 40)
    if pelo == "largo":   # melena larga y despeinada detrás
        dr.ell(hx, hy - S(20), S(200), S(190), pc)
        for k in range(7):
            a = math.radians(-160 + k * 24)
            dr.poly([(hx + math.cos(a) * S(150), hy + S(40)), (hx + math.cos(a) * S(230), hy + S(190) + (k % 2) * S(40)), (hx + math.cos(a) * S(120), hy + S(120))], pc)
    dr.ell(hx, hy, S(168), S(170), skin, shade=True)
    if hinchado:   # cachete hinchado con venda amarrada en la cabeza
        dr.ell(hx + S(120), hy + S(60), S(90), S(80), (246, 170, 150))
        dr.poly([(hx + S(100), hy - S(170)), (hx + S(170), hy - S(150)), (hx + S(200), hy + S(120)), (hx + S(130), hy + S(140))], (250, 248, 240))
        dr.poly([(hx + S(40), hy - S(200)), (hx + S(20), hy - S(270)), (hx + S(80), hy - S(240))], (250, 248, 240))
        dr.poly([(hx + S(60), hy - S(200)), (hx + S(130), hy - S(270)), (hx + S(110), hy - S(200))], (250, 248, 240))
    if pelo == "largo":
        dr.chord(hx, hy - S(40), S(172), S(150), 180, 360, pc)
        for k in range(5): dr.poly([(hx - S(160) + k * S(70), hy - S(120)), (hx - S(120) + k * S(70), hy - S(40)), (hx - S(90) + k * S(70), hy - S(120))], pc)
    else:   # DEGRADADO: lados cortos (más claros abajo) y tupé alto brillante
        dr.chord(hx, hy - S(40), S(170), S(146), 180, 360, (80, 52, 34))
        for k in range(3):
            dr.rrect(hx - S(170) + k * S(4), hy - S(70) + k * S(20), hx - S(130), hy - S(50) + k * S(20), S(6), (150, 110, 80), nolin=True)
            dr.rrect(hx + S(130), hy - S(70) + k * S(20), hx + S(170) - k * S(4), hy - S(50) + k * S(20), S(6), (150, 110, 80), nolin=True)
        dr.ell(hx + S(10), hy - S(150), S(140), S(80), pc, shade=True)
        dr.ell(hx + S(70), hy - S(200), S(90), S(55), pc)
        dr.line([(hx - S(50), hy - S(185)), (hx + S(60), hy - S(225))], (200, 150, 100), S(12), nolin=True)
        dr.line([(hx - S(140), hy - S(110)), (hx - S(60), hy - S(130))], (250, 250, 250), S(5), nolin=True)   # raya de la tijera
    for sx in (-1, 1): dr.ell(hx + sx * S(166), hy + S(10), S(28), S(40), skin)
    blink = (t % 3.3) < 0.12
    for sx in (-1, 1):
        ex, ey = hx + sx * S(62), hy - S(10)
        if eyes_closed or blink:
            dr.rrect(ex - S(30), ey - S(4), ex + S(30), ey + S(6), S(4), INK)
        else:
            big = 1.3 if expr in ("shock", "wow") else 1.0
            dr.ell(ex, ey, S(30) * big, S(34) * big, (255, 255, 255))
            dr.ell(ex + look[0] * S(10), ey + look[1] * S(10), S(15), S(18), INK)
            dr.ell(ex + look[0] * S(10) - S(5), ey + look[1] * S(10) - S(6), S(5), S(5), (255, 255, 255), nolin=True)
        tilt = {"angry": 26, "happy": -12, "wow": -18, "pain": -22}.get(expr, 0) * sx
        dr.line([(ex - S(44), ey - S(56) + S(tilt) * 0.5), (ex + S(44), ey - S(56) - S(tilt) * 0.5)], (110, 60, 30), S(20))
    dr.ell(hx, hy + S(50), S(36), S(30), (226, 150, 120))   # nariz
    mo = clamp(mouth)
    if mo > 0.06: dr.ell(hx, hy + S(122), S(44 + 10 * mo), S(10 + 44 * mo), (110, 30, 40))
    elif expr in ("happy", "wow"): dr.chord(hx, hy + S(112), S(46), S(30), 0, 180, (110, 30, 40))
    else: dr.line([(hx - S(36), hy + S(122)), (hx + S(36), hy + S(118))], (110, 30, 40), S(9))
    for sx in (-1, 1):   # bigote enorme naranja
        dr.poly([(hx, hy + S(80)), (hx + sx * S(150), hy + S(90)), (hx + sx * S(190), hy + S(50)), (hx + sx * S(170), hy + S(120)), (hx + sx * S(20), hy + S(110))], (220, 120, 50))
    return dict(head=(hx, hy), hands=hands)

@personaje
def guardia(dr, x, y, s, t, k=0, fade=True, col=(60, 80, 160), lanza=True, face=1, mouth=0.0, casco=False):
    S = lambda v: v * s; bob = S(6) * abs(math.sin(t * 3 + k)); y = y - bob
    for sx in (-1, 1): dr.rrect(x + sx * S(40) - S(24), y - S(240), x + sx * S(40) + S(24), y, S(14), (90, 70, 60))
    dr.rrect(x - S(110), y - S(520), x + S(110), y - S(210), S(50), (150, 156, 170), shade=True)
    dr.poly([(x - S(100), y - S(500)), (x + S(100), y - S(500)), (x + S(116), y - S(200)), (x - S(116), y - S(200))], col)
    dr.rrect(x - S(20), y - S(500), x + S(20), y - S(200), 0, (246, 200, 60), nolin=True)
    if lanza:
        dr.line([(x + face * S(150), y - S(900)), (x + face * S(150), y + S(10))], (110, 80, 50), S(14))
        dr.poly([(x + face * S(150) - S(24), y - S(900)), (x + face * S(150), y - S(990)), (x + face * S(150) + S(24), y - S(900))], (200, 206, 220))
    dr.line([(x + face * S(100), y - S(470)), (x + face * S(150), y - S(330))], (150, 156, 170), S(40))
    hx, hy = x, y - S(640)
    dr.ell(hx, hy, S(120), S(122), (236, 190, 156), shade=True)
    if casco:
        dr.chord(hx, hy - S(10), S(130), S(130), 180, 360, (170, 176, 190))
        dr.rrect(hx - S(10), hy - S(130), hx + S(10), hy + S(40), S(4), (150, 156, 170))
    elif fade:
        dr.chord(hx, hy - S(30), S(122), S(100), 180, 360, (70, 46, 30))
        dr.ell(hx + S(10), hy - S(110), S(100), S(55), (110, 70, 40), shade=True)
        dr.ell(hx + S(50), hy - S(145), S(60), S(36), (110, 70, 40))
        dr.line([(hx - S(110), hy - S(70)), (hx - S(50), hy - S(90))], (250, 250, 250), S(4), nolin=True)
    for sx in (-1, 1):
        dr.ell(hx + sx * S(42) + face * S(8), hy, S(18), S(22), (255, 255, 255)); dr.ell(hx + sx * S(42) + face * S(14), hy + S(2), S(9), S(12), INK)
    mo = clamp(mouth)
    if mo > 0.05: dr.ell(hx + face * S(8), hy + S(70), S(24), S(8 + 22 * mo), (110, 30, 40))
    else: dr.chord(hx + face * S(8), hy + S(60), S(30), S(20), 0, 180, (110, 30, 40))

@personaje
def rey(dr, x, y, s, t, mouth=0.0):
    S = lambda v: v * s; bob = S(4) * math.sin(t * 2)
    dr.poly([(x - S(170), y), (x - S(120), y - S(560) + bob), (x + S(120), y - S(560) + bob), (x + S(170), y)], (110, 50, 140), shade=True)
    dr.poly([(x - S(176), y), (x - S(176), y - S(60)), (x + S(176), y - S(60)), (x + S(176), y)], (250, 248, 244))
    for k in range(6): dr.ell(x - S(140) + k * S(56), y - S(30), S(8), S(12), INK, nolin=True)
    dr.rrect(x - S(150), y - S(580) + bob, x + S(150), y - S(500) + bob, S(30), (250, 248, 244))
    hx, hy = x, y - S(700) + bob
    dr.ell(hx, hy, S(130), S(132), (240, 196, 164), shade=True)
    dr.chord(hx, hy - S(30), S(132), S(100), 180, 360, (90, 60, 40))   # degradado
    for k in range(3): dr.rrect(hx - S(132), hy - S(60) + k * S(16), hx - S(100), hy - S(46) + k * S(16), S(4), (170, 130, 100), nolin=True)
    dr.poly([(hx - S(110), hy + S(40)), (hx + S(110), hy + S(40)), (hx + S(60), hy + S(200)), (hx, hy + S(230)), (hx - S(60), hy + S(200))], (230, 226, 220))
    for sx in (-1, 1):
        dr.ell(hx + sx * S(46), hy - S(10), S(20), S(24), (255, 255, 255)); dr.ell(hx + sx * S(46), hy - S(8), S(10), S(13), INK)
    mo = clamp(mouth)
    if mo > 0.05: dr.ell(hx, hy + S(80), S(24), S(8 + 20 * mo), (110, 30, 40))
    dr.poly([(hx - S(110), hy - S(110)), (hx - S(120), hy - S(230)), (hx - S(60), hy - S(160)), (hx, hy - S(250)), (hx + S(60), hy - S(160)), (hx + S(120), hy - S(230)), (hx + S(110), hy - S(110))], (246, 200, 60))
    for dx in (-60, 0, 60): dr.ell(hx + S(dx), hy - S(140), S(12), S(12), (200, 40, 50) if dx else TURQ, nolin=True)

@personaje
def caballo(dr, x, y, s, t, face=1, fade=True):
    S = lambda v: v * s; F = lambda dx: x + face * S(dx); col = (150, 96, 60); cold = (120, 74, 46)
    for k, dx in enumerate((-170, -110, 120, 180)):
        sw = math.sin(t * 3 + k) * S(6)
        dr.rrect(F(dx) - S(22) + sw, y - S(280), F(dx) + S(22) + sw, y - S(30), S(14), col if k % 2 else cold)
        dr.rrect(F(dx) - S(28) + sw, y - S(40), F(dx) + S(28) + sw, y, S(8), (60, 46, 40))
    dr.ell(x, y - S(330), S(260), S(120), col, shade=True)
    dr.poly([(F(150), y - S(380)), (F(230), y - S(620)), (F(320), y - S(600)), (F(260), y - S(320))], col)
    dr.ell(F(310), y - S(610), S(90), S(56), col, shade=True)
    dr.ell(F(380), y - S(580), S(50), S(40), (200, 150, 120))
    dr.ell(F(390), y - S(590), S(8), S(8), INK, nolin=True)
    dr.ell(F(300), y - S(635), S(16), S(18), (255, 255, 255)); dr.ell(F(306), y - S(633), S(8), S(10), INK)
    dr.poly([(F(260), y - S(650)), (F(240), y - S(720)), (F(285), y - S(660))], col)
    mane = (50, 34, 26)
    if fade:   # crin con degradado: cortita y con tupé
        dr.poly([(F(150), y - S(420)), (F(225), y - S(640)), (F(250), y - S(630)), (F(180), y - S(410))], (110, 80, 60))
        dr.poly([(F(230), y - S(650)), (F(240), y - S(740)), (F(320), y - S(700)), (F(290), y - S(650))], mane)
    else:
        for k in range(5): dr.poly([(F(150 + k * 18), y - S(400 + k * 50)), (F(110 + k * 18), y - S(380 + k * 50)), (F(170 + k * 18), y - S(440 + k * 50))], mane)
    dr.poly([(F(-250), y - S(360)), (F(-330), y - S(200)), (F(-290), y - S(180)), (F(-240), y - S(320))], mane)

@personaje
def enemigo(dr, x, y, s, t, k=0, face=1, ticket=True):
    S = lambda v: v * s; bob = S(5) * abs(math.sin(t * 2.5 + k)); y = y - bob; col = (60, 120, 70)
    for sx in (-1, 1): dr.rrect(x + sx * S(38) - S(22), y - S(230), x + sx * S(38) + S(22), y, S(14), (70, 60, 56))
    dr.rrect(x - S(100), y - S(500), x + S(100), y - S(200), S(46), col, shade=True)
    dr.ell(x - face * S(90), y - S(360), S(80), S(110), (220, 200, 70))   # escudo
    dr.ell(x - face * S(90), y - S(360), S(40), S(60), col, nolin=True)
    hx, hy = x, y - S(620)
    dr.ell(hx, hy, S(110), S(112), (236, 196, 160), shade=True)
    dr.chord(hx, hy - S(10), S(120), S(120), 180, 360, (110, 116, 130))
    dr.rrect(hx - S(126), hy - S(26), hx + S(126), hy - S(4), S(6), (90, 96, 110))
    for sx in (-1, 1):
        dr.ell(hx + sx * S(40) + face * S(8), hy + S(20), S(16), S(20), (255, 255, 255)); dr.ell(hx + sx * S(40) + face * S(14), hy + S(22), S(8), S(10), INK)
    dr.chord(hx + face * S(10), hy + S(70), S(26), S(16), 0, 180, (110, 30, 40))
    if ticket:
        tx, ty = x + face * S(150), y - S(470)
        dr.line([(x + face * S(80), y - S(430)), (tx, ty)], col, S(36))
        dr.rrect(tx - S(40), ty - S(70), tx + S(40), ty, S(6), (250, 248, 240))
        dr.text(tx, ty - S(35), str(240 + k), S(30), INK, f=F_BLACK)

def espejo(dr, x, y, s=1.0):
    S = lambda v: v * s
    dr.line([(x, y + S(110)), (x, y + S(320))], (150, 100, 60), S(30))
    dr.ell(x, y, S(110), S(130), (200, 160, 60))
    dr.ell(x, y, S(90), S(110), (200, 230, 246))
    dr.line([(x - S(40), y - S(60)), (x + S(10), y - S(90))], (255, 255, 255), S(10), nolin=True)

def brillos(dr, t, pts, s=1.0):
    for k, (x, y) in enumerate(pts):
        r = (30 + 20 * abs(math.sin(t * 5 + k))) * s
        dr.poly([(x, y - r), (x + r * 0.25, y - r * 0.25), (x + r, y), (x + r * 0.25, y + r * 0.25), (x, y + r), (x - r * 0.25, y + r * 0.25), (x - r, y), (x - r * 0.25, y - r * 0.25)], (255, 240, 120))

def muela(dr, x, y, s=1.0):
    S = lambda v: v * s
    dr.poly([(x - S(120), y - S(80)), (x - S(80), y - S(140)), (x, y - S(110)), (x + S(80), y - S(140)), (x + S(120), y - S(80)), (x + S(110), y + S(40)), (x + S(60), y + S(200)), (x + S(20), y + S(60)), (x - S(20), y + S(60)), (x - S(60), y + S(200)), (x - S(110), y + S(40))], (250, 248, 240), shade=True)

def tenazas(dr, x, y, s=1.0, a=0.2):
    S = lambda v: v * s
    for sg in (-1, 1):
        dr.line([(x, y), (x + sg * S(60), y + S(300))], (120, 126, 140), S(20))
        dr.line([(x, y), (x + sg * S(40) * (1 + a), y - S(110))], (150, 156, 170), S(24))
    dr.ell(x, y, S(14), S(14), INK)

SHOTS = []
def shot(fn): SHOTS.append(fn); return fn
def tl(k, frac): return LEAD + len(VOZ[k]) / SR * frac

@shot
def s01(t, D, T):   # gancho: Nico barbero con tijeras frente a su barbería en el patio del castillo
    cam = Cam(560, 1080 + 330 - t * 18, 1.15 + t * 0.03)
    dr = Lienzo(cam); patio(dr, t, gy=1380)
    tienda(dr, 470, 2080, 0.95, t)
    info = nico(dr, 520, 1990, 0.74, t, traje="barbero", arms=(115, 30), elbows=(-25, 0), expr="happy", look=(-0.3, -0.3))
    hx, hy = info["hands"][0]; tijeras(dr, hx, hy - 30, 1.0, t)
    f_ = tinta(dr); img = acabado(f_, T)
    if t > 0.9: burst(img, "¡BARBERÍA!", 540, 470, 140, t - 0.9, col=(255, 210, 60), ang=-7)
    return img, 0

@shot
def s02(t, D, T):   # portal → castillo medieval
    cam = Cam(540, 1080 + 120 - t * 20, 0.95 + 0.02 * t)
    dr = Lienzo(cam); patio(dr, t, gy=1350, puerta=True)
    o = ease(t / 0.4) * (1 - ease((t - D + 0.6) / 0.4))
    portal(dr, 250, 1500, 210, t, o)
    u = clamp((t - 0.5) / 0.8)
    if t > 0.5:
        nico(dr, lerp(250, 640, eob(u)), 1960, 0.7, t, traje="barbero", arms=(30, 150) if t > 2 else (20, 20), elbows=(0, 30), expr="shock" if t < 1.6 else "happy", look=(0.4, -0.5))
    guardia(dr, 980, 1800, 0.5, t, 0, fade=False, casco=True, face=-1)
    f_ = tinta(dr); img = acabado(f_, T)
    if t > 1.3: cartel(img, t - 1.3, "EDAD MEDIA", "AÑO 1300", y=330)
    return img, 0

@shot
def s03(t, D, T):   # "¡Barbería Nico abierta! ¡Cortes degradados!"
    cam = Cam(540, 1080 + 420, 1.22 + t * 0.03)
    dr = Lienzo(cam); patio(dr, t, gy=1380)
    tienda(dr, 480, 2080, 1.0, t)
    info = nico(dr, 560, 2000, 0.68, t, traje="barbero", arms=(115, 115), elbows=(-25, -25), expr="happy", mouth=boca(2, t), look=(0.3, 0))
    hx, hy = info["hands"][1]; maquinilla(dr, hx, hy - 30, 0.9, t)
    hx, hy = info["hands"][0]; tijeras(dr, hx, hy - 30, 0.9, t)
    for k, x in enumerate((70, 1010)):   # campesinos curiosos de fondo
        dr.rrect(x - 80, 2090 - 360, x + 80, 2090, 50, (150, 120, 80) if k else (120, 110, 90), shade=True)
        dr.ell(x, 2090 - 450, 95, 95, (236, 196, 160), shade=True)
        dr.chord(x, 2090 - 470, 98, 90, 180, 360, (110, 100, 80))
        for sx in (-1, 1): dr.ell(x + sx * 34, 2090 - 440, 11, 14, INK, nolin=True)
        dr.ell(x, 2090 - 390, 16, 10, (110, 30, 40), nolin=True)
    f_ = tinta(dr); img = acabado(f_, T)
    if t > tl(2, 0.55): burst(img, "¡DEGRADADOS!", 560, 430, 110, t - tl(2, 0.55), col=(120, 240, 200), ang=5)
    return img, 0

@shot
def s04(t, D, T):   # Sir Bruno entra con la muela hinchada
    cam = Cam(540, 1100 - t * 12, 1.42 + t * 0.04)
    dr = Lienzo(cam); patio(dr, t, gy=1380)
    bruno(dr, 540, 1960, 0.95, t, mouth=boca(3, t), expr="pain", look=(-0.3, 0))
    f_ = tinta(dr); img = acabado(f_, T)
    tarjeta_nombre(img, t - 0.1, "SIR BRUNO", "caballero · le duele una muela")
    if t > tl(3, 0.75): burst(img, "¿¡SANGRÍA!?", 760, 800, 90, t - tl(3, 0.75), col=(255, 90, 90), ang=8)
    return img, 3

@shot
def s05(t, D, T):   # Nico escandalizado (primer plano)
    cam = Cam(540, 1240, 1.9 + t * 0.08)
    dr = Lienzo(cam); patio(dr, t, gy=1380); tienda(dr, 480, 2080, 1.0, t)
    nico(dr, 540, 1950, 0.72, t, traje="barbero", arms=(160, 160), elbows=(40, 40), expr="shock", mouth=boca(4, t), look=(0, -0.2), sweat=True)
    f_ = tinta(dr); img = acabado(f_, T)
    if t > tl(4, 0.5): burst(img, "¡SOLO PELO!", 540, 470, 120, t - tl(4, 0.5), col=(255, 214, 10), ang=-6)
    return img, 4

@shot
def s06(t, D, T):   # dato real: barberos-dentistas (pergamino)
    cam = Cam(540, 1080 + 300, 1.05 + t * 0.02)
    dr = Lienzo(cam, bg=(40, 26, 20))
    dr.rrect(-700, -900, 1800, 2700, 0, (70, 44, 34))
    dr.rrect(60, 650, 1020, 2050, 30, (236, 214, 166), shade=True)
    for k in range(9): dr.line([(140, 1500 + k * 55), (940 - (k % 3) * 120, 1500 + k * 55)], (190, 160, 120), 6, nolin=True)
    muela(dr, 370, 1290, 1.0 + 0.05 * math.sin(t * 6))
    tenazas(dr, 730, 1250, 1.1, 0.3 * abs(math.sin(t * 4)))
    dr.ell(540, 1620, 160, 40, (120, 120, 130))   # cuenco
    dr.chord(540, 1590, 160, 110, 0, 180, (150, 156, 170))
    f_ = tinta(dr); add_cono(f_, 540, 0, 1900, 140, 900, (255, 230, 170), 0.22); img = acabado(f_, T)
    ficha(img, max(0, t - 0.05), "DATO REAL", 300, col=(255, 214, 10))
    if t > tl(5, 0.55): ficha(img, t - tl(5, 0.55), "BARBERO = DENTISTA", 460, col=(250, 240, 210), fg=(170, 40, 40), size=64)
    return img, 0

@shot
def s07(t, D, T):   # el poste rojo y blanco: sangre y vendas
    cam = Cam(540, 1150, 1.25 + t * 0.05)
    dr = Lienzo(cam); patio(dr, t, gy=1380)
    poste(dr, 540, 1900, 1250, t * 1.6, 2.0)
    f_ = tinta(dr); img = acabado(f_, T)
    d = ImageDraw.Draw(img)
    if t > tl(6, 0.3):
        k = eob((t - tl(6, 0.3)) / 0.3)
        d.rounded_rectangle([40, 700, 400, 820], radius=24, fill=(210, 40, 46), outline=INK, width=7)
        d.text((220, 760), "SANGRE", font=font(58 * k + 1), fill=(255, 255, 255), anchor="mm", stroke_width=4, stroke_fill=INK)
    if t > tl(6, 0.55):
        k = eob((t - tl(6, 0.55)) / 0.3)
        d.rounded_rectangle([680, 1000, 1040, 1120], radius=24, fill=(250, 248, 244), outline=INK, width=7)
        d.text((860, 1060), "VENDAS", font=font(58 * k + 1), fill=INK, anchor="mm")
    return img, 0

@shot
def s08(t, D, T):   # Nico le hace el degradado: pelo volando
    cam = Cam(540, 1180, 1.35 + t * 0.04, sx=4 * math.sin(t * 30))
    dr = Lienzo(cam); patio(dr, t, gy=1380); tienda(dr, 480, 2080, 1.0, t)
    dr.rrect(300, 1700, 760, 1760, 10, (120, 80, 50)); dr.rrect(330, 1760, 360, 2000, 6, (120, 80, 50)); dr.rrect(700, 1760, 730, 2000, 6, (120, 80, 50))
    u = clamp(t / (D * 0.9))
    bruno(dr, 520, 2000, 0.72, t, expr="happy" if u > 0.6 else "pain", pelo="fade" if u > 0.55 else "largo", hinchado=u < 0.55, sentado=True, eyes_closed=u < 0.55, sombra=False)
    info = nico(dr, 860, 2040, 0.62, t, traje="barbero", arms=(130, 20), elbows=(-30, 0), expr="smug", look=(-0.6, -0.2))
    hx, hy = info["hands"][0]; maquinilla(dr, hx - 10, hy - 20, 0.9, t)
    mechones(dr, t, 520, 900, 14, 1.0)
    f_ = tinta(dr); img = acabado(f_, T)
    burst(img, "¡BZZZZ!", 300, 470, 120, t, col=(120, 240, 200), ang=-8)
    return img, 2

@shot
def s09(t, D, T):   # "¡Por mis barbas! ¡Me veo… guapísimo!"
    cam = Cam(560, 1080 - t * 10, 1.55 + t * 0.05)
    dr = Lienzo(cam); patio(dr, t, gy=1380)
    info = bruno(dr, 480, 1980, 0.92, t, mouth=boca(8, t), expr="wow", pelo="fade", hinchado=False, arms=(20, 120), look=(0.5, -0.2))
    hx, hy = info["hands"][1]; espejo(dr, hx + 60, hy - 200, 1.0)
    if t > tl(8, 0.55): brillos(dr, t, [(260, 560), (720, 520), (300, 980), (820, 900)], 1.2)
    f_ = tinta(dr); img = acabado(f_, T)
    if t > tl(8, 0.6): burst(img, "¡GUAPÍSIMO!", 540, 450, 120, t - tl(8, 0.6), col=(255, 140, 200), ang=6)
    return img, 0

@shot
def s10(t, D, T):   # todos con degradado: guardias, rey… ¡y el caballo!
    cam = Cam(230 + t * 140, 1480, 1.25)
    dr = Lienzo(cam); patio(dr, t, gy=1350)
    for k, x in enumerate((-120, 140)):
        guardia(dr, x, 1960, 0.72, t, k, fade=True, face=1)
    rey(dr, 470, 1960, 0.74, t, mouth=0.3 * abs(math.sin(t * 6)))
    caballo(dr, 900, 1980, 0.85, t, face=1)
    brillos(dr, t, [(-60, 1180), (200, 1200), (470, 1300), (1150, 1350)], 0.9)
    f_ = tinta(dr); img = acabado(f_, T)
    if t > tl(9, 0.45): ficha(img, t - tl(9, 0.45), "EL REY ✓", 300, col=(250, 240, 210), fg=(110, 50, 140), size=70)
    if t > tl(9, 0.72): burst(img, "¡EL CABALLO!", 640, 500, 120, t - tl(9, 0.72), col=(255, 210, 60), ang=-6)
    return img, 0

@shot
def s11(t, D, T):   # el ejército enemigo hace fila para pedir turno
    cam = Cam(600 - t * 40, 1500, 1.22)
    dr = Lienzo(cam); patio(dr, t, gy=1350, puerta=True)
    for k in range(6):
        x = 1300 - k * 190 + max(0, 1.2 - t) * 300
        enemigo(dr, x, 1900 + (k % 2) * 30, 0.6, t, k, face=-1)
    poste(dr, 120, 1880, 520, t, 0.9)
    nico(dr, 280, 1960, 0.62, t, traje="barbero", arms=(130, 20), elbows=(-40, 0), expr="happy_eyes")
    f_ = tinta(dr); img = acabado(f_, T)
    d = ImageDraw.Draw(img)
    if t > tl(10, 0.6):
        k = eob((t - tl(10, 0.6)) / 0.3)
        d.rounded_rectangle([560, 300, 1010, 520], radius=26, fill=(250, 240, 210), outline=INK, width=8)
        d.text((785, 360), "TURNO Nº", font=font(54 * k + 1), fill=INK, anchor="mm")
        d.text((785, 455), "247", font=font(90 * k + 1), fill=(200, 50, 50), anchor="mm")
    if t > tl(10, 0.35): burst(img, "¡A LA FILA!", 330, 470, 100, t - tl(10, 0.35), col=(120, 240, 140), ang=-6)
    return img, 0

@shot
def s12(t, D, T):   # cierre con pregunta + portal
    cam = Cam(540, 1080 + 300, 1.0)
    dr = Lienzo(cam, bg=(18, 10, 30)); patio(dr, t, gy=1380)
    o = 1 - ease((t - D + 1.0) / 0.8)
    portal(dr, 540, 1400, 300, t, o)
    if t < D - 1.2:
        info = nico(dr, 540, 2000, 0.8, t, traje="barbero", arms=(115, 20), elbows=(-20, 0), expr="happy", mouth=boca(11, t))
        hx, hy = info["hands"][0]; tijeras(dr, hx, hy - 30, 0.9, t)
    f_ = tinta(dr); add_glow(f_, *cam.p(540, 1400), 420, (150, 120, 255), 0.5 * o)
    img = acabado(f_, T)
    if t < tl(11, 0.55):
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
    # danza medieval en modo dórico (D), 120 bpm, laúd + tambor
    e8 = 60 / 120 / 2
    esc = [62, 64, 65, 67, 69, 71, 72, 74]
    mel = [0, 2, 4, 2, 3, 1, 2, None, 4, 5, 4, 3, 2, 1, 0, None]
    bajo = [50, 50, 48, 48, 50, 50, 45, 45]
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
    for kk in range(3):   # tijeretazos
        x = seg(0.08); add(S_[2] + 0.3 + kk * 0.25, 0.12 * np.exp(-x * 60) * bp(2000, 7000)[:len(x)])
    x = seg(0.5); add(S_[3] + 0.1, 0.15 * np.exp(-x * 4) * np.sin(2 * np.pi * (300 - 150 * x) * x))   # quejido/boing
    x = seg(0.7); add(S_[4] + 0.1, 0.15 * np.exp(-x * 3) * np.sin(2 * np.pi * (900 - 500 * x) * x))   # susto
    x = seg(1.5); add(S_[5] + 0.1, 0.12 * np.exp(-x * 1.5) * (np.sin(2 * np.pi * 330 * x) + 0.5 * np.sin(2 * np.pi * 495 * x)))
    x = seg(D_ := DURS[7]); add(S_[7], 0.05 * bp(100, 400)[:len(x)] * (0.6 + 0.4 * np.sin(2 * np.pi * 60 * x)))   # maquinilla
    x = seg(1.2); add(S_[8] + tl(8, 0.55), 0.15 * np.exp(-x * 2) * (np.sin(2 * np.pi * 1319 * x) + np.sin(2 * np.pi * 1568 * x) + np.sin(2 * np.pi * 2093 * x)))   # brillo
    x = seg(0.8); add(S_[9] + tl(9, 0.72), 0.12 * np.sin(2 * np.pi * (500 + 300 * np.sin(2 * np.pi * 7 * x)) * x) * np.exp(-x * 3))   # relincho
    x = seg(1.2); add(S_[10] + 0.2, 0.1 * np.exp(-x * 1.5) * (np.sin(2 * np.pi * 220 * x) + np.sin(2 * np.pi * 277 * x)))   # cuerno
    x = seg(0.4); add(S_[10] + tl(10, 0.6), 0.15 * np.exp(-x * 6) * np.sin(2 * np.pi * 1200 * x))   # ding del turno
    x = seg(1.0); add(S_[11] + DURS[11] - 0.9, 0.12 * np.sin(2 * np.pi * (300 + 600 * x) * x) * np.sin(np.pi * x))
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
