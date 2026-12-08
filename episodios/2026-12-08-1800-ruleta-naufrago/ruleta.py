#!/usr/bin/env python3
"""LA RULETA DE NICO · T7: ¡NÁUFRAGO! · Capítulo 1/3.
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
NOMBRE = {"C": ("NICO", TURQ), "P": ("DON PINZAS", (226, 92, 52))}

CHUNKS = [
    [("¿Y si la ruleta", ["ruleta"]), ("te deja solo…", ["solo…"]), ("en una isla", ["isla"]), ("perdida en", []), ("medio del mar?", ["mar?"])],
    [("Nueva serie de", ["Nueva"]), ("La Ruleta de Nico.", ["Ruleta"]), ("Ustedes eligieron", []), ("náufrago", ["náufrago"]), ("o Marte…", ["Marte…"]), ("y la ruleta gira,", ["gira,"]), ("gira…", ["gira…"]), ("¡NÁUFRAGO!", ["¡NÁUFRAGO!"])],
    [("Nico cruza", []), ("el portal…", ["portal…"]), ("y cae en", []), ("un botecito,", ["botecito,"]), ("en plena", []), ("tormenta", ["tormenta"])],
    [("¡No, no, no!", ["no!"]), ("¡Yo pedí", []), ("un crucero!", ["crucero!"])],
    [("Una ola gigante", ["gigante"]), ("voltea el bote…", ["bote…"]), ("y Nico despierta", ["despierta"]), ("en una isla", []), ("diminuta,", ["diminuta,"]), ("con una sola", []), ("palmera", ["palmera"])],
    [("¿Hola?", ["¿Hola?"]), ("¿Hay wifi?", ["wifi?"]), ("¡Esta isla es", []), ("más pequeña", ["pequeña"]), ("que mi cuarto!", ["cuarto!"])],
    [("Regla de la ruleta:", ["Regla"]), ("un barco pasa", ["barco"]), ("por aquí", []), ("en tres días.", ["tres"]), ("Si Nico no le", []), ("hace una señal…", ["señal…"]), ("se queda en la isla", []), ("para siempre", ["siempre"])],
    [("¡Oye, tú!", ["tú!"]), ("¡Estás pisando", ["pisando"]), ("mi casa!", ["casa!"])],
    [("Es Don Pinzas,", ["Pinzas,"]), ("un cangrejo ermitaño", ["cangrejo"]), ("que vive en una", []), ("lata de sardinas…", ["sardinas…"]), ("y dice que es", []), ("el dueño", ["dueño"]), ("de la isla", [])],
    [("Mucho gusto,", []), ("Don Pinzas.", ["Pinzas."]), ("¿Dónde consigo", []), ("agua por aquí?", ["agua"])],
    [("¿Agua?", ["¿Agua?"]), ("¡Tienes todo", []), ("el mar, muchacho!", ["mar,"])],
    [("Dato real:", ["real:"]), ("no se puede tomar", []), ("agua de mar.", ["mar."]), ("Tiene tanta sal,", ["sal,"]), ("que tus riñones", ["riñones"]), ("gastan más agua", ["más"]), ("de la que tomaste", []), ("para sacarla.", []), ("Te da más sed", ["sed"])],
    [("¡Puaj!", ["¡Puaj!"]), ("¡Sabe a sopa", ["sopa"]), ("de pescado!", ["pescado!"])],
    [("Así que Nico", []), ("se trepa a la palmera", ["palmera"]), ("por un coco…", ["coco…"])],
    [("¡Lo tengo!", ["tengo!"]), ("¡Lo tengo!", ["tengo!"]), ("¡Aaay!", ["¡Aaay!"])],
    [("Cae de cabeza", ["cabeza"]), ("en la arena…", ["arena…"]), ("y el coco,", ["coco,"]), ("ni un rasguño", ["rasguño"])],
    [("Así no se abre,", ["abre,"]), ("muchacho.", []), ("Mira y aprende", ["aprende"])],
    [("¡Crac!", ["¡Crac!"]), ("Agua de coco.", ["coco."]), ("Nico sobrevive", ["sobrevive"]), ("el día uno.", ["uno."]), ("Pero cuando", []), ("cae la noche…", ["noche…"])],
    [("la marea sube…", ["marea"]), ("y la isla se hace", []), ("cada vez", []), ("más pequeña", ["pequeña"])],
    [("Ah, sí.", []), ("Se me olvidó", ["olvidó"]), ("decirte:", []), ("de noche,", ["noche,"]), ("el mar se come", ["come"]), ("la isla", ["isla"])],
    [("¡¿Qué?!", ["¡¿Qué?!"]), ("¡¿Y me lo dices", []), ("AHORA?!", ["AHORA?!"])],
    [("Y en el agua", []), ("oscura…", ["oscura…"]), ("aparecen", []), ("tres aletas,", ["aletas,"]), ("dando vueltas", ["vueltas"]), ("alrededor", []), ("de la isla", [])],
    [("¿Qué hace Nico?", ["Nico?"]), ("Uno:", ["Uno:"]), ("trepar a la palmera", ["palmera"]), ("y esperar a que", []), ("baje la marea.", ["marea."]), ("Dos:", ["Dos:"]), ("armar una balsa", ["balsa"]), ("con hojas de palmera", []), ("y remar hacia", ["remar"]), ("una luz", ["luz"]), ("a lo lejos", [])],
    [("¿Uno o dos?", ["Uno", "dos?"]), ("Comenta,", ["Comenta,"]), ("y en la próxima parte", []), ("verás si", []), ("elegiste bien.", ["bien."]), ("Nos vemos en otro", []), ("mundo hipotético", ["hipotético"])],
]
RK = 1
DURS[0] += 0.3; DURS[1] += 0.4; DURS[22] += 0.35; DURS[23] += 0.4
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

# ------------------------------------------------------------ insignias
def badge(img, T):
    d = ImageDraw.Draw(img)
    f = font(36)
    d.rounded_rectangle([36, 110, 36 + f.getlength("LA RULETA DE NICO") + 44, 170], radius=16, fill=(230, 40, 50), outline=INK, width=5)
    d.text((58, 140), "LA RULETA DE NICO", font=f, fill=(255, 255, 255), anchor="lm")
    txt = "CAPÍTULO 1/3"
    x1 = W - 36; x0 = x1 - f.getlength(txt) - 44
    d.rounded_rectangle([x0, 110, x1, 170], radius=16, fill=(255, 214, 10), outline=INK, width=5)
    d.text((x0 + 22, 140), txt, font=f, fill=INK, anchor="lm")
    if T > STARTS[2]:
        f2 = font(30); t2 = "¡NÁUFRAGO!"
        d.rounded_rectangle([36, 182, 36 + f2.getlength(t2) + 40, 230], radius=14, fill=(90, 190, 230), outline=INK, width=4)
        d.text((56, 206), t2, font=f2, fill=INK, anchor="lm")
    if T > STARTS[6]:   # contador de días (el barco pasa al día 3)
        noche = T > STARTS[17] + tl(17, 0.7)
        f3 = font(34); t3 = "DÍA 1 DE 3" + ("  · NOCHE" if noche else "")
        x1 = W - 36; x0 = x1 - f3.getlength(t3) - 40
        d.rounded_rectangle([x0, 182, x1, 230], radius=14, fill=(30, 36, 70) if noche else (255, 190, 70), outline=INK, width=4)
        d.text((x0 + 20, 206), t3, font=f3, fill=(150, 236, 255) if noche else INK, anchor="lm")

def ang_ruleta(T):
    t0, t1 = STARTS[RK] + LEAD + len(VOZ[RK]) / SR * 0.55, STARTS[RK] + LEAD + len(VOZ[RK]) / SR * 0.9
    final = -45 * SEG_ENC - 360 * 4
    if T < t0: return 0.0
    u = clamp((T - t0) / (t1 - t0))
    return final * (1 - (1 - u) ** 3)

SHOTS = []
def shot(fn): SHOTS.append(fn); return fn
def tl(k, frac): return LEAD + len(VOZ[k]) / SR * frac
NA = "naufrago"

# ------------------------------------------------------------ planos
@shot
def s01(t, D, T):    # gancho: islita perdida en el mar, la cámara baja hasta Nico solo
    u = t / D; k = ease(u)
    cam = Cam(lerp(540, 520, k), lerp(900, 1240, k), lerp(0.7, 1.5, k))
    dr = D_(cam); cielo_mar(dr, t, 1150, "atardecer")
    isla(dr, 520, 1500, 0.8, t, lata_on=False)
    nico(dr, 380, 1500, 0.34, t, traje=NA, arms=(60, 60), elbows=(30, 30), expr="worried", look=(0.6, 0))
    f = tinta(dr); add_glow(f, *cam.p(820, 1030), 260, (255, 200, 120), 0.4); img = acabado(f, T)
    k2 = eob(t / 0.3); d = ImageDraw.Draw(img)
    d.polygon([(0, 270), (W, 230), (W, 400), (0, 440)], fill=(230, 40, 50), outline=INK, width=8)
    d.text((540, 335), "NUEVA SERIE", font=font(int(84 * k2) + 1), fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=INK)
    if u > 0.55: burst(img, "¿SOLO?", 540, 620, 120, t - 0.55 * D, col=(255, 222, 40), ang=-8)
    return img, 0

@shot
def s02(t, D, T):    # la ruleta → NÁUFRAGO
    stop = T > STARTS[RK] + tl(RK, 0.9)
    cam = Cam(540, 1000, lerp(1.0, 1.12, ease(t / D)))
    dr = D_(cam); escenario_ruleta(dr, t); ruleta(dr, 540, 1080, 300, ang_ruleta(T), t, glow_seg=SEG_ENC if stop else None)
    f = tinta(dr)
    for x in (300, 780): add_cono(f, x, -50, 1700, 60, 520, (255, 236, 180), 0.3)
    if stop: add_glow(f, 540, 760, 260, (120, 200, 255), 0.5)
    img = acabado(f, T)
    if t < tl(RK, 0.55):
        d = ImageDraw.Draw(img)
        for k, (n, txt, col) in enumerate((("1", "NÁUFRAGO", (60, 150, 210)), ("2", "MARTE", (200, 80, 50)))):
            if t > tl(RK, 0.3 + 0.08 * k):
                x = 290 + k * 500
                d.rounded_rectangle([x - 220, 1400, x + 220, 1510], radius=30, fill=col, outline=INK, width=8)
                d.text((x, 1455), f"{n} · {txt}", font=font(46), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=INK)
    if stop: burst(img, "¡ZAS!", 820, 1460, 100, t - tl(RK, 0.9), col=(120, 220, 255), ang=-5)
    return img, (2 * math.sin(T * 40) if not stop else 6 * math.exp(-(t - tl(RK, 0.9)) * 5))

@shot
def s03(t, D, T):    # portal en el cielo de tormenta → Nico cae al botecito
    u = t / D
    cam = Cam(540, lerp(900, 1150, ease(u)), lerp(1.0, 1.25, ease(u)))
    dr = D_(cam); cielo_mar(dr, t, 1250, "tormenta")
    o = 1 - ease((u - 0.55) / 0.3)
    portal(dr, 540, 520, 160, t, max(0.0, o) * min(1, u * 4))
    yb = 1560 + 30 * math.sin(t * 3)
    bote(dr, 540, yb, 0.8, t)
    fall = clamp((t - 0.3 * D) / 0.5)
    if t > 0.3 * D:
        nico(dr, 540, lerp(620, yb - 110, fall ** 2), 0.42, t, traje=NA, arms=(160, 160) if fall < 1 else (120, 120), elbows=(0, 20), expr="shock", look=(0, 0.5))
    agua_frente(dr, yb - 40, t, (34, 58, 78), 40)
    f = tinta(dr); f = noche(f, 0.9, (0.9, 0.95, 1.1)); add_glow(f, *cam.p(540, 520), 260, (150, 120, 255), 0.5 * max(0, o))
    if int(t * 3) % 5 == 2: f = np.clip(f * 1.5, 0, 255)   # relámpago
    img = acabado(f, T); lluvia(img, t)
    if fall >= 1: burst(img, "¡PLAF!", 760, 1100, 110, t - 0.3 * D - 0.5, col=(255, 222, 40), ang=-6)
    return img, (4 if 0.98 < fall < 1 else 1)

@shot
def s04(t, D, T):    # Nico en el bote: ¡yo pedí un crucero! (primer plano, lluvia)
    cam = Cam(540, 1080, 1.7)
    dr = D_(cam); cielo_mar(dr, t, 1150, "tormenta", astro=False)
    yb = 1720 + 20 * math.sin(t * 3)
    sh = math.sin(t * 12) * 18
    nico(dr, 540, yb - 70, 0.62, t, traje=NA, arms=(130 + sh, 130 - sh), elbows=(-30, -30), expr="shock", mouth=boca(3, t), look=(0, -0.3), sweat=True)
    bote(dr, 540, yb + 120, 1.0, t)
    agua_frente(dr, yb + 60, t, (30, 54, 74), 50)
    f = tinta(dr); f = noche(f, 0.92, (0.9, 0.95, 1.1)); img = acabado(f, T); lluvia(img, t)
    if t > tl(3, 0.45): burst(img, "¡UN CRUCERO!", 540, 520, 110, t - tl(3, 0.45), col=(255, 222, 40), ang=-6)
    return img, 2

@shot
def s05(t, D, T):    # la ola gigante voltea el bote → Nico despierta en una isla diminuta
    u = t / D
    if u < 0.42:
        k = ease(u / 0.42)
        cam = Cam(540, 1100, 1.0)
        dr = D_(cam); cielo_mar(dr, t, 1250, "tormenta")
        bote(dr, 540 + 80 * k, 1560 - 120 * k, 0.6, t)
        nico(dr, 540 + 80 * k, 1470 - 120 * k, 0.32, t, traje=NA, arms=(160, 160), elbows=(0, 0), expr="shock", look=(-1, -0.6))
        top = lerp(2400, 300, k)
        pts = [(-500, 2600), (-500, top + 500), (-100, top + 150), (250, top), (520, top + 80), (640, top + 260), (520, top + 300), (420, top + 240), (380, top + 420), (1600, top + 1400), (1600, 2600)]
        dr.poly(pts, (40, 96, 140), shade=True)
        dr.line([(-100, top + 150), (250, top), (520, top + 80), (640, top + 260)], (230, 244, 250), 40)
        f = tinta(dr); f = noche(f, 0.9, (0.9, 0.95, 1.1)); img = acabado(f, T); lluvia(img, t)
        burst(img, "¡BUUUM!", 540, 600, 150, t - 0.1, col=(255, 222, 40), ang=-8)
        return img, 6 * k
    v = ease((u - 0.42) / 0.58)
    cam = Cam(540, lerp(1300, 1350, v), lerp(0.75, 1.0, v))
    dr = D_(cam); cielo_mar(dr, t, 1150, "dia")
    isla(dr, 540, 1500, 0.75, t, lata_on=True)
    nico(dr, 420, 1500, 0.3, t, traje=NA, arms=(20, 20), elbows=(0, 0), expr="happy_eyes" if v < 0.5 else "worried", look=(0, -0.3))
    f = tinta(dr); add_glow(f, *cam.p(820, 770), 220, (255, 240, 180), 0.4); img = acabado(f, T)
    if v < 0.12:
        a = np.asarray(img).astype(np.float32); img = Image.fromarray(np.clip(a + 255 * (1 - v / 0.12), 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    if v > 0.4:
        d.rounded_rectangle([590, 560, 1020, 660], radius=24, fill=(255, 255, 255), outline=INK, width=6)
        d.text((805, 610), "1 PALMERA", font=font(50), fill=INK, anchor="mm")
    return img, 0

@shot
def s06(t, D, T):    # ¿Hola? ¿Hay wifi? (primer plano con el celular sin señal)
    cam = Cam(540, 1080, 1.6)
    dr = D_(cam); cielo_mar(dr, t, 1250, "dia", astro=False)
    dr.ell(540, 1760, 900, 160, (246, 224, 164))
    wifi = t < tl(5, 0.45)
    r = nico(dr, 540, 1680, 0.62, t, traje=NA, arms=(150, 40) if wifi else (110, 110), elbows=(20, 20) if wifi else (-40, -40), expr="worried" if wifi else "angry", mouth=boca(5, t), look=(-0.6, -0.6) if wifi else (0, 0))
    if wifi:
        hx, hy = r["hands"][0]
        dr.rrect(hx - 40, hy - 150, hx + 40, hy - 10, 14, (30, 30, 40)); dr.rrect(hx - 30, hy - 140, hx + 30, hy - 26, 8, (120, 200, 240))
    f = tinta(dr); img = acabado(f, T)
    if wifi:
        d = ImageDraw.Draw(img); X, Y = cam.p(*r["hands"][0])
        d.rounded_rectangle([X - 230, Y - 430, X + 120, Y - 330], radius=22, fill=(255, 255, 255), outline=INK, width=6)
        d.text((X - 55, Y - 380), "SIN SEÑAL", font=font(46), fill=(220, 40, 50), anchor="mm")
    else: burst(img, "¡MINI ISLA!", 540, 520, 110, t - tl(5, 0.45), col=(255, 222, 40), ang=-6)
    return img, 0

@shot
def s07(t, D, T):    # REGLA DE LA RULETA: un barco en 3 días; si no le hace señal, se queda para siempre
    cam = Cam(540, 1000, 1.0)
    dr = D_(cam); cielo_mar(dr, t, 1250, "dia", astro=False)
    isla(dr, 300, 1560, 0.4, t, lata_on=False, cocos=2)
    k = ease((t - tl(6, 0.2)) / (D * 0.7))
    bx = lerp(1300, 760, k)
    dr.poly([(bx - 160, 1230), (bx + 160, 1230), (bx + 120, 1280), (bx - 130, 1280)], (60, 60, 80))   # barco lejano
    dr.rrect(bx - 70, 1160, bx + 50, 1230, 8, (240, 240, 245)); dr.rrect(bx - 20, 1100, bx + 10, 1160, 4, (220, 60, 50))
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    d.polygon([(0, 290), (W, 240), (W, 470), (0, 520)], fill=(255, 140, 40), outline=INK, width=8)
    d.text((540, 340), "REGLA DE LA RULETA", font=font(62), fill=INK, anchor="mm")
    d.text((540, 430), "UN BARCO PASA EN 3 DÍAS", font=font(46), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=INK)
    for j in range(3):   # calendario de 3 días
        if t > tl(6, 0.25 + 0.08 * j):
            x = 250 + j * 290
            d.rounded_rectangle([x - 110, 580, x + 110, 760], radius=20, fill=(255, 255, 255), outline=INK, width=7)
            d.rectangle([x - 104, 586, x + 104, 630], fill=(230, 40, 50))
            d.text((x, 700), f"DÍA {j + 1}", font=font(46), fill=INK, anchor="mm")
            if j == 2: d.text((x + 80, 560), "🚢" if False else "!", font=font(70), fill=(255, 214, 10), anchor="mm", stroke_width=7, stroke_fill=INK)
    if t > tl(6, 0.72):
        d.rounded_rectangle([170, 840, 910, 940], radius=26, fill=(30, 30, 40), outline=INK, width=6)
        d.text((540, 890), "SIN SEÑAL = PARA SIEMPRE", font=font(46), fill=(255, 214, 10), anchor="mm")
    return img, 0

@shot
def s08(t, D, T):    # Don Pinzas sale de la lata: ¡estás pisando mi casa!
    u = t / D
    cam = Cam(560, 1420, 1.35)
    dr = D_(cam); cielo_mar(dr, t, 1100, "dia", astro=False)
    dr.ell(540, 1900, 1100, 260, (246, 224, 164))
    up = ease(u / 0.3)
    nico(dr, 300, 1880, 0.5, t, traje=NA, arms=(60, 60), elbows=(80, 80), expr="shock" if u > 0.2 else "happy", look=(1, 0.4))
    pinzas(dr, 780, lerp(2050, 1890, up), 0.62, t, mouth=boca(7, t), face=-1, expr="angry", claw=0.6 * up, look=(-0.8, -0.2))
    f = tinta(dr); img = acabado(f, T)
    if u > 0.25: burst(img, "¡MI CASA!", 720, 540, 120, t - 0.25 * D, col=(255, 150, 110), ang=6)
    return img, 2 * math.exp(-t * 3)

@shot
def s09(t, D, T):    # tarjeta: DON PINZAS (cartel "PROPIEDAD PRIVADA")
    cam = Cam(560, 1450, 1.45)
    dr = D_(cam); cielo_mar(dr, t, 1100, "dia", astro=False)
    dr.ell(540, 1900, 1100, 260, (246, 224, 164))
    dr.line([(300, 1880), (300, 1500)], (130, 86, 50), 22)   # cartel
    dr.rrect(140, 1420, 460, 1560, 12, (196, 150, 96), shade=True)
    dr.text(300, 1465, "PROPIEDAD", 36, INK); dr.text(300, 1515, "PRIVADA", 36, INK)
    pinzas(dr, 700, 1880, 0.7, t, mouth=0, face=-1, expr="smug", claw=0.2 + 0.2 * math.sin(t * 3), look=(-0.2, 0))
    f = tinta(dr); img = acabado(f, T)
    tarjeta_nombre(img, t - 0.1, "DON PINZAS", "cangrejo ermitaño · dueño de la isla", col=(226, 92, 52))
    return img, 0

@shot
def s10(t, D, T):    # Nico: mucho gusto… ¿dónde consigo agua?
    cam = Cam(540, 1400, 1.4)
    dr = D_(cam); cielo_mar(dr, t, 1100, "dia", astro=False)
    dr.ell(540, 1900, 1100, 260, (246, 224, 164))
    nico(dr, 380, 1860, 0.62, t, traje=NA, arms=(40, 120), elbows=(30, 40), expr="happy", mouth=boca(9, t), look=(1, 0.2), sweat=True)
    pinzas(dr, 800, 1890, 0.42, t, face=-1, expr="smug", look=(-0.8, -0.4))
    f = tinta(dr); img = acabado(f, T)
    if t > tl(9, 0.5): burst(img, "¿AGUA?", 420, 540, 110, t - tl(9, 0.5), col=(120, 220, 255), ang=-6)
    return img, 0

@shot
def s11(t, D, T):    # Don Pinzas: ¡tienes todo el mar, muchacho! (primer plano, señala el mar)
    cam = Cam(600, 1530, 1.6)
    dr = D_(cam); cielo_mar(dr, t, 1150, "dia", astro=False)
    dr.ell(540, 1950, 1100, 220, (246, 224, 164))
    pinzas(dr, 560, 1900, 0.8, t, mouth=boca(10, t), face=1, expr="smug", claw=0.8, look=(0.6, 0))
    f = tinta(dr); img = acabado(f, T)
    if t > tl(10, 0.35): burst(img, "¡TODO EL MAR!", 540, 520, 110, t - tl(10, 0.35), col=(120, 220, 255), ang=-6)
    return img, 0

@shot
def s12(t, D, T):    # DATO REAL: el agua de mar te deshidrata
    cam = Cam(540, 1000, 1.0)
    dr = D_(cam, bg=(30, 70, 110))
    for k in range(18):
        a = k * math.pi / 9 + t * 0.3
        dr.poly([(540, 1150), (540 + math.cos(a) * 2000, 1150 + math.sin(a) * 2000), (540 + math.cos(a + 0.17) * 2000, 1150 + math.sin(a + 0.17) * 2000)], (40, 86, 130))
    second = t > tl(11, 0.5)
    # vaso de agua de mar con sal
    gx, gy = 330, 1560
    dr.poly([(gx - 130, gy - 380), (gx + 130, gy - 380), (gx + 100, gy), (gx - 100, gy)], (200, 230, 245))
    dr.poly([(gx - 120, gy - 300), (gx + 120, gy - 300), (gx + 100, gy - 10), (gx - 100, gy - 10)], (60, 150, 200))
    for j in range(12): dr.rrect(gx - 80 + (j * 37) % 160, gy - 260 + (j * 53) % 220, gx - 66 + (j * 37) % 160, gy - 246 + (j * 53) % 220, 2, (255, 255, 255), nolin=True)
    r = nico(dr, 760, 1660, 0.5, t, traje=NA, arms=(30, 30) if not second else (50, 120), elbows=(0, 0) if not second else (60, 60), expr="happy" if not second else "worried", look=(-0.6, 0.2), sweat=second, sick=second)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    d.polygon([(0, 290), (W, 240), (W, 400), (0, 450)], fill=(255, 214, 10), outline=INK, width=8)
    d.text((540, 345), "DATO REAL", font=font(76), fill=INK, anchor="mm")
    if t > tl(11, 0.25):
        d.rounded_rectangle([140, 490, 940, 600], radius=26, fill=(255, 255, 255), outline=INK, width=6)
        d.text((540, 545), "AGUA DE MAR ≈ 3,5 % SAL", font=font(52), fill=INK, anchor="mm")
    if second:
        d.rounded_rectangle([200, 640, 880, 750], radius=26, fill=(230, 40, 50), outline=INK, width=6)
        d.text((540, 695), "= ¡MÁS SED!", font=font(64), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=INK)
    return img, 0

@shot
def s13(t, D, T):    # ¡Puaj! ¡sabe a sopa de pescado! (escupe)
    cam = Cam(540, 1080, 1.7)
    dr = D_(cam); cielo_mar(dr, t, 1250, "dia", astro=False)
    nico(dr, 540, 1660, 0.62, t, traje=NA, arms=(70, 70), elbows=(90, 90), expr="angry", mouth=boca(12, t), look=(0.5, 0), sick=True)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    for j in range(8):   # chorro de agua escupida
        k = (t * 2 + j * 0.13) % 1
        x = 620 + 500 * k; y = 1240 - 300 * k + 500 * k * k
        d.ellipse([x - 22, y - 22, x + 22, y + 22], fill=(90, 180, 230), outline=INK, width=4)
    burst(img, "¡PUAJ!", 540, 480, 150, t - 0.05, col=(150, 236, 110), ang=-8)
    if t > tl(12, 0.45): burst(img, "SOPA DE PESCADO", 600, 680, 66, t - tl(12, 0.45), col=(255, 255, 255), ang=5)
    return img, 3 * math.exp(-t * 3)

@shot
def s14(t, D, T):    # Nico se trepa a la palmera por un coco (plano vertical contrapicado)
    u = t / D
    cam = Cam(560, lerp(1300, 900, ease(u)), 0.95)
    dr = D_(cam); cielo_mar(dr, t, 1900, "dia", astro=False)
    dr.ell(540, 2100, 1100, 200, (246, 224, 164))
    tx, ty = palmera(dr, 470, 2060, 1.55, t, cocos=3)
    k = ease(u)
    ny = lerp(1900, ty + 520, k); nx = 470 + 140 * ((2060 - ny) / (2060 - ty)) ** 2
    nico(dr, nx - 20, ny, 0.4, t, traje=NA, arms=(160, 150) if int(t * 4) % 2 else (150, 165), elbows=(20, 10), expr="angry", look=(0, -1), sweat=True)
    f = tinta(dr); img = acabado(f, T)
    burst(img, "¡ÑÑÑ!", 800, 1200, 90, t - 0.3, col=(255, 222, 40), ang=8)
    return img, 0

@shot
def s15(t, D, T):    # ¡Lo tengo! ¡Lo tengo! ¡Aaay! (arriba, agarra el coco y se resbala)
    u = t / D; fall = t > tl(14, 0.68)
    cam = Cam(560, 900, 1.25)
    dr = D_(cam); cielo_mar(dr, t, 2400, "dia", astro=False)
    tx, ty = palmera(dr, 300, 2600, 1.8, t, cocos=2)
    if not fall:
        r = nico(dr, tx + 160, ty + 760, 0.6, t, traje=NA, arms=(170, 120), elbows=(0, 20), expr="happy", mouth=boca(14, t), look=(-0.4, -0.6))
        hx, hy = r["hands"][0]; coco(dr, hx, hy + 70, 0.9, sombra=False)
    else:
        k = clamp((t - tl(14, 0.68)) / 0.5)
        nico(dr, tx + 160, ty + 760 + 900 * k * k, 0.6, t, traje=NA, arms=(170, 170), elbows=(0, 0), expr="shock", mouth=boca(14, t), look=(0, 1))
        coco(dr, tx + 60, ty + 600 + 1000 * k * k, 0.9, sombra=False)
    f = tinta(dr); img = acabado(f, T)
    if not fall and t > 0.3: burst(img, "¡LO TENGO!", 540, 520, 110, t - 0.3, col=(110, 230, 110), ang=-6)
    if fall: burst(img, "¡AAAY!", 540, 520, 140, t - tl(14, 0.68), col=(255, 150, 110), ang=8)
    return img, (3 if fall else 0)

@shot
def s16(t, D, T):    # cae de cabeza en la arena… el coco ni un rasguño
    u = t / D
    cam = Cam(540, 1300, 1.35)
    dr = D_(cam); cielo_mar(dr, t, 1000, "dia", astro=False)
    dr.ell(540, 1900, 1200, 300, (246, 224, 164))
    nico(dr, 480, 1880, 0.55, t, traje=NA, arms=(60, 60), elbows=(40, 40), expr="happy_eyes", look=(0, 0), squash=0.86 + 0.06 * math.sin(t * 8))
    b = abs(math.sin(min(t, 1.2) * 7)) * 180 * math.exp(-t * 2)
    coco(dr, 820, 1890 - b, 0.95)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    X, Y = cam.p(480, 1880 - 0.55 * 870)
    for j in range(4):   # estrellitas del mareo
        a = t * 4 + j * math.pi / 2
        sx, sy = X + math.cos(a) * 150, Y - 40 + math.sin(a) * 40
        d.regular_polygon((sx, sy, 26), 5, rotation=t * 90, fill=(255, 222, 40), outline=INK)
    burst(img, "¡PUM!", 360, 560, 120, t - 0.05, col=(255, 222, 40), ang=-8)
    if t > tl(15, 0.6):
        d.rounded_rectangle([600, 1110, 1040, 1210], radius=24, fill=(255, 255, 255), outline=INK, width=6)
        d.text((820, 1160), "COCO: 100 %", font=font(46), fill=(40, 150, 60), anchor="mm")
    return img, 5 * math.exp(-t * 6)

@shot
def s17(t, D, T):    # Don Pinzas: así no se abre, muchacho. Mira y aprende.
    cam = Cam(600, 1520, 1.5)
    dr = D_(cam); cielo_mar(dr, t, 1150, "dia", astro=False)
    dr.ell(540, 1950, 1100, 240, (246, 224, 164))
    coco(dr, 900, 1900, 0.9)
    pinzas(dr, 520, 1900, 0.72, t, mouth=boca(16, t), face=1, expr="smug", claw=0.5 + 0.3 * math.sin(t * 2), look=(0.8, 0))
    f = tinta(dr); img = acabado(f, T)
    if t > tl(16, 0.55): burst(img, "MIRA Y APRENDE", 540, 520, 90, t - tl(16, 0.55), col=(255, 150, 110), ang=-5)
    return img, 0

@shot
def s18(t, D, T):    # ¡CRAC! agua de coco → día 1 superado → cae la noche
    u = t / D; ka = ease((t - tl(17, 0.55)) / (D * 0.4))
    cam = Cam(540, 1250, lerp(1.4, 1.0, ka))
    dr = D_(cam); cielo_mar(dr, t, 1150, "dia", "noche", ka, astro=False)
    dr.ell(540, 1900, 1100, 260, mezcla((246, 224, 164), (120, 120, 150), ka))
    ab = t > tl(17, 0.08)
    pinzas(dr, 260, 1880, 0.45, t, face=1, expr="smug", claw=0.3, look=(0.6, 0))
    r = nico(dr, 660, 1880, 0.62, t, traje=NA, arms=(150, 30), elbows=(40, 10), expr="happy_eyes" if ab else "happy", look=(-0.3, -0.3))
    if ab:
        hx, hy = r["hands"][0]; dr.chord(hx, hy - 40, 70, 64, 0, 180, (120, 76, 42)); dr.ell(hx, hy - 40, 56, 14, (250, 248, 236))
        dr.line([(hx, hy - 40), (r["head"][0] - 20, r["head"][1] + 90)], (255, 120, 160), 10)   # pajilla
        coco(dr, 360, 1880, 0.6, abierto=True)
    f = tinta(dr); img = acabado(f, T)
    if t < tl(17, 0.3): burst(img, "¡CRAC!", 400, 600, 150, t - tl(17, 0.02), col=(255, 222, 40), ang=-8)
    elif t < tl(17, 0.6):
        d = ImageDraw.Draw(img); d.rounded_rectangle([250, 520, 830, 640], radius=30, fill=(110, 220, 110), outline=INK, width=8)
        d.text((540, 580), "DÍA 1 ✓" if False else "DÍA 1: SUPERADO", font=font(52), fill=INK, anchor="mm")
    return img, (4 * math.exp(-(t - tl(17, 0.02)) * 6) if ab else 0)

@shot
def s19(t, D, T):    # de noche la marea sube y la isla se encoge (plano general)
    u = t / D; nv = ease(u)
    cam = Cam(540, 1250, 1.0)
    dr = D_(cam); cielo_mar(dr, t, 1150, "noche")
    isla(dr, 540, 1560, 0.85, t, nivel=0.15 + 0.6 * nv, lata_on=True, cocos=2)
    nico(dr, 470, 1555, 0.24, t, traje=NA, arms=(40, 40), elbows=(60, 60), expr="worried", look=(0, 0.5))
    pinzas(dr, 610, 1555, 0.16, t, face=-1, expr="smug")
    f = tinta(dr); f = noche(f, 0.7); add_glow(f, *cam.p(820, 530), 200, (220, 230, 255), 0.3); img = acabado(f, T)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([110, 1180, 450, 1280], radius=22, fill=(30, 36, 70), outline=INK, width=6)
    d.text((280, 1230), f"ISLA: {100 - int(65 * nv)} %", font=font(46), fill=(150, 236, 255), anchor="mm")
    for j in range(3):   # flechas: el agua sube
        X = 200 + j * 340; Y = 1700 - 60 * ((t * 1.5 + j * 0.3) % 1)
        d.polygon([(X - 34, Y + 30), (X + 34, Y + 30), (X, Y - 30)], fill=(150, 236, 255), outline=INK)
    return img, 0

@shot
def s20(t, D, T):    # Don Pinzas: de noche el mar se come la isla (bostezando, tranquilo)
    cam = Cam(600, 1530, 1.55)
    dr = D_(cam); cielo_mar(dr, t, 1200, "noche", astro=False)
    dr.ell(540, 1950, 1000, 220, (180, 170, 150))
    yawn = t < tl(19, 0.18)
    pinzas(dr, 560, 1900, 0.8, t, mouth=boca(19, t), face=1, expr="smug", claw=0.15, look=(0.3, 0), yawn=yawn)
    agua_frente(dr, 1990, t, (18, 34, 74), 20)
    f = tinta(dr); f = noche(f, 0.75); img = acabado(f, T)
    if t > tl(19, 0.55): burst(img, "¡ÑAM!", 760, 1500, 100, t - tl(19, 0.55), col=(120, 220, 255), ang=-8)
    if yawn: burst(img, "AHHH…", 540, 520, 90, t, col=(255, 255, 255), ang=-5)
    return img, 0

@shot
def s21(t, D, T):    # Nico: ¡¿Y me lo dices AHORA?! (primer plano, agua a los tobillos)
    cam = Cam(540, 1080, 1.75)
    dr = D_(cam); cielo_mar(dr, t, 1150, "noche", astro=False)
    sh = math.sin(t * 14) * 22
    nico(dr, 540, 1660, 0.62, t, traje=NA, arms=(120 + sh, 120 - sh), elbows=(-40, -40), expr="angry", mouth=boca(20, t), look=(-0.5, 0.2), sweat=True)
    agua_frente(dr, 1610, t, (24, 44, 90), 16)
    f = tinta(dr); f = noche(f, 0.8); img = acabado(f, T)
    burst(img, "¡¿AHORA?!", 540, 500, 140, t - tl(20, 0.45), col=(255, 150, 110), ang=-7)
    return img, 3 * math.exp(-t * 2)

@shot
def s22(t, D, T):    # tres aletas dando vueltas alrededor de la isla
    u = t / D
    cam = Cam(540, lerp(1300, 1380, ease(u)), lerp(1.0, 1.15, ease(u)))
    dr = D_(cam); cielo_mar(dr, t, 1100, "noche")
    on = clamp((t - tl(21, 0.35)) / 0.6)
    ang = [t * 0.9 + k * 2 * math.pi / 3 for k in range(3)]
    pos = [(540 + math.cos(a) * 470, 1560 + math.sin(a) * 140) for a in ang]
    for (x, y), a in zip(pos, ang):
        if y < 1560 and on > 0: aleta(dr, x, y, 0.9 * on, (90, 100, 124))
    isla(dr, 540, 1560, 0.85, t, nivel=0.78, lata_on=False, cocos=2)
    nico(dr, 500, 1560, 0.26, t, traje=NA, arms=(70, 70), elbows=(70, 70), expr="shock", look=(0.8, 0.5), sweat=True)
    pinzas(dr, 620, 1560, 0.15, t, face=-1, expr="shock")
    for (x, y), a in zip(pos, ang):
        if y >= 1560 and on > 0: aleta(dr, x, y, 1.1 * on, (90, 100, 124))
    f = tinta(dr); f = noche(f, 0.68); add_glow(f, *cam.p(820, 480), 200, (220, 230, 255), 0.3); img = acabado(f, T)
    if on > 0.5: burst(img, "3 ALETAS", 540, 600, 110, t - tl(21, 0.45), col=(255, 80, 80), ang=-6)
    return img, 0

@shot
def s23(t, D, T):    # dilema: 1 trepar a la palmera / 2 balsa hacia la luz
    cam = Cam(540, 960, 1.0)
    dr = D_(cam); cielo_mar(dr, t, 1150, "noche", astro=False)
    o1 = t > tl(22, 0.12); o2 = t > tl(22, 0.5)
    dr.poly([(470, -100), (610, -100), (610, 2600), (470, 2600)], (20, 16, 26))
    if o1:
        k = eob((t - tl(22, 0.12)) / 0.3)
        palmera(dr, 220, 1420, 0.5 * k + 0.01, t, cocos=2)
        dr.ell(220, 1430, 180 * k + 1, 40 * k + 1, (150, 140, 120))
    if o2:
        k = eob((t - tl(22, 0.5)) / 0.3)
        S = 0.7 * k + 0.01
        for j in range(5): dr.rrect(860 - 200 * S + j * 80 * S, 1380 - 30 * S, 860 - 140 * S + j * 80 * S, 1420, 10 * S, (60, 140, 70))
        dr.line([(980, 1100), (900, 1400)], (150, 100, 60), 12 * S + 1)
        dr.ell(1000, 1150, 16, 16, (255, 240, 150), nolin=True)   # luz lejana
    nico(dr, 540, 1660, 0.5, t, traje=NA, arms=(70, 70), elbows=(60, 60), expr="worried", look=(-0.8 if t < tl(22, 0.5) else 0.8, -0.3))
    for k in range(3):
        a = t * 0.9 + k * 2.1
        aleta(dr, 540 + math.cos(a) * 420, 1900 + math.sin(a) * 60, 0.7, (90, 100, 124))
    f = tinta(dr); f = noche(f, 0.8)
    if o2: add_glow(f, *cam.p(1000, 1150), 90, (255, 240, 150), 0.6)
    img = acabado(f, T); d = ImageDraw.Draw(img)
    d.text((540, 300), "¿QUÉ HACE NICO?", font=font(92), fill=(255, 222, 40), anchor="mm", stroke_width=12, stroke_fill=INK)
    for ok, x, n, a, b in ((o1, 270, "1", "TREPAR A", "LA PALMERA"), (o2, 810, "2", "BALSA HACIA", "LA LUZ")):
        if not ok: continue
        d.ellipse([x - 90, 440, x + 90, 620], fill=(255, 255, 255), outline=INK, width=10)
        d.text((x, 532), n, font=font(130), fill=INK, anchor="mm")
        d.text((x, 700), a, font=font(50), fill=(255, 255, 255), anchor="mm", stroke_width=7, stroke_fill=INK)
        d.text((x, 760), b, font=font(44), fill=(255, 255, 255), anchor="mm", stroke_width=7, stroke_fill=INK)
    if o1: d.text((270, 1540), "¿y si sube más?", font=font(40), fill=(200, 200, 230), anchor="mm", stroke_width=5, stroke_fill=INK)
    if o2: d.text((810, 1540), "¿y las aletas?", font=font(40), fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=INK)
    return img, 0

@shot
def s24(t, D, T):    # comenta 1 o 2 + portal + capítulo 2 mañana
    cam = Cam(540, 1100, 1.15)
    dr = D_(cam, bg=(40, 120, 170))
    for k in range(18):
        a = k * math.pi / 9 - t * 0.6
        dr.poly([(540, 1100), (540 + math.cos(a) * 2000, 1100 + math.sin(a) * 2000), (540 + math.cos(a + 0.17) * 2000, 1100 + math.sin(a + 0.17) * 2000)], (70, 160, 200))
    o = ease((t - D + 1.5) / 0.6)
    portal(dr, 540, 1150, 340, t, o)
    if t < D - 0.5:
        nico(dr, 440, 1900, 0.72, t, traje=NA, arms=(100, 170), elbows=(-20, 0), expr="happy", mouth=0)
        pinzas(dr, 850, 1720, 0.4, t, face=-1, expr="smug", claw=0.8)
    f = tinta(dr); add_glow(f, *cam.p(540, 1150), 450, (150, 120, 255), 0.5 * o); img = acabado(f, T)
    d = ImageDraw.Draw(img)
    for k, (x, n) in enumerate(((330, "1"), (750, "2"))):
        p = 1 + 0.08 * math.sin(t * 8 + k * 3); r = 95 * p
        d.ellipse([x - r, 420 - r, x + r, 420 + r], fill=(255, 214, 10), outline=INK, width=10)
        d.text((x, 420), n, font=font(130 * p), fill=INK, anchor="mm")
    d.text((540, 610), "COMENTA", font=font(84), fill=(255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=INK)
    if t > D - 2.4:
        d.rounded_rectangle([150, 690, 930, 850], radius=36, fill=(255, 214, 10), outline=INK, width=8)
        d.text((540, 745), "CAPÍTULO 2", font=font(66), fill=INK, anchor="mm")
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
    rng = np.random.default_rng(28)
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
    # gancho
    musica(S_[0], S_[1], 0.5); olas(S_[0], S_[1], 0.05)
    # ruleta
    t0 = S_[RK] + tl(RK, 0.55); t1 = S_[RK] + tl(RK, 0.9)
    xr = seg(t1 - t0); add(t0, 0.06 * bp(150, 600)[:len(xr)] * (0.6 + 0.4 * np.sin(2 * np.pi * 18 * xr)))
    prev = int(ang_ruleta(t0) / 22.5)
    for k in range(int((t1 - t0) * FPS) + 2):
        T = t0 + k / FPS; a = ang_ruleta(T)
        if int(a / 22.5) != prev:
            prev = int(a / 22.5); xc = seg(0.03); add(T, 0.25 * np.exp(-xc * 200) * np.sin(2 * np.pi * 2500 * xc))
    x = seg(1.2); add(t1, 0.35 * np.exp(-x * 2.5) * (np.sin(2 * np.pi * 392 * x) + np.sin(2 * np.pi * 494 * x) + np.sin(2 * np.pi * 587 * x)) / 3)
    dron(S_[1], S_[2], 0.06)
    # tormenta
    xp = seg(1.4); add(S_[2] + 0.1, 0.15 * wh[:len(xp)] * np.sin(np.pi * xp / 1.4) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * xp)))
    lluv(S_[2], S_[4] + DURS[4] * 0.42, 0.07); dron(S_[2], S_[4] + DURS[4] * 0.42, 0.08)
    trueno(S_[2] + 0.5, 0.4); trueno(S_[3] + 0.6, 0.35); golpe(S_[2] + 0.3 * DURS[2] + 0.5, 0.3)
    trueno(S_[4] + 0.2, 0.5); golpe(S_[4] + DURS[4] * 0.3, 0.6)
    # isla de día
    olas(S_[4] + DURS[4] * 0.42, S_[17] + DURS[17] * 0.6, 0.06)
    musica(S_[4] + DURS[4] * 0.45, S_[17] + DURS[17] * 0.6, 0.75)
    golpe(S_[7] + 0.1, 0.3)
    zuup(S_[14] + tl(14, 0.68), 0.6, 0.2, down=True); golpe(S_[15] + 0.05, 0.5)
    for k in range(5): golpe(S_[15] + 0.3 + k * 0.25, 0.12 * math.exp(-k * 0.6))
    xc = seg(0.25); add(S_[17] + tl(17, 0.02), 0.4 * bp(800, 4000)[:len(xc)] * np.exp(-xc * 30))   # ¡crac!
    # noche
    olas(S_[17] + DURS[17] * 0.6, TOTAL, 0.08); dron(S_[17] + DURS[17] * 0.6, S_[23], 0.09)
    musica(S_[18], S_[21], 0.3, dark=True)
    latido(S_[21], S_[23], 0.22)
    golpe(S_[21] + tl(21, 0.35), 0.45)
    musica(S_[23], TOTAL, 0.7)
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
