#!/usr/bin/env python3
"""¿Por qué las ruedas del tren tienen forma de CONO? (formato "¿Por qué…?" de días pares, 2026-12-14 08:00)
Estilo vector + cómic (motor/vc.py v2). Gran Carrera de la Montaña (la vía con más curvas del mundo).
Nico con traje MAQUINISTA. Rival nuevo: Don Cilindro (todo cilindros: chistera altísima, cuerpo de barril, ruedas planas).
Jueza nueva: Doña Cabra (cabra montañesa, jefa de estación).
Datos: las dos ruedas van fijas al mismo eje y giran igual; la rueda es cónica (≈ 1 en 20): en la curva el eje se corre
hacia afuera, la rueda de afuera rueda sobre un diámetro mayor y la de adentro sobre uno menor, así el tren gira solo; la
pestaña es el respaldo (Wikipedia "Wheelset (rail transport)"; Practical Engineering "Why Are Rails Shaped Like That?",
2023; Science Buddies/Scientific American "Train Wheel Science"). En una vuelta de 90° el riel de afuera mide
1,435 m × π/2 ≈ 2,25 m más (trocha estándar)."""
import math, os, sys, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "motor"))
from vc import *

FPS = 30
OUT = sys.argv[1] if len(sys.argv) > 1 else "video.mp4"
VOZ_DIR = os.path.join(HERE, "voz")
VOZ_F = sorted(f for f in os.listdir(VOZ_DIR) if f.endswith("_f.wav"))
VOZ = [wavfile.read(f"{VOZ_DIR}/{f}")[1].astype(np.float32) / 32768 for f in VOZ_F]
SR = 44100; LEAD = 0.1
SPK = [f.split("_")[1] for f in VOZ_F]
SPKN = {"C": ("DON CILINDRO", (190, 40, 46)), "G": ("DOÑA CABRA", (60, 96, 170)), "N": ("NICO", (40, 186, 204))}
DURS = [len(v) / SR + LEAD + 0.15 for v in VOZ]
DURS[0] += 0.5; DURS[1] += 1.0; DURS[10] += 0.6; DURS[13] += 0.4; DURS[17] += 0.3; DURS[18] += 0.6
CHUNKS = [
    [("¿Por qué", []), ("las ruedas", ["ruedas"]), ("del tren", []), ("tienen forma", []), ("de cono…", ["cono…"]), ("y no son planas?", ["planas?"])],
    [("Nico cruza", []), ("el portal", ["portal"]), ("y cae en", []), ("la Gran Carrera", ["Carrera"]), ("de la Montaña:", []), ("la vía con", []), ("más curvas", ["curvas"]), ("del mundo", [])],
    [("¡Soy", []), ("Don Cilindro!", ["Cilindro!"]), ("Mis ruedas", []), ("son rectas,", ["rectas,"]), ("planas…", ["planas…"]), ("¡perfectas!", ["¡perfectas!"])],
    [("Uno.", ["Uno."]), ("Nico hace", []), ("algo rarísimo:", ["rarísimo:"]), ("lija sus ruedas", []), ("en forma", []), ("de cono.", ["cono."]), ("Gordas", ["Gordas"]), ("por dentro,", []), ("flaquitas", ["flaquitas"]), ("por fuera", [])],
    [("¿Ruedas", []), ("chuecas?", ["chuecas?"]), ("¡Eso no es", []), ("un tren,", []), ("es un trompo!", ["trompo!"]), ("¡Ja, ja!", [])],
    [("Soy Doña Cabra,", ["Cabra,"]), ("jefa de estación.", []), ("¡El que se salga", ["salga"]), ("en la Curva", []), ("del Diablo,", ["Diablo,"]), ("pierde!", ["pierde!"])],
    [("¡Arrancan!", ["¡Arrancan!"]), ("En la recta,", ["recta,"]), ("Don Cilindro", []), ("vuela,", ["vuela,"]), ("y todos", []), ("le aplauden", [])],
    [("Tranquilos.", ["Tranquilos."]), ("Esperen", []), ("a que llegue", []), ("la curva", ["curva"])],
    [("Dos.", ["Dos."]), ("La curva.", ["curva."]), ("Aquí está", []), ("el truco:", ["truco:"]), ("el riel de afuera", ["afuera"]), ("es más largo", ["largo"]), ("que el de adentro.", []), ("En una vuelta", []), ("de noventa grados,", ["noventa"]), ("¡más de dos", ["dos"]), ("metros extra!", ["metros"])],
    [("Pero las", []), ("dos ruedas", ["dos"]), ("van pegadas", []), ("al mismo eje:", ["eje:"]), ("dan exactamente", []), ("las mismas", ["mismas"]), ("vueltas", ["vueltas"])],
    [("Las ruedas planas", ["planas"]), ("de Don Cilindro", []), ("se arrastran,", ["arrastran,"]), ("chirrían,", ["chirrían,"]), ("raspan el riel…", []), ("¡y el tren", []), ("se sale!", ["sale!"])],
    [("¡Mi tren!", ["tren!"]), ("¡Mi carrera!", ["carrera!"]), ("¡Mi bigote!", ["bigote!"])],
    [("Tres.", ["Tres."]), ("El cono.", ["cono."]), ("En la curva,", []), ("el tren de Nico", []), ("se corre solito", ["solito"]), ("hacia afuera", ["afuera"])],
    [("La rueda", []), ("de afuera", ["afuera"]), ("pisa su", []), ("parte gorda", ["gorda"]), ("y avanza más.", ["más."]), ("La de adentro", ["adentro"]), ("pisa la flaquita", ["flaquita"]), ("y avanza menos.", ["menos."]), ("¡El tren", []), ("gira solo!", ["solo!"])],
    [("¡Ni toqué nada!", ["nada!"]), ("¡El cono", ["cono"]), ("maneja", ["maneja"]), ("por mí!", [])],
    [("Y es real:", ["real:"]), ("casi todas", []), ("las ruedas", []), ("de tren", []), ("tienen una", []), ("inclinación", ["inclinación"]), ("de uno en veinte", ["uno", "veinte"])],
    [("¡Ganador:", ["¡Ganador:"]), ("el tren", []), ("de los conos!", ["conos!"])],
    [("¿Y Don Cilindro?", ["Cilindro?"]), ("Ahora maneja", []), ("un tren…", []), ("que solo va", []), ("en línea recta.", ["recta."]), ("Ida y vuelta.", ["vuelta."]), ("Todo el día", ["día"])],
    [("Nos vemos en otro", []), ("mundo hipotético", ["hipotético"]), ("¿Qué otro secreto", ["secreto"]), ("de ingeniería quieres ver?", ["ingeniería"]), ("¡Comenta!", ["¡Comenta!"])],
]
STARTS = np.cumsum([0] + DURS).tolist(); TOTAL = STARTS[-1]
ENV = []
for v in VOZ:
    hop = SR // 60
    e = np.array([np.sqrt(np.mean(v[i:i + hop] ** 2)) for i in range(0, len(v), hop)])
    e = e / (np.percentile(e, 95) + 1e-6); ENV.append(np.convolve(e, np.ones(3) / 3, mode="same"))
def boca(k, t):
    i = int((t - LEAD) * 60)
    return float(np.clip(ENV[k][i] * 1.15 - 0.12, 0, 1)) if 0 <= i < len(ENV[k]) else 0.0

assert len(CHUNKS) == len(VOZ), (len(CHUNKS), len(VOZ))
CAPS = []
for k, (ch, v) in enumerate(zip(CHUNKS, VOZ)):
    dv = len(v) / SR; s0 = STARTS[k] + LEAD
    lens = np.array([len(c[0]) + 4 for c in ch], float); cum = np.concatenate([[0], np.cumsum(lens) / lens.sum()])
    for m, (txt, hl) in enumerate(ch):
        st = STARTS[k] if m == 0 else s0 + cum[m] * dv
        en = STARTS[k + 1] if m == len(ch) - 1 else s0 + cum[m + 1] * dv
        CAPS.append((st, en, txt, hl))

def caption(img, T, y=1660):
    for s, e, txt, hl in CAPS:
        if s <= T < e:
            words = txt.split(); size = 96
            while True:
                f = font(size); sp = f.getlength(" ")
                tot = sum(f.getlength(w) for w in words) + sp * (len(words) - 1)
                if tot <= W - 90 or size < 54: break
                size -= 6
            k = 0.65 + 0.35 * eob((T - s) / 0.14)
            f = font(size * k); sp = f.getlength(" ")
            tot = sum(f.getlength(w) for w in words) + sp * (len(words) - 1)
            d = ImageDraw.Draw(img); x = W / 2 - tot / 2
            for w in words:
                d.text((x, y), w, font=f, fill=(248, 231, 28) if w in hl else (255, 255, 255), anchor="lm", stroke_width=int(11 * k), stroke_fill=INK)
                x += f.getlength(w) + sp
            return

def mix(a, b, k): return tuple(int(lerp(a[i], b[i], k)) for i in range(3))
GLASS = (170, 214, 240)
def portal(dr, x, y, r, t, o=1.0):
    R = r * o
    if R < 4: return
    dr.ell(x, y, R, R * 1.18, (40, 16, 70), nolin=True)
    for k in range(7):
        rr = R * (1 - k * 0.12); a0 = (t * (160 + 30 * k) * (1 if k % 2 else -1)) % 360
        X, Y = dr.cam.p(x, y); rx, ry = dr.cam.s(rr), dr.cam.s(rr * 1.18)
        dr.d.arc([X - rx, Y - ry, X + rx, Y + ry], a0, a0 + 240, fill=(90, 230, 255) if k % 2 == 0 else (190, 110, 255), width=max(3, int(dr.cam.s(R * 0.05))))
        dr.dn.arc([X - rx, Y - ry, X + rx, Y + ry], a0, a0 + 240, fill=255, width=max(3, int(dr.cam.s(R * 0.05))) + 4)

def rayos_fondo(dr, cx, cy, t, c1, c2):
    dr.rrect(-900, -1200, 2000, 3200, 0, c1)
    for k in range(16):
        a = k * math.pi / 8 + t * 0.4
        dr.poly([(cx, cy), (cx + math.cos(a) * 2600, cy + math.sin(a) * 2600), (cx + math.cos(a + 0.2) * 2600, cy + math.sin(a + 0.2) * 2600)], c2)

def persona(dr, x, y, s, t, col, ph=0.0, dizzy=False, run=False, **kw):
    S = lambda v: v * s
    b = S(10) * abs(math.sin(t * (14 if run else 2) + ph))
    for sx in (-1, 1):
        a = math.sin(t * 14 + ph) * 0.6 * sx if run else 0
        dr.line([(x + sx * S(25), y - S(160)), (x + sx * S(25) + math.sin(a) * S(140), y - S(10))], (40, 40, 50), S(26))
    dr.rrect(x - S(70), y - S(400) - b, x + S(70), y - S(150) - b, S(40), col, shade=True)
    hx, hy = x, y - S(500) - b
    dr.ell(hx, hy, S(95), S(100), (236, 196, 160) if not dizzy else (200, 226, 170), shade=True)
    for sx in (-1, 1):
        ex = hx + sx * S(35)
        if dizzy:
            dr.ell(ex, hy - S(10), S(22), S(22), (255, 255, 255)); dr.ell(ex, hy - S(10), S(11), S(11), INK); dr.ell(ex, hy - S(10), S(4), S(4), (255, 255, 255))
        else:
            dr.ell(ex, hy - S(10), S(16), S(19), (255, 255, 255)); dr.ell(ex, hy - S(8), S(8), S(10), INK)
    dr.ell(hx, hy + S(50), S(24), S(10 + 12 * (dizzy or run)), (100, 24, 34))
    dr.chord(hx, hy - S(30), S(100), S(90), 180, 360, mix(col, (40, 30, 30), 0.6))

def check(img, x, y, ok, size=1.0):
    d = ImageDraw.Draw(img); r = 70 * size
    d.ellipse([x - r, y - r, x + r, y + r], fill=(80, 200, 110) if ok else (230, 60, 60), outline=INK, width=8)
    if ok: d.line([(x - r * 0.45, y), (x - r * 0.1, y + r * 0.38), (x + r * 0.5, y - r * 0.35)], fill=(255, 255, 255), width=int(18 * size))
    else:
        for s_ in (-1, 1): d.line([(x - r * 0.4, y - s_ * r * 0.4), (x + r * 0.4, y + s_ * r * 0.4)], fill=(255, 255, 255), width=int(18 * size))
# ------------------------------------------------------------ texto / gráficos encima
def burst(img, txt, x, y, size, t, col=(255, 222, 40), ang=-6):
    k = eob(t / 0.22) if t < 0.22 else 1.0
    if k <= 0.02 or t < 0: return
    f = font(size * k)
    lay = Image.new("RGBA", (int(f.getlength(txt) + 140), int(size * k * 1.7)), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((70, 16), txt, font=f, fill=col + (255,), stroke_width=int(15 * k), stroke_fill=INK)
    lay = lay.rotate(ang, resample=Image.BICUBIC, expand=True)
    img.paste(lay, (int(x - lay.width / 2), int(y - lay.height / 2)), lay)

def cartel(img, t, l1, l2, y=470, c1=(30, 40, 80), c2=(40, 140, 160)):
    k = eob(t / 0.3); d = ImageDraw.Draw(img)
    if k < 0.05: return
    d.rounded_rectangle([120, y, 960, y + 180], radius=30, fill=(250, 246, 236), outline=INK, width=8)
    d.text((540, y + 55), l1, font=font(66 * k + 1), fill=c1, anchor="mm")
    d.text((540, y + 128), l2, font=font(50 * k + 1), fill=c2, anchor="mm")

def tarjeta_paso(img, t, n, label, dur=1.5):
    """Tarjeta diagonal con número de paso que cruza la pantalla."""
    if t < 0 or t > dur: return
    u = t / dur
    x = lerp(-700, 1780, 0.5 - 0.5 * math.cos(math.pi * u)) if u < 0.2 or u > 0.8 else lerp(lerp(-700, 1780, 0.5 - 0.5 * math.cos(math.pi * 0.2)), lerp(-700, 1780, 0.5 - 0.5 * math.cos(math.pi * 0.8)), (u - 0.2) / 0.6)
    lay = Image.new("RGBA", (1100, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([10, 30, 1090, 270], radius=26, fill=(248, 231, 28, 255), outline=INK + (255,), width=10)
    d.ellipse([40, 45, 250, 255], fill=INK + (255,))
    d.text((145, 150), str(n), font=font(170), fill=(248, 231, 28, 255), anchor="mm")
    d.text((290, 150), label, font=font(92), fill=INK + (255,), anchor="lm")
    lay = lay.rotate(8, resample=Image.BICUBIC, expand=True)
    img.paste(lay, (int(x - lay.width / 2), int(480 - lay.height / 2)), lay)

def nombre(img, t, txt, sub, y=420, col=(186, 40, 44)):
    k = eob(t / 0.3)
    if k < 0.05: return
    d = ImageDraw.Draw(img); x0 = lerp(-600, 60, k)
    d.polygon([(x0, y), (x0 + 640, y), (x0 + 600, y + 110), (x0 - 40, y + 110)], fill=col, outline=INK)
    d.line([(x0, y), (x0 + 640, y), (x0 + 600, y + 110), (x0 - 40, y + 110), (x0, y)], fill=INK, width=8)
    fs = 76
    while font(fs).getlength(txt) > 560 and fs > 40: fs -= 4
    d.text((x0 + 300, y + 55), txt, font=font(fs), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=INK)
    d.rounded_rectangle([x0 + 20, y + 120, x0 + 560, y + 190], radius=14, fill=(250, 250, 250), outline=INK, width=6)
    d.text((x0 + 290, y + 155), sub, font=font(40), fill=INK, anchor="mm")

def medidor(img, t, val, x=830, y=560, label="BALANCEO"):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x - 200, y - 170, x + 200, y + 90], radius=24, fill=(250, 250, 246), outline=INK, width=8)
    for k in range(5):
        a0 = 180 + k * 36
        d.pieslice([x - 160, y - 140, x + 160, y + 180], a0, a0 + 36, fill=[(90, 200, 110), (170, 220, 80), (250, 210, 50), (250, 140, 40), (230, 50, 50)][k], outline=INK, width=4)
    d.pieslice([x - 90, y - 70, x + 90, y + 110], 180, 360, fill=(250, 250, 246), outline=INK, width=4)
    a = math.radians(180 + 180 * clamp(val))
    d.line([(x, y + 20), (x + math.cos(a) * 150, y + 20 + math.sin(a) * 150)], fill=INK, width=12)
    d.ellipse([x - 18, y + 2, x + 18, y + 38], fill=INK)
    d.text((x, y + 66), label, font=font(38), fill=INK, anchor="mm")

def lluvia(img, t, a=1.0, wind=1.0):
    d = ImageDraw.Draw(img)
    for k in range(int(70 * a)):
        ph = (t * 2.2 + k * 0.137) % 1
        x = (k * 131 + t * 300 * wind) % (W + 300) - 150; y = ph * (H + 200) - 100
        d.line([(x, y), (x + 40 * wind, y + 70)], fill=(190, 206, 230), width=4)

def viento(img, t, a=1.0):
    d = ImageDraw.Draw(img)
    for k in range(int(9 * a)):
        ph = (t * 1.4 + k * 0.29) % 1
        y = 300 + (k * 173) % 1200; x = lerp(-500, 1500, ph)
        pts = [(x + j * 30, y + 18 * math.sin(j * 0.6 + t * 8 + k)) for j in range(14)]
        d.line(pts, fill=(240, 246, 255), width=7)

def badge(img, T):
    d = ImageDraw.Draw(img); f = font(36); txt = "¿POR QUÉ…?"
    d.rounded_rectangle([36, 110, 36 + f.getlength(txt) + 44, 170], radius=16, fill=TURQ, outline=INK, width=5)
    d.text((58, 140), txt, font=f, fill=(255, 255, 255), anchor="lm")

def flechas(img, x, y, dirx, col, size=1.0, txt=None):
    d = ImageDraw.Draw(img); L = 150 * size
    x1 = x + dirx * L
    d.line([(x, y), (x1, y)], fill=INK, width=int(30 * size)); d.line([(x, y), (x1, y)], fill=col, width=int(18 * size))
    d.polygon([(x1 + dirx * 50 * size, y), (x1, y - 40 * size), (x1, y + 40 * size)], fill=col, outline=INK)
    if txt: d.text(((x + x1) / 2, y - 60 * size), txt, font=font(46 * size), fill=col, anchor="mm", stroke_width=7, stroke_fill=INK)

def flash(f, t, t0, d=0.15):
    if 0 <= t - t0 < d: f += 255 * (1 - (t - t0) / d)


def plano_azul(dr):
    dr.rrect(-600, -400, 1700, 2400, 0, (28, 58, 108), nolin=True)
    for k in range(-2, 16): dr.line([(k * 80, -200), (k * 80, 2200)], (44, 78, 132), 3, nolin=True)
    for k in range(-2, 30): dr.line([(-200, k * 80), (1300, k * 80)], (44, 78, 132), 3, nolin=True)

def flecha(d, x0, y0, x1, y1, col, w=22):
    a = math.atan2(y1 - y0, x1 - x0); L = w * 2.2
    bx, by = x1 - math.cos(a) * L, y1 - math.sin(a) * L
    d.line([(x0, y0), (bx, by)], fill=INK, width=w + 12); d.line([(x0, y0), (bx, by)], fill=col, width=w)
    p = [(x1, y1), (bx + math.sin(a) * L * 0.8, by - math.cos(a) * L * 0.8), (bx - math.sin(a) * L * 0.8, by + math.cos(a) * L * 0.8)]
    d.polygon(p, fill=col, outline=INK); d.line(p + [p[0]], fill=INK, width=6)
def confeti(img, t, a=1.0):
    d = ImageDraw.Draw(img)
    for k in range(int(60 * a)):
        ph = (t * 0.6 + k * 0.071) % 1
        x = (k * 97 + 40 * math.sin(t * 3 + k)) % W; y = ph * (H + 100) - 50
        c = PAS[k % 5] if k % 4 else TURQ
        d.rectangle([x, y, x + 18, y + 10], fill=c)



STEEL = (172, 178, 192); STEEL_HOT = (250, 120, 50); WOOD = (122, 82, 50); WOOD_D = (92, 60, 36); BAL = (150, 136, 118)
PAS = [(220, 80, 80), (80, 120, 210), (240, 180, 60), (120, 180, 100), (180, 100, 200)]

def valle(dr, t, calor=0.0, yh=900, sol=True):
    day = [(90, 160, 230), (124, 184, 238), (166, 208, 242), (220, 232, 240)]
    hot = [(236, 140, 60), (246, 170, 80), (252, 200, 110), (255, 228, 160)]
    for k in range(4):
        dr.rrect(-1200, -1400 + k * 600, 2400, (-1400 + (k + 1) * 600 + 4) if k < 3 else yh + 10, 0, mix(day[k], hot[k], calor))
    if sol:
        r = 80 + 60 * calor
        for k in range(12):
            a = k * math.pi / 6 + t * 0.3
            dr.poly([(820 + math.cos(a) * r * 1.1, 330 + math.sin(a) * r * 1.1), (820 + math.cos(a + 0.12) * r * 1.9, 330 + math.sin(a + 0.12) * r * 1.9),
                     (820 + math.cos(a - 0.12) * r * 1.9, 330 + math.sin(a - 0.12) * r * 1.9)], mix((255, 236, 120), (255, 170, 60), calor), nolin=True)
        dr.ell(820, 330, r, r, mix((255, 232, 100), (255, 190, 60), calor))
    for k in range(5):   # nubes lentas
        x = 1500 - ((k * 610 + t * 40) % 2600)
        for j in range(3): dr.ell(x + j * 90, 200 + (k % 3) * 120 - (j % 2) * 30, 110, 55, mix((250, 250, 252), (255, 236, 200), calor), nolin=True)
    # montañas facetadas (cara de luz + cara de sombra)
    far = mix((150, 176, 210), (210, 170, 150), calor); far_d = mix((120, 146, 186), (180, 140, 124), calor)
    for mx, mh, mw in ((-150, 360, 420), (300, 460, 480), (760, 400, 440), (1180, 470, 460)):
        dr.poly([(mx - mw, yh), (mx, yh - mh), (mx, yh)], far, nolin=True)
        dr.poly([(mx, yh - mh), (mx + mw, yh), (mx, yh)], far_d, nolin=True)
        dr.poly([(mx - mw * 0.22, yh - mh * 0.78), (mx, yh - mh), (mx + mw * 0.2, yh - mh * 0.8), (mx, yh - mh * 0.7)], (250, 250, 252), nolin=True)
    g1 = mix((110, 170, 80), (190, 170, 80), calor); g2 = mix((84, 146, 64), (170, 146, 60), calor)
    dr.poly([(-1200, yh), (-300, yh - 120), (300, yh - 40), (900, yh - 150), (2400, yh - 30), (2400, 4000), (-1200, 4000)], g2, nolin=True)
    for k in range(-3, 12):   # pinos de fondo
        px = k * 130 + (k % 3) * 30; py = yh - 30 + (k % 2) * 20; s = 0.8 + (k % 3) * 0.2
        c = mix((40, 100, 60), (110, 110, 50), calor)
        for j in range(3): dr.poly([(px - 50 * s + j * 8 * s, py - j * 50 * s), (px + 50 * s - j * 8 * s, py - j * 50 * s), (px, py - (j + 1.6) * 50 * s)], c, nolin=True)
    dr.rrect(-1200, yh, 2400, 4000, 0, g1, nolin=True)
    for k in range(40):   # matitas de pasto
        gx = (k * 197) % 1600 - 260; gy = yh + 60 + (k * 131) % 1500
        dr.line([(gx, gy), (gx - 10, gy - 26), (gx, gy), (gx + 12, gy - 30)], g2, 6, nolin=True)

def via(dr, xv, yh, ybot, hw, t, wave=0.0, zc=3.6, gaps=False, glow=0.0, n=30, near=1.0):
    """Vía en perspectiva hacia el horizonte. wave = amplitud del pandeo (rieles doblados)."""
    pts = []
    for i in range(n):
        z = near + i * 0.55; s = 1 / z
        off = wave * hw * 1.6 * math.sin((z - zc) * 1.9) * math.exp(-((z - zc) / 1.7) ** 2)
        pts.append((xv + off * s, yh + (ybot - yh) * s, hw * s, s))
    L = [(x - w * 1.3, y) for x, y, w, s in pts]; R = [(x + w * 1.3, y) for x, y, w, s in pts]
    dr.poly(L + R[::-1], BAL, nolin=True)
    for i in range(n - 1, -1, -1):
        x, y, w, s = pts[i]
        dy = (ybot - yh) * (s - (1 / (near + (i + 1) * 0.55)))
        dr.poly([(x - w * 1.05, y - dy * 0.18), (x + w * 1.05, y - dy * 0.18), (x + w * 1.08, y + dy * 0.2), (x - w * 1.08, y + dy * 0.2)], WOOD, nolin=s < 0.18)
    col = mix(STEEL, STEEL_HOT, glow)
    for side in (-0.64, 0.64):
        for i in range(n - 1):
            x0, y0, w0, s0 = pts[i]; x1, y1, w1, s1 = pts[i + 1]
            a = (x0 + side * w0, y0); b = (x1 + side * w1, y1)
            if gaps and i % 3 == 2:
                b = (lerp(a[0], b[0], 0.8), lerp(a[1], b[1], 0.8))
            ww = max(2, 30 * s0 * hw / 520)
            dr.line([a, b], col, ww, nolin=s0 < 0.2)
            if s0 > 0.25: dr.line([(a[0] - ww * 0.15, a[1]), (b[0] - ww * 0.15, b[1])], mix(col, (255, 255, 255), 0.5), ww * 0.25, nolin=True)
    return pts

def via_lado(dr, x0, x1, y, t, gap=0, seg=330, shine=0.0, glow=0.0):
    """Vía vista de lado. y = parte de arriba del riel."""
    dr.rrect(x0, y + 26, x1, y + 90, 10, BAL)
    for k in range(int((x1 - x0) / 85) + 1):
        sx = x0 + k * 85
        dr.rrect(sx, y + 14, sx + 52, y + 40, 4, WOOD)
    col = mix(STEEL, STEEL_HOT, glow)
    x = x0
    while x < x1:
        dr.rrect(x, y - 4, min(x1, x + seg - gap), y + 18, 4, col)
        dr.rrect(x, y - 4, min(x1, x + seg - gap), y + 2, 2, mix(col, (255, 255, 255), 0.5), nolin=True)
        x += seg
    if shine > 0:
        sx = x0 + ((t * 0.6) % 1) * (x1 - x0)
        dr.poly([(sx, y - 4), (sx + 40, y - 4), (sx + 20, y + 18), (sx - 20, y + 18)], (255, 255, 255), nolin=True)

def humo(dr, x, y, t, s=1.0, n=5, dirx=-1, col=(240, 240, 244)):
    for k in range(n):
        ph = (t * 0.9 + k / n) % 1
        dr.ell(x + dirx * ph * 260 * s, y - ph * 280 * s, (30 + 60 * ph) * s, (26 + 50 * ph) * s, col, nolin=ph > 0.6)

def loco(dr, x, y, s, t, col=(180, 40, 40), acc=(246, 200, 60), name="", run=0.0, face=1, driver=None, smoke=True):
    """Locomotora de vapor de lado. (x, y) = centro sobre el riel."""
    F = lambda dx: x + face * dx * s; S = lambda v: v * s
    def R(ax, ay, bx, by, r, c, **k): dr.rrect(min(F(ax), F(bx)), y - S(ay), max(F(ax), F(bx)), y - S(by), S(r), c, **k)
    if smoke: humo(dr, F(130), y - S(330), t, s * 1.2, dirx=-face)
    R(-250, 300, -90, 60, 10, mix(col, (0, 0, 0), 0.2))   # fondo de cabina
    if driver: driver(F(-170), y - S(130))
    R(-260, 320, -80, 290, 8, (40, 36, 40))   # techo
    R(-250, 300, -230, 60, 4, col); R(-110, 300, -90, 60, 4, col)
    R(-250, 160, -90, 60, 8, col, shade=True)   # panel bajo de cabina
    R(-110, 220, 180, 80, 50, col, shade=True)   # caldera
    for bx in (-40, 60, 150): R(bx, 220, bx + 14, 80, 4, acc)
    dr.ell(F(185), y - S(150), S(50), S(70), (60, 60, 70), shade=True)
    dr.poly([(F(100), y - S(215)), (F(160), y - S(215)), (F(175), y - S(330)), (F(85), y - S(330))], (40, 36, 40))
    R(80, 345, 180, 320, 6, (40, 36, 40))
    dr.ell(F(20), y - S(228), S(42), S(30), acc)
    dr.rrect(min(F(150), F(200)), y - S(250), max(F(150), F(200)), y - S(205), S(8), (255, 230, 120))
    dr.poly([(F(190), y - S(70)), (F(270), y - S(4)), (F(190), y - S(4))], (60, 56, 60))
    dr.text(F(-170), y - S(136), name, int(S(34)), (255, 255, 255), stroke=4) if name else None
    for wx, wr in ((-170, 55), (-40, 66), (90, 66), (210, 34)):
        dr.ell(F(wx), y - S(wr), S(wr), S(wr), (40, 36, 44))
        dr.ell(F(wx), y - S(wr), S(wr * 0.7), S(wr * 0.7), acc)
        for j in range(4):
            a = run * t * 6 + j * math.pi / 4
            dr.line([(F(wx) + math.cos(a) * S(wr * 0.7), y - S(wr) + math.sin(a) * S(wr * 0.7)), (F(wx) - math.cos(a) * S(wr * 0.7), y - S(wr) - math.sin(a) * S(wr * 0.7))], (40, 36, 44), S(8), nolin=True)
    a = run * t * 6
    dr.line([(F(-40) + math.cos(a) * S(40), y - S(66) + math.sin(a) * S(40)), (F(90) + math.cos(a) * S(40), y - S(66) + math.sin(a) * S(40))], (200, 200, 210), S(12))

def loco_frente(dr, x, y, s, t, col=(120, 60, 160), smoke=True):
    S = lambda v: v * s
    if smoke: humo(dr, x, y - S(420), t, s, dirx=1)
    for sx in (-1, 1): dr.ell(x + sx * S(120), y - S(40), S(36), S(42), (40, 36, 44))
    dr.rrect(x - S(160), y - S(330), x + S(160), y - S(60), S(20), col, shade=True)
    dr.ell(x, y - S(210), S(118), S(118), (70, 70, 80), shade=True)
    dr.ell(x, y - S(210), S(70), S(70), (50, 50, 58))
    dr.rrect(x - S(36), y - S(440), x + S(36), y - S(320), S(8), (40, 36, 40))
    dr.ell(x, y - S(345), S(40), S(34), (255, 236, 130))
    dr.poly([(x - S(170), y - S(60)), (x + S(170), y - S(60)), (x + S(110), y), (x - S(110), y)], (60, 56, 60))

# ------------------------------------------------------------ personajes nuevos
WHEEL = (60, 58, 70); WHEEL_L = (120, 118, 134); RED_C = (190, 40, 46); GOLD = (236, 190, 70)

@personaje
def cilindro(dr, x, y, s, t, mouth=0.0, expr="smug", arm_r=20, arm_l=20, look=(0, 0), soot=0.0, bigote=1.0, jump=0.0):
    """Don Cilindro: todo es cilindro. Chistera altísima con gafas de piloto, cuerpo de barril rojo con aros dorados,
    bigotazo rizado. soot = hollín (descarrilado), bigote = tamaño del bigote (0.4 = chamuscado). (x, y) = pies. Alto ≈ 1250*s."""
    S = lambda v: v * s
    y = y - S(jump); bob = S(5) * math.sin(t * 2.6)
    skin = mix((244, 204, 172), (110, 100, 100), soot * 0.7)
    body = mix(RED_C, (70, 50, 50), soot * 0.6)
    for sx in (-1, 1):
        dr.rrect(x + sx * S(60) - S(34), y - S(220), x + sx * S(60) + S(34), y - S(20), S(14), (40, 40, 56))
        dr.ell(x + sx * S(70), y - S(16), S(58), S(24), (26, 22, 26))
    dr.rrect(x - S(175), y - S(590) + bob, x + S(175), y - S(190), S(70), body, shade=True)   # barril
    for by in (250, 400, 540):
        dr.rrect(x - S(178), y - S(by) - S(14) + bob, x + S(178), y - S(by) + S(14) + bob, S(10), mix(GOLD, (90, 80, 60), soot * 0.6))
    for k in range(5): dr.ell(x - S(120) + k * S(60), y - S(400) + bob, S(7), S(7), (255, 236, 160), nolin=True)
    hands = []
    for sx, ang in ((-1, arm_l), (1, arm_r)):
        shx, shy = x + sx * S(160), y - S(540) + bob
        a = math.radians(ang)
        ex, ey = shx + sx * math.sin(a) * S(170), shy + math.cos(a) * S(170)
        hx_, hy_ = ex + sx * math.sin(a * 1.1) * S(150), ey + math.cos(a * 1.1) * S(150)
        dr.line([(shx, shy), (ex, ey), (hx_, hy_)], body, S(52))
        dr.ell(hx_, hy_, S(34), S(34), (250, 250, 246)); hands.append((hx_, hy_))
    hx, hy = x, y - S(720) + bob
    dr.ell(hx, hy, S(125), S(130), skin, shade=True)
    hat = mix((36, 34, 42), (20, 20, 24), soot)
    dr.rrect(hx - S(165), hy - S(122), hx + S(165), hy - S(90), S(14), hat)   # ala
    dr.rrect(hx - S(100), hy - S(520), hx + S(100), hy - S(100), S(16), hat, shade=True)   # chistera altísima (cilindro)
    dr.rrect(hx - S(100), hy - S(170), hx + S(100), hy - S(130), S(4), mix(GOLD, (90, 80, 60), soot * 0.6))
    for k in range(3): dr.ell(hx - S(50) + k * S(50), hy - S(300), S(16), S(16), mix(GOLD, (90, 80, 60), soot * 0.6))   # remaches de la chistera
    tilt = {"smug": -12, "angry": 22, "shock": -18, "happy": -10, "sad": -24}.get(expr, 0)
    for sx in (-1, 1):
        ex, ey = hx + sx * S(46), hy - S(10)
        big = 1.3 if expr == "shock" else 1.0
        dr.ell(ex, ey, S(24) * big, S(27) * big, (255, 255, 255))
        dr.ell(ex + look[0] * S(7), ey + look[1] * S(7), S(10), S(12), INK)
        if expr == "smug": dr.chord(ex, ey - S(2), S(26), S(29), 180, 360, skin)
        dr.line([(ex - S(28), ey - S(46) + sx * S(tilt) * 0.5), (ex + S(28), ey - S(46) - sx * S(tilt) * 0.5)], (40, 30, 30), S(10))
    dr.ell(hx, hy + S(30), S(30), S(26), mix((236, 140, 120), (100, 90, 90), soot * 0.6))   # nariz
    mo = clamp(mouth)
    if mo > 0.06 or expr == "shock":
        dr.ell(hx, hy + S(96), S(32), S(8 + 28 * max(mo, 0.5 if expr == "shock" else 0)), (100, 24, 34))
    elif expr == "happy":
        dr.chord(hx, hy + S(86), S(36), S(28), 0, 180, (100, 24, 34))
    else:
        dr.line([(hx - S(26), hy + S(98)), (hx + S(26), hy + S(92))], (100, 24, 34), S(7))
    b = bigote
    mc = (70, 44, 30) if soot < 0.5 else (30, 26, 26)
    for sx in (-1, 1):   # bigotazo rizado
        dr.ell(hx + sx * S(48) * b, hy + S(62), S(56) * b, S(20), mc)
        dr.ell(hx + sx * S(100) * b, hy + S(48), S(18) * b, S(18) * b, mc)
    if soot > 0.3:
        for k in range(3):
            ph = (t * 0.8 + k / 3) % 1
            dr.ell(hx + S(80) * math.sin(k * 2 + t), hy - S(540) - ph * S(220), S(30 + 40 * ph), S(26 + 30 * ph), (90, 90, 96), nolin=True)
    return dict(hands=hands, head=(hx, hy))

@personaje
def cabra(dr, x, y, s, t, mouth=0.0, expr="neutral", arm_r=20, arm_l=20, look=(0, 0), bandera=False, jump=0.0):
    """Doña Cabra: cabra montañesa jefa de estación. Gorra azul con banda roja, chaleco azul con botones dorados,
    cuernos curvos, barbita, pupilas horizontales. bandera = bandera a cuadros en la mano derecha. Alto ≈ 1250*s."""
    S = lambda v: v * s
    y = y - S(jump); bob = S(5) * math.sin(t * 2.2 + 1)
    fur = (238, 230, 212); fur_d = (206, 194, 172)
    for sx in (-1, 1):
        dr.line([(x + sx * S(50), y - S(300)), (x + sx * S(56), y - S(40))], fur_d, S(40))
        dr.rrect(x + sx * S(56) - S(30), y - S(50), x + sx * S(56) + S(30), y, S(10), (60, 50, 50))   # pezuñas
    dr.ell(x, y - S(470) + bob, S(160), S(210), fur, shade=True)
    dr.poly([(x - S(150), y - S(620) + bob), (x + S(150), y - S(620) + bob), (x + S(130), y - S(330) + bob), (x - S(130), y - S(330) + bob)], (52, 84, 160))   # chaleco
    dr.poly([(x - S(40), y - S(620) + bob), (x + S(40), y - S(620) + bob), (x, y - S(520) + bob)], fur)
    for k in range(3): dr.ell(x, y - S(500) + k * S(56) + bob, S(10), S(10), GOLD)
    hands = []
    for sx, ang in ((-1, arm_l), (1, arm_r)):
        shx, shy = x + sx * S(140), y - S(590) + bob
        a = math.radians(ang)
        hx_, hy_ = shx + sx * math.sin(a) * S(260), shy + math.cos(a) * S(260)
        dr.line([(shx, shy), (hx_, hy_)], fur, S(50))
        dr.ell(hx_, hy_, S(30), S(28), (90, 76, 70)); hands.append((hx_, hy_))
    if bandera:
        hx_, hy_ = hands[1]
        dr.line([(hx_, hy_ + S(40)), (hx_, hy_ - S(330))], (110, 80, 50), S(14))
        for i in range(4):
            for j in range(3):
                wv = S(18) * math.sin(t * 9 + i * 0.9)
                x0 = hx_ + S(10) + i * S(55); y0 = hy_ - S(330) + j * S(50) + wv
                dr.poly([(x0, y0), (x0 + S(55), y0 + S(18) * math.sin(t * 9 + (i + 1) * 0.9) - wv), (x0 + S(55), y0 + S(50) + S(18) * math.sin(t * 9 + (i + 1) * 0.9) - wv), (x0, y0 + S(50))],
                        INK if (i + j) % 2 else (250, 250, 250), nolin=True)
    hx, hy = x, y - S(850) + bob
    for sx in (-1, 1):   # cuernos curvos hacia atrás
        dr.poly([(hx + sx * S(40), hy - S(120)), (hx + sx * S(90), hy - S(250)), (hx + sx * S(170), hy - S(270)), (hx + sx * S(200), hy - S(220)),
                 (hx + sx * S(140), hy - S(230)), (hx + sx * S(100), hy - S(200)), (hx + sx * S(80), hy - S(110))], (170, 146, 110))
        dr.ell(hx + sx * S(150), hy - S(50), S(70), S(26), fur_d)   # orejas de lado
    dr.ell(hx, hy, S(120), S(150), fur, shade=True)
    dr.ell(hx, hy + S(90), S(80), S(66), (246, 240, 228))   # hocico
    dr.ell(hx - S(22), hy + S(70), S(10), S(7), (60, 40, 40)); dr.ell(hx + S(22), hy + S(70), S(10), S(7), (60, 40, 40))
    dr.poly([(hx - S(30), hy + S(140)), (hx + S(30), hy + S(140)), (hx, hy + S(230) + S(6) * math.sin(t * 5))], (226, 214, 190))   # barbita
    for sx in (-1, 1):
        ex, ey = hx + sx * S(56), hy - S(30)
        dr.ell(ex, ey, S(28), S(26), (250, 224, 120))   # ojos amarillos de cabra
        if expr == "happy":
            dr.chord(ex, ey + S(6), S(22), S(16), 180, 360, INK)
        else:
            w_ = 22 if expr == "shock" else 18
            dr.rrect(ex - S(w_) + look[0] * S(5), ey - S(6), ex + S(w_) + look[0] * S(5), ey + S(6), S(4), INK)   # pupila horizontal
        tilt = {"angry": 22, "happy": -10, "shock": -16, "neutral": 8}.get(expr, 0)
        dr.line([(ex - S(28), ey - S(40) - sx * S(tilt) * 0.5), (ex + S(28), ey - S(40) + sx * S(tilt) * 0.5)], (150, 130, 100), S(9))
    mo = clamp(mouth) if expr != "shock" else max(clamp(mouth), 0.6)
    if mo > 0.06 or expr == "happy":
        dr.chord(hx, hy + S(110), S(34), S(10 + 32 * max(mo, 0.3)), 0, 180, (100, 30, 40))
    else:
        dr.line([(hx - S(24), hy + S(116)), (hx, hy + S(110)), (hx + S(24), hy + S(116))], (80, 50, 50), S(6))
    # gorra de jefa de estación
    dr.rrect(hx - S(115), hy - S(190), hx + S(115), hy - S(100), S(30), (40, 64, 130), shade=True)
    dr.rrect(hx - S(118), hy - S(130), hx + S(118), hy - S(100), S(6), (200, 50, 60))
    dr.chord(hx, hy - S(100), S(120), S(34), 0, 180, (24, 30, 50))
    dr.ell(hx, hy - S(160), S(18), S(18), GOLD)
    return dict(hands=hands, head=(hx, hy))

def persona_ch(dr, x, y, s, t, col, ph=0.0, aplaude=False):
    """Espectador con brazos arriba (aplaude)."""
    S = lambda v: v * s
    persona(dr, x, y, s, t, col, ph=ph)
    if aplaude:
        a = 0.3 * math.sin(t * 14 + ph)
        for sx in (-1, 1):
            dr.line([(x + sx * S(60), y - S(370)), (x + sx * S(110 + 40 * a), y - S(620))], col, S(30))

# ------------------------------------------------------------ diagramas (dibujo directo sobre la imagen)
def eje_frente(img, cx, cy, sc, shift, cono=True, etiquetas=False, spin=0.0, gauge=520, chispas=0.0):
    """Par de ruedas visto de frente sobre dos rieles. shift > 0 = el eje se corre a la derecha (afuera de una curva a la
    izquierda). Cono: radio grande en el borde interior (junto a la pestaña), chico en el exterior. Devuelve radios de contacto."""
    d = ImageDraw.Draw(img)
    G = gauge * sc; ww = 130 * sc; Rb = 175 * sc; Rs = (95 if cono else 175) * sc; Rm = (Rb + Rs) / 2
    rail_y = cy
    for sx in (-1, 1):   # rieles (perfil) + durmiente
        rx = cx + sx * G / 2
        d.polygon([(rx - 34 * sc, rail_y), (rx + 34 * sc, rail_y), (rx + 22 * sc, rail_y + 40 * sc), (rx + 12 * sc, rail_y + 40 * sc), (rx + 12 * sc, rail_y + 90 * sc),
                   (rx + 50 * sc, rail_y + 110 * sc), (rx - 50 * sc, rail_y + 110 * sc), (rx - 12 * sc, rail_y + 90 * sc), (rx - 12 * sc, rail_y + 40 * sc), (rx - 22 * sc, rail_y + 40 * sc)],
                  fill=STEEL, outline=INK)
    d.rounded_rectangle([cx - G / 2 - 160 * sc, rail_y + 110 * sc, cx + G / 2 + 160 * sc, rail_y + 160 * sc], radius=int(10 * sc), fill=WOOD, outline=INK, width=max(3, int(6 * sc)))
    res = []
    centers = []
    for sx in (-1, 1):
        wc = cx + sx * G / 2 + shift * sc
        rel = (cx + sx * G / 2) - wc   # contacto relativo al centro de la rueda
        u = clamp((ww / 2 - sx * rel) / ww) if sx == 1 else clamp((ww / 2 + rel) / ww)
        # u: 0 = borde exterior (radio chico), 1 = borde interior (radio grande)
        u = clamp((ww / 2 + rel) / ww) if sx == -1 else clamp((ww / 2 - rel) / ww)
        r = lerp(Rs, Rb, u)
        ay = rail_y - r
        out_x = wc + sx * ww / 2; in_x = wc - sx * ww / 2
        d.polygon([(out_x, ay - Rs), (in_x, ay - Rb), (in_x, ay + Rb), (out_x, ay + Rs)], fill=WHEEL, outline=INK)
        d.line([(out_x, ay - Rs), (in_x, ay - Rb)], fill=INK, width=max(4, int(8 * sc)))
        d.line([(out_x, ay + Rs), (in_x, ay + Rb)], fill=INK, width=max(4, int(8 * sc)))
        # brillo
        d.polygon([(lerp(out_x, in_x, 0.25), ay - lerp(Rs, Rb, 0.25) + 10 * sc), (lerp(out_x, in_x, 0.45), ay - lerp(Rs, Rb, 0.45) + 10 * sc),
                   (lerp(out_x, in_x, 0.45), ay - lerp(Rs, Rb, 0.45) + 50 * sc), (lerp(out_x, in_x, 0.25), ay - lerp(Rs, Rb, 0.25) + 50 * sc)], fill=WHEEL_L)
        fx0, fx1 = sorted((in_x, in_x - sx * 22 * sc))   # pestaña
        d.rounded_rectangle([fx0, ay - Rb - 38 * sc, fx1, ay + Rb + 38 * sc], radius=int(8 * sc), fill=(90, 88, 104), outline=INK, width=max(3, int(5 * sc)))
        # banda de contacto (círculo de rodadura)
        cxp = cx + sx * G / 2
        col = (248, 231, 28) if cono else (255, 120, 90)
        d.line([(cxp, ay - r), (cxp, ay + r)], fill=col, width=max(5, int(12 * sc)))
        if chispas > 0 and sx == 1:
            for k in range(int(10 * chispas)):
                a = -math.pi * (0.2 + 0.6 * ((k * 0.37 + spin * 3) % 1)); L = (40 + (k * 23) % 80) * sc
                d.line([(cxp, rail_y), (cxp + math.cos(a) * L * sx, rail_y + math.sin(a) * L)], fill=(255, 200 + (k % 3) * 20, 80), width=max(3, int(6 * sc)))
        centers.append((wc, ay)); res.append(r)
    (x0, y0), (x1, y1) = centers
    d.line([(x0, y0), (x1, y1)], fill=INK, width=int(46 * sc)); d.line([(x0, y0), (x1, y1)], fill=(150, 150, 166), width=int(30 * sc))
    if etiquetas:
        for (wc, ay), r, sx in zip(centers, res, (-1, 1)):
            big = r > Rm + 2 * sc
            txt = "GORDA" if big else ("FLACA" if r < Rm - 2 * sc else "")
            if txt:
                d.text((wc, ay - Rb - 90 * sc), txt, font=font(int(58 * sc) + 1), fill=(248, 231, 28) if big else (150, 220, 255), anchor="mm", stroke_width=max(4, int(8 * sc)), stroke_fill=INK)
    return res

def curva_top(img, cx, cy, R, gw, a0, a1, prog=1.0, col_in=(150, 220, 255), col_out=(248, 231, 28), w=16):
    """Vía vista desde arriba: dos rieles en arco (centro cx, cy). Ángulos en grados (PIL)."""
    d = ImageDraw.Draw(img)
    for rr in (R - gw / 2 - 30, R + gw / 2 + 30):
        pass
    # durmientes
    n = 22
    for k in range(n + 1):
        a = math.radians(lerp(a0, a1, k / n))
        p0 = (cx + math.cos(a) * (R - gw / 2 - 40), cy + math.sin(a) * (R - gw / 2 - 40)); p1 = (cx + math.cos(a) * (R + gw / 2 + 40), cy + math.sin(a) * (R + gw / 2 + 40))
        d.line([p0, p1], fill=WOOD, width=22)
    for rr, col in ((R - gw / 2, col_in), (R + gw / 2, col_out)):
        d.arc([cx - rr, cy - rr, cx + rr, cy + rr], a0, a1, fill=INK, width=w + 10)
        d.arc([cx - rr, cy - rr, cx + rr, cy + rr], a0, lerp(a0, a1, prog), fill=col, width=w)
        if prog < 1: d.arc([cx - rr, cy - rr, cx + rr, cy + rr], lerp(a0, a1, prog), a1, fill=STEEL, width=w)

def trompo(d, x, y, k, t):
    a = t * 12
    d.polygon([(x - 90 * k, y - 40 * k), (x + 90 * k, y - 40 * k), (x + 6 * k, y + 110 * k), (x - 6 * k, y + 110 * k)], fill=(230, 80, 80), outline=INK)
    d.line([(x - 90 * k, y - 40 * k), (x + 90 * k, y - 40 * k)], fill=INK, width=8)
    for j in range(3):
        xx = x - 60 * k + j * 60 * k + 20 * k * math.sin(a + j)
        d.line([(xx, y - 38 * k), (x + (xx - x) * 0.1, y + 100 * k)], fill=(250, 220, 80), width=6)
    d.rectangle([x - 10 * k, y - 90 * k, x + 10 * k, y - 40 * k], fill=(150, 100, 60), outline=INK)

def estacion(dr, x, base, t, letrero="CURVA DEL DIABLO"):
    dr.rrect(x - 260, base - 40, x + 260, base + 30, 8, (180, 170, 156), shade=True)   # andén
    dr.rrect(x - 220, base - 420, x - 190, base - 40, 4, (110, 80, 50)); dr.rrect(x + 190, base - 420, x + 220, base - 40, 4, (110, 80, 50))
    dr.poly([(x - 290, base - 420), (x + 290, base - 420), (x + 240, base - 520), (x - 240, base - 520)], (170, 60, 60), shade=True)
    dr.rrect(x - 200, base - 380, x + 200, base - 300, 10, (250, 244, 226))
    dr.text(x, base - 340, letrero, 40, (150, 40, 40))

def montana_curvas(dr, t, yh=760):
    """Valle con la vía serpenteando por la montaña al fondo."""
    valle(dr, t, 0.0, yh)
    pts = [(-100 + k * 30, yh + 30 + 60 * math.sin(k * 0.45) + k * 6) for k in range(45)]
    dr.line(pts, (120, 90, 70), 16, nolin=True); dr.line(pts, (190, 190, 200), 5, nolin=True)

# ------------------------------------------------------------ planos
SHOTS = []
def shot(fn): SHOTS.append(fn); return fn
def tl(k, frac): return LEAD + len(VOZ[k]) / SR * frac
def D_(cam, bg=(0, 0, 0)): return D(cam, bg)

@shot
def s01(t, D, T):    # gancho: par de ruedas en cono, gigante, sobre la montaña
    u = ease(t / D)
    cam = Cam(540, 960, lerp(1.0, 1.08, u))
    dr = D_(cam); montana_curvas(dr, t, 900)
    via(dr, 540, 900, 2300, 520, t, wave=0.4, zc=2.5)
    f = tinta(dr); img = acabado(f, T)
    sc = lerp(1.25, 1.4, u)
    eje_frente(img, 540, 1330, sc, 0.0, cono=True)
    burst(img, "¿POR QUÉ?", 540, 300, 150, t - 0.1, ang=-6)
    if t > tl(0, 0.55):
        k = eob((t - tl(0, 0.55)) / 0.3); d = ImageDraw.Draw(img)
        d.text((540, 560), "¿CONO?", font=font(110 * k + 1), fill=(248, 231, 28), anchor="mm", stroke_width=12, stroke_fill=INK)
    return img, 0

@shot
def s02(t, D, T):    # portal → Nico maquinista aterriza en la estación
    tp = 1.3
    if t < tp:
        cam = Cam(540, 1000, 1.0)
        dr = D_(cam); rayos_fondo(dr, 540, 1000, t, (18, 10, 30), (34, 20, 56))
        portal(dr, 540, 1050, 300, t, ease(t / 0.4))
        walk = clamp((t - 0.3) / (tp - 0.4))
        if walk < 1: nico(dr, 540, 1560 - 30 * walk, 0.6 * (1 - 0.5 * walk), t, arms=(30, 30), expr="happy")
        f = tinta(dr); add_glow(f, 540, 1050, 380, (150, 120, 255), 0.5)
        if t > tp - 0.15: f += 255 * clamp((t - (tp - 0.15)) / 0.15)
        return acabado(f, T), 0
    tt = t - tp
    cam = Cam(560, 1100, lerp(0.95, 1.02, ease(tt / (D - tp))))
    dr = D_(cam); montana_curvas(dr, t, 950)
    via_lado(dr, -400, 1600, 1500, t)
    loco(dr, 880, 1500, 0.9, t, col=(40, 120, 90), acc=TURQ, run=0.0)
    land = clamp(tt / 0.35)
    sq = 1 - 0.3 * math.exp(-tt * 7) * math.cos(tt * 20) if land >= 1 else 1.15
    nico(dr, 380, lerp(900, 1760, land ** 2), 0.7, t, traje="maquinista", arms=(140, 140) if land < 1 else (150, 20), elbows=(0, 10), expr="shock" if tt < 0.9 else "happy", squash=sq, look=(0.4, -0.3))
    f = tinta(dr)
    if tt < 0.2: f += 255 * (1 - tt / 0.2)
    img = acabado(f, T)
    if tt > 0.4: cartel(img, tt - 0.4, "GRAN CARRERA", "DE LA MONTAÑA", y=280, c1=(150, 40, 40), c2=(40, 120, 90))
    return img, 0

@shot
def s03(t, D, T):    # Don Cilindro y su tren de ruedas planas
    u = ease(t / D)
    cam = Cam(lerp(560, 520, u), 1150, lerp(1.0, 1.08, u))
    dr = D_(cam); montana_curvas(dr, t, 900)
    via_lado(dr, -400, 1600, 1420, t, shine=1.0)
    loco(dr, 760, 1420, 1.0, t, col=RED_C, acc=GOLD, run=0.0)
    mo = boca(2, t)
    cilindro(dr, 330, 1980, 0.8, t, mouth=mo, expr="smug" if mo < 0.25 else "happy", arm_r=110 + 20 * math.sin(t * 5), arm_l=30)
    f = tinta(dr); img = acabado(f, T)
    nombre(img, t - 0.1, "DON CILINDRO", "rey de la línea recta", col=RED_C)
    if t > tl(2, 0.75): burst(img, "¡PERFECTAS!", 700, 1250, 90, t - tl(2, 0.75), col=(255, 160, 140), ang=5)
    return img, 0

@shot
def s04(t, D, T):    # PASO 1: Nico lija las ruedas en forma de cono
    cam = Cam(540, 1100, 1.0)
    dr = D_(cam); montana_curvas(dr, t, 800)
    dr.rrect(-400, 1350, 1500, 2400, 0, (150, 120, 90), nolin=True)   # taller
    nico(dr, 250, 1950, 0.62, t, traje="maquinista", arms=(80 + 20 * math.sin(t * 16), 110), elbows=(40, 30), expr="happy", look=(0.6, 0.2))
    f = tinta(dr); img = acabado(f, T)
    k = clamp((t - 0.6) / (D * 0.5))
    eje_frente(img, 640, 1500, 0.95, 0.0, cono=k > 0.5, chispas=1.0 if k < 1 else 0.0, spin=t)
    tarjeta_paso(img, t, 1, "EL CONO")
    d = ImageDraw.Draw(img)
    if t > tl(3, 0.7):
        kk = eob((t - tl(3, 0.7)) / 0.3)
        d.text((640, 1000), "GORDA ADENTRO", font=font(60 * kk + 1), fill=(248, 231, 28), anchor="mm", stroke_width=9, stroke_fill=INK)
        d.text((640, 1080), "FLAQUITA AFUERA", font=font(60 * kk + 1), fill=(150, 220, 255), anchor="mm", stroke_width=9, stroke_fill=INK)
    return img, 0

@shot
def s05(t, D, T):    # Don Cilindro se burla: ¡es un trompo!
    cam = Cam(540, 1000, 1.5)
    dr = D_(cam); montana_curvas(dr, t, 900)
    mo = boca(4, t)
    cilindro(dr, 540, 1480, 0.62, t, mouth=mo, expr="happy" if mo > 0.1 else "smug", arm_r=160, arm_l=20)
    f = tinta(dr); img = acabado(f, T)
    if t > tl(4, 0.45):
        k = eob((t - tl(4, 0.45)) / 0.3); trompo(ImageDraw.Draw(img), 850, 560, k, t)
    burst(img, "¡JA, JA!", 260, 470, 110, t - tl(4, 0.8), col=(255, 160, 140), ang=-8)
    return img, (2 * math.sin(t * 30) if t > tl(4, 0.8) else 0)

@shot
def s06(t, D, T):    # Doña Cabra, jefa de estación: la Curva del Diablo
    u = ease(t / D)
    cam = Cam(540, 1080, lerp(1.1, 1.2, u))
    dr = D_(cam); montana_curvas(dr, t, 900)
    estacion(dr, 820, 1500, t)
    mo = boca(5, t)
    cabra(dr, 430, 1990, 0.78, t, mouth=mo, expr="neutral" if mo < 0.3 else "shock", arm_r=140 if t > tl(5, 0.45) else 30, arm_l=20)
    f = tinta(dr); img = acabado(f, T)
    nombre(img, t - 0.1, "DOÑA CABRA", "jefa de estación", col=(60, 96, 170))
    if t > tl(5, 0.5):
        k = eob((t - tl(5, 0.5)) / 0.3); d = ImageDraw.Draw(img)
        d.rounded_rectangle([600, 640, 1020, 860], radius=20, fill=(250, 200, 40), outline=INK, width=8)
        d.text((810, 750), "↰", font=font(int(150 * k) + 1, F_SERIF), fill=INK, anchor="mm")
    return img, 0

@shot
def s07(t, D, T):    # ¡Arrancan! En la recta Don Cilindro vuela, la gente aplaude
    cam = Cam(540, 1100, 0.92)
    dr = D_(cam); valle(dr, t * 4, 0.0, 950)
    via_lado(dr, -600, 1700, 1300, t); via_lado(dr, -600, 1700, 1640, t)
    xa = lerp(300, 820, ease(t / D)); xb = lerp(200, 420, ease(t / D))
    loco(dr, xa, 1300, 0.62, t, col=RED_C, acc=GOLD, run=3.0)
    loco(dr, xb, 1640, 0.62, t, col=(40, 120, 90), acc=TURQ, run=2.0)
    for k in range(5): persona_ch(dr, 60 + k * 230, 2120 + (k % 2) * 40, 0.42, t, PAS[k % 5], ph=k, aplaude=True)
    f = tinta(dr); img = acabado(f, T)
    burst(img, "¡ARRANCAN!", 540, 330, 120, t - 0.05, col=(255, 236, 140), ang=-5)
    d = ImageDraw.Draw(img)
    for k in range(6):   # líneas de velocidad
        y = 1000 + k * 70; x = (t * 2400 + k * 300) % 1400 - 300
        d.line([(x, y), (x - 200, y)], fill=(255, 255, 255), width=6)
    return img, 0

@shot
def s08(t, D, T):    # Nico tranquilo en la cabina
    cam = Cam(540, 1080, 1.55)
    dr = D_(cam); valle(dr, t * 6, 0.0, 1100)
    dr.rrect(-300, 1350, 1400, 2400, 0, (40, 110, 84), shade=True)   # borde de la cabina
    dr.rrect(-300, 1340, 1400, 1380, 6, TURQ)
    mo = boca(7, t)
    nico(dr, 540, 1650, 0.72, t, traje="maquinista", arms=(25, 125), elbows=(0, 60), expr="smug" if mo < 0.2 else "happy", mouth=mo, look=(-0.4, -0.2))
    f = tinta(dr); img = acabado(f, T)
    if t > tl(7, 0.6):
        k = eob((t - tl(7, 0.6)) / 0.3); d = ImageDraw.Draw(img)
        d.text((840, 430), "↰", font=font(int(170 * k) + 1, F_SERIF), fill=(248, 231, 28), anchor="mm", stroke_width=8, stroke_fill=INK)
    return img, 0

@shot
def s09(t, D, T):    # PASO 2: la curva desde arriba: el riel de afuera es más largo
    cam = Cam(540, 960, 1.0)
    dr = D_(cam); plano_azul(dr)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    prog = clamp((t - 0.4) / 1.6)
    curva_top(img, 140, 1250, 560, 200, 270, 360, prog)
    d.text((300, 1300), "ADENTRO", font=font(54), fill=(150, 220, 255), anchor="mm", stroke_width=8, stroke_fill=INK)
    d.text((880, 1360), "AFUERA", font=font(54), fill=(248, 231, 28), anchor="mm", stroke_width=8, stroke_fill=INK)
    tarjeta_paso(img, t, 2, "LA CURVA")
    if t > tl(8, 0.35):   # barras desenrolladas: comparar largos
        k = eob(clamp((t - tl(8, 0.35)) / 0.5))
        L1 = 460 * k; L2 = 460 * 1.43 * k
        d.rounded_rectangle([90, 1480, 990, 1640], radius=18, fill=(250, 246, 236), outline=INK, width=6)
        d.rectangle([130, 1510, 130 + L1, 1540], fill=(150, 220, 255), outline=INK, width=4)
        d.rectangle([130, 1575, 130 + L2, 1605], fill=(248, 231, 28), outline=INK, width=4)
        if k > 0.95: d.text((130 + L1 + 20, 1525), "", font=font(30), fill=INK, anchor="lm")
    if t > tl(8, 0.72):
        k = eob((t - tl(8, 0.72)) / 0.3)
        d.rounded_rectangle([150, 250, 930, 420], radius=24, fill=(248, 231, 28), outline=INK, width=8)
        d.text((540, 335), "+2 METROS", font=font(int(110 * k) + 1), fill=INK, anchor="mm")
        d.text((780, 1110), "90°", font=font(80), fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=INK)
    return img, 0

@shot
def s10(t, D, T):    # mismo eje = mismas vueltas
    cam = Cam(540, 960, 1.0)
    dr = D_(cam); plano_azul(dr)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    eje_frente(img, 540, 1250, 1.0, 0.0, cono=False)
    d.rounded_rectangle([110, 300, 970, 460], radius=24, fill=(250, 246, 236), outline=INK, width=8)
    d.text((540, 380), "UN SOLO EJE DE ACERO", font=font(64), fill=INK, anchor="mm")
    if t > tl(9, 0.5):
        n = int(clamp((t - tl(9, 0.5)) / 0.9) * 10)
        for x in (260, 820):
            d.rounded_rectangle([x - 200, 1480, x + 200, 1600], radius=20, fill=(248, 231, 28), outline=INK, width=7)
            d.text((x, 1540), f"{n} VUELTAS", font=font(50), fill=INK, anchor="mm")
        d.text((540, 1540), "=", font=font(110), fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=INK)
    # flechas de giro
    a = t * 5
    for x in (280, 800):
        d.arc([x - 120, 800, x + 120, 1040], math.degrees(a), math.degrees(a) + 250, fill=(255, 255, 255), width=14)
    return img, 0

@shot
def s11(t, D, T):    # las ruedas planas chirrían y el tren de Don Cilindro se sale
    tc = tl(10, 0.72)
    cam = Cam(540, 1100, 1.0)
    dr = D_(cam); montana_curvas(dr, t, 900)
    via(dr, 540, 900, 2300, 520, t, wave=0.9, zc=2.2)
    k = clamp((t - tc) / 0.9)
    lx = 540 + 40 * math.sin(t * 40) * (t < tc) + 900 * k ** 1.5; ly = 1800 - 600 * math.sin(math.pi * min(k, 1) * 0.9)
    loco_frente(dr, lx, ly, 1.25, t, col=RED_C)
    if k > 0:
        cilindro(dr, lx + 40, ly - 520, 0.35, t, expr="shock", arm_r=170, arm_l=170, soot=k)
    f = tinta(dr)
    if tc < t < tc + 0.1: f += 120
    img = acabado(f, T); d = ImageDraw.Draw(img)
    if t < tc:   # chispas en las ruedas
        X, Y = cam.p(540, 1800)
        for j in range(18):
            a = -math.pi * (0.1 + 0.8 * ((j * 0.37 + t * 3) % 1)); L = 60 + (j * 37) % 120
            for sx in (-1, 1): d.line([(X + sx * 150, Y), (X + sx * 150 + math.cos(a) * L * sx, Y + math.sin(a) * L)], fill=(255, 200 + (j % 3) * 20, 80), width=6)
        if t > 0.3: burst(img, "¡IIIIIH!", 540, 520, 110, t - 0.3, col=(255, 236, 140), ang=-4)
    else:
        burst(img, "¡CRAAASH!", 540, 520, 170, t - tc, col=(255, 120, 90), ang=-8)
        for j in range(10):   # polvo
            r = 300 * k + j * 20; a = j * 0.63
            px, py = cam.p(540 + math.cos(a) * r, 1820 + math.sin(a) * r * 0.3)
            d.ellipse([px - 60, py - 40, px + 60, py + 40], fill=(200, 180, 150))
    sh = 18 * math.exp(-(t - tc) * 5) if t > tc else 4 * math.sin(t * 50)
    return img, sh

@shot
def s12(t, D, T):    # Don Cilindro tiznado: ¡mi tren, mi carrera, mi bigote!
    cam = Cam(540, 1000, 1.5)
    dr = D_(cam); montana_curvas(dr, t, 900)
    mo = boca(11, t)
    bg = 1.0 - 0.55 * clamp((t - tl(11, 0.66)) / 0.3)
    cilindro(dr, 540, 1480, 0.62, t, mouth=mo, expr="sad" if mo < 0.2 else "shock", arm_r=165 + 10 * math.sin(t * 12), arm_l=165, soot=1.0, bigote=bg)
    f = tinta(dr); img = acabado(f, T)
    for j, (txt, fr) in enumerate((("TREN", 0.05), ("CARRERA", 0.36), ("BIGOTE", 0.68))):
        if t > tl(11, fr):
            k = eob((t - tl(11, fr)) / 0.25); d = ImageDraw.Draw(img); y = 330 + j * 120
            d.text((540, y), txt, font=font(76 * k + 1), fill=(255, 170, 150), anchor="mm", stroke_width=10, stroke_fill=INK)
            d.line([(330, y), (750, y)], fill=(230, 60, 60), width=10)
    return img, 3 * math.sin(t * 35) * (t < 0.6)

@shot
def s13(t, D, T):    # PASO 3: el eje de Nico se corre hacia afuera
    cam = Cam(540, 960, 1.0)
    dr = D_(cam); plano_azul(dr)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    sh = 50 * ease(clamp((t - tl(12, 0.45)) / 0.8))
    eje_frente(img, 540, 1300, 1.0, sh, cono=True, etiquetas=sh > 30)
    tarjeta_paso(img, t, 3, "EL CONO")
    if t > tl(12, 0.45):
        k = eob((t - tl(12, 0.45)) / 0.3)
        flecha(d, 400, 760, 400 + 260 * k, 760, (255, 255, 255), 24)
        d.text((540, 680), "HACIA AFUERA", font=font(64), fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=INK)
    d.text((170, 1640), "ADENTRO", font=font(48), fill=(150, 220, 255), anchor="mm", stroke_width=7, stroke_fill=INK)
    d.text((910, 1640), "AFUERA", font=font(48), fill=(248, 231, 28), anchor="mm", stroke_width=7, stroke_fill=INK)
    return img, 0

@shot
def s14(t, D, T):    # vista desde arriba: el par de conos gira solito por la curva
    cam = Cam(540, 960, 1.0)
    dr = D_(cam); plano_azul(dr)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    cx, cy, R, gw = 140, 1350, 640, 220
    curva_top(img, cx, cy, R, gw, 255, 360)
    u = (t / D) * 1.05
    a = math.radians(lerp(355, 262, clamp(u)))
    px, py = cx + math.cos(a) * R, cy + math.sin(a) * R
    nx, ny = math.cos(a), math.sin(a); tx, ty = -ny, nx
    for side, col in ((-1, (150, 220, 255)), (1, (248, 231, 28))):   # ruedas como trapecios (vista de arriba)
        wx, wy = px + nx * side * gw / 2, py + ny * side * gw / 2
        big = 70 if side == 1 else 50
        pts = [(wx + tx * big + nx * 30, wy + ty * big + ny * 30), (wx - tx * big + nx * 30, wy - ty * big + ny * 30),
               (wx - tx * big - nx * 30, wy - ty * big - ny * 30), (wx + tx * big - nx * 30, wy + ty * big - ny * 30)]
        d.polygon(pts, fill=WHEEL, outline=INK); d.line(pts + [pts[0]], fill=col, width=8)
    d.line([(px - nx * gw / 2, py - ny * gw / 2), (px + nx * gw / 2, py + ny * gw / 2)], fill=INK, width=26)
    d.line([(px - nx * gw / 2, py - ny * gw / 2), (px + nx * gw / 2, py + ny * gw / 2)], fill=(150, 150, 166), width=14)
    if t > tl(13, 0.15):
        d.rounded_rectangle([560, 1420, 1040, 1530], radius=18, fill=(248, 231, 28), outline=INK, width=7)
        d.text((800, 1475), "AFUERA: +MÁS", font=font(50), fill=INK, anchor="mm")
    if t > tl(13, 0.45):
        d.rounded_rectangle([40, 1420, 520, 1530], radius=18, fill=(150, 220, 255), outline=INK, width=7)
        d.text((280, 1475), "ADENTRO: −MENOS", font=font(46), fill=INK, anchor="mm")
    if t > tl(13, 0.8): burst(img, "¡GIRA SOLO!", 560, 330, 120, t - tl(13, 0.8), col=(255, 236, 140), ang=-5)
    return img, 0

@shot
def s15(t, D, T):    # Nico, manos arriba: ¡el cono maneja por mí!
    cam = Cam(540, 1080, 1.5)
    dr = D_(cam); valle(dr, t * 6, 0.0, 1100)
    dr.rrect(-300, 1350, 1400, 2400, 0, (40, 110, 84), shade=True)
    dr.rrect(-300, 1340, 1400, 1380, 6, TURQ)
    mo = boca(14, t); lean = 30 * math.sin(t * 1.5)
    nico(dr, 540 + lean, 1650, 0.72, t, traje="maquinista", arms=(160, 160), elbows=(10, 10), expr="happy", mouth=mo, look=(0.3, -0.2))
    f = tinta(dr); img = acabado(f, T)
    check(img, 880, 560, True, 1.0)
    burst(img, "¡SIN MANOS!", 330, 420, 90, t - 0.3, col=(255, 236, 140), ang=-6)
    return img, 0

@shot
def s16(t, D, T):    # dato: 1 en 20
    cam = Cam(540, 960, 1.0)
    dr = D_(cam); plano_azul(dr)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    # perfil de una rueda (de cerca) con el triángulo de pendiente
    x0, x1, yb = 220, 860, 1180
    d.polygon([(x0, yb - 260), (x1, yb - 260 + 64), (x1, yb), (x0, yb)], fill=WHEEL, outline=INK)
    d.line([(x0, yb - 260), (x1, yb - 260 + 64)], fill=(248, 231, 28), width=12)
    d.rounded_rectangle([x0 - 40, yb - 380, x0, yb], radius=8, fill=(90, 88, 104), outline=INK, width=6)
    d.line([(x0, yb - 300), (x1, yb - 300)], fill=(255, 255, 255), width=4)
    if t > tl(15, 0.5):
        k = eob((t - tl(15, 0.5)) / 0.3)
        d.rounded_rectangle([240, 1350, 840, 1560], radius=30, fill=(248, 231, 28), outline=INK, width=9)
        d.text((540, 1455), "1 : 20", font=font(int(140 * k) + 1), fill=INK, anchor="mm")
    d.rounded_rectangle([110, 300, 970, 470], radius=24, fill=(250, 246, 236), outline=INK, width=8)
    d.text((540, 385), "¡ES REAL!", font=font(80), fill=(190, 40, 46), anchor="mm")
    return img, 0

@shot
def s17(t, D, T):    # Doña Cabra: ¡ganador el tren de los conos!
    u = ease(t / D)
    cam = Cam(540, 1080, lerp(1.1, 1.18, u))
    dr = D_(cam); montana_curvas(dr, t, 900)
    via_lado(dr, -400, 1600, 1560, t)
    loco(dr, lerp(1500, 760, ease(clamp(t / 0.8))), 1560, 0.7, t, col=(40, 120, 90), acc=TURQ, run=2.0)
    mo = boca(16, t)
    cabra(dr, 300, 1990, 0.72, t, mouth=mo, expr="happy" if mo < 0.3 else "shock", arm_r=150, arm_l=150, bandera=True, jump=abs(math.sin(t * 7)) * 30)
    f = tinta(dr); img = acabado(f, T)
    confeti(img, t, 1.0)
    burst(img, "¡GANADOR!", 600, 330, 130, t - 0.2, col=(255, 236, 140), ang=-5)
    return img, 0

@shot
def s18(t, D, T):    # remate: Don Cilindro en una vía cortita y recta, ida y vuelta
    cam = Cam(540, 1060, 1.0)
    dr = D_(cam); montana_curvas(dr, t, 950)
    via_lado(dr, 140, 940, 1500, t)
    for x in (120, 960): dr.rrect(x - 20, 1420, x + 20, 1530, 4, (200, 50, 60))   # topes
    lx = 540 + 260 * math.sin(t * 2.2)
    loco(dr, lx, 1500, 0.5, t, col=RED_C, acc=GOLD, run=2.0, face=1 if math.cos(t * 2.2) > 0 else -1)
    cilindro(dr, 880, 1440, 0.4, t, expr="sad", arm_r=20, arm_l=20, bigote=0.5)
    f = tinta(dr); img = acabado(f, T)
    cartel(img, t - 0.3, "LÍNEA RECTA EXPRESS", "ida y vuelta · todo el día", y=230, c1=(190, 40, 46), c2=(60, 60, 90))
    return img, 0

@shot
def s19(t, D, T):    # cierre + pregunta
    cam = Cam(540, 1000, 1.0)
    dr = D_(cam); rayos_fondo(dr, 540, 1000, -t, (18, 10, 30), (34, 20, 56))
    o = 1 - ease((t - D + 0.9) / 0.7)
    portal(dr, 540, 1080, 330, t, o)
    if t < D - 1.1:
        nico(dr, 540, 1560, 0.55, t, traje="maquinista", arms=(150, 30), elbows=(30, 0), expr="happy")
    f = tinta(dr); add_glow(f, 540, 1080, 450, (150, 120, 255), 0.5 * o)
    img = acabado(f, T); d = ImageDraw.Draw(img)
    if t > tl(18, 0.4):
        k = eob((t - tl(18, 0.4)) / 0.3)
        d.rounded_rectangle([70, 290, 1010, 560], radius=36, fill=(248, 231, 28), outline=INK, width=8)
        d.text((540, 375), "¿QUÉ OTRO SECRETO DE", font=font(56 * k + 1), fill=INK, anchor="mm")
        d.text((540, 470), "INGENIERÍA QUIERES VER?", font=font(56 * k + 1), fill=INK, anchor="mm")
        d.text((540, 640), "¡COMENTA!", font=font(80), fill=(255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=INK)
    return img, 0
def etiqueta(img, T, i):
    """Nombre de quien habla junto al subtítulo (lección @bastiankra.ia)."""
    sp = SPK[i]
    if sp not in SPKN or not (STARTS[i] + LEAD <= T < STARTS[i + 1]): return
    txt, col = SPKN[sp]; d = ImageDraw.Draw(img); f = font(40)
    w = f.getlength(txt) + 50
    d.rounded_rectangle([W / 2 - w / 2, 1548, W / 2 + w / 2, 1606], radius=18, fill=col, outline=INK, width=5)
    d.text((W / 2, 1577), txt, font=f, fill=(255, 255, 255), anchor="mm")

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
    if i > 0 and t < 0.06:
        img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), 0.5 * (1 - t / 0.06))
    badge(img, T)
    etiqueta(img, T, i)
    caption(img, T)
    return img

# ------------------------------------------------------------ sonido
def make_audio(path):
    from scipy.signal import butter, sosfilt
    sr = SR; n = int(TOTAL * sr) + sr; out = np.zeros(n)
    rng = np.random.default_rng(14)
    def add(s, sig, g=1.0):
        i0 = int(s * sr); i1 = min(n, i0 + len(sig))
        if 0 <= i0 < n: out[i0:i1] += g * sig[:i1 - i0]
    def seg(d): return np.arange(int(d * sr)) / sr
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    noise = rng.standard_normal(n)
    bp = lambda lo, hi: sosfilt(butter(2, [lo, hi], btype="band", fs=sr, output="sos"), noise)
    wh = bp(400, 3500); low = sosfilt(butter(2, 160, btype="low", fs=sr, output="sos"), noise); hi = bp(2000, 8000)
    S_ = STARTS
    def musica(t0, t1, vol=1.0, e8=0.16, mel=None):   # marcha de tren (bajo + xilófono + bombo + escobilla)
        mel = mel or [72, 74, 76, 79, 77, 76, 74, 71, 72, 76, 79, 81, 79, 77, 76, 74]
        bass = [48, 43, 45, 41]
        k = 0; s = t0
        while s < t1:
            x = seg(e8 * 1.5); m = mel[k % len(mel)]
            add(s, vol * 0.05 * np.sin(2 * np.pi * hz(m) * x) * np.exp(-x * 14) + vol * 0.02 * np.sin(4 * np.pi * hz(m) * x) * np.exp(-x * 20))
            if k % 2 == 0:
                xb = seg(e8 * 2); bm = bass[(k // 8) % len(bass)]
                add(s, vol * 0.1 * np.exp(-xb * 4) * np.sin(2 * np.pi * hz(bm) * xb))
            if k % 4 == 0: add(s, vol * 0.22 * np.exp(-seg(0.2) * 25) * np.sin(2 * np.pi * 55 * seg(0.2)))
            add(s, vol * 0.04 * hi[:len(x)] * np.exp(-x * 40))   # chucu-chucu
            k += 1; s += e8
    def silbato(t0, g=0.12, d=0.9):
        x = seg(d); env = np.clip(x / 0.05, 0, 1) * np.clip((d - x) / 0.15, 0, 1)
        add(t0, g * env * (np.sin(2 * np.pi * 880 * x) + 0.6 * np.sin(2 * np.pi * 1100 * x) + 0.4 * np.sin(2 * np.pi * 1320 * x)) / 2)
    def chirrido(t0, d, g=0.08):
        x = seg(d); f = 2600 + 400 * np.sin(2 * np.pi * 7 * x)
        add(t0, g * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.clip(x / 0.1, 0, 1))
    def crash(t0, g=0.8):
        for j in range(6):
            x = seg(0.12); add(t0 + j * 0.06, g * 0.4 * hi[:len(x)] / (np.max(np.abs(hi[:len(x)])) + 1e-9) * np.exp(-x * 30))
        x = seg(1.4); add(t0, g * 0.9 * low[:len(x)] / (np.max(np.abs(low[:len(x)])) + 1e-9) * np.exp(-x * 3))
        xs = seg(1.2)
        add(t0, g * 0.2 * sum(np.sin(2 * np.pi * f * xs) * np.exp(-xs * dmp) for f, dmp in ((180, 3), (433, 4), (771, 5), (1190, 6))))
    def campanitas(t0, g=0.08):
        for j, m in enumerate((84, 88, 91, 96)):
            x = seg(0.8); add(t0 + j * 0.08, g * np.sin(2 * np.pi * hz(m) * x) * np.exp(-x * 5))
    MEL = [72, 76, 79, 76, 81, 79, 76, 74, 72, 74, 76, 79, 84, 81, 79, 76]
    musica(0, S_[10], 0.9, 0.15, MEL)
    x = seg(1.2); add(S_[1] + 0.1, 0.12 * np.sin(2 * np.pi * (200 + 600 * x) * x) * np.sin(np.pi * x / 1.2))   # portal
    x = seg(0.3); add(S_[1] + 1.3, 0.5 * np.exp(-x * 14) * np.sin(2 * np.pi * 70 * x))   # aterrizaje
    silbato(S_[1] + 2.0, 0.1)
    campanitas(S_[0] + 0.2); campanitas(S_[2] + 0.3, 0.06)
    for j in range(int((S_[4] - S_[3]) / 0.12) - 4): x = seg(0.1); add(S_[3] + 0.5 + j * 0.12, 0.08 * np.exp(-x * 25) * bp(2500, 7000)[:len(x)])   # lija / esmeril
    silbato(S_[6] + 0.1, 0.14, 1.2)
    for j in range(8): x = seg(0.12); add(S_[6] + 0.8 + j * 0.15, 0.08 * np.exp(-x * 30) * hi[:len(x)])   # aplausos
    chirrido(S_[10] + 0.1, tl(10, 0.72) - 0.1, 0.07)
    crash(S_[10] + tl(10, 0.72), 0.9)
    for j in range(3): x = seg(0.3); add(S_[11] + tl(11, 0.05 + j * 0.31), 0.1 * np.sin(2 * np.pi * (500 - 300 * x) * x) * np.exp(-x * 4))
    x = seg(1.4); add(S_[13] + tl(13, 0.8), 0.12 * np.exp(-x * 1.2) * (np.sin(2 * np.pi * 523 * x) + np.sin(2 * np.pi * 659 * x) + np.sin(2 * np.pi * 784 * x)) / 3)
    campanitas(S_[15] + 0.5, 0.07)
    silbato(S_[16] + 0.05, 0.12, 0.8); campanitas(S_[16] + 0.3, 0.09)
    x = seg(0.8); add(S_[17] + tl(17, 0.85), 0.1 * np.sin(2 * np.pi * (300 - 200 * x) * x) * np.exp(-x * 2))   # trombón triste
    musica(S_[12], TOTAL, 0.8, 0.15, MEL)
    for k in range(1, len(S_) - 1):
        x = seg(0.3); add(S_[k] - 0.08, 0.12 * wh[:len(x)] * np.sin(np.pi * x / 0.3))
    for k in (3, 8, 12):
        x = seg(0.5); add(S_[k] + 0.15, 0.2 * wh[:len(x)] * np.sin(np.pi * x / 0.5)); x = seg(0.2); add(S_[k] + 0.4, 0.2 * np.exp(-x * 20) * np.sin(2 * np.pi * 900 * x))
    out = np.tanh(out * 1.3); out = out / (np.max(np.abs(out)) + 1e-9) * 0.3
    voice = np.zeros(n)
    for k, v in enumerate(VOZ):
        i0 = int((STARTS[k] + LEAD) * sr); i1 = min(n, i0 + len(v)); voice[i0:i1] += v[:i1 - i0] / (np.max(np.abs(v)) + 1e-9)
    voice *= 0.9
    env = np.convolve(np.abs(voice), np.ones(4410) / 4410, mode="same")
    mixx = out * (1 - 0.5 * np.clip(env / 0.05, 0, 1)) + voice
    mixx = mixx[:int(TOTAL * sr)]; tt = np.arange(len(mixx)) / sr
    mixx *= np.clip((TOTAL - tt) / 0.5, 0, 1); mixx = mixx / np.max(np.abs(mixx)) * 0.95
    wavfile.write(path, sr, (mixx * 32767).astype(np.int16))
if __name__ == "__main__":
    if os.environ.get("PREVIEW"):
        ts = [float(x) for x in os.environ["PREVIEW"].split(",")] if os.environ["PREVIEW"] != "all" else [STARTS[k] + DURS[k] * 0.6 for k in range(len(SHOTS))]
        ims = [frame(T).resize((270, 480)) for T in ts]
        sheet = Image.new("RGB", (270 * 6, 480 * ((len(ims) + 5) // 6)))
        for k, im in enumerate(ims): sheet.paste(im, ((k % 6) * 270, (k // 6) * 480))
        sheet.save("sheet.png"); print("TOTAL", round(TOTAL, 2), [round(s, 2) for s in STARTS]); sys.exit()
    if os.environ.get("BIG"):
        for k, T in enumerate(os.environ["BIG"].split(",")): frame(float(T)).save(f"big{k}.png")
        sys.exit()
    if os.environ.get("PART"):
        i, n = map(int, os.environ["PART"].split("/")); N = int(TOTAL * FPS)
        a, b = N * i // n, N * (i + 1) // n
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-tune", "animation", "-pix_fmt", "yuv420p", f"part{i}.mp4"], stdin=subprocess.PIPE)
        for k in range(a, b):
            p.stdin.write(frame(k / FPS).convert("RGB").tobytes())
            if k % 200 == 0: print(f"{k}/{b}", flush=True)
        p.stdin.close(); p.wait(); print("parte lista", i); sys.exit()
    if os.environ.get("JOIN"):
        make_audio("audio.wav"); n = int(os.environ["JOIN"])
        open("parts.txt", "w").write("".join(f"file 'part{i}.mp4'\n" for i in range(n)))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "parts.txt", "-i", "audio.wav", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT], check=True)
        print("listo", OUT, TOTAL); sys.exit()
    make_audio("audio.wav")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", "audio.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-tune", "animation", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    N = int(TOTAL * FPS)
    for k in range(N):
        p.stdin.write(frame(k / FPS).convert("RGB").tobytes())
        if k % 300 == 0: print(f"{k}/{N}", flush=True)
    p.stdin.close(); p.wait(); print("listo", OUT, TOTAL)
