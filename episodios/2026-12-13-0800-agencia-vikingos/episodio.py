#!/usr/bin/env python3
"""¿Qué pasaría si abres una AGENCIA DE VIAJES para VIKINGOS? — 08:00 del 2026-12-13 (estilo vector + cómic, motor v2)."""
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
DURS = [len(v) / SR + LEAD + 0.1 for v in VOZ]
DURS[0] += 0.3; DURS[5] += 0.4; DURS[8] += 0.4; DURS[10] += 0.3; DURS[12] += 0.6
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
QUIEN = ["", "N", "G", "N", "G", "", "N", "G", "", "N", "", "G", "N"]
NOMBRE = {"N": ("NICO", TURQ), "G": ("GUNNAR", (176, 52, 44))}

CHUNKS = [
    [("¿Qué pasaría si", []), ("abres una AGENCIA", ["AGENCIA"]), ("DE VIAJES…", ["VIAJES…"]), ("para VIKINGOS?", ["VIKINGOS?"])],
    [("¡Viajes NICO!", ["NICO!"]), ("¡Todo INCLUIDO!", ["INCLUIDO!"]), ("¡Barco y escudo", []), ("de REGALO!", ["REGALO!"])],
    [("¿Agencia", []), ("de viajes?", []), ("Niño…", []), ("los vikingos", []), ("viajamos SOLOS.", ["SOLOS."])],
    [("¡Pero tengo", []), ("el destino ESTRELLA!", ["ESTRELLA!"]), ("Un continente", []), ("nuevo…", []), ("¡AMÉRICA!", ["¡AMÉRICA!"])],
    [("¿América?", []), ("Ya FUIMOS.", ["FUIMOS."]), ("Mi tío hizo", []), ("CASITAS allá.", ["CASITAS"])],
    [("Y es REAL:", ["REAL:"]), ("en Terranova,", []), ("CANADÁ,", ["CANADÁ,"]), ("hay casas vikingas", []), ("con madera cortada", []), ("en el año 1021.", ["1021."]), ("Casi 500 años", ["500"]), ("antes de COLÓN.", ["COLÓN."])],
    [("Bueno…", []), ("¿y un CRUCERO", ["CRUCERO"]), ("a CONSTANTINOPLA?", ["CONSTANTINOPLA?"])],
    [("Ahí trabaja", []), ("mi PRIMO.", ["PRIMO."]), ("Es guardaespaldas", []), ("del EMPERADOR.", ["EMPERADOR."])],
    [("También es real:", ["real:"]), ("el emperador tenía", []), ("una GUARDIA", ["GUARDIA"]), ("de VIKINGOS.", ["VIKINGOS."]), ("Y uno, HALFDAN,", ["HALFDAN,"]), ("grabó su nombre", []), ("en SANTA SOFÍA.", ["SOFÍA."])],
    [("¡Ustedes no", []), ("necesitan viajes!", []), ("Necesitan…", []), ("¡RECUERDOS!", ["¡RECUERDOS!"])],
    [("Nico cambia", []), ("el negocio:", []), ("camisetas de", []), ("«Yo estuve", []), ("en AMÉRICA»…", ["AMÉRICA»…"]), ("¡AGOTADAS!", ["¡AGOTADAS!"])],
    [("¡Por fin!", []), ("Ya no tengo", []), ("que RAYAR", ["RAYAR"]), ("iglesias.", [])],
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


# ------------------------------------------------------------ NORUEGA, AÑO 1000 (fiordo, aldea, puerto)
def mix(a, b, k): return tuple(int(lerp(a[i], b[i], k)) for i in range(3))
MADERA, MADERA_D = (150, 98, 58), (110, 70, 40)
VELA = (200, 50, 46)

def montanas(dr, base=900):
    for k, (cx, w, h, c1, c2) in enumerate([(-200, 1000, 560, (118, 140, 178), (88, 106, 146)), (620, 1200, 700, (104, 126, 166), (78, 96, 134)), (1400, 1000, 520, (118, 140, 178), (88, 106, 146))]):
        pk = base - h
        dr.poly([(cx - w / 2, base), (cx - 30, pk), (cx + 10, pk + 30), (cx - 10, base)], c1, nolin=True)
        dr.poly([(cx - 10, base), (cx + 10, pk + 30), (cx + 30, pk), (cx + w / 2, base)], c2, nolin=True)
        dr.poly([(cx - w * 0.16, pk + h * 0.28), (cx - 30, pk), (cx + 30, pk), (cx + w * 0.17, pk + h * 0.3), (cx + w * 0.06, pk + h * 0.22), (cx, pk + h * 0.3), (cx - w * 0.07, pk + h * 0.21)], (240, 246, 252), nolin=True)

def agua(dr, t, y0=930, y1=1150):
    dr.rrect(-1200, y0, 2300, y1, 0, (50, 100, 146), nolin=True)
    for r in range(5):
        for j in range(-8, 18):
            x = j * 140 + (r % 2) * 70 + 30 * math.sin(t * 1.2 + r)
            dr.rrect(x, y0 + 30 + r * 42, x + 70, y0 + 38 + r * 42, 4, (110, 162, 204), nolin=True)

def casa_larga(dr, x, gy, w, h, k=0):
    wood = [(130, 84, 50), (150, 98, 58), (116, 74, 44)][k % 3]
    dr.rrect(x, gy - h, x + w, gy, 0, wood, shade=True)
    for j in range(int(w / 40)):
        dr.line([(x + 20 + j * 40, gy - h + 6), (x + 20 + j * 40, gy - 6)], (96, 60, 36), 5, nolin=True)
    dr.poly([(x - 40, gy - h + 10), (x + w / 2, gy - h - h * 0.75), (x + w + 40, gy - h + 10)], (96, 140, 70))
    dr.poly([(x + w / 2, gy - h - h * 0.75), (x + w + 40, gy - h + 10), (x + w / 2, gy - h + 10)], (74, 112, 56), shade=True)
    for sx in (-1, 1):
        ex = x + w / 2 + sx * 30
        dr.line([(ex, gy - h - h * 0.72), (ex + sx * 50, gy - h - h * 0.95), (ex + sx * 85, gy - h - h * 0.9)], (110, 70, 40), 16)
    dr.rrect(x + w * 0.42, gy - h * 0.62, x + w * 0.58, gy, 20, (60, 36, 24))

def drakkar(dr, x, y, s, t, face=1):
    """(x, y) = línea de flotación al centro."""
    S = lambda v: v * s
    y = y + S(8) * math.sin(t * 1.6)
    dr.line([(x, y - S(40)), (x, y - S(560))], (110, 76, 46), S(22))
    for k in range(5):
        dr.rrect(x - S(230), y - S(540) + k * S(84), x + S(230), y - S(456) + k * S(84), 0, VELA if k % 2 == 0 else (246, 236, 220))
    hull = [(x - S(480), y - S(100)), (x + S(480), y - S(100)), (x + S(380), y + S(40)), (x - S(380), y + S(40))]
    dr.poly(hull, (130, 86, 50), shade=True)
    dr.line([(x + face * S(470), y - S(100)), (x + face * S(540), y - S(260)), (x + face * S(600), y - S(280)), (x + face * S(590), y - S(240))], (130, 86, 50), S(40))
    dr.ell(x + face * S(585), y - S(268), S(10), S(10), INK)
    dr.line([(x - face * S(470), y - S(100)), (x - face * S(540), y - S(240)), (x - face * S(510), y - S(270))], (130, 86, 50), S(36))
    for k in range(7):
        sx = x - S(360) + k * S(120)
        dr.ell(sx, y - S(70), S(46), S(46), [(220, 180, 60), (50, 110, 170), (190, 50, 46), TURQ][k % 4])
        dr.ell(sx, y - S(70), S(12), S(12), (160, 160, 170))

def cartel_mad(dr, x, y, w, txt1, txt2, s=1.0):
    """Letrero de madera tallada colgado de dos postes. (x, y) = base centro."""
    S = lambda v: v * s
    for sx in (-1, 1): dr.rrect(x + sx * w / 2 - S(16), y - S(560), x + sx * w / 2 + S(16), y, S(6), MADERA_D)
    dr.rrect(x - w / 2 - S(30), y - S(620), x + w / 2 + S(30), y - S(410), S(24), MADERA, shade=True)
    for sx in (-1, 1):   # cabezas de dragón en las puntas
        dr.line([(x + sx * (w / 2 + S(20)), y - S(600)), (x + sx * (w / 2 + S(70)), y - S(660)), (x + sx * (w / 2 + S(110)), y - S(640))], MADERA_D, S(22))
    dr.text(x, y - S(555), txt1, S(76), (250, 240, 210), stroke=int(S(5)))
    dr.text(x, y - S(462), txt2, S(58), TURQ, stroke=int(S(5)))

def poster(dr, x, y, s, kind):
    """Póster de viaje. (x, y) = centro."""
    S = lambda v: v * s
    dr.rrect(x - S(170), y - S(230), x + S(170), y + S(230), S(16), (250, 240, 210), shade=True)
    if kind == "america":
        dr.rrect(x - S(140), y - S(200), x + S(140), y + S(110), S(8), (120, 200, 240), nolin=True)
        dr.ell(x + S(70), y - S(120), S(42), S(42), (255, 214, 60), nolin=True)
        dr.poly([(x - S(140), y + S(110)), (x - S(140), y + S(10)), (x - S(40), y - S(40)), (x + S(60), y + S(20)), (x + S(140), y - S(10)), (x + S(140), y + S(110))], (90, 170, 80))
        dr.text(x, y + S(170), "AMÉRICA", S(58), (200, 50, 46))
    else:
        dr.rrect(x - S(140), y - S(200), x + S(140), y + S(110), S(8), (250, 170, 110), nolin=True)
        dr.chord(x, y + S(20), S(90), S(100), 180, 360, (150, 90, 140))
        dr.rrect(x - S(120), y + S(10), x + S(120), y + S(110), 0, (130, 76, 124))
        for sx in (-1, 1): dr.rrect(x + sx * S(115) - S(10), y - S(110), x + sx * S(115) + S(10), y + S(110), S(4), (120, 70, 116))
        dr.text(x, y + S(170), "CONSTANTINOPLA", S(30), (120, 60, 130))

def puesto(dr, x, gy, t, s=1.0, camisetas=False):
    """Mostrador de VIAJES NICO en el muelle. (x, gy) = base centro."""
    S = lambda v: v * s
    if camisetas:
        cartel_mad(dr, x, gy - S(520), S(620), "RECUERDOS", "NICO", s)
        dr.line([(x - S(360), gy - S(620)), (x + S(360), gy - S(620))], (230, 220, 190), S(6), nolin=True)
        for j in range(4): camiseta(dr, x - S(270) + j * S(180), gy - S(500) + S(6) * math.sin(t * 3 + j), S(0.4), [(250, 250, 250), TURQ, (250, 214, 60), (250, 250, 250)][j])
    else:
        cartel_mad(dr, x, gy - S(520), S(620), "VIAJES", "NICO", s)
        poster(dr, x - S(330), gy - S(330) - S(150), S(0.55), "america"); poster(dr, x + S(330), gy - S(330) - S(150), S(0.55), "const")
    dr.rrect(x - S(380), gy - S(330), x + S(380), gy, S(16), MADERA, shade=True)
    for j in range(6): dr.line([(x - S(380), gy - S(270) + j * S(52)), (x + S(380), gy - S(270) + j * S(52))], MADERA_D, S(5), nolin=True)
    dr.rrect(x - S(400), gy - S(360), x + S(400), gy - S(320), S(10), (120, 76, 44))
    dr.rrect(x - S(400), gy - S(330), x + S(400), gy - S(306), S(4), TURQ)

def camiseta(dr, x, y, s, col, txt=True):
    """Camiseta de recuerdo "YO ESTUVE EN AMÉRICA". (x, y) = centro; s ≈ 1 → 500 px de ancho."""
    S = lambda v: v * s
    dr.poly([(x - S(130), y - S(260)), (x - S(60), y - S(280)), (x, y - S(240)), (x + S(60), y - S(280)), (x + S(130), y - S(260)), (x + S(250), y - S(150)), (x + S(190), y - S(80)),
             (x + S(150), y - S(120)), (x + S(150), y + S(260)), (x - S(150), y + S(260)), (x - S(150), y - S(120)), (x - S(190), y - S(80)), (x - S(250), y - S(150))], col, shade=True)
    if txt:
        dr.text(x, y - S(80), "YO ESTUVE EN", S(46), INK)
        dr.text(x, y + S(10), "AMÉRICA", S(70), (200, 50, 46))
        dr.text(x, y + S(110), "♥", S(80), (220, 60, 80))

def aldea(dr, t, gy=1380, casas=True, barco=True):
    cielo_degradado(dr, -1200, 940, (96, 150, 214), (236, 214, 196))
    dr.ell(880, 320, 90, 90, (255, 246, 214), nolin=True)
    montanas(dr, 940)
    agua(dr, t, 930, 1150)
    if barco: drakkar(dr, 900 + 30 * math.sin(t * 0.3), 1060, 0.42, t, face=-1)
    dr.rrect(-1200, 1140, 2300, gy, 0, (112, 150, 84))
    if casas:
        for k, (x, w, h) in enumerate([(-520, 380, 210), (-60, 340, 190)]):
            casa_larga(dr, x, gy - 10 + (k % 2) * 16, w, h, k)
    dr.rrect(-1200, gy, 2300, 2800, 0, (150, 112, 74))   # muelle de tablas
    for j in range(18): dr.line([(-1200, gy + 40 + j * 70), (2300, gy + 40 + j * 70)], (126, 92, 60), 6, nolin=True)

@personaje
def vikingo(dr, x, y, s, t, mouth=0.0, expr="happy", arm_r=20, arm_l=20, elb_r=0, elb_l=0, look=(0, 0),
            barba=(210, 110, 50), tunica=(60, 100, 150), bob_ph=0.0, playera=False, cuchillo=False):
    """(x, y) = pies. Vikingo grandote con casco SIN cuernos, barba trenzada y chaleco de piel. Altura ≈ 980*s."""
    S = lambda v: v * s
    bob = S(5) * math.sin(t * 2.2 + bob_ph)
    skin = (240, 190, 150)
    for sx in (-1, 1):
        dr.rrect(x + sx * S(70) - S(34), y - S(260), x + sx * S(70) + S(34), y - S(20), S(18), (90, 66, 46))
        dr.ell(x + sx * S(74), y - S(20), S(56), S(24), (60, 40, 30))
        for k in range(3): dr.line([(x + sx * S(70) - S(34), y - S(60) - k * S(55)), (x + sx * S(70) + S(34), y - S(40) - k * S(55))], (150, 110, 70), S(8))
    tw = S(200)
    dr.rrect(x - tw, y - S(620) + bob, x + tw, y - S(220), S(110), (250, 250, 250) if playera else tunica, shade=True)
    if playera:
        dr.text(x, y - S(470) + bob, "YO ESTUVE EN", S(40), INK)
        dr.text(x, y - S(400) + bob, "AMÉRICA", S(60), (200, 50, 46))
    else:
        for sx in (-1, 1):
            dr.poly([(x + sx * S(40), y - S(615) + bob), (x + sx * tw * 1.02, y - S(560) + bob), (x + sx * tw * 1.02, y - S(300)), (x + sx * S(70), y - S(300))], (140, 104, 70))
    dr.rrect(x - tw * 1.03, y - S(330), x + tw * 1.03, y - S(280), S(10), (70, 46, 30))
    dr.rrect(x - S(30), y - S(338), x + S(30), y - S(272), S(8), (210, 170, 60))
    hands = []
    for sx, ang, eb in ((-1, arm_l, elb_l), (1, arm_r, elb_r)):
        shx, shy = x + sx * (tw - S(20)), y - S(560) + bob
        a1 = math.radians(ang); a2 = math.radians(ang + eb)
        L = S(130)
        ex, ey = shx + sx * math.sin(a1) * L, shy + math.cos(a1) * L
        hx, hy = ex + sx * math.sin(a2) * L, ey + math.cos(a2) * L
        dr.line([(shx, shy), (ex, ey)], skin, S(80))
        dr.line([(ex, ey), (hx, hy)], skin, S(70))
        dr.rrect(ex + (hx - ex) * 0.55 - S(42), ey + (hy - ey) * 0.55 - S(30), ex + (hx - ex) * 0.55 + S(42), ey + (hy - ey) * 0.55 + S(30), S(10), (120, 84, 54))
        dr.ell(hx, hy, S(48), S(48), skin)
        hands.append((hx, hy))
    if cuchillo:
        hx_, hy_ = hands[1]; dr.line([(hx_, hy_), (hx_ - S(40), hy_ + S(90))], (200, 206, 220), S(16))
    hx, hy = x, y - S(790) + bob
    dr.ell(hx, hy, S(160), S(160), skin, shade=True)
    dr.poly([(hx - S(160), hy + S(10)), (hx - S(120), hy + S(200)), (hx - S(40), hy + S(250)), (hx + S(40), hy + S(250)), (hx + S(120), hy + S(200)), (hx + S(160), hy + S(10)), (hx + S(80), hy + S(90)), (hx - S(80), hy + S(90))], barba)
    for sx in ((-1, 1) if not playera else ()):
        dr.rrect(hx + sx * S(50) - S(22), hy + S(230), hx + sx * S(50) + S(22), hy + S(360), S(14), barba)
        dr.rrect(hx + sx * S(50) - S(24), hy + S(330), hx + sx * S(50) + S(24), hy + S(350), S(4), TURQ if sx > 0 else (210, 170, 60))
    for sx in (-1, 1): dr.ell(hx + sx * S(55), hy + S(80), S(70), S(26), mix(barba, (255, 255, 255), 0.15))
    dr.ell(hx, hy + S(30), S(40), S(40), (226, 150, 120))
    mo = clamp(mouth)
    if mo > 0.06 or expr in ("shock", "laugh"):
        mo = max(mo, 0.6 if expr in ("shock", "laugh") else 0)
        dr.ell(hx, hy + S(130), S(56), S(12 + 40 * mo), (100, 24, 30))
        dr.ell(hx, hy + S(130 + 24 * mo), S(30), S(8 + 10 * mo), (230, 110, 120))
    elif expr == "smug":
        dr.line([(hx - S(44), hy + S(132)), (hx + S(10), hy + S(136)), (hx + S(50), hy + S(116))], (100, 24, 30), S(12))
    elif expr == "angry":
        dr.line([(hx - S(44), hy + S(124)), (hx + S(44), hy + S(124))], (100, 24, 30), S(12))
    else:
        dr.chord(hx, hy + S(100), S(55), S(44), 0, 180, (100, 24, 30))
    blink = ((t + bob_ph) % 3.7) < 0.12
    for sx in (-1, 1):
        ex, ey = hx + sx * S(60), hy - S(30)
        if expr == "laugh":
            dr.chord(ex, ey + S(10), S(30), S(22), 180, 360, INK); dr.chord(ex, ey + S(16), S(26), S(16), 180, 360, skin)
        elif blink:
            dr.rrect(ex - S(28), ey - S(3), ex + S(28), ey + S(5), S(3), INK)
        elif expr == "smug":
            dr.ell(ex, ey, S(30), S(30), (255, 255, 255)); dr.ell(ex + look[0] * S(10), ey + S(6), S(14), S(14), INK)
            dr.chord(ex, ey - S(2), S(34), S(34), 180, 360, skin)
        else:
            big = 1.25 if expr == "shock" else 1.0
            dr.ell(ex, ey, S(30) * big, S(34) * big, (255, 255, 255))
            dr.ell(ex + look[0] * S(10), ey + look[1] * S(10), S(14), S(17), INK)
        tilt = {"angry": 18, "smug": 8, "shock": -12, "laugh": -8}.get(expr, -4)
        dr.line([(ex - S(38), ey - S(55) + sx * S(tilt) * 0.5), (ex + S(38), ey - S(55) - sx * S(tilt) * 0.5)], mix(barba, (0, 0, 0), 0.2), S(18))
    for sx in (-1, 1): dr.ell(hx + sx * S(105), hy + S(40), S(22), S(13), (240, 140, 130))
    dr.chord(hx, hy - S(70), S(172), S(150), 180, 360, (150, 156, 170))
    dr.rrect(hx - S(178), hy - S(85), hx + S(178), hy - S(58), S(8), (120, 126, 140))
    dr.rrect(hx - S(14), hy - S(210), hx + S(14), hy + S(10), S(6), (120, 126, 140))
    return dict(hands=hands, head=(hx, hy))

def chispas(img, x, y, t, n=6, r=200, col=(255, 255, 255)):
    d = ImageDraw.Draw(img)
    for j in range(n):
        a = j * 2 * math.pi / n + t * 1.5; rr = r * (0.7 + 0.3 * math.sin(t * 8 + j)); sz = 26 + 14 * math.sin(t * 10 + j * 2)
        cx, cy = x + math.cos(a) * rr, y + math.sin(a) * rr
        d.polygon([(cx, cy - sz), (cx + sz * 0.3, cy - sz * 0.3), (cx + sz, cy), (cx + sz * 0.3, cy + sz * 0.3), (cx, cy + sz), (cx - sz * 0.3, cy + sz * 0.3), (cx - sz, cy), (cx - sz * 0.3, cy - sz * 0.3)], fill=col, outline=INK)

def runas(dr, x, y, s, n=7, prog=1.0, col=(90, 80, 76)):
    """Runas rayadas (Halfdan) en el mármol. prog = cuántas van grabadas."""
    S = lambda v: v * s
    pat = [(1, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1), (1, 0, 0), (0, 1, 0), (1, 1, 0)]
    for j in range(int(n * prog + 0.999)):
        xx = x - S(n * 60) / 2 + j * S(60) + S(30)
        dr.line([(xx, y - S(60)), (xx, y + S(60))], col, S(9), nolin=True)
        a, b, c = pat[j % 7]
        if a: dr.line([(xx, y - S(40)), (xx + S(24), y - S(60))], col, S(8), nolin=True)
        if b: dr.line([(xx, y), (xx - S(24), y - S(24))], col, S(8), nolin=True)
        if c: dr.line([(xx, y + S(20)), (xx + S(24), y + S(46))], col, S(8), nolin=True)

SHOTS = []
def shot(fn): SHOTS.append(fn); return fn
def tl(k, frac): return LEAD + len(VOZ[k]) / SR * frac
def NV(dr, x, y, s, t, **kw): return nico(dr, x, y, s, t, traje="vikingo_real", **kw)
GUN = dict(barba=(196, 92, 40), tunica=(176, 52, 44))

@shot
def s01(t, D, T):   # gancho: portal en el fiordo → Nico vikingo con folleto
    cam = Cam(540, 1360 - t * 20, 1.05 + 0.03 * t)
    dr = Lienzo(cam); aldea(dr, t, gy=1380)
    o = ease(t / 0.35) * (1 - ease((t - 1.6) / 0.4))
    portal(dr, 760, 1560, 220, t, o)
    u = clamp((t - 0.3) / 0.7)
    if t > 0.3: NV(dr, lerp(760, 460, eob(u)), 2000, 0.66, t, arms=(30, 150) if t > 1.0 else (20, 20), elbows=(0, 30), expr="happy", look=(0.3, -0.2))
    f_ = tinta(dr); img = acabado(f_, T)
    if t > 0.9: cartel(img, t - 0.9, "NORUEGA", "AÑO 1000", y=330)
    return img, 0

@shot
def s02(t, D, T):   # Viajes Nico: mostrador con pósters
    cam = Cam(540, 1500, 1.08 + t * 0.03)
    dr = Lienzo(cam); aldea(dr, t, gy=1380)
    puesto(dr, 560, 2060, t, 0.95)
    NV(dr, 560, 1880, 0.62, t, arms=(150, 150) if (t * 2) % 2 < 1 else (130, 160), elbows=(20, 20), expr="happy", mouth=boca(1, t))
    f_ = tinta(dr); img = acabado(f_, T)
    if t > tl(1, 0.35): burst(img, "¡TODO INCLUIDO!", 540, 420, 100, t - tl(1, 0.35), col=(120, 240, 220), ang=-6)
    return img, 0

@shot
def s03(t, D, T):   # Gunnar llega: "los vikingos viajamos solos"
    cam = Cam(540, 1170 - t * 10, 1.45 + t * 0.04)
    dr = Lienzo(cam); aldea(dr, t, gy=1380)
    vikingo(dr, 540, 2050, 1.0, t, expr="smug" if t > tl(2, 0.6) else "angry", mouth=boca(2, t), arm_r=35, arm_l=35, elb_r=70, elb_l=70, look=(-0.5, 0), **GUN)
    f_ = tinta(dr); img = acabado(f_, T)
    tarjeta_nombre(img, t - 0.1, "GUNNAR", "jarl · el más gruñón de Noruega", col=(176, 52, 44))
    return img, 0

@shot
def s04(t, D, T):   # Nico revela el destino estrella: ¡AMÉRICA!
    cam = Cam(540, 1300, 1.12 + t * 0.05)
    dr = Lienzo(cam); aldea(dr, t, gy=1380, barco=False)
    rev = t > tl(3, 0.68)
    info = NV(dr, 330, 2060, 0.66, t, arms=(60, 150) if not rev else (150, 160), elbows=(10, 20), expr="happy" if not rev else "happy_eyes", mouth=boca(3, t))
    k = eob((t - tl(3, 0.6)) / 0.4) if t > tl(3, 0.6) else 0.0
    if k > 0.02: poster(dr, 760, 1460, 1.25 * k, "america")
    f_ = tinta(dr)
    if rev: add_glow(f_, *cam.p(760, 1460), 300, (255, 240, 180), 0.5)
    img = acabado(f_, T)
    if rev: chispas(img, 760, 900, t, 6, 320); burst(img, "¡AMÉRICA!", 540, 420, 140, t - tl(3, 0.68), col=(255, 214, 10), ang=-6)
    return img, 2 if 0 < t - tl(3, 0.68) < 0.3 else 0

@shot
def s05(t, D, T):   # Gunnar: "¿América? Ya fuimos."
    cam = Cam(540, 1260, 1.25 + t * 0.03)
    dr = Lienzo(cam); aldea(dr, t, gy=1380)
    vikingo(dr, 640, 2080, 0.92, t, expr="smug", mouth=boca(4, t), arm_r=110, arm_l=40, elb_r=-60, elb_l=10, look=(-0.6, 0), **GUN)
    NV(dr, 200, 2120, 0.56, t, arms=(20, 20), expr="shock", look=(0.7, -0.4))
    f_ = tinta(dr); img = acabado(f_, T)
    if t > tl(4, 0.3): burst(img, "YA FUIMOS", 540, 420, 120, t - tl(4, 0.3), col=(255, 255, 255), ang=6)
    return img, 0

def mapa(dr, t, prog):
    dr.rrect(-900, -1000, 2000, 2800, 0, (40, 92, 140))
    for j in range(16): dr.line([(-900, -800 + j * 230), (2000, -800 + j * 230)], (52, 104, 152), 4, nolin=True)
    tierra = (226, 210, 160)
    dr.poly([(780, 700), (900, 560), (1100, 520), (1200, 800), (1100, 1000), (960, 1080), (860, 980)], tierra, shade=True)     # Noruega
    dr.poly([(380, 560), (560, 520), (640, 640), (600, 860), (480, 940), (400, 820)], (244, 244, 250), shade=True)       # Groenlandia
    dr.poly([(0, 1100), (260, 1040), (420, 1120), (440, 1300), (320, 1420), (0, 1460)], tierra, shade=True)          # Terranova
    dr.text(1000, 780, "NORUEGA", 44, (110, 70, 40)); dr.text(510, 740, "GROENLANDIA", 34, (80, 100, 130)); dr.text(220, 1250, "TERRANOVA", 40, (110, 70, 40))
    ruta = [(880, 820), (700, 760), (560, 980), (460, 1080), (360, 1160)]
    pts = []
    for i in range(41):
        u = i / 40 * (len(ruta) - 1); a = int(min(u, len(ruta) - 2)); f = u - a
        pts.append((lerp(ruta[a][0], ruta[a + 1][0], f), lerp(ruta[a][1], ruta[a + 1][1], f)))
    n = int(prog * 40)
    for i in range(0, n, 2): dr.line([pts[i], pts[i + 1]], (200, 50, 46), 12, nolin=True)
    px, py = pts[n]
    drakkar(dr, px, py + 30, 0.16, t, face=-1)
    return pts[-1]

@shot
def s06(t, D, T):   # dato real: L'Anse aux Meadows, madera cortada en 1021
    cam = Cam(540, 1080, 0.85 + t * 0.015)
    dr = Lienzo(cam)
    fin = mapa(dr, t, clamp(t / (D * 0.45)))
    if t > D * 0.45:
        k = eob((t - D * 0.45) / 0.3)
        for j in range(3): casa_larga(dr, 200 + j * 110, 1380, 90 * k + 1, 50 * k + 1, j)
    f_ = tinta(dr); img = acabado(f_, T)
    ficha(img, max(0, t - 0.05), "DATO REAL", 230, col=(255, 214, 10))
    if t > tl(5, 0.5): ficha(img, t - tl(5, 0.5), "MADERA CORTADA EN 1021", 1360, col=(250, 240, 210), fg=(40, 40, 60), size=56)
    if t > tl(5, 0.78): ficha(img, t - tl(5, 0.78), "CASI 500 AÑOS ANTES DE COLÓN", 1500 - 280, col=(255, 120, 90), fg=(255, 255, 255), size=52)
    return img, 0

@shot
def s07(t, D, T):   # Nico: ¿y un crucero a Constantinopla?
    cam = Cam(540, 1300, 1.15 + t * 0.04)
    dr = Lienzo(cam); aldea(dr, t, gy=1380, barco=False)
    hope = t > tl(6, 0.3)
    NV(dr, 320, 1990, 0.8, t, arms=(20, 20) if not hope else (60, 150), elbows=(0, 20), expr="worried" if not hope else "nervous", mouth=boca(6, t), sweat=not hope)
    if hope: poster(dr, 790, 1380, 1.1 * eob((t - tl(6, 0.3)) / 0.4) + 0.01, "const")
    f_ = tinta(dr); img = acabado(f_, T)
    return img, 0

@shot
def s08(t, D, T):   # Gunnar: mi primo es guardaespaldas del emperador
    cam = Cam(540, 1250, 1.2 + t * 0.04)
    dr = Lienzo(cam); aldea(dr, t, gy=1380, casas=False)
    vikingo(dr, 360, 2080, 0.9, t, expr="happy" if t < tl(7, 0.5) else "laugh", mouth=boca(7, t), arm_r=150, arm_l=20, elb_r=-20, **GUN)
    # globo de pensamiento: el primo con hacha junto a la corona del emperador
    k = eob((t - tl(7, 0.4)) / 0.35) if t > tl(7, 0.4) else 0
    if k > 0.02:
        for j, (dx, dy, r) in enumerate(((560, 1030, 26), (620, 960, 40))): dr.ell(dx, dy, r * k, r * k, (255, 255, 255))
        dr.ell(800, 780, 260 * k, 220 * k, (255, 255, 255))
        if k > 0.9:
            vikingo(dr, 740, 950, 0.24, t, expr="angry", arm_r=150, elb_r=-30, barba=(240, 210, 120), tunica=(120, 70, 140), bob_ph=2)
            dr.poly([(840, 720), (860, 670), (885, 705), (910, 660), (935, 705), (960, 670), (980, 720)], (240, 196, 60))
            dr.rrect(840, 720, 980, 750, 6, (240, 196, 60))
    f_ = tinta(dr); img = acabado(f_, T)
    if t > tl(7, 0.15): burst(img, "¡MI PRIMO!", 540, 400, 110, t - tl(7, 0.15), col=(255, 214, 10), ang=-5)
    return img, 0

@shot
def s09(t, D, T):   # Santa Sofía: guardia varega + Halfdan graba su nombre
    cam = Cam(540, 1250, 1.05 + t * 0.03)
    dr = Lienzo(cam, bg=(60, 40, 30))
    dr.rrect(-900, -1000, 2000, 2800, 0, (196, 150, 90))
    dr.chord(540, 900, 700, 760, 180, 360, (226, 186, 110))
    for j in range(9):   # ventanas de la cúpula
        a = math.radians(200 + j * 17.5); dr.rrect(540 + math.cos(a) * 620 - 18, 900 + math.sin(a) * 680 - 50, 540 + math.cos(a) * 620 + 18, 900 + math.sin(a) * 680 + 10, 14, (255, 240, 190), nolin=True)
    for sx in (-1, 1): dr.rrect(540 + sx * 520 - 60, 700, 540 + sx * 520 + 60, 1900, 20, (176, 120, 110), shade=True)
    dr.rrect(-900, 1500, 2000, 2800, 0, (150, 110, 80))
    dr.rrect(-200, 1180, 1280, 1560, 10, (236, 232, 224), shade=True)   # parapeto de mármol
    for j in range(6): dr.line([(-200 + j * 260, 1200), (-120 + j * 260, 1540)], (214, 208, 200), 5, nolin=True)
    fase2 = t > tl(8, 0.55)
    if fase2: runas(dr, 600, 1360, 1.3, 7, clamp((t - tl(8, 0.55)) / 1.2))
    vikingo(dr, 280 if fase2 else 540, 1900, 0.72, t, expr="smug" if fase2 else "angry", arm_r=60 if fase2 else 150, elb_r=60 if fase2 else -30, look=(0.6, 0), barba=(240, 210, 120), tunica=(120, 70, 140), cuchillo=fase2, bob_ph=1.2)
    f_ = tinta(dr); add_glow(f_, *cam.p(540, 420), 380, (255, 240, 200), 0.35)
    img = acabado(f_, T)
    if not fase2: ficha(img, t, "GUARDIA VAREGA", 240, col=(255, 214, 10))
    else:
        ficha(img, t - tl(8, 0.55), "SANTA SOFÍA · ESTAMBUL", 240, col=(250, 240, 210), fg=(40, 40, 60), size=56)
        if t > tl(8, 0.75): burst(img, "«HALFDAN»", 640, 880, 110, t - tl(8, 0.75), col=(255, 255, 255), ang=-4)
    return img, 1 if fase2 and int(t * 8) % 2 else 0

@shot
def s10(t, D, T):   # Nico tiene la idea: ¡RECUERDOS!
    cam = Cam(540, 1250, 1.6 + t * 0.05)
    dr = Lienzo(cam); aldea(dr, t, gy=1380)
    idea = t > tl(9, 0.6)
    NV(dr, 540, 2000, 0.8, t, arms=(150, 160) if idea else (60, 20), elbows=(20, 20) if idea else (60, 0), expr="happy_eyes" if idea else "smug", mouth=boca(9, t), look=(0, -0.4))
    f_ = tinta(dr)
    if idea: add_glow(f_, *cam.p(540, 1020), 220, (255, 250, 200), 0.7)
    img = acabado(f_, T)
    if idea:
        d = ImageDraw.Draw(img)   # bombillo
        d.ellipse([460, 160, 620, 320], fill=(255, 236, 90), outline=INK, width=8); d.rectangle([505, 310, 575, 360], fill=(150, 150, 160), outline=INK, width=6)
        burst(img, "¡RECUERDOS!", 540, 520, 130, t - tl(9, 0.6), col=(120, 240, 220), ang=-6)
    return img, 0

@shot
def s11(t, D, T):   # camisetas "Yo estuve en América" → fila de vikingos → ¡AGOTADO!
    cam = Cam(560 - t * 20, 1500, 1.0 + t * 0.02)
    dr = Lienzo(cam); aldea(dr, t, gy=1380)
    puesto(dr, 560, 2000, t, 0.85, camisetas=True)
    NV(dr, 560, 1840, 0.5, t, arms=(150, 30), elbows=(20, 0), expr="happy", look=(0.4, 0))
    for j in range(4):
        vikingo(dr, -80 + j * 330 + (j > 1) * 280, 2260, 0.5, t, expr="laugh" if j % 2 else "happy", playera=True, arm_r=150 if j % 2 else 30, elb_r=-20,
                barba=[(196, 92, 40), (240, 210, 120), (120, 80, 50), (200, 200, 200)][j], tunica=(60, 100, 150), bob_ph=j)
    f_ = tinta(dr); img = acabado(f_, T)
    if t > tl(10, 0.8):
        k = eob((t - tl(10, 0.8)) / 0.25)
        lay = Image.new("RGBA", (900, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle([20, 20, 880, 240], radius=26, outline=(220, 40, 40), width=18)
        d.text((450, 130), "¡AGOTADO!", font=font(150 * k + 1), fill=(220, 40, 40), anchor="mm")
        lay = lay.rotate(12, resample=Image.BICUBIC, expand=True); img.paste(lay, (int(540 - lay.width / 2), int(900 - lay.height / 2)), lay)
    return img, 3 if 0 < t - tl(10, 0.8) < 0.25 else 0

@shot
def s12(t, D, T):   # Gunnar con su camiseta: "ya no tengo que rayar iglesias"
    cam = Cam(540, 1420, 1.4 + t * 0.03)
    dr = Lienzo(cam); aldea(dr, t, gy=1380)
    vikingo(dr, 540, 2080, 0.95, t, expr="laugh" if t > tl(11, 0.5) else "happy", mouth=boca(11, t), playera=True, arm_r=150, arm_l=150, elb_r=-30, elb_l=-30, barba=GUN["barba"])
    f_ = tinta(dr); img = acabado(f_, T)
    if t > tl(11, 0.55): burst(img, "¡JA JA!", 820, 560, 100, t - tl(11, 0.55), col=(255, 214, 10), ang=10)
    return img, 0

@shot
def s13(t, D, T):   # cierre con pregunta + portal
    cam = Cam(540, 1380, 1.0)
    dr = Lienzo(cam, bg=(18, 10, 30)); aldea(dr, t, gy=1380)
    o = 1 - ease((t - D + 1.0) / 0.8)
    portal(dr, 540, 1400, 300, t, o)
    if t < D - 1.2:
        vikingo(dr, 900, 2020, 0.55, t, expr="happy", playera=True, arm_r=150, elb_r=-20, barba=GUN["barba"])
        NV(dr, 430, 2020, 0.8, t, arms=(20, 150), elbows=(0, 20), expr="happy", mouth=boca(12, t))
    f_ = tinta(dr); add_glow(f_, *cam.p(540, 1400), 420, (150, 120, 255), 0.5 * o)
    img = acabado(f_, T)
    if t < tl(12, 0.5):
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
    rng = np.random.default_rng(13)
    def add(s, sig, g=1.0):
        i0 = int(s * sr); i1 = min(n, i0 + len(sig))
        if 0 <= i0 < n: out[i0:i1] += g * sig[:i1 - i0]
    def seg(d): return np.arange(int(d * sr)) / sr
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    noise = rng.standard_normal(n)
    bp = lambda lo, hi: sosfilt(butter(2, [lo, hi], btype="band", fs=sr, output="sos"), noise)
    wh = bp(400, 3500); clk = bp(1500, 6000)
    def violin(f0, d=0.3):   # violín nórdico (sierra suave con vibrato)
        x = seg(d); ph = 2 * np.pi * f0 * x + 0.3 * np.sin(2 * np.pi * 5.5 * x)
        return np.minimum(1, x * 30) * np.exp(-x * 3) * (np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph))
    def tambor(f0=80, d=0.35):
        x = seg(d); return np.exp(-x * 9) * np.sin(2 * np.pi * (f0 + 60 * np.exp(-x * 30)) * x)
    # giga vikinga a 120 bpm en re dórico: tambor de guerra + bordón + violín
    e8 = 60 / 120 / 2
    esc = [62, 64, 65, 67, 69, 71, 72, 74]
    mel = [0, 2, 4, 4, 3, 2, 1, 2, 0, 2, 4, 7, 5, 4, 2, None]
    k = 0; s = STARTS[1]
    while s < TOTAL - 1.0:
        if k % 4 == 0: add(s, 0.18 * tambor(60))
        if k % 4 == 2: add(s, 0.10 * tambor(110, 0.2))
        if k % 2 == 1:
            x = seg(0.05); add(s, 0.03 * np.exp(-x * 80) * clk[int(s * sr):int(s * sr) + len(x)])
        m = mel[k % len(mel)]
        if m is not None and k % 2 == 0: add(s, 0.035 * violin(hz(esc[m]), 0.45))
        if k % 16 == 0:
            x = seg(16 * e8); add(s, 0.025 * np.sin(2 * np.pi * hz(38) * x) * np.minimum(1, x * 4) * np.minimum(1, (16 * e8 - x) * 4))
        k += 1; s += e8
    S_ = STARTS
    for s0 in S_[1:-1]:
        x = seg(0.3); add(s0, 0.2 * wh[int(s0 * sr):int(s0 * sr) + len(x)] * np.sin(np.pi * x / 0.3) ** 2)
    x = seg(1.2); add(0.3, 0.12 * np.sin(2 * np.pi * (200 + 600 * x) * x) * np.sin(np.pi * x / 1.2))   # portal
    x = seg(1.4); add(S_[0] + 1.0, 0.06 * np.sin(2 * np.pi * hz(50) * x) * np.sin(np.pi * x / 1.4))   # cuerno
    x = seg(0.5); add(S_[1] + 0.2, 0.12 * np.exp(-x * 6) * (np.sin(2 * np.pi * 1047 * x) + np.sin(2 * np.pi * 1319 * x)))   # ding
    add(S_[2] + 0.1, 0.2 * tambor(50, 0.5))
    x = seg(1.0); add(S_[3] + tl(3, 0.68), 0.12 * np.exp(-x * 4) * (np.sin(2 * np.pi * 2093 * x) + np.sin(2 * np.pi * 2637 * x)))
    x = seg(0.6); add(S_[4] + tl(4, 0.3), 0.1 * np.sin(2 * np.pi * (600 - 350 * x) * x) * np.exp(-x * 4))   # wah wah
    for j in range(8):   # olas del mapa
        x = seg(0.5); add(S_[5] + 0.2 + j * 0.6, 0.03 * wh[int((S_[5] + j) * sr):int((S_[5] + j) * sr) + len(x)] * np.sin(np.pi * x / 0.5))
    for j in range(10):   # raspado de runas
        x = seg(0.07); add(S_[8] + tl(8, 0.55) + j * 0.15, 0.07 * np.exp(-x * 40) * clk[int((S_[8] + j) * sr):int((S_[8] + j) * sr) + len(x)])
    x = seg(0.8); add(S_[9] + tl(9, 0.6), 0.12 * np.exp(-x * 4) * np.sin(2 * np.pi * (800 + 800 * x) * x))   # idea
    for j in range(5): add(S_[10] + 0.3 + j * 0.3, 0.06 * tambor(300 + 50 * j, 0.15))   # caja registradora
    add(S_[10] + tl(10, 0.8), 0.25 * tambor(45, 0.6))   # ¡AGOTADO!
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
