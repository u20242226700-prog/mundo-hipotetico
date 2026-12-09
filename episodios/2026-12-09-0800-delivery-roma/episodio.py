#!/usr/bin/env python3
"""¿Qué pasaría si abres un DELIVERY de comida en la Antigua Roma? — 08:00 del 2026-12-09 (estilo vector + cómic, motor v2)."""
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
DURS[0] += 0.3; DURS[4] += 0.3; DURS[5] += 0.4; DURS[10] += 0.4; DURS[12] += 0.3; DURS[13] += 0.7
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
QUIEN = ["", "", "N", "M", "", "", "N", "", "", "N", "", "", "N", "N"]
NOMBRE = {"N": ("NICO", TURQ), "M": ("MARCO", (196, 52, 44))}

CHUNKS = [
    [("¿Qué pasaría si", []), ("abres un DELIVERY", ["DELIVERY"]), ("de comida…", []), ("en la Antigua ROMA?", ["ROMA?"])],
    [("Roma, año 80.", ["80."]), ("Nico abre", []), ("NICO EATS:", ["EATS:"]), ("¡comida a domicilio!", ["domicilio!"])],
    [("¡Pida por TABLILLA", ["TABLILLA"]), ("y se lo llevo", []), ("a su CASA!", ["CASA!"])],
    [("¿A mi casa?", []), ("¡Si en mi casa", []), ("no hay COCINA!", ["COCINA!"])],
    [("Dato real:", ["real:"]), ("muchos romanos", []), ("vivían en edificios", []), ("de pisos, las ÍNSULAS,", ["ÍNSULAS,"]), ("casi sin COCINA,", ["COCINA,"]), ("porque el FUEGO", ["FUEGO"]), ("quemaba barrios enteros", [])],
    [("Comían en la CALLE.", ["CALLE."]), ("Solo en Pompeya", []), ("se han encontrado", []), ("158 PUESTOS", ["158", "PUESTOS"]), ("de comida", [])],
    [("¡O sea que", []), ("toda Roma es CLIENTE!", ["CLIENTE!"]), ("¡500 PEDIDOS!", ["500", "PEDIDOS!"])],
    [("Pero una ley", []), ("de Julio CÉSAR", ["CÉSAR"]), ("prohibía los CARROS", ["CARROS"]), ("en Roma de DÍA", ["DÍA"])],
    [("Así que Nico", []), ("sube a PIE.", ["PIE."]), ("Sexto PISO.", ["PISO."]), ("Sin ASCENSOR.", ["ASCENSOR."])],
    [("¡Ya no puedo más!", []), ("¡Necesito repartidores", []), ("FUERTES!", ["FUERTES!"])],
    [("Contrata", []), ("GLADIADORES.", ["GLADIADORES."]), ("Entregan en 3 minutos…", ["3"]), ("atravesando PAREDES", ["PAREDES"])],
    [("Y el EMPERADOR", ["EMPERADOR"]), ("pide comida", []), ("para todo el Coliseo:", ["Coliseo:"]), ("¡50.000 PEDIDOS!", ["50.000", "PEDIDOS!"])],
    [("¿Cincuenta MIL?", ["MIL?"]), ("Eh…", []), ("¿alguien sabe", []), ("dónde quedó el PORTAL?", ["PORTAL?"])],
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


# ------------------------------------------------------------ ANTIGUA ROMA (año 80)
CIELO = ((80, 150, 220), (255, 210, 160))
OCRE, OCRE_D, OCRE_L = (222, 150, 84), (186, 112, 60), (240, 186, 120)
TEJA = (184, 76, 48); PIEDRA = (214, 204, 184); PIEDRA_D = (170, 160, 142)
MADERA, MADERA_D = (170, 112, 64), (130, 82, 46)
LINO = (246, 242, 228); PURP = (120, 40, 110); ORO = (236, 186, 60); ROJO = (196, 52, 44)

def coliseo(dr, x, base, w):
    h = w * 0.42
    dr.rrect(x - w / 2, base - h, x + w / 2, base, w * 0.02, PIEDRA, nolin=True)
    dr.rrect(x + w * 0.18, base - h, x + w / 2, base, w * 0.02, PIEDRA_D, nolin=True)
    for r in range(3):   # tres pisos de arcos
        y0 = base - h + h * (0.12 + r * 0.29)
        dr.rrect(x - w / 2, y0 - h * 0.05, x + w / 2, y0 - h * 0.025, 0, PIEDRA_D, nolin=True)
        for k in range(12):
            ax = x - w / 2 + w * (k + 0.5) / 12
            dr.rrect(ax - w * 0.022, y0 + h * 0.03, ax + w * 0.022, y0 + h * 0.21, w * 0.02, (120, 100, 90), nolin=True)
    dr.rrect(x - w / 2, base - h - h * 0.07, x + w / 2, base - h, 0, PIEDRA_D, nolin=True)

def insula(dr, x, base, w, pisos, col=OCRE, t=0, ventanas=True, k=0):
    fh = 150
    dr.rrect(x - w / 2, base - fh * pisos, x + w / 2, base, 0, col, shade=True)
    dr.poly([(x - w / 2 - 30, base - fh * pisos), (x, base - fh * pisos - 90), (x + w / 2 + 30, base - fh * pisos)], TEJA)
    dk = tuple(int(c * 0.82) for c in col)
    for p in range(pisos):
        y0 = base - fh * (p + 1)
        dr.rrect(x - w / 2, y0 - 6, x + w / 2, y0 + 6, 0, dk, nolin=True)
        if p == 0:   # tiendas (tabernae) en la planta baja
            for j in range(max(1, int(w // 170))):
                ax = x - w / 2 + 40 + j * 170
                dr.rrect(ax, base - 120, ax + 110, base, 40, (70, 46, 36))
        elif ventanas:
            for j in range(max(1, int(w // 110))):
                ax = x - w / 2 + 40 + j * 110
                lit = (j + p + k) % 3 == 0
                dr.rrect(ax, y0 + 40, ax + 44, y0 + 100, 6, (250, 214, 120) if lit else (64, 40, 34))
                if (j + p) % 4 == 1: dr.line([(ax - 10, y0 + 104), (ax + 54, y0 + 104)], (110, 160, 80), 10)   # maceta / ropa

def roma(dr, t, gy=1350, col=True):
    cielo_degradado(dr, -900, gy, CIELO[0], CIELO[1])
    dr.ell(880, 360, 110, 110, (255, 244, 200), nolin=True)
    colinas_capas(dr, gy - 300, [(196, 190, 170), (170, 176, 140), (150, 160, 116)], t, seed=5, amp=50)
    for xx in (-300, 360, 1000, 1500):   # cipreses lejanos
        dr.ell(xx, gy - 340, 26, 90, (70, 110, 70), nolin=True)
    if col: coliseo(dr, 300, gy - 120, 700)
    insula(dr, -420, gy, 520, 5, OCRE_L, t, k=1); insula(dr, 1000, gy, 460, 6, OCRE, t, k=2); insula(dr, 1470, gy, 420, 4, (226, 170, 110), t)
    dr.rrect(-900, gy - 20, 2000, 2800, 0, (176, 164, 146))
    for r in range(9):   # adoquines
        yy = gy + 30 + r * (40 + r * 14)
        for j in range(16):
            xx = -800 + j * 170 + (r % 2) * 85
            dr.rrect(xx, yy, xx + 150, yy + 30 + r * 10, 12, (196, 184, 164) if (j + r) % 3 else (160, 148, 130), nolin=True)

def caja(dr, x, y, s=1.0):
    """Caja térmica de reparto NICO EATS. (x, y) = base centro."""
    S = lambda v: v * s
    dr.rrect(x - S(90), y - S(150), x + S(90), y, S(14), TURQ, shade=True)
    dr.rrect(x - S(90), y - S(150), x + S(90), y - S(118), S(10), TURQ_D)
    dr.text(x, y - S(70), "NICO", S(40), (255, 255, 255)); dr.text(x, y - S(32), "EATS", S(34), (255, 236, 120))

def tablilla(dr, x, y, s=1.0, txt="PEDIDO"):
    S = lambda v: v * s
    dr.rrect(x - S(70), y - S(52), x + S(70), y + S(52), S(8), MADERA)
    dr.rrect(x - S(56), y - S(40), x + S(56), y + S(40), S(4), (96, 70, 40))
    for j in range(3): dr.line([(x - S(42), y - S(20) + j * S(18)), (x + S(30 - j * 14), y - S(20) + j * S(18))], (200, 170, 120), S(5), nolin=True)

def puesto(dr, x, gy, s=1.0, t=0, eats=True):
    """Puesto de Nico (o termopolio): mostrador de piedra con ollas (dolia) empotradas y toldo."""
    S = lambda v: v * s
    for sx in (-1, 1): dr.rrect(x + sx * S(420) - S(22), gy - S(1100), x + sx * S(420) + S(22), gy - S(460), 0, MADERA, shade=True)
    for k in range(8):
        x0 = x - S(480) + k * S(120); c = TURQ if (k % 2 == 0 and eats) else (ROJO if k % 2 == 0 else LINO)
        dr.poly([(x0, gy - S(1150)), (x0 + S(120), gy - S(1150)), (x0 + S(120), gy - S(1030)), (x0, gy - S(1030))], c)
        dr.chord(x0 + S(60), gy - S(1030), S(60), S(40), 0, 180, c)
    if eats:
        dr.rrect(x - S(340), gy - S(1310), x + S(340), gy - S(1170), S(16), LINO)
        dr.text(x, gy - S(1240), "NICO EATS", S(80), TURQ_D)
    dr.rrect(x - S(450), gy - S(480), x + S(450), gy, S(10), (232, 222, 204), shade=True)   # mostrador de mármol
    for k in range(6): dr.rrect(x - S(430) + k * S(150), gy - S(380), x - S(330) + k * S(150), gy - S(120), S(8), [(200, 70, 50), (60, 120, 90), (230, 170, 60)][k % 3], nolin=True)
    for k in range(3):   # ollas
        ox = x - S(260) + k * S(260)
        dr.ell(ox, gy - S(480), S(80), S(26), (120, 70, 44)); dr.ell(ox, gy - S(484), S(62), S(16), (70, 40, 28), nolin=True)

@personaje
def romano(dr, x, y, s, t, skin=(232, 180, 136), ropa=LINO, banda=None, gordo=False, calvo=False, casco=False, laurel=False,
           barba=False, expr="neutral", mouth=0.0, arms=(20, 20), look=(0, 0), k=0, pelo=(60, 40, 30), escudo=False):
    """Romano chibi con túnica y toga. casco = gladiador (pecho descubierto, casco con cresta)."""
    S = lambda v: v * s; bob = S(5) * math.sin(t * 2.5 + k)
    W_ = 1.3 if gordo else 1.0
    skd = tuple(int(c * 0.82) for c in skin)
    for sx in (-1, 1):
        dr.line([(x + sx * S(40), y - S(200)), (x + sx * S(42), y - S(20))], skin, S(50))
        dr.ell(x + sx * S(50), y - S(10), S(46), S(16), (130, 84, 46))
        for j in range(3): dr.line([(x + sx * S(22), y - S(40) - j * S(34)), (x + sx * S(62), y - S(56) - j * S(34))], (130, 84, 46), S(6), nolin=True)
    if casco:   # gladiador: pecho descubierto, faldón y cinturón ancho
        dr.poly([(x - S(130), y - S(480) + bob), (x + S(130), y - S(480) + bob), (x + S(110), y - S(250)), (x - S(110), y - S(250))], skin, shade=True)
        dr.poly([(x - S(116), y - S(280)), (x + S(116), y - S(280)), (x + S(140), y - S(150)), (x - S(140), y - S(150))], ROJO)
        dr.rrect(x - S(120), y - S(300), x + S(120), y - S(250), S(8), (150, 110, 60))
        dr.line([(x - S(110), y - S(470) + bob), (x + S(100), y - S(280))], (150, 110, 60), S(16))
    else:
        dr.poly([(x - S(110) * W_, y - S(470) + bob), (x + S(110) * W_, y - S(470) + bob), (x + S(130) * W_, y - S(150)), (x - S(130) * W_, y - S(150))], ropa, shade=True)
        dr.poly([(x - S(110) * W_, y - S(470) + bob), (x - S(40), y - S(470) + bob), (x + S(130) * W_, y - S(170)), (x + S(60), y - S(160))], (236, 230, 214))   # toga cruzada
        if banda: dr.line([(x - S(80), y - S(468) + bob), (x + S(118) * W_, y - S(190))], banda, S(18))
    hands = []
    for sx, a in ((-1, arms[0]), (1, arms[1])):
        shx, shy = x + sx * S(110) * W_, y - S(440) + bob
        ar = math.radians(a); hx_, hy_ = shx + sx * math.sin(ar) * S(190), shy + math.cos(ar) * S(190)
        dr.line([(shx, shy), (hx_, hy_)], skin, S(44)); dr.ell(hx_, hy_, S(30), S(30), skin)
        hands.append((hx_, hy_))
    if escudo:
        hx_, hy_ = hands[0]; dr.rrect(hx_ - S(90), hy_ - S(150), hx_ + S(90), hy_ + S(150), S(30), ROJO, shade=True)
        dr.ell(hx_, hy_, S(30), S(30), ORO)
    hx, hy = x, y - S(680) + bob
    if not calvo and not casco: dr.ell(hx, hy - S(40), S(176), S(160), pelo)
    dr.ell(hx, hy + S(10), S(165) * (1.08 if gordo else 1), S(170), skin, shade=True)
    if not calvo and not casco:   # flequillo romano de mechones
        for j in range(7): dr.ell(hx - S(150) + j * S(50), hy - S(120) + abs(j - 3) * S(10), S(36), S(30), pelo)
    if calvo:
        for sx in (-1, 1): dr.ell(hx + sx * S(150), hy - S(20), S(40), S(60), pelo)
    if barba: dr.chord(hx, hy + S(70), S(150), S(110), 0, 180, pelo)
    blink = (t + k * 0.7) % 3.4 < 0.12
    for sx in (-1, 1):
        ex, ey = hx + sx * S(62), hy + S(10)
        if blink or expr == "joy": dr.chord(ex, ey + S(6), S(30), S(22), 180, 360, INK)
        else:
            big = 1.3 if expr == "shock" else 1.0
            dr.ell(ex, ey, S(32) * big, S(30) * big, (255, 255, 255))
            dr.ell(ex + look[0] * S(10), ey + look[1] * S(8), S(16), S(18), INK)
            dr.ell(ex + look[0] * S(10) - S(5), ey + look[1] * S(8) - S(6), S(5), S(5), (255, 255, 255), nolin=True)
        tilt = {"angry": -18, "shock": 16, "sad": 14}.get(expr, 0)
        dr.line([(ex - S(36), ey - S(50) - S(tilt) * (0.5 if sx > 0 else -0.5)), (ex + S(36), ey - S(50) + S(tilt) * (0.5 if sx > 0 else -0.5))], pelo if not casco else INK, S(14))
    dr.ell(hx, hy + S(60), S(22), S(16), skd, nolin=True)
    mo = clamp(mouth)
    if mo > 0.06: dr.ell(hx, hy + S(112), S(30 + 8 * mo), S(8 + 34 * mo), (110, 30, 40))
    elif expr == "shock": dr.ell(hx, hy + S(112), S(26), S(32), (110, 30, 40))
    elif expr == "joy": dr.chord(hx, hy + S(100), S(40), S(28), 0, 180, (110, 30, 40))
    elif expr == "angry": dr.line([(hx - S(34), hy + S(116)), (hx + S(34), hy + S(108))], (110, 30, 40), S(9))
    else: dr.chord(hx, hy + S(104), S(30), S(16), 0, 180, (110, 30, 40))
    for sx in (-1, 1): dr.ell(hx + sx * S(165), hy + S(20), S(24), S(34), skin)
    if casco:   # casco de gladiador con cresta roja y rejilla
        dr.chord(hx, hy - S(60), S(185), S(190), 180, 360, (176, 170, 160))
        dr.rrect(hx - S(196), hy - S(84), hx + S(196), hy - S(50), S(10), (150, 144, 134))
        dr.poly([(hx - S(150), hy - S(200)), (hx, hy - S(370)), (hx + S(150), hy - S(200)), (hx, hy - S(240))], ROJO)
    if laurel:
        for sx in (-1, 1):
            for j in range(6):
                a = math.radians(200 + j * 14) if sx < 0 else math.radians(340 - j * 14)
                dr.ell(hx + math.cos(a) * S(180), hy - S(50) + math.sin(a) * S(120), S(30), S(15), (120, 170, 70) if j % 2 else ORO)
    return dict(head=(hx, hy), hands=hands)

def escalera(dr, t, piso=6):
    """Interior de la ínsula: escalera de madera que sube, paredes con grietas."""
    dr.rrect(-900, -1000, 2000, 2800, 0, (196, 140, 92))
    for j in range(12):
        dr.rrect(-900, -400 + j * 260, 2000, -390 + j * 260, 0, (176, 122, 80), nolin=True)
    dr.line([(140, 400), (190, 520), (160, 640)], (140, 96, 60), 8, nolin=True)
    for j in range(9):   # escalones en diagonal
        x0 = -200 + j * 150; y0 = 2300 - j * 130
        dr.rrect(x0, y0, x0 + 170, y0 + 40, 4, MADERA); dr.rrect(x0, y0 + 40, x0 + 170, y0 + 140, 0, MADERA_D, nolin=True)
    dr.line([(-200, 2100), (1200, 1050)], MADERA_D, 16)
    dr.rrect(760, 300, 1000, 420, 14, LINO); dr.text(880, 360, f"PISO {piso}", 56, ROJO)

def pila(dr, x, y, n, s=1.0, t=0):
    for j in range(n):
        tablilla(dr, x + math.sin(j * 1.7) * 30 * s, y - j * 70 * s, s, "")

SHOTS = []
def shot(fn): SHOTS.append(fn); return fn
def tl(k, frac): return LEAD + len(VOZ[k]) / SR * frac
def NR(dr, x, y, s, t, **kw): return nico(dr, x, y, s, t, traje="romano", **kw)
PIELES = [(232, 180, 136), (200, 146, 104), (176, 122, 84), (240, 196, 160), (150, 104, 74)]

@shot
def s01(t, D, T):   # gancho: Nico repartidor con la caja frente al Coliseo
    cam = Cam(560, 1430 - t * 18, 1.1 + t * 0.03)
    dr = Lienzo(cam); roma(dr, t, gy=1400)
    info = NR(dr, 560, 2010, 0.76, t, arms=(150, 30), elbows=(-30, 0), expr="happy", look=(-0.3, -0.3))
    caja(dr, 820, 1960, 1.2)
    f_ = tinta(dr); img = acabado(f_, T)
    if t > 0.7: burst(img, "¡DELIVERY!", 540, 470, 130, t - 0.7, col=(120, 240, 220), ang=-7)
    return img, 0

@shot
def s02(t, D, T):   # portal → Roma año 80, abre NICO EATS
    cam = Cam(540, 1300 - t * 20, 0.98 + 0.02 * t)
    dr = Lienzo(cam); roma(dr, t, gy=1350)
    o = ease(t / 0.4) * (1 - ease((t - 1.3) / 0.4))
    portal(dr, 200, 1560, 200, t, o)
    puesto(dr, 620, 2080, 0.75, t)
    u = clamp((t - 0.4) / 0.8)
    if t > 0.4: NR(dr, lerp(200, 560, eob(u)), 2000, 0.62, t, arms=(150, 150) if t > 1.4 else (20, 20), elbows=(20, 20), expr="happy")
    for j in range(2): romano(dr, 980 + j * 160, 1880 - j * 20, 0.34, t, k=j, skin=PIELES[j + 1], expr="shock" if t > 1 else "neutral", look=(-0.6, 0))
    f_ = tinta(dr); img = acabado(f_, T)
    if t > 0.9: cartel(img, t - 0.9, "ROMA", "AÑO 80 d. C.", y=330)
    return img, 0

@shot
def s03(t, D, T):   # "¡Pida por tablilla!"
    cam = Cam(540, 1500, 1.25 + t * 0.03)
    dr = Lienzo(cam); roma(dr, t, gy=1380); puesto(dr, 540, 2120, 1.0, t)
    info = NR(dr, 540, 2020, 0.7, t, arms=(150, 60), elbows=(-20, 40), expr="happy", mouth=boca(2, t))
    hx, hy = info["hands"][0]; tablilla(dr, hx, hy - 60, 1.1)
    f_ = tinta(dr); img = acabado(f_, T)
    if t > tl(2, 0.5): burst(img, "¡A DOMICILIO!", 540, 480, 110, t - tl(2, 0.5), col=(255, 214, 10), ang=5)
    return img, 0

@shot
def s04(t, D, T):   # Marco: "¡Si en mi casa no hay cocina!"
    cam = Cam(540, 1180 - t * 12, 1.4 + t * 0.04)
    dr = Lienzo(cam); roma(dr, t, gy=1380, col=False)
    romano(dr, 540, 2010, 0.95, t, gordo=True, calvo=True, expr="angry", mouth=boca(3, t), arms=(150, 30), skin=(236, 184, 140), pelo=(90, 70, 60), banda=ROJO)
    f_ = tinta(dr); img = acabado(f_, T)
    tarjeta_nombre(img, t - 0.1, "MARCO", "vecino del 6.º piso · no cocina", col=(196, 52, 44))
    if t > tl(3, 0.55): burst(img, "¡SIN COCINA!", 560, 860, 104, t - tl(3, 0.55), col=(255, 120, 90), ang=7)
    return img, 2

@shot
def s05(t, D, T):   # dato real: ínsulas sin cocina (corte del edificio + fuego)
    cam = Cam(540, 1250, 1.0 + t * 0.02)
    dr = Lienzo(cam); cielo_degradado(dr, -900, 1700, CIELO[0], CIELO[1])
    dr.rrect(-900, 1650, 2000, 2800, 0, (176, 164, 146))
    insula(dr, 540, 1700, 860, 6, OCRE, t, ventanas=False)
    for p in range(1, 6):   # cuartos chiquitos con gente durmiendo / comiendo de pie
        y0 = 1700 - 150 * (p + 1)
        for j in range(3):
            rx = 160 + j * 280
            dr.rrect(rx, y0 + 20, rx + 240, y0 + 140, 4, (150, 100, 66), nolin=True)
            dr.ell(rx + 120, y0 + 120, 22, 22, PIELES[(p + j) % 5]); dr.rrect(rx + 100, y0 + 120, rx + 140, y0 + 142, 6, LINO, nolin=True)
    ph = t * 2
    for j in range(4): dr.ell(860 + math.sin(ph + j) * 20, 700 - j * 70 - (ph * 40) % 60, 50 - j * 6, 40, (120, 116, 120), nolin=True)   # humo
    f_ = tinta(dr)
    add_glow(f_, *cam.p(860, 790), 160, (255, 140, 40), 0.6)
    img = acabado(f_, T)
    ficha(img, max(0, t - 0.05), "DATO REAL", 280, col=(255, 214, 10))
    if t > tl(4, 0.55): ficha(img, t - tl(4, 0.55), "¡CASI SIN COCINA!", 440, col=(250, 240, 210), fg=(170, 40, 40), size=60)
    return img, 0

@shot
def s06(t, D, T):   # termopolios: 158 en Pompeya
    cam = Cam(540, 1520, 1.12 + t * 0.03)
    dr = Lienzo(cam); roma(dr, t, gy=1380)
    puesto(dr, 540, 2080, 1.0, t, eats=False)
    for j, xx in enumerate((150, 380, 700, 930)):
        info = romano(dr, xx, 2200, 0.5, t, k=j, skin=PIELES[j], expr="joy", arms=(120, 20), barba=j == 2, pelo=[(60, 40, 30), (30, 24, 20), (120, 80, 40), (40, 30, 26)][j])
        hx, hy = info["hands"][0]; dr.ell(hx, hy - 20, 44, 18, (130, 80, 50)); dr.ell(hx, hy - 30, 34, 10, (230, 180, 90), nolin=True)
    f_ = tinta(dr); img = acabado(f_, T)
    if t > tl(5, 0.45):
        d = ImageDraw.Draw(img); k = eob((t - tl(5, 0.45)) / 0.3)
        d.rounded_rectangle([140, 290, 940, 560], radius=34, fill=(255, 214, 10), outline=INK, width=8)
        d.text((540, 390), "158", font=font(130 * k + 1), fill=INK, anchor="mm")
        d.text((540, 500), "PUESTOS EN POMPEYA", font=font(50 * k + 1), fill=(170, 40, 40), anchor="mm")
    return img, 0

@shot
def s07(t, D, T):   # "¡Toda Roma es cliente! ¡Quinientos pedidos!"
    cam = Cam(540, 1480, 1.3 + t * 0.05)
    dr = Lienzo(cam); roma(dr, t, gy=1380); puesto(dr, 540, 2120, 1.0, t)
    n = int(clamp(t / D) * 9) + 1
    pila(dr, 820, 1700, n, 0.9, t)
    NR(dr, 420, 2000, 0.72, t, arms=(165, 165), elbows=(-10, -10), expr="happy", mouth=boca(6, t), look=(0.5, -0.4))
    f_ = tinta(dr); img = acabado(f_, T)
    nn = int(clamp(t / (D * 0.8)) * 500)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([300, 300, 780, 430], radius=30, fill=TURQ, outline=INK, width=8)
    d.text((540, 365), f"{nn} PEDIDOS", font=font(66), fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=INK)
    return img, 0

@shot
def s08(t, D, T):   # ley de César: nada de carros de día
    cam = Cam(540, 1450, 1.12 + t * 0.03)
    dr = Lienzo(cam); roma(dr, t, gy=1380)
    cx = 520 + min(t, 0.8) * 60
    dr.rrect(cx - 260, 1700, cx + 260, 1880, 20, MADERA, shade=True)   # carro
    for k in range(4): caja(dr, cx - 180 + k * 120, 1700, 0.65)
    for sx in (-1, 1): dr.ell(cx + sx * 180, 1900, 90, 90, MADERA_D); dr.ell(cx + sx * 180, 1900, 30, 30, (90, 60, 40))
    NR(dr, cx - 360, 2010, 0.6, t, arms=(70, 20), elbows=(-20, 0), expr="shock" if t > tl(7, 0.5) else "happy")
    info = romano(dr, 900, 2040, 0.62, t, casco=False, skin=(214, 160, 116), expr="angry", arms=(170, 20), banda=ROJO, k=3)
    f_ = tinta(dr); img = acabado(f_, T)
    d = ImageDraw.Draw(img); k = eob(t / 0.35)
    d.rounded_rectangle([110, 280, 970, 500], radius=26, fill=(236, 214, 160), outline=INK, width=8)
    d.text((540, 340), "LEY DE JULIO CÉSAR", font=font(54 * k + 1, F_SERIF), fill=(90, 50, 30), anchor="mm")
    d.text((540, 430), "NADA DE CARROS DE DÍA", font=font(52 * k + 1), fill=(200, 40, 40), anchor="mm")
    if t > tl(7, 0.55):
        X, Y = cam.p(cx, 1790); u = eob((t - tl(7, 0.55)) / 0.25) * 230
        d.line([(X - u, Y - u), (X + u, Y + u)], fill=(220, 30, 30), width=40); d.line([(X - u, Y + u), (X + u, Y - u)], fill=(220, 30, 30), width=40)
    return img, 3 if 0 < t - tl(7, 0.55) < 0.25 else 0

@shot
def s09(t, D, T):   # sube a pie: sexto piso, sin ascensor
    cam = Cam(480 + t * 70, 1450 - t * 110, 1.15)
    dr = Lienzo(cam); escalera(dr, t, piso=1 + min(5, int(t / D * 6.5)))
    u = clamp(t / D)
    x = lerp(0, 900, u); y = lerp(2250, 1150, u)
    NR(dr, x, y, 0.64, t * 3, arms=(40 + 20 * math.sin(t * 12), 160), elbows=(20, 40), expr="nervous" if u < 0.6 else "worried", sweat=True)
    for j in range(3): caja(dr, x + 10 + j * 8, y - 540 - j * 100, 0.7)
    f_ = tinta(dr); img = acabado(f_, T)
    if t > tl(8, 0.7): burst(img, "SIN ASCENSOR", 540, 1350, 96, t - tl(8, 0.7), col=(255, 120, 120), ang=-5)
    return img, 0

@shot
def s10(t, D, T):   # Nico agotado
    cam = Cam(540, 1250, 1.8 + t * 0.05)
    dr = Lienzo(cam); escalera(dr, t, piso=6)
    NR(dr, 540, 1880, 0.72, t, arms=(10, 170), elbows=(0, 60), expr="worried", mouth=boca(9, t), squash=0.94, sweat=True, look=(0, 0.4))
    f_ = tinta(dr); img = acabado(f_, T)
    if t > 0.2: burst(img, "¡UF!", 820, 520, 120, t - 0.2, col=(255, 255, 255), ang=8)
    return img, 0

@shot
def s11(t, D, T):   # gladiadores repartidores atraviesan la pared
    cam = Cam(540, 1450, 1.15 + t * 0.04)
    dr = Lienzo(cam); escalera(dr, t, piso=6)
    u = eob(clamp(t / 0.6))
    romano(dr, 840, 2020, 0.55, t, gordo=True, calvo=True, expr="shock", arms=(60, 60), skin=(236, 184, 140), pelo=(90, 70, 60), banda=ROJO)
    for j, (xx, ss) in enumerate(((lerp(-200, 420, u), 0.66), (lerp(-500, 150, u), 0.56))):
        info = romano(dr, xx, 2060 - j * 40, ss, t, casco=True, k=j, skin=PIELES[j + 1], expr="joy", arms=(110, 60))
        hx, hy = info["hands"][0]; caja(dr, hx + 40, hy + 60, 0.8)
    for j in range(8):   # escombros
        a = j * 0.8; r = 200 + t * 600
        dr.rrect(80 + math.cos(a) * r, 1500 + math.sin(a) * r * 0.6, 140 + math.cos(a) * r, 1550 + math.sin(a) * r * 0.6, 6, (176, 122, 80))
    f_ = tinta(dr); img = acabado(f_, T)
    burst(img, "¡CRASH!", 300, 560, 140, t, col=(255, 214, 10), ang=-8)
    if t > tl(10, 0.4): ficha(img, t - tl(10, 0.4), "ENTREGA: 3 MIN", 300, col=TURQ, fg=(255, 255, 255))
    return img, 6 if t < 0.35 else 0

@shot
def s12(t, D, T):   # el emperador pide para todo el Coliseo
    cam = Cam(540, 1420, 1.0 + t * 0.04)
    dr = Lienzo(cam); cielo_degradado(dr, -900, 1500, CIELO[0], CIELO[1])
    coliseo(dr, 540, 1560, 1500)
    dr.rrect(-900, 1540, 2000, 2800, 0, (220, 196, 150))
    romano(dr, 540, 2080, 0.78, t, laurel=True, ropa=LINO, banda=PURP, expr="joy", mouth=boca(11, t) * 0.3, arms=(165, 20), skin=(234, 186, 144), pelo=(70, 50, 40))
    f_ = tinta(dr); img = acabado(f_, T)
    tarjeta_nombre(img, t - 0.1, "EL EMPERADOR", "tiene hambre (y 50.000 invitados)", col=(120, 40, 110))
    if t > tl(11, 0.6): ficha(img, t - tl(11, 0.6), "50.000 PEDIDOS", 1260, col=(255, 214, 10), size=80)
    return img, 0

@shot
def s13(t, D, T):   # "¿Cincuenta mil? ¿Dónde quedó el portal?"
    cam = Cam(540, 1350, 1.5 + t * 0.06)
    dr = Lienzo(cam); roma(dr, t, gy=1380)
    pila(dr, 200, 1900, 14, 0.9, t); pila(dr, 880, 1900, 14, 0.9, t)
    look = (-0.7, 0) if t < D / 2 else (0.7, 0)
    NR(dr, 540, 1990, 0.74, t, arms=(30, 30) if t < D / 2 else (120, 20), elbows=(0, 0) if t < D / 2 else (-30, 0), expr="shock" if t < D / 2 else "nervous", mouth=boca(12, t), look=look, sweat=True)
    f_ = tinta(dr); img = acabado(f_, T)
    return img, 3 if t < 0.25 else 0

@shot
def s14(t, D, T):   # cierre con pregunta + portal
    cam = Cam(540, 1380, 1.0)
    dr = Lienzo(cam, bg=(18, 10, 30)); roma(dr, t, gy=1380)
    o = 1 - ease((t - D + 1.0) / 0.8)
    portal(dr, 540, 1400, 300, t, o)
    if t < D - 1.2:
        NR(dr, 540, 2000, 0.8, t, arms=(150, 20), elbows=(-20, 0), expr="happy", mouth=boca(13, t))
        caja(dr, 800, 1960, 1.0)
    f_ = tinta(dr); add_glow(f_, *cam.p(540, 1400), 420, (150, 120, 255), 0.5 * o)
    img = acabado(f_, T)
    if t < tl(13, 0.5):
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
    def oud(f0, d=0.6):
        x = seg(d); return np.exp(-x * 6) * (np.sin(2 * np.pi * f0 * x) + 0.6 * np.sin(4 * np.pi * f0 * x) + 0.3 * np.sin(6 * np.pi * f0 * x) + 0.15 * np.sin(8 * np.pi * f0 * x)) * (1 - np.exp(-x * 600))
    # marcha romana en Re mixolidio, 120 bpm: lira (pulsada) + tambor militar
    e8 = 60 / 120 / 2
    esc = [62, 64, 66, 67, 69, 71, 72, 74]
    mel = [0, 2, 4, 2, 4, 5, 4, None, 3, 2, 1, 2, 4, 2, 0, None]
    bajo = [50, 50, 55, 57, 50, 50, 48, 50]
    k = 0; s = STARTS[1]
    while s < TOTAL - 1.0:
        if k % 4 == 0:
            x = seg(0.3); add(s, 0.16 * np.exp(-x * 10) * np.sin(2 * np.pi * (90 - 20 * x) * x))
        if k % 4 == 2 or k % 8 == 7:
            x = seg(0.09); add(s, 0.06 * np.exp(-x * 40) * bp(1200, 5000)[int(s * sr):int(s * sr) + len(x)])
        m = mel[k % len(mel)]
        if m is not None and k % 2 == 0: add(s, 0.045 * oud(hz(esc[m])))
        if k % 4 == 0: add(s, 0.045 * oud(hz(bajo[(k // 4) % len(bajo)]), 1.1))
        k += 1; s += e8
    S_ = STARTS
    for s0 in S_[1:-1]:
        x = seg(0.3); add(s0, 0.2 * wh[int(s0 * sr):int(s0 * sr) + len(x)] * np.sin(np.pi * x / 0.3) ** 2)
    def trompeta(s0, notas, g=0.07, d=0.28):
        for j, m in enumerate(notas):
            x = seg(d); f = hz(m)
            add(s0 + j * d, g * np.sin(np.pi * np.clip(x / 0.04, 0, 0.5)) * np.exp(-x * 2) * sum(np.sin(2 * np.pi * f * h_ * x) / h_ for h_ in (1, 2, 3, 4)))
    x = seg(1.2); add(S_[1] + 0.1, 0.12 * np.sin(2 * np.pi * (200 + 600 * x) * x) * np.sin(np.pi * x / 1.2))   # portal
    trompeta(0.6, [62, 66, 69, 74], 0.05)
    x = seg(0.5); add(S_[2] + 0.2, 0.12 * np.exp(-x * 6) * (np.sin(2 * np.pi * 1047 * x) + np.sin(2 * np.pi * 1319 * x)))   # ding
    x = seg(0.4); add(S_[3] + 0.05, 0.12 * np.exp(-x * 6) * np.sin(2 * np.pi * (160 - 60 * x) * x))   # golpe en la mesa
    for j in range(3):   # fuego crepitando
        x = seg(0.5); add(S_[4] + 1.0 + j * 0.6, 0.05 * np.exp(-x * 4) * bp(800, 4000)[int((S_[4] + j) * sr):int((S_[4] + j) * sr) + len(x)])
    x = seg(0.5); add(S_[5] + tl(5, 0.45), 0.14 * np.exp(-x * 5) * (np.sin(2 * np.pi * 1175 * x) + np.sin(2 * np.pi * 1568 * x)))
    for j in range(8):   # pedidos que caen (clic de tablillas)
        x = seg(0.08); add(S_[6] + 0.2 + j * 0.3, 0.08 * np.exp(-x * 50) * np.sin(2 * np.pi * 900 * x))
    x = seg(1.2); add(S_[7] + tl(7, 0.55), 0.13 * np.sin(2 * np.pi * (300 - 150 * x) * x) * np.exp(-x * 2))   # womp
    for j in range(10):   # pasos en la escalera
        x = seg(0.12); add(S_[8] + 0.1 + j * 0.3, 0.1 * np.exp(-x * 30) * np.sin(2 * np.pi * 110 * x))
    x = seg(0.8); add(S_[10] + 0.02, 0.3 * np.exp(-x * 5) * bp(60, 2000)[int(S_[10] * sr):int(S_[10] * sr) + len(x)])   # ¡crash!
    trompeta(S_[11] + 0.1, [62, 62, 66, 69, 74, 74], 0.08, 0.22)
    x = seg(0.7); add(S_[12] + 0.05, 0.16 * np.exp(-x * 3) * np.sin(2 * np.pi * (900 - 500 * x) * x))   # susto
    x = seg(1.0); add(S_[13] + DURS[13] - 0.9, 0.12 * np.sin(2 * np.pi * (300 + 600 * x) * x) * np.sin(np.pi * x))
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
