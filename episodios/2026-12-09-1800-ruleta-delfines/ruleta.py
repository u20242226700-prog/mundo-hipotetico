#!/usr/bin/env python3
"""LA RULETA DE NICO · T7: ¡NÁUFRAGO! · Capítulo 2/3 (balsa → delfines → faro). Basado en el cap. 1/3.
La ruleta cae en NÁUFRAGO: Nico (traje nuevo de náufrago: camiseta rota, pañuelo y cinturón de cuerda turquesa) cae en
un botecito en plena tormenta; una ola lo voltea y despierta en una isla diminuta con una sola palmera. Regla: un barco
pasa en 3 días; si no le hace señal, se queda para siempre (un día por capítulo). Don Pinzas: cangrejo ermitaño gruñón
que vive en una lata de sardinas. Dato real: el agua de mar (~3,5 % de sal) deshidrata (NOAA/USGS). Coco, ¡crac!;
de noche sube la marea y la isla se encoge; aparecen tres aletas. Dilema: 1 trepar a la palmera / 2 balsa hacia una luz."""
import math, os, sys, subprocess
import numpy as np
from PIL import Image, ImageDraw
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "motor"))
from vc import *

FPS = 30
OUT = sys.argv[1] if len(sys.argv) > 1 else "video.mp4"
VOZ_DIR = os.path.join(HERE, "voz")
VOZ_F = sorted(f for f in os.listdir(VOZ_DIR) if f.endswith(".wav"))
VOZ = [wavfile.read(f"{VOZ_DIR}/{f}")[1].astype(np.float32) / 32768 for f in VOZ_F]
SR = 44100; LEAD = 0.08
DURS = [len(v) / SR + LEAD + 0.16 for v in VOZ]
ENV = []
for v in VOZ:
    hop = SR // 60
    e = np.array([np.sqrt(np.mean(v[i:i + hop] ** 2)) for i in range(0, len(v), hop)])
    e = e / (np.percentile(e, 95) + 1e-6); ENV.append(np.convolve(e, np.ones(3) / 3, mode="same"))
def boca(k, t):
    i = int((t - LEAD) * 60)
    return float(np.clip(ENV[k][i] * 1.15 - 0.12, 0, 1)) if 0 <= i < len(ENV[k]) else 0.0


QUIEN = [f.split("_")[1][0] for f in VOZ_F]
NOMBRE = {"C": ("NICO", TURQ), "P": ("DON PINZAS", (226, 92, 52)), "D": ("DELFI", (70, 150, 210)), "X": ("¿¿¿???", (60, 40, 90))}

CHUNKS = [
    [("Antes en", []), ("La Ruleta de Nico:", ["Ruleta"]), ("Nico naufragó", ["naufragó"]), ("en una isla", []), ("diminuta,", ["diminuta,"]), ("la marea subía…", ["marea"]), ("y aparecieron", []), ("tres aletas", ["aletas"])],
    [("Nico tenía", []), ("que elegir.", ["elegir."]), ("Y eligió la dos:", ["dos:"]), ("armar una balsa", ["balsa"]), ("y remar", []), ("hacia la luz", ["luz"])],
    [("¡Don Pinzas,", ["Pinzas,"]), ("ayúdeme a amarrar", []), ("estas hojas!", ["hojas!"])],
    [("¿Yo?", ["¿Yo?"]), ("¡Yo no me subo", []), ("a esa ensalada", ["ensalada"]), ("flotante!", ["flotante!"])],
    [("Pero una ola", ["ola"]), ("le moja la lata…", ["lata…"]), ("y Don Pinzas", []), ("es el primero", ["primero"]), ("en saltar", []), ("a la balsa", ["balsa"])],
    [("¡Rema,", ["¡Rema,"]), ("rema,", ["rema,"]), ("rema!", ["rema!"])],
    [("Las tres aletas", ["aletas"]), ("los siguen,", []), ("cada vez", []), ("más cerca.", ["cerca."]), ("Y la ruleta gira…", ["ruleta"]), ("gira…", ["gira…"])],
    [("¡DELFINES!", ["¡DELFINES!"]), ("No eran", []), ("tiburones:", ["tiburones:"]), ("eran tres", []), ("delfines curiosos", ["curiosos"])],
    [("¡Hola, hola!", ["hola!"]), ("¿Quieren jugar?", ["jugar?"])],
    [("¡Yo no juego", []), ("con peces!", ["peces!"])],
    [("¡Somos", []), ("mamíferos,", ["mamíferos,"]), ("señor!", [])],
    [("Dato real:", ["real:"]), ("los delfines", []), ("duermen con", []), ("medio cerebro.", ["medio"]), ("La otra mitad", ["mitad"]), ("se queda despierta", ["despierta"]), ("para respirar", ["respirar"]), ("y vigilar", ["vigilar"])],
    [("¡Como yo", []), ("en la clase de", []), ("matemáticas!", ["matemáticas!"])],
    [("Los delfines", []), ("empujan la balsa", ["empujan"]), ("toda la noche.", ["noche."]), ("Y al amanecer,", ["amanecer,"]), ("la luz era…", ["luz"]), ("¡un faro!", ["faro!"])],
    [("Día dos.", ["dos."]), ("Una isla de rocas", ["rocas"]), ("con un faro viejo.", ["faro"]), ("Desde arriba,", []), ("el barco", ["barco"]), ("los vería seguro", ["seguro"])],
    [("¡Lo logramos!", ["logramos!"]), ("¡Mañana", []), ("nos rescatan!", ["rescatan!"])],
    [("Muchacho…", []), ("ese faro", []), ("está apagado", ["apagado"])],
    [("La lámpara", []), ("está rota.", ["rota."]), ("Y mañana", []), ("el barco pasa…", ["barco"]), ("de noche", ["noche"])],
    [("Y desde lo alto", []), ("del faro,", ["faro,"]), ("dos ojos", ["ojos"]), ("los miran…", ["miran…"]), ("y una voz dice:", ["voz"])],
    [("¿Quién anda", []), ("en mi faro?", ["faro?"])],
    [("Don Pinzas…", ["Pinzas…"]), ("¿usted escuchó", []), ("eso?", ["eso?"])],
    [("¿Qué hace Nico?", ["Nico?"]), ("Uno:", ["Uno:"]), ("subir los 200", ["200"]), ("escalones del faro", ["faro"]), ("para arreglar", []), ("la lámpara.", ["lámpara."]), ("Dos:", ["Dos:"]), ("quemar la balsa", ["balsa"]), ("y hacer una", []), ("fogata gigante", ["fogata"]), ("en la playa", [])],
    [("¿Uno o dos?", ["Uno", "dos?"]), ("Comenta,", ["Comenta,"]), ("y en la próxima parte", []), ("verás si", []), ("elegiste bien.", ["bien."]), ("Nos vemos en otro", []), ("mundo hipotético", ["hipotético"])],
]
RK = 6
DURS[0] += 0.5; DURS[6] += 0.5; DURS[19] += 0.4; DURS[21] += 0.4; DURS[22] += 0.6
STARTS = np.cumsum([0] + DURS).tolist(); TOTAL = STARTS[-1]
assert len(CHUNKS) == len(VOZ), (len(CHUNKS), len(VOZ))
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
            if q in NOMBRE:   # etiqueta con el nombre de quien habla
                nm, col = NOMBRE[q]; fn = font(40); wn = fn.getlength(nm) + 44
                d.rounded_rectangle([W / 2 - wn / 2, y - 130, W / 2 + wn / 2, y - 74], radius=18, fill=col, outline=INK, width=5)
                d.text((W / 2, y - 102), nm, font=fn, fill=(255, 255, 255), anchor="mm", stroke_width=4, stroke_fill=INK)
            return

def escenario_ruleta(dr, t, luces=1.0):
    dr.rrect(-400, -400, 1480, 2400, 0, (34, 18, 52))
    for k in range(9):
        x = -60 + k * 150
        dr.rrect(x, 200, x + 120, 1250, 20, (44, 24, 66))
    dr.ell(540, 1520, 820, 210, (58, 30, 86))
    dr.ell(540, 1510, 700, 160, (78, 42, 112))
    dr.rrect(-400, 1600, 1480, 2400, 0, (24, 12, 36))
    for sx in (-1, 1):
        for k in range(5):
            x0 = (540 + sx * 560) + sx * k * 70
            dr.poly([(x0, -100), (x0 + sx * 90, -100), (x0 + sx * 60 + 20 * math.sin(t + k), 1800), (x0 - sx * 10, 1800)], (160, 26, 40) if k % 2 else (130, 18, 32))
    dr.rrect(-400, -100, 1480, 60, 0, (130, 18, 32))
    if luces > 0.5 and dr.cam.z < 1.1:
        dr.text(540, 250, "LA RULETA", 120, (255, 230, 90), stroke=6)
        dr.text(540, 370, "DE NICO", 120, (90, 236, 255), stroke=6)

SEG = [("NÁUFRAGO", (60, 150, 210)), ("MARTE", (200, 80, 50)), ("???", (30, 26, 40)), ("TITANIC", (40, 60, 110)),
       ("ROBOT IA", (120, 90, 200)), ("SELVA", (60, 140, 70)), ("VOLCÁN", (230, 110, 40)), ("CASTILLO", (130, 120, 110))]
SEG_ENC = 0
def ruleta(dr, cx, cy, r, ang, t, glow_seg=None):
    dr.ell(cx, cy, r * 1.12, r * 1.12, (60, 40, 30))
    dr.ell(cx, cy, r * 1.06, r * 1.06, (230, 190, 60))
    for i, (name, col) in enumerate(SEG):
        a0 = -90 - 22.5 + i * 45 + ang
        c = col if glow_seg != i or int(t * 8) % 2 else (255, 255, 255)
        dr.pie(cx, cy, r, a0, a0 + 45, c)
    for i, (name, col) in enumerate(SEG):
        a = math.radians(-90 + i * 45 + ang)
        tx, ty = cx + math.cos(a) * r * 0.64, cy + math.sin(a) * r * 0.64
        dr.text(tx, ty, name, 24 if len(name) > 8 else (28 if len(name) > 6 else 36), (255, 255, 255), stroke=4)
    for k in range(16):
        a = math.radians(k * 22.5)
        on = (int(t * 10) + k) % 2 == 0
        dr.ell(cx + math.cos(a) * r * 1.09, cy + math.sin(a) * r * 1.09, r * 0.035, r * 0.035, (255, 245, 180) if on else (150, 110, 40), nolin=True)
    dr.ell(cx, cy, r * 0.16, r * 0.16, (230, 190, 60))
    dr.ell(cx, cy, r * 0.08, r * 0.08, TURQ)
    dr.poly([(cx - r * 0.13, cy - r * 1.22), (cx + r * 0.13, cy - r * 1.22), (cx, cy - r * 0.95)], (230, 40, 50))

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
    f = font(size * k)
    lay = Image.new("RGBA", (int(f.getlength(txt) + 140), int(size * k * 1.7)), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((70, 16), txt, font=f, fill=col + (255,), stroke_width=int(15 * k), stroke_fill=INK)
    lay = lay.rotate(ang, resample=Image.BICUBIC, expand=True)
    img.paste(lay, (int(x - lay.width / 2), int(y - lay.height / 2)), lay)

def tarjeta_nombre(img, t, nombre, sub, col=(230, 40, 50)):
    k = eob(t / 0.3)
    lay = Image.new("RGBA", (W, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    off = (1 - k) * -W
    d.polygon([(off, 80), (off + W, 20), (off + W, 300), (off, 360)], fill=col + (255,), outline=INK, width=10)
    d.text((off + 70, 120), nombre, font=font(92), fill=(255, 255, 255), stroke_width=8, stroke_fill=INK)
    d.text((off + 76, 236), sub, font=font(46), fill=(255, 222, 60), stroke_width=6, stroke_fill=INK)
    img.paste(lay, (0, 260), lay)

def D_(cam, bg=(0, 0, 0)): return D(cam, bg)
def noche(f, k=0.62, tint=(0.78, 0.88, 1.18)): return np.clip(f * k * np.array(tint, np.float32), 0, 255)

# ------------------------------------------------------------ MAR, CIELO E ISLA
CIELOS = {
    "dia": ((86, 166, 232), (196, 232, 248), (44, 156, 196), (22, 96, 156)),
    "atardecer": ((236, 120, 96), (255, 206, 128), (70, 104, 160), (40, 62, 120)),
    "noche": ((10, 14, 40), (36, 48, 100), (18, 34, 74), (8, 16, 44)),
    "tormenta": ((36, 40, 56), (84, 90, 108), (34, 58, 78), (18, 34, 50)),
}
def mezcla(a, b, k): return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))

def cielo_mar(dr, t, hor=1100, modo="dia", modo2=None, k2=0.0, astro=True):
    c = CIELOS[modo]
    if modo2: c = tuple(mezcla(c[i], CIELOS[modo2][i], k2) for i in range(4))
    cielo_degradado(dr, -1500, hor, c[0], c[1])
    noche_k = (1.0 if modo == "noche" else 0.0) * (1 - k2) + (k2 if modo2 == "noche" else 0)
    if noche_k > 0.3:
        for k in range(40):
            sx = (k * 263) % 2600 - 800; sy = -600 + (k * 157) % (hor + 500)
            if sy < hor - 60: dr.ell(sx, sy, 4 + k % 3, 4 + k % 3, (250, 250, 220), nolin=True)
        if astro: dr.ell(820, hor - 620, 70, 70, (250, 246, 214), nolin=True)
    elif astro and modo != "tormenta":
        sy = hor - 380 if modo == "dia" else hor - 120
        dr.ell(820, sy, 110, 110, (255, 236, 160) if modo == "dia" else (255, 200, 110), nolin=True)
    if modo == "dia" and not modo2:   # nubes
        for k, (cx, cy) in enumerate(((-120, hor - 700), (380, hor - 520), (1000, hor - 820))):
            cx += (t * 12) % 200
            for dx, r in ((-80, 70), (0, 100), (90, 76)): dr.ell(cx + dx, cy, r * 1.5, r, (250, 252, 255), nolin=True)
    dr.rrect(-2000, hor, 3000, 4000, 0, c[2], nolin=True)
    for k in range(14):   # franjas de mar más oscuras hacia abajo
        y = hor + (k / 14) ** 1.7 * 2600
        dr.rrect(-2000, y, 3000, y + 3000, 0, mezcla(c[2], c[3], (k + 1) / 14), nolin=True)
    for k in range(46):   # brillitos de olas que se mueven
        row = k % 9; y = hor + 20 + (row / 9) ** 1.6 * 2400
        x = ((k * 211 + t * (30 + row * 18)) % 2600) - 800
        w = 30 + row * 16
        dr.line([(x - w, y), (x, y - 6 - row), (x + w, y)], mezcla(c[2], (255, 255, 255), 0.45), 4 + row, nolin=True)

def lluvia(img, t, a=1.0):
    d = ImageDraw.Draw(img)
    for j in range(90):
        x = (j * 137 + t * 900) % (W + 400) - 200; y = (j * 293 + t * 2600) % (H + 300) - 150
        d.line([(x, y), (x - 40, y + 110)], fill=(200, 214, 236), width=3)

@personaje
def coco(dr, x, y, s, abierto=False):
    S = lambda v: v * s
    if not abierto:
        dr.ell(x, y - S(70), S(80), S(72), (120, 76, 42), shade=True)
        for dx in (-22, 0, 22): dr.ell(x + S(dx), y - S(110), S(9), S(9), (70, 40, 24), nolin=True)
    else:
        for sx in (-1, 1):
            dr.chord(x + sx * S(70), y - S(40), S(76), S(70), 0, 180, (120, 76, 42))
            dr.ell(x + sx * S(70), y - S(40), S(62), S(16), (250, 248, 236))

def palmera(dr, x, y, s, t, cocos=3, lean=1):
    S = lambda v: v * s
    pts = [(x + lean * S(90) * (k / 9) ** 2 + S(8) * math.sin(t * 1.2) * k / 9, y - S(118) * k) for k in range(10)]
    for k in range(9):
        (x0, y0), (x1, y1) = pts[k], pts[k + 1]; w0, w1 = S(54 - k * 3), S(51 - k * 3)
        dr.poly([(x0 - w0, y0), (x0 + w0, y0), (x1 + w1, y1 + S(6)), (x1 - w1, y1 + S(6))], (156, 104, 62) if k % 2 else (132, 86, 50), shade=True)
    tx, ty = pts[-1]
    for i, a in enumerate((-160, -125, -90, -55, -20, 15, 200)):
        sw = 4 * math.sin(t * 1.6 + i)
        ar = math.radians(a + sw); L = S(430)
        p = []
        for j in range(9):
            u = j / 8
            px = tx + math.cos(ar) * L * u; py = ty + math.sin(ar) * L * u + S(260) * u * u
            p.append((px, py))
        left = []; right = []
        for j, (px, py) in enumerate(p):
            wv = S(58) * math.sin(math.pi * min(1, j / 8 + 0.08))
            left.append((px, py - wv)); right.append((px, py + wv * 0.4))
        dr.poly(left + right[::-1], (64, 156, 72) if i % 2 else (44, 126, 62))
        dr.line(p, (36, 96, 48), S(6), nolin=True)
    for k in range(cocos): coco(dr, tx - S(40) + k * S(42), ty + S(80) + (k % 2) * S(20), 0.55 * s, sombra=False)
    return (tx, ty)

def lata(dr, x, y, s):
    S = lambda v: v * s
    dr.rrect(x - S(150), y - S(90), x + S(150), y, S(24), (196, 204, 214), shade=True)
    dr.rrect(x - S(150), y - S(70), x + S(150), y - S(26), 0, (60, 110, 190))
    dr.text(x, y - S(48), "SARDINAS", S(30), (255, 255, 255))
    dr.poly([(x + S(120), y - S(90)), (x + S(220), y - S(170)), (x + S(250), y - S(140)), (x + S(150), y - S(80))], (210, 216, 226))

def isla(dr, x, y, s, t, nivel=0.0, palm=True, lata_on=True, cocos=3):
    S = lambda v: v * s
    r = S(560) * (1 - 0.5 * nivel)
    dr.ell(x, y + S(14), r * 1.22, r * 0.33, (226, 244, 250), nolin=True)   # espuma
    dr.ell(x, y + S(6), r * 1.1, r * 0.29, (206, 182, 128))                 # arena mojada
    dr.ell(x, y - S(6), r, r * 0.25, (246, 224, 164))                       # arena
    for k in range(5): dr.ell(x - r * 0.6 + k * r * 0.3, y - S(8) + (k % 2) * S(14), S(14), S(6), (220, 196, 140), nolin=True)
    top = None
    if palm: top = palmera(dr, x + r * 0.32, y - S(20), s, t, cocos=cocos)
    if lata_on: lata(dr, x - r * 0.55, y + S(10), 0.5 * s)
    return top

@personaje
def bote(dr, x, y, s, t):
    S = lambda v: v * s
    dr.poly([(x - S(330), y - S(150)), (x + S(330), y - S(150)), (x + S(250), y), (x - S(250), y)], (150, 96, 56), shade=True)
    for k in range(3): dr.line([(x - S(300) + k * S(25), y - S(110) + k * S(40)), (x + S(300) - k * S(25), y - S(110) + k * S(40))], (120, 74, 42), S(6), nolin=True)
    dr.rrect(x - S(340), y - S(170), x + S(340), y - S(140), S(10), (186, 130, 80))
    dr.rrect(x - S(200), y - S(160), x - S(120), y - S(150), S(4), TURQ)

def agua_frente(dr, y, t, col=(34, 58, 78), amp=30):
    pts = [(-800, 3000)] + [(-800 + i * 60, y + amp * math.sin(i * 0.7 + t * 4)) for i in range(45)] + [(2000, 3000)]
    dr.poly(pts, col)

# ------------------------------------------------------------ DON PINZAS (cangrejo ermitaño en una lata de sardinas)
CR = (226, 92, 52); CR_D = (180, 62, 36)
@personaje
def pinzas(dr, x, y, s, t, mouth=0.0, face=1, expr="angry", claw=0.0, look=(0, 0), yawn=False):
    """(x, y) = patas. Alto ≈ 520*s. Cejas y bigote blancos de viejo gruñón."""
    S = lambda v: v * s
    F = lambda dx: x + face * S(dx)
    by = y - S(140)
    # lata de sardinas como concha (detrás)
    dr.rrect(F(-360), by - S(170), F(-10), by + S(80), S(40), (196, 204, 214), shade=True)
    dr.rrect(F(-360), by - S(90), F(-10), by - S(10), 0, (60, 110, 190))
    dr.text(F(-185), by - S(50), "SARDINAS", S(44), (255, 255, 255))
    for k in range(3): dr.line([(F(-330) + face * k * S(20), by - S(150)), (F(-330) + face * k * S(20), by + S(60))], (170, 178, 190), S(5), nolin=True)
    # patas
    for k in range(3):
        for side in (-1, 1):
            st = S(16) * math.sin(t * 9 + k * 2) if expr == "walk" else 0
            px = F(20 + k * 60) + st
            dr.line([(px, by + S(40)), (px + face * side * S(50), by + S(80)), (px + face * side * S(70) + side * S(10), y - S(2))], CR_D, S(16))
    # cuerpo
    bx = F(60)
    dr.ell(bx, by, S(150), S(116), CR, shade=True)
    # tallos de los ojos
    ys = by - S(260)
    for k, dx in enumerate((-40, 40)):
        ex = bx + face * S(dx) + S(10) * math.sin(t * 3 + k)
        dr.line([(bx + face * S(dx * 0.6), by - S(90)), (ex, ys)], CR_D, S(18))
        if (t % 3.1) < 0.12 or yawn: dr.line([(ex - S(32), ys), (ex + S(32), ys)], (60, 20, 20), S(9))
        else:
            big = 1.3 if expr == "shock" else 1.0
            dr.ell(ex, ys, S(40) * big, S(44) * big, (255, 255, 255))
            px, py = ex + (look[0] + face * 0.2) * S(12), ys + look[1] * S(12) + S(4)
            dr.ell(px, py, S(18), S(20), (30, 20, 20)); dr.ell(px - S(6), py - S(8), S(6), S(6), (255, 255, 255), nolin=True)
        inner = (dx > 0) == (face > 0)
        ang = 1 if expr == "angry" else (0.4 if expr == "smug" else -0.3)
        for j in range(3):   # cejas blancas peludas (3 mechones)
            jx = ex - S(36) + j * S(36); jy = ys - S(58) + ((S(16) * ang) * ((2 - j) / 2 if inner else j / 2))
            dr.ell(jx, jy, S(24), S(15), (248, 248, 244))
    # bigote blanco + boca
    my = by + S(20); mx = bx + face * S(70)
    mo = clamp(mouth) if not yawn else 0.9
    if mo > 0.06: dr.ell(mx, my + S(26), S(40), S(10 + 34 * mo), (110, 30, 40))
    for sx in (-1, 1): dr.ell(mx + sx * S(40), my, S(48), S(22), (248, 248, 244))
    # pinza grande (adelante) y pinza chica
    cx, cy = F(250), by - S(30) - S(220) * claw
    dr.line([(F(120), by + S(10)), (F(200), by + S(20)), (cx, cy + S(40))], CR_D, S(34))
    op = 18 + 22 * abs(math.sin(t * 6)) * (1 if (mo > 0.1 or claw > 0.3) else 0.3)
    dr.ell(cx + face * S(40), cy - S(40), S(100), S(60), CR, shade=True)
    dr.ell(cx + face * S(60), cy + S(30) + S(op), S(80), S(38), CR)
    dr.chord(cx + face * S(110), cy, S(40), S(op + 10), 0, 360, (40, 30, 40)) if op > 26 else None
    dr.line([(F(-10), by + S(40)), (F(-60), by + S(70))], CR_D, S(20))
    dr.ell(F(-80), by + S(70), S(44), S(28), CR)
    return dict(head=(bx, ys), claw=(cx + face * S(60), cy))


SEG = [("TIBURONES", (120, 130, 150)), ("???", (30, 26, 40)), ("TORMENTA", (60, 70, 100)), ("PULPO", (200, 80, 150)),
       ("BALLENA", (50, 90, 160)), ("REMOLINO", (40, 140, 170)), ("NIEBLA", (150, 150, 170)), ("PIRATAS", (130, 40, 40))]
SEG_ENC = 1

# ------------------------------------------------------------ personajes y escenarios nuevos
DL = (104, 156, 204); DL_D = (74, 118, 168); DL_B = (226, 236, 244)
@personaje(suelo=False)
def delfin(dr, x, y, s, t, face=1, mouth=0.0, expr="happy", tilt=0.0, wink=False):
    """(x, y) = centro del cuerpo. Largo ≈ 640*s. tilt en grados (positivo = nariz arriba)."""
    S = lambda v: v * s; f = face
    a = math.radians(tilt)
    def P(dx, dy):
        rx = dx * math.cos(a) + dy * math.sin(a)
        return (x + f * rx, y - dx * math.sin(a) + dy * math.cos(a))
    # cola
    tx, ty = P(-300, 10)
    dr.poly([P(-230, -10), P(-330, -90), P(-300, 10), P(-330, 100), P(-230, 20)], DL_D)
    # cuerpo
    pts = [P(-260, 0), P(-180, -70), P(-40, -118), P(90, -112), P(200, -70), P(250, -30), P(250, 30), P(180, 70), P(40, 92), P(-120, 70), P(-240, 24)]
    dr.poly(pts, DL, shade=True)
    dr.poly([P(-200, 26), P(-40, 80), P(150, 66), P(240, 34), P(170, 20), P(20, 40), P(-150, 16)], DL_B)
    # aleta dorsal y pectoral
    dr.poly([P(-30, -110), P(-90, -210), P(40, -116)], DL_D)
    dr.poly([P(40, 60), P(-30, 150), P(100, 76)], DL_D)
    # hocico
    m = clamp(mouth)
    dr.poly([P(220, -26), P(332, -12), P(334, 10), P(222, 14)], DL)
    dr.poly([P(214, 14), P(322, 14 + 30 * m), P(306, 32 + 40 * m), P(210, 34)], DL_B)
    if m > 0.08:
        dr.ell(*P(260, 20 + 18 * m), S(40), S(8 + 16 * m), (150, 40, 60))
    # ojo
    ex, ey = P(150, -40)
    if wink or (t % 2.7) < 0.1: dr.line([(ex - S(22), ey), (ex + S(22), ey)], (30, 30, 50), S(8))
    else:
        dr.ell(ex, ey, S(30), S(34), (255, 255, 255))
        dr.ell(ex + f * S(6), ey + S(4), S(17), S(20), (30, 30, 50))
        dr.ell(ex + f * S(1), ey - S(6), S(7), S(7), (255, 255, 255), nolin=True)
    if expr == "smug": dr.line([(ex - S(30), ey - S(40)), (ex + S(30), ey - S(32))], (40, 60, 100), S(9))
    dr.ell(*P(120, 10), S(20), S(12), (240, 150, 170), nolin=True)   # cachete
    return dict(head=(ex, ey))

def salpicar(dr, x, y, s, t, col=(220, 240, 250)):
    for k in range(7):
        a = math.radians(-160 + k * 23); r = s * (90 + 50 * ((k * 7) % 3))
        dr.ell(x + math.cos(a) * r, y + math.sin(a) * r * 0.9, s * 22, s * 22, col)

@personaje
def balsa(dr, x, y, s, t):
    S = lambda v: v * s
    for j in range(6):
        x0 = x - S(300) + j * S(100)
        dr.rrect(x0, y - S(60), x0 + S(96), y, S(18), (70, 150, 74) if j % 2 else (52, 128, 64))
        dr.line([(x0 + S(48), y - S(56)), (x0 + S(48), y - S(4))], (36, 96, 48), S(5), nolin=True)
    for xx in (x - S(170), x + S(170)): dr.line([(xx, y - S(66)), (xx, y + S(4))], TURQ, S(10))

def remo(dr, x, y, s, ang):
    a = math.radians(ang); L = 300 * s
    x1, y1 = x + math.cos(a) * L, y + math.sin(a) * L
    dr.line([(x - math.cos(a) * L * 0.3, y - math.sin(a) * L * 0.3), (x1, y1)], (150, 104, 62), 14 * s)
    dr.ell(x1, y1, 30 * s, 60 * s, (170, 120, 70))

def rocas(dr, x, y, s, t):
    S = lambda v: v * s
    dr.ell(x, y + S(10), S(720), S(90), (226, 244, 250), nolin=True)
    for k, (dx, h, w, c) in enumerate(((-520, 160, 220, (110, 112, 124)), (-260, 280, 320, (132, 134, 146)), (60, 340, 380, (120, 122, 134)), (380, 220, 300, (140, 142, 152)), (600, 120, 180, (106, 108, 120)))):
        bx = x + S(dx)
        dr.poly([(bx - S(w), y), (bx - S(w * 0.6), y - S(h * 0.8)), (bx - S(w * 0.1), y - S(h)), (bx + S(w * 0.5), y - S(h * 0.7)), (bx + S(w), y)], c, shade=True)
        dr.poly([(bx - S(w * 0.1), y - S(h)), (bx + S(w * 0.5), y - S(h * 0.7)), (bx + S(w), y), (bx + S(w * 0.2), y)], mezcla(c, (60, 60, 80), 0.35))
    for k in range(6): dr.ell(x - S(500) + k * S(200), y - S(30) - (k % 2) * S(40), S(26), S(10), (250, 250, 250), nolin=True)   # gaviotas posadas/espuma

def faro(dr, x, y, s, t, luz=False, ojos=0.0, rota=False):
    """(x, y) = base. Alto ≈ 1250*s."""
    S = lambda v: v * s
    H = S(1000); wb, wt = S(170), S(110)
    n = 6
    for k in range(n):
        y0 = y - H * k / n; y1 = y - H * (k + 1) / n
        w0 = wb + (wt - wb) * k / n; w1 = wb + (wt - wb) * (k + 1) / n
        dr.poly([(x - w0, y0), (x + w0, y0), (x + w1, y1), (x - w1, y1)], (230, 60, 60) if k % 2 == 0 else (246, 244, 236), shade=True)
    dr.rrect(x - S(30), y - S(120), x + S(30), y, S(10), (90, 60, 50))   # puerta
    for k in (2, 4): dr.rrect(x - S(16), y - H * (k + 0.5) / n - S(24), x + S(16), y - H * (k + 0.5) / n + S(24), S(8), (40, 40, 60))
    yt = y - H
    dr.rrect(x - S(150), yt - S(20), x + S(150), yt + S(10), S(6), (60, 60, 70))       # balcón
    for k in range(9): dr.line([(x - S(140) + k * S(35), yt - S(20)), (x - S(140) + k * S(35), yt - S(70))], (60, 60, 70), S(6), nolin=True)
    dr.line([(x - S(150), yt - S(70)), (x + S(150), yt - S(70))], (60, 60, 70), S(8))
    glass = (255, 236, 150) if luz else (36, 44, 66)
    dr.rrect(x - S(90), yt - S(220), x + S(90), yt - S(20), S(10), glass)
    for dx in (-30, 30): dr.line([(x + S(dx), yt - S(220)), (x + S(dx), yt - S(20))], (60, 60, 70), S(6), nolin=True)
    if rota:
        dr.line([(x - S(60), yt - S(180)), (x - S(10), yt - S(120)), (x - S(40), yt - S(70)), (x + S(20), yt - S(40))], (200, 210, 230), S(5), nolin=True)
    if ojos > 0:
        bl = (t % 2.3) < 0.12
        for dx in (-34, 34):
            if bl: dr.line([(x + S(dx) - S(22), yt - S(120)), (x + S(dx) + S(22), yt - S(120))], (255, 230, 60), S(8), nolin=True)
            else: dr.ell(x + S(dx), yt - S(120), S(24) * ojos, S(30) * ojos, (255, 230, 60), nolin=True); dr.ell(x + S(dx), yt - S(116), S(8) * ojos, S(18) * ojos, (20, 10, 10), nolin=True)
    dr.poly([(x - S(120), yt - S(220)), (x + S(120), yt - S(220)), (x, yt - S(330))], (200, 50, 50), shade=True)
    dr.ell(x, yt - S(340), S(20), S(20), TURQ)
    return (x, yt - S(120))

# ------------------------------------------------------------ insignias
def badge(img, T):
    d = ImageDraw.Draw(img)
    f = font(36)
    d.rounded_rectangle([36, 110, 36 + f.getlength("LA RULETA DE NICO") + 44, 170], radius=16, fill=(230, 40, 50), outline=INK, width=5)
    d.text((58, 140), "LA RULETA DE NICO", font=f, fill=(255, 255, 255), anchor="lm")
    txt = "CAPÍTULO 2/3"
    x1 = W - 36; x0 = x1 - f.getlength(txt) - 44
    d.rounded_rectangle([x0, 110, x1, 170], radius=16, fill=(255, 214, 10), outline=INK, width=5)
    d.text((x0 + 22, 140), txt, font=f, fill=INK, anchor="lm")
    f2 = font(30); t2 = "¡NÁUFRAGO!"
    d.rounded_rectangle([36, 182, 36 + f2.getlength(t2) + 40, 230], radius=14, fill=(90, 190, 230), outline=INK, width=4)
    d.text((56, 206), t2, font=f2, fill=INK, anchor="lm")
    if T < STARTS[14]: dia, noche = 1, True
    else: dia, noche = 2, T > STARTS[18]
    f3 = font(34); t3 = f"DÍA {dia} DE 3" + ("  · NOCHE" if noche else "")
    x1 = W - 36; x0 = x1 - f3.getlength(t3) - 40
    d.rounded_rectangle([x0, 182, x1, 230], radius=14, fill=(30, 36, 70) if noche else (255, 190, 70), outline=INK, width=4)
    d.text((x0 + 20, 206), t3, font=f3, fill=(150, 236, 255) if noche else INK, anchor="lm")

def ang_ruleta(T):
    t0, t1 = STARTS[RK] + LEAD + len(VOZ[RK]) / SR * 0.55, STARTS[RK] + LEAD + len(VOZ[RK]) / SR * 0.95
    final = -45 * SEG_ENC - 360 * 4
    if T < t0: return 0.0
    u = clamp((T - t0) / (t1 - t0))
    return final * (1 - (1 - u) ** 3)

SHOTS = []
def shot(fn): SHOTS.append(fn); return fn
def tl(k, frac): return LEAD + len(VOZ[k]) / SR * frac
NA = "naufrago"

def amanecer(dr, t, hor, k):   # k: 0 noche → 1 amanecer
    cielo_mar(dr, t, hor, "noche", "atardecer", k, astro=k > 0.5)

# ------------------------------------------------------------ planos
@shot
def s01(t, D, T):    # ANTES EN… islita de noche con tres aletas
    u = t / D
    cam = Cam(540, 1340, lerp(1.25, 1.0, ease(u)))
    dr = D_(cam); cielo_mar(dr, t, 1100, "noche")
    ang = [t * 0.9 + k * 2 * math.pi / 3 for k in range(3)]
    pos = [(540 + math.cos(a) * 470, 1560 + math.sin(a) * 140) for a in ang]
    for (x, y) in pos:
        if y < 1560: aleta(dr, x, y, 0.9, (90, 100, 124))
    isla(dr, 540, 1560, 0.85, t, nivel=0.78, lata_on=False, cocos=2)
    nico(dr, 500, 1560, 0.27, t, traje=NA, arms=(70, 70), elbows=(70, 70), expr="shock", look=(0.8, 0.5), sweat=True)
    pinzas(dr, 620, 1560, 0.16, t, face=-1, expr="shock")
    for (x, y) in pos:
        if y >= 1560: aleta(dr, x, y, 1.1, (90, 100, 124))
    f = tinta(dr); f = noche(f, 0.7); add_glow(f, *cam.p(820, 480), 200, (220, 230, 255), 0.3); img = acabado(f, T)
    a = np.asarray(img).astype(np.float32); g = a.mean(axis=2, keepdims=True)
    img = Image.fromarray(np.clip(g * 0.55 + a * 0.45, 0, 255).astype(np.uint8))   # recuerdo: casi sin color
    d = ImageDraw.Draw(img)
    d.polygon([(0, 300), (W, 260), (W, 420), (0, 460)], fill=(230, 40, 50), outline=INK, width=8)
    d.text((540, 360), "ANTES EN LA RULETA…", font=font(70), fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=INK)
    return img, 0

@shot
def s02(t, D, T):    # Nico eligió la 2: balsa hacia la luz
    cam = Cam(540, 1000, 1.0)
    dr = D_(cam, bg=(20, 30, 70))
    for k in range(18):
        a = k * math.pi / 9 + t * 0.4
        dr.poly([(540, 1150), (540 + math.cos(a) * 2000, 1150 + math.sin(a) * 2000), (540 + math.cos(a + 0.17) * 2000, 1150 + math.sin(a + 0.17) * 2000)], (30, 46, 96))
    k2 = eob(t / 0.3)
    balsa(dr, 540, 1560, 0.9 * k2 + 0.01, t)
    nico(dr, 480, 1500, 0.42, t, traje=NA, arms=(150, 30), elbows=(20, 10), expr="happy", look=(0.4, -0.4))
    f = tinta(dr); add_glow(f, 900, 900, 80, (255, 240, 150), 0.8); img = acabado(f, T); d = ImageDraw.Draw(img)
    r = 120 * (1 + 0.06 * math.sin(t * 8))
    d.ellipse([540 - r, 520 - r, 540 + r, 520 + r], fill=(255, 214, 10), outline=INK, width=12)
    d.text((540, 520), "2", font=font(int(180 * r / 120)), fill=INK, anchor="mm")
    if t > tl(1, 0.55):
        d.rounded_rectangle([140, 690, 940, 800], radius=30, fill=(255, 255, 255), outline=INK, width=8)
        d.text((540, 745), "BALSA HACIA LA LUZ", font=font(58), fill=INK, anchor="mm")
    return img, 0

@shot
def s03(t, D, T):    # Nico amarra hojas de palmera
    cam = Cam(540, 1100, 1.6)
    dr = D_(cam); cielo_mar(dr, t, 1150, "noche", astro=False)
    dr.ell(540, 1760, 900, 160, (150, 140, 120))
    r = nico(dr, 520, 1680, 0.62, t, traje=NA, arms=(100 + 20 * math.sin(t * 9), 100 - 20 * math.sin(t * 9)), elbows=(50, 50), expr="nervous", mouth=boca(2, t), look=(0.6, 0.2), sweat=True)
    for k, (hx, hy) in enumerate(r["hands"]):
        dr.poly([(hx, hy), (hx + 160 * (1 if k else -1), hy + 60), (hx + 220 * (1 if k else -1), hy + 160), (hx + 40 * (1 if k else -1), hy + 70)], (64, 156, 72))
    pinzas(dr, 900, 1820, 0.3, t, face=-1, expr="smug", look=(-0.8, -0.3))
    f = tinta(dr); f = noche(f, 0.85); add_glow(f, *cam.p(860, 600), 180, (220, 230, 255), 0.25); img = acabado(f, T)
    burst(img, "¡AMARRA!", 540, 520, 110, t - 0.4, col=(110, 230, 110), ang=-6)
    return img, 0

@shot
def s04(t, D, T):    # Don Pinzas: ¡no me subo a esa ensalada flotante!
    cam = Cam(600, 1520, 1.55)
    dr = D_(cam); cielo_mar(dr, t, 1150, "noche", astro=False)
    dr.ell(540, 1950, 1100, 220, (150, 140, 120))
    balsa(dr, 980, 1960, 0.6, t)
    pinzas(dr, 480, 1900, 0.8, t, mouth=boca(3, t), face=1, expr="angry", claw=0.4 + 0.4 * math.sin(t * 5), look=(0.6, 0))
    f = tinta(dr); f = noche(f, 0.85); img = acabado(f, T)
    if t > tl(3, 0.45): burst(img, "¿ENSALADA?", 540, 520, 120, t - tl(3, 0.45), col=(110, 230, 110), ang=-6)
    return img, 0

@shot
def s05(t, D, T):    # ola moja la lata → Pinzas salta primero a la balsa
    u = t / D
    cam = Cam(540, 1400, 1.2)
    dr = D_(cam); cielo_mar(dr, t, 1150, "noche", astro=False)
    dr.ell(400, 1800, 700, 160, (150, 140, 120))
    balsa(dr, 760, 1830, 0.7, t)
    nico(dr, 360, 1790, 0.42, t, traje=NA, arms=(70, 70), elbows=(60, 60), expr="shock" if u > 0.55 else "happy", look=(1, 0))
    if u < 0.5:
        pinzas(dr, 560, 1790, 0.36, t, face=-1, expr="shock" if u > 0.3 else "smug")
        w = ease(u / 0.35); top = lerp(2300, 1500, w) if u < 0.35 else 1500 + (u - 0.35) * 2000
        dr.poly([(-300, 2600), (-300, top + 200), (200, top), (520, top + 40), (700, top + 220), (1400, top + 500), (1400, 2600)], (40, 80, 130))
        if u > 0.3: salpicar(dr, 560, 1700, 1.2, t)
    else:
        j = clamp((u - 0.5) / 0.2)
        pinzas(dr, lerp(560, 760, j), 1770 - 300 * math.sin(math.pi * j), 0.36, t, face=1, expr="smug", claw=0.6)
    f = tinta(dr); f = noche(f, 0.85); img = acabado(f, T)
    if 0.3 < u < 0.5: burst(img, "¡SPLASH!", 540, 560, 120, t - 0.3 * D, col=(120, 220, 255), ang=-6)
    if u > 0.7: burst(img, "¡PRIMERO!", 760, 560, 110, t - 0.7 * D, col=(255, 150, 110), ang=6)
    return img, (3 if 0.3 < u < 0.4 else 0)

@shot
def s06(t, D, T):    # ¡Rema, rema, rema! (balsa en el mar, aletas detrás, luz lejana)
    cam = Cam(540, 1300, 1.15)
    dr = D_(cam); cielo_mar(dr, t, 1150, "noche", astro=False)
    for k in range(3): aleta(dr, 80 + k * 110 + 40 * math.sin(t * 2 + k), 1640 + 20 * k, 0.8, (90, 100, 124))
    yb = 1640 + 20 * math.sin(t * 4)
    balsa(dr, 600, yb, 0.8, t)
    ra = 60 * math.sin(t * 12)
    nico(dr, 560, yb - 50, 0.42, t, traje=NA, arms=(90 + ra * 0.5, 90 - ra * 0.5), elbows=(40, 40), expr="angry", mouth=boca(5, t), look=(1, 0), sweat=True)
    remo(dr, 700, yb - 260, 1.2, 60 + ra)
    pinzas(dr, 360, yb - 50, 0.22, t, face=1, expr="shock", claw=0.8)
    agua_frente(dr, yb + 10, t, (16, 30, 70), 20)
    f = tinta(dr); f = noche(f, 0.8); add_glow(f, *cam.p(1000, 1110), 60, (255, 240, 150), 0.8); img = acabado(f, T)
    d = ImageDraw.Draw(img)
    for j in range(7):   # líneas de velocidad
        y = 900 + j * 120; x = (j * 173 - t * 2200) % (W + 400) - 200
        d.line([(x, y), (x + 220, y)], fill=(200, 220, 255), width=6)
    burst(img, "¡REMA!", 540, 520, 140, t - 0.05, col=(255, 222, 40), ang=-8)
    return img, 2

@shot
def s07(t, D, T):    # aletas más cerca… y la ruleta gira
    show_r = t > tl(6, 0.42)
    if not show_r:
        u = t / tl(6, 0.42)
        cam = Cam(540, 1250, lerp(1.0, 1.25, ease(u)))
        dr = D_(cam); cielo_mar(dr, t, 1150, "noche", astro=False)
        yb = 1500
        balsa(dr, 540, yb, 0.5, t)
        nico(dr, 520, yb - 30, 0.26, t, traje=NA, arms=(60, 60), elbows=(80, 80), expr="shock", look=(0, 0.6), sweat=True)
        for k in range(3): aleta(dr, 300 + k * 240, lerp(2000, 1640, ease(u)) + 30 * (k % 2), 1.3, (80, 90, 114))
        f = tinta(dr); f = noche(f, 0.75); img = acabado(f, T)
        burst(img, "¡MÁS CERCA!", 540, 560, 110, t - 0.2, col=(255, 80, 80), ang=-6)
        return img, 1
    stop = T > STARTS[RK] + tl(RK, 0.95)
    cam = Cam(540, 930, lerp(1.0, 1.12, ease(t / D)))
    dr = D_(cam); escenario_ruleta(dr, t); ruleta(dr, 540, 1080, 300, ang_ruleta(T), t, glow_seg=SEG_ENC if stop else None)
    f = tinta(dr)
    for x in (300, 780): add_cono(f, x, -50, 1700, 60, 520, (255, 236, 180), 0.3)
    if stop: add_glow(f, 540, 760, 260, (255, 255, 255), 0.5)
    img = acabado(f, T)
    if stop: burst(img, "¡???!", 820, 1460, 110, t - tl(RK, 0.95), col=(255, 222, 40), ang=-5)
    return img, (2 * math.sin(T * 40) if not stop else 6 * math.exp(-(t - tl(RK, 0.95)) * 5))

@shot
def s08(t, D, T):    # ¡DELFINES! saltan alrededor de la balsa
    cam = Cam(540, 1300, 1.05)
    dr = D_(cam); cielo_mar(dr, t, 1150, "noche")
    balsa(dr, 540, 1640, 0.7, t)
    nico(dr, 500, 1600, 0.34, t, traje=NA, arms=(150, 150), elbows=(10, 10), expr="happy_eyes" if t > 0.8 else "shock", look=(0, -0.6))
    pinzas(dr, 680, 1600, 0.2, t, face=-1, expr="shock")
    for k, (x0, ph) in enumerate(((200, 0.0), (860, 0.35), (540, 0.7))):
        j = ((t / 1.6) + ph) % 1
        jx = x0 + (j - 0.5) * 320 * (1 if k % 2 == 0 else -1); jy = 1700 - 700 * math.sin(math.pi * j)
        delfin(dr, jx, jy, 0.42, t, face=1 if k % 2 == 0 else -1, tilt=40 * math.cos(math.pi * j))
        if j > 0.9: salpicar(dr, jx, 1720, 0.8, t)
    agua_frente(dr, 1700, t, (18, 34, 74), 16)
    f = tinta(dr); f = noche(f, 0.85); add_glow(f, *cam.p(820, 530), 200, (220, 230, 255), 0.35); img = acabado(f, T)
    burst(img, "¡DELFINES!", 540, 480, 140, t - 0.05, col=(120, 220, 255), ang=-6)
    return img, 3 * math.exp(-t * 4)

@shot
def s09(t, D, T):    # Delfi: ¡Hola, hola! ¿Quieren jugar?
    cam = Cam(540, 1200, 1.4)
    dr = D_(cam); cielo_mar(dr, t, 1150, "noche", astro=False)
    delfin(dr, 520, 1420 + 20 * math.sin(t * 5), 1.0, t, face=1, mouth=boca(8, t), tilt=25 + 8 * math.sin(t * 6))
    agua_frente(dr, 1620, t, (18, 34, 74), 26)
    f = tinta(dr); f = noche(f, 0.88); img = acabado(f, T)
    tarjeta_nombre(img, t - 0.1, "DELFI", "delfín · hiperactivo · 0 horas de sueño", col=(70, 150, 210))
    return img, 0

@shot
def s10(t, D, T):    # Pinzas: ¡Yo no juego con peces!
    cam = Cam(560, 1420, 1.6)
    dr = D_(cam); cielo_mar(dr, t, 1150, "noche", astro=False)
    balsa(dr, 560, 2040, 1.2, t)
    pinzas(dr, 560, 1940, 0.8, t, mouth=boca(9, t), face=-1, expr="angry", claw=0.7, look=(-0.6, 0))
    f = tinta(dr); f = noche(f, 0.88); img = acabado(f, T)
    if t > tl(9, 0.4): burst(img, "¡PECES!", 560, 520, 130, t - tl(9, 0.4), col=(255, 150, 110), ang=6)
    return img, 0

@shot
def s11(t, D, T):    # Delfi: ¡Somos mamíferos, señor!
    cam = Cam(540, 1200, 1.4)
    dr = D_(cam); cielo_mar(dr, t, 1150, "noche", astro=False)
    delfin(dr, 560, 1400, 1.0, t, face=-1, mouth=boca(10, t), expr="smug", tilt=15)
    agua_frente(dr, 1620, t, (18, 34, 74), 26)
    f = tinta(dr); f = noche(f, 0.88); img = acabado(f, T)
    if t > tl(10, 0.3): burst(img, "¡MAMÍFEROS!", 540, 600, 110, t - tl(10, 0.3), col=(120, 220, 255), ang=-6)
    return img, 0

@shot
def s12(t, D, T):    # DATO REAL: duermen con medio cerebro
    cam = Cam(540, 1000, 1.0)
    dr = D_(cam, bg=(20, 40, 90))
    for k in range(18):
        a = k * math.pi / 9 + t * 0.3
        dr.poly([(540, 1150), (540 + math.cos(a) * 2000, 1150 + math.sin(a) * 2000), (540 + math.cos(a + 0.17) * 2000, 1150 + math.sin(a + 0.17) * 2000)], (30, 56, 110))
    delfin(dr, 540, 1480, 0.95, t, face=1, tilt=0, wink=True)
    second = t > tl(11, 0.45)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    d.polygon([(0, 290), (W, 240), (W, 400), (0, 450)], fill=(255, 214, 10), outline=INK, width=8)
    d.text((540, 345), "DATO REAL", font=font(76), fill=INK, anchor="mm")
    # cerebro partido en dos: mitad dormida / mitad despierta
    cx, cy, r = 540, 760, 190
    d.pieslice([cx - r, cy - r * 0.75, cx + r, cy + r * 0.75], 90, 270, fill=(120, 110, 170), outline=INK, width=8)
    d.pieslice([cx - r, cy - r * 0.75, cx + r, cy + r * 0.75], 270, 90, fill=(255, 150, 170) if second else (150, 140, 180), outline=INK, width=8)
    d.text((cx - 95, cy), "Zzz", font=font(60), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=INK)
    if second:
        d.text((cx + 95, cy), "ON", font=font(64), fill=(255, 214, 10), anchor="mm", stroke_width=6, stroke_fill=INK)
        d.rounded_rectangle([170, 980, 910, 1080], radius=26, fill=(255, 255, 255), outline=INK, width=6)
        d.text((540, 1030), "RESPIRAR + VIGILAR", font=font(52), fill=INK, anchor="mm")
    return img, 0

@shot
def s13(t, D, T):    # Nico: ¡como yo en la clase de matemáticas! (un ojo cerrado)
    cam = Cam(540, 1080, 1.7)
    dr = D_(cam); cielo_mar(dr, t, 1250, "noche", astro=False)
    nico(dr, 540, 1660, 0.62, t, traje=NA, arms=(40, 130), elbows=(10, 60), expr="smug", mouth=boca(12, t), look=(0.3, 0))
    f = tinta(dr); f = noche(f, 0.9); img = acabado(f, T); d = ImageDraw.Draw(img)
    d.ellipse([600, 380, 1040, 640], fill=(255, 255, 255), outline=INK, width=7)
    for k, (x, y) in enumerate(((620, 660), (590, 700))): d.ellipse([x - 18 + k * 8, y - 18 + k * 8, x + 18 - k * 8, y + 18 - k * 8], fill=(255, 255, 255), outline=INK, width=5)
    d.text((820, 470), "2 + 2 = ?", font=font(58), fill=INK, anchor="mm")
    d.text((820, 560), "Zzz…", font=font(52), fill=(90, 110, 200), anchor="mm")
    return img, 0

@shot
def s14(t, D, T):    # los delfines empujan la balsa toda la noche → amanecer: ¡un faro!
    u = t / D; ka = ease((u - 0.35) / 0.5)
    cam = Cam(540, 1300, 1.0)
    dr = D_(cam); amanecer(dr, t, 1150, ka)
    if ka > 0.05:
        faro(dr, 960, 1160, 0.25 * ka + 0.01, t)
    yb = 1640 + 15 * math.sin(t * 4)
    xb = lerp(380, 560, u)
    balsa(dr, xb, yb, 0.7, t)
    nico(dr, xb - 40, yb - 40, 0.32, t, traje=NA, arms=(150, 30) if ka > 0.7 else (40, 40), elbows=(10, 10), expr="happy" if ka > 0.7 else "happy_eyes", look=(1, -0.3))
    pinzas(dr, xb + 160, yb - 40, 0.18, t, face=1, expr="smug")
    for k in range(3):
        delfin(dr, xb - 330 + k * 40, yb + 40 - k * 10, 0.3, t, face=1, tilt=10 * math.sin(t * 6 + k))
    agua_frente(dr, yb + 30, t, mezcla((18, 34, 74), (40, 62, 120), ka), 16)
    f = tinta(dr); f = noche(f, lerp(0.8, 1.0, ka), (lerp(0.78, 1, ka), lerp(0.88, 1, ka), lerp(1.18, 1, ka)))
    img = acabado(f, T)
    for j in range(5):
        d = ImageDraw.Draw(img); y = 1500 + j * 60; x = (j * 173 - t * 1800) % (W + 400) - 200
        d.line([(x, y), (x + 160, y)], fill=(220, 236, 255), width=5)
    if ka > 0.8: burst(img, "¡UN FARO!", 540, 520, 130, t - 0.85 * D, col=(255, 222, 40), ang=-6)
    return img, 0

@shot
def s15(t, D, T):    # DÍA DOS: isla de rocas con faro viejo (plano general, contrapicado suave)
    u = t / D
    cam = Cam(540, lerp(1100, 1250, ease(u)), lerp(0.85, 1.0, ease(u)))
    dr = D_(cam); cielo_mar(dr, t, 1350, "atardecer")
    rocas(dr, 600, 1420, 0.9, t)
    faro(dr, 640, 1230, 0.85, t)
    balsa(dr, 300, 1680, 0.5, t)
    nico(dr, 270, 1650, 0.26, t, traje=NA, arms=(150, 150), elbows=(10, 10), expr="happy", look=(1, -0.6))
    pinzas(dr, 390, 1650, 0.14, t, face=1, expr="smug")
    f = tinta(dr); add_glow(f, *cam.p(860, 1230), 220, (255, 200, 120), 0.4); img = acabado(f, T); d = ImageDraw.Draw(img)
    d.polygon([(0, 290), (W, 250), (W, 400), (0, 440)], fill=(255, 190, 70), outline=INK, width=8)
    d.text((540, 345), "DÍA 2 DE 3", font=font(84), fill=INK, anchor="mm")
    return img, 0

@shot
def s16(t, D, T):    # ¡Lo logramos! (salta feliz con el faro detrás)
    cam = Cam(540, 1180, 1.5)
    dr = D_(cam); cielo_mar(dr, t, 1500, "atardecer", astro=False)
    faro(dr, 860, 1500, 0.8, t)
    rocas(dr, 540, 1900, 1.0, t)
    j = abs(math.sin(t * 5)) * 80
    nico(dr, 460, 1780 - j, 0.62, t, traje=NA, arms=(165, 165), elbows=(0, 0), expr="happy", mouth=boca(15, t), look=(0, -0.3))
    f = tinta(dr); img = acabado(f, T)
    burst(img, "¡RESCATE!", 540, 520, 130, t - 0.3, col=(110, 230, 110), ang=-6)
    return img, 0

@shot
def s17(t, D, T):    # Pinzas: ese faro está apagado
    cam = Cam(600, 1500, 1.55)
    dr = D_(cam); cielo_mar(dr, t, 1500, "atardecer", astro=False)
    faro(dr, 980, 1480, 0.7, t, luz=False)
    dr.ell(540, 1950, 1100, 220, (130, 132, 144))
    pinzas(dr, 500, 1900, 0.8, t, mouth=boca(16, t), face=1, expr="smug", claw=0.9, look=(0.6, -0.4))
    f = tinta(dr); img = acabado(f, T)
    if t > tl(16, 0.5): burst(img, "APAGADO", 640, 520, 110, t - tl(16, 0.5), col=(200, 200, 210), ang=-6)
    return img, 0

@shot
def s18(t, D, T):    # lámpara rota + el barco pasa de noche
    cam = Cam(640, 740, 2.1)
    dr = D_(cam); cielo_mar(dr, t, 1500, "atardecer", astro=False)
    faro(dr, 640, 1600, 1.0, t, luz=False, rota=True)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    d.rounded_rectangle([170, 1180, 910, 1290], radius=28, fill=(230, 40, 50), outline=INK, width=7)
    d.text((540, 1235), "LÁMPARA: ROTA", font=font(62), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=INK)
    if t > tl(17, 0.5):
        d.rounded_rectangle([170, 1320, 910, 1430], radius=28, fill=(30, 36, 70), outline=INK, width=7)
        d.text((540, 1375), "BARCO: DE NOCHE 🌙" if False else "BARCO: DE NOCHE", font=font(58), fill=(150, 236, 255), anchor="mm")
    return img, 0

@shot
def s19(t, D, T):    # de noche, dos ojos en lo alto del faro
    u = t / D
    cam = Cam(540, lerp(1300, 900, ease(u)), 1.0)
    dr = D_(cam); cielo_mar(dr, t, 1700, "noche")
    rocas(dr, 540, 1800, 1.0, t)
    eo = clamp((t - tl(18, 0.4)) / 0.4)
    faro(dr, 540, 1640, 1.15, t, ojos=eo)
    nico(dr, 330, 1800, 0.25, t, traje=NA, arms=(30, 30), elbows=(40, 40), expr="worried", look=(0.5, -1))
    pinzas(dr, 760, 1800, 0.15, t, face=-1, expr="shock")
    f = tinta(dr); f = noche(f, 0.62)
    if eo > 0: X, Y = cam.p(540, 1640 - 1150 - 120 * 1.15); add_glow(f, X, Y, 140, (255, 230, 60), 0.5 * eo)
    img = acabado(f, T)
    return img, 0

@shot
def s20(t, D, T):    # ¿Quién anda en mi faro? (primer plano de los ojos)
    cam = Cam(540, 420, 2.4 + 0.2 * t / D)
    dr = D_(cam); cielo_mar(dr, t, 1700, "noche", astro=False)
    faro(dr, 540, 1640, 1.15, t, ojos=1.0)
    f = tinta(dr); f = noche(f, 0.62); add_glow(f, *cam.p(540, 362), 240, (255, 230, 60), 0.6); img = acabado(f, T)
    burst(img, "¿QUIÉN ANDA?", 540, 1250, 110, t - 0.3, col=(255, 230, 60), ang=-5)
    return img, 3 * math.exp(-t * 2) + 1

@shot
def s21(t, D, T):    # Nico susurra asustado; Pinzas escondido en la lata
    cam = Cam(540, 1100, 1.6)
    dr = D_(cam); cielo_mar(dr, t, 1250, "noche", astro=False)
    dr.ell(540, 1780, 900, 160, (90, 92, 110))
    sh = 6 * math.sin(t * 30)
    nico(dr, 440 + sh, 1680, 0.62, t, traje=NA, arms=(70, 70), elbows=(100, 100), expr="nervous", mouth=boca(20, t), look=(0.8, -0.5), sweat=True)
    lata(dr, 760, 1520, 0.9)
    for dx in (-30, 30): dr.ell(760 + dx, 1460, 22, 26, (255, 255, 255)); dr.ell(760 + dx + 6, 1464, 10, 12, (20, 20, 30))
    f = tinta(dr); f = noche(f, 0.75); img = acabado(f, T)
    return img, 0

@shot
def s22(t, D, T):    # dilema: 1 subir 200 escalones / 2 fogata con la balsa
    cam = Cam(540, 960, 1.0)
    dr = D_(cam); cielo_mar(dr, t, 1150, "noche", astro=False)
    o1 = t > tl(21, 0.12); o2 = t > tl(21, 0.55)
    dr.poly([(470, -100), (610, -100), (610, 2600), (470, 2600)], (20, 16, 26))
    if o1:
        k = eob((t - tl(21, 0.12)) / 0.3)
        faro(dr, 250, 1460, 0.42 * k + 0.01, t, ojos=1.0)
    if o2:
        k = eob((t - tl(21, 0.55)) / 0.3)
        balsa(dr, 830, 1440, 0.5 * k + 0.01, t)
        for j in range(5):   # llamas
            fx = 730 + j * 50; fh = (120 + 40 * math.sin(t * 9 + j)) * k
            dr.poly([(fx - 30, 1400), (fx, 1400 - fh), (fx + 30, 1400)], (255, 150, 40) if j % 2 else (255, 210, 60), nolin=True)
    nico(dr, 540, 1660, 0.5, t, traje=NA, arms=(70, 70), elbows=(60, 60), expr="worried", look=(-0.8 if t < tl(21, 0.55) else 0.8, -0.3))
    f = tinta(dr); f = noche(f, 0.8)
    if o2: add_glow(f, 830, 1330, 150, (255, 170, 60), 0.6)
    if o1: add_glow(f, 250, 1460 - 0.42 * 1120, 70, (255, 230, 60), 0.5)
    img = acabado(f, T); d = ImageDraw.Draw(img)
    d.text((540, 300), "¿QUÉ HACE NICO?", font=font(92), fill=(255, 222, 40), anchor="mm", stroke_width=12, stroke_fill=INK)
    for ok, x, n, a, b in ((o1, 270, "1", "SUBIR AL", "FARO"), (o2, 810, "2", "FOGATA CON", "LA BALSA")):
        if not ok: continue
        d.ellipse([x - 90, 440, x + 90, 620], fill=(255, 255, 255), outline=INK, width=10)
        d.text((x, 532), n, font=font(130), fill=INK, anchor="mm")
        d.text((x, 700), a, font=font(50), fill=(255, 255, 255), anchor="mm", stroke_width=7, stroke_fill=INK)
        d.text((x, 760), b, font=font(50), fill=(255, 255, 255), anchor="mm", stroke_width=7, stroke_fill=INK)
    if o1: d.text((270, 1540), "¿y los ojos?", font=font(40), fill=(255, 230, 120), anchor="mm", stroke_width=5, stroke_fill=INK)
    if o2: d.text((810, 1540), "¿y sin balsa?", font=font(40), fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=INK)
    return img, 0

@shot
def s23(t, D, T):    # comenta 1 o 2 + portal + capítulo 3 mañana
    cam = Cam(540, 1100, 1.15)
    dr = D_(cam, bg=(40, 120, 170))
    for k in range(18):
        a = k * math.pi / 9 - t * 0.6
        dr.poly([(540, 1100), (540 + math.cos(a) * 2000, 1100 + math.sin(a) * 2000), (540 + math.cos(a + 0.17) * 2000, 1100 + math.sin(a + 0.17) * 2000)], (70, 160, 200))
    o = ease((t - D + 1.5) / 0.6)
    portal(dr, 540, 1150, 340, t, o)
    if t < D - 0.5:
        nico(dr, 400, 1900, 0.72, t, traje=NA, arms=(100, 170), elbows=(-20, 0), expr="happy", mouth=0)
        pinzas(dr, 860, 1760, 0.36, t, face=-1, expr="smug", claw=0.8)
        delfin(dr, 820, 1420 + 30 * math.sin(t * 4), 0.4, t, face=-1, tilt=20)
    f = tinta(dr); add_glow(f, *cam.p(540, 1150), 450, (150, 120, 255), 0.5 * o); img = acabado(f, T)
    d = ImageDraw.Draw(img)
    for k, (x, n) in enumerate(((330, "1"), (750, "2"))):
        p = 1 + 0.08 * math.sin(t * 8 + k * 3); r = 95 * p
        d.ellipse([x - r, 420 - r, x + r, 420 + r], fill=(255, 214, 10), outline=INK, width=10)
        d.text((x, 420), n, font=font(130 * p), fill=INK, anchor="mm")
    d.text((540, 610), "COMENTA", font=font(84), fill=(255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=INK)
    if t > D - 2.6:
        d.rounded_rectangle([150, 690, 930, 850], radius=36, fill=(255, 214, 10), outline=INK, width=8)
        d.text((540, 745), "CAPÍTULO 3 · FINAL", font=font(62), fill=INK, anchor="mm")
        d.text((540, 810), "MAÑANA · 6 P. M.", font=font(44), fill=(200, 40, 50), anchor="mm")
    return img, 0
assert len(SHOTS) == len(VOZ), (len(SHOTS), len(VOZ))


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
    badge(img, T)
    caption(img, T)
    return img


# ------------------------------------------------------------ sonido
def make_audio(path):
    from scipy.signal import butter, sosfilt
    sr = SR; n = int(TOTAL * sr) + sr; out = np.zeros(n)
    rng = np.random.default_rng(29)
    def add(s, sig, g=1.0):
        i0 = int(s * sr); i1 = min(n, i0 + len(sig))
        if 0 <= i0 < n: out[i0:i1] += g * sig[:i1 - i0]
    def seg(d): return np.arange(int(max(0.01, d) * sr)) / sr
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    noise = rng.standard_normal(n)
    bp = lambda lo, hi: sosfilt(butter(2, [lo, hi], btype="band", fs=sr, output="sos"), noise)
    wh = bp(400, 3500); low = sosfilt(butter(2, 160, btype="low", fs=sr, output="sos"), noise)
    olas_n = sosfilt(butter(2, [200, 1200], btype="band", fs=sr, output="sos"), noise)
    S_ = STARTS
    def musica(s, tend, g=1.0, dark=False):   # marimba isleña (calipso) + bajo + maraca
        e = 0.15
        prog = [[60, 64, 67, 72], [65, 69, 72, 77], [67, 71, 74, 79], [60, 64, 67, 72]] if not dark else [[50, 53, 57, 62], [49, 52, 56, 61]]
        pat = [0, 2, 1, 3, 2, 1, 0, 2]; on = [1, 0, 1, 1, 0, 1, 1, 0]
        k = 0
        while s < tend:
            ch = prog[(k // 16) % len(prog)]; m = ch[pat[k % 8]] + 12
            if on[k % 8]:
                x = seg(e * 1.6)
                add(s, g * 0.05 * (np.sin(2 * np.pi * hz(m) * x) + 0.3 * np.sin(2 * np.pi * hz(m) * 4 * x)) * np.exp(-x * 11))
            if k % 8 == 0 or k % 8 == 3:
                xb = seg(e * 3); add(s, g * 0.08 * np.sin(2 * np.pi * hz(ch[0] - 24) * xb) * np.exp(-xb * 3))
            if k % 2 == 1: add(s, g * 0.025 * rng.standard_normal(len(seg(0.06))) * np.exp(-seg(0.06) * 60))
            k += 1; s += e
    def dron(s, tend, g=0.08):
        xd = seg(tend - s); add(s, g * (np.sin(2 * np.pi * 41 * xd) + 0.5 * np.sin(2 * np.pi * 61.7 * xd)) * np.clip(xd / 1.5, 0, 1))
    def golpe(s, g=0.5):
        x = seg(0.6); add(s, g * (np.sin(2 * np.pi * (40 + 30 * np.exp(-x * 12)) * x) * np.exp(-x * 6) + 0.4 * low[:len(x)] * np.exp(-x * 8)))
    def trueno(s, g=0.5):
        x = seg(2.0); add(s, g * low[int(s * sr):int(s * sr) + len(x)] * 3 * np.exp(-x * 1.6) * np.clip(x / 0.05, 0, 1))
    def olas(s, tend, g=0.05):
        i0 = int(s * sr); x = seg(tend - s); add(s, g * olas_n[i0:i0 + len(x)] * (0.5 + 0.5 * np.sin(2 * np.pi * x / 4.5)) ** 2)
    def lluv(s, tend, g=0.06):
        i0 = int(s * sr); x = seg(tend - s); add(s, g * wh[i0:i0 + len(x)])
    def zuup(s, d=1.2, g=0.25, down=True):
        x = seg(d); f0 = (1200 * np.exp(-x * 2.5) + 150) if down else (150 + 900 * x / d)
        add(s, g * np.sin(2 * np.pi * np.cumsum(f0) / sr) * np.sin(np.pi * x / d))
    def latido(s, tend, g=0.2):
        k = 0
        while s + k * 0.8 < tend:
            for o in (0, 0.18):
                x = seg(0.15); add(s + k * 0.8 + o, g * np.sin(2 * np.pi * 55 * x) * np.exp(-x * 25))
            k += 1
    # recuerdo
    dron(S_[0], S_[1], 0.07); olas(S_[0], S_[2], 0.06); latido(S_[0], S_[1], 0.15)
    musica(S_[1], S_[2], 0.4)
    # en la isla de noche, la balsa
    olas(S_[2], S_[14], 0.06); musica(S_[2], S_[5], 0.45, dark=True)
    golpe(S_[4] + DURS[4] * 0.3, 0.5); xs = seg(0.8); add(S_[4] + DURS[4] * 0.3, 0.2 * wh[:len(xs)] * np.exp(-xs * 4))
    zuup(S_[4] + DURS[4] * 0.5, 0.5, 0.15, down=False)
    for k in range(int(DURS[5] / 0.26)):
        xs = seg(0.15); add(S_[5] + k * 0.26, 0.12 * wh[:len(xs)] * np.exp(-xs * 20))   # remadas
    dron(S_[5], S_[RK] + tl(RK, 0.4), 0.09); latido(S_[RK], S_[RK] + tl(RK, 0.42), 0.25)
    # ruleta
    t0 = S_[RK] + tl(RK, 0.55); t1 = S_[RK] + tl(RK, 0.95)
    xr = seg(t1 - t0); add(t0, 0.06 * bp(150, 600)[:len(xr)] * (0.6 + 0.4 * np.sin(2 * np.pi * 18 * xr)))
    prev = int(ang_ruleta(t0) / 22.5)
    for k in range(int((t1 - t0) * FPS) + 2):
        T = t0 + k / FPS; a = ang_ruleta(T)
        if int(a / 22.5) != prev:
            prev = int(a / 22.5); xc = seg(0.03); add(T, 0.25 * np.exp(-xc * 200) * np.sin(2 * np.pi * 2500 * xc))
    x = seg(1.2); add(t1, 0.35 * np.exp(-x * 2.5) * (np.sin(2 * np.pi * 392 * x) + np.sin(2 * np.pi * 494 * x) + np.sin(2 * np.pi * 587 * x)) / 3)
    # delfines: alegre
    musica(S_[7], S_[13], 0.8)
    for k in range(4):
        xs = seg(0.35); add(S_[7] + 0.2 + k * 0.8, 0.15 * np.sin(2 * np.pi * np.cumsum(2000 + 1500 * np.sin(xs * 40)) / SR) * np.exp(-xs * 6))   # chirridos
        golpe(S_[7] + 0.9 + k * 0.8, 0.15)
    # amanecer y faro
    musica(S_[13], S_[17], 0.6)
    x = seg(1.5); add(S_[13] + DURS[13] * 0.8, 0.3 * np.exp(-x * 2) * (np.sin(2 * np.pi * 523 * x) + np.sin(2 * np.pi * 659 * x) + np.sin(2 * np.pi * 784 * x)) / 3)
    zuup(S_[16] + tl(16, 0.5), 0.9, 0.2, down=True)
    # noche: suspenso
    dron(S_[17], S_[22], 0.1); musica(S_[17], S_[19], 0.3, dark=True)
    latido(S_[18], S_[21], 0.25); golpe(S_[18] + tl(18, 0.4), 0.5); golpe(S_[19] + 0.05, 0.6); trueno(S_[19] + 0.1, 0.3)
    musica(S_[22], TOTAL, 0.7)
    x = seg(1.6); add(TOTAL - 1.6, 0.2 * wh[:len(x)] * np.sin(np.pi * x / 1.6) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * x)))
    for k in range(1, len(S_) - 1):
        x = seg(0.25); add(S_[k] - 0.08, 0.06 * wh[:len(x)] * np.sin(np.pi * x / 0.25))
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
        ts = [STARTS[i] + DURS[i] * 0.6 for i in range(len(SHOTS))] if os.environ["PREVIEW"] == "auto" else [float(x) for x in os.environ["PREVIEW"].split(",")]
        ims = [frame(T).resize((270, 480)) for T in ts]
        sheet = Image.new("RGB", (270 * 6, 480 * ((len(ims) + 5) // 6)))
        for k, im in enumerate(ims): sheet.paste(im, ((k % 6) * 270, (k // 6) * 480))
        sheet.save(os.environ.get("SHEET", "sheet.png")); print("TOTAL", round(TOTAL, 2), [round(s, 2) for s in STARTS]); sys.exit()
    if os.environ.get("BIG"):
        for k, T in enumerate(os.environ["BIG"].split(",")): frame(float(T)).save(os.path.join(os.environ.get("BIGDIR", "."), f"big{k}.png"))
        sys.exit()
    if os.environ.get("AUDIO"):
        make_audio(os.environ.get("AUDIO_OUT", "audio.wav")); sys.exit()
    if os.environ.get("RANGE"):
        a, b = [int(v) for v in os.environ["RANGE"].split(",")]
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-tune", "animation", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
        for k in range(a, b):
            p.stdin.write(frame(k / FPS).convert("RGB").tobytes())
            if k % 300 == 0: print(f"{k}/{b}", flush=True)
        p.stdin.close(); p.wait(); print("tramo listo", OUT); sys.exit()
    print("NFRAMES", int(TOTAL * FPS))
