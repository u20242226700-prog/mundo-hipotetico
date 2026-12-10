#!/usr/bin/env python3
"""LA RULETA DE NICO · T7: ¡NÁUFRAGO! · Capítulo 3/3 FINAL (faro → Doña Lechuza → lente de Fresnel → niebla → rescate).
Nico eligió la 1 (subir los 200 escalones). Doña Lechuza (farera); la lámpara se rompió, solo queda una velita; dato real:
una llama sola pierde ~97 % de su luz, el lente de Fresnel (1822) la junta y se ve a más de 20 millas (NPS). La ruleta cae en
NIEBLA: el haz no atraviesa; Nico: "que nos oiga": lechuza ulula, Pinzas golpea la lata, delfines chillan → el barco llega.
Día 3: rescate; Pinzas se cuela en el bolsillo "solo vengo por el bufé". Próxima serie: 1 MARTE / 2 TITANIC."""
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
QUIEN = [f.split("_")[1][0] for f in VOZ_F]
NOMBRE = {"C": ("NICO", TURQ), "P": ("DON PINZAS", (226, 92, 52)), "L": ("DOÑA LECHUZA", (150, 110, 70)), "K": ("CAPITÁN", (40, 60, 110))}

CHUNKS = [
    [("Antes en", []), ("La Ruleta de Nico:", ["Ruleta"]), ("unos delfines", ["delfines"]), ("llevaron a Nico", []), ("hasta un faro", ["faro"]), ("apagado…", ["apagado…"]), ("y desde arriba,", []), ("dos ojos", ["ojos"]), ("lo miraban", ["miraban"])],
    [("Nico tenía", []), ("que elegir.", ["elegir."]), ("Y eligió la uno:", ["uno:"]), ("subir los", []), ("doscientos escalones", ["escalones"])],
    [("¡Ciento noventa", []), ("y ocho…", ["ocho…"]), ("ciento noventa", []), ("y nueve…", ["nueve…"]), ("¡DOSCIENTOS!", ["¡DOSCIENTOS!"])],
    [("Yo subí", []), ("en tu cabeza,", ["cabeza,"]), ("muchacho.", []), ("Ni sudé.", ["sudé."])],
    [("Arriba,", []), ("los ojos amarillos", ["amarillos"]), ("eran de…", []), ("una lechuza", ["lechuza"]), ("con lentes", ["lentes"]), ("y gorro de dormir", ["dormir"])],
    [("¿Quién anda", []), ("en mi faro?", ["faro?"]), ("¡Aquí no viene", []), ("nadie desde hace", []), ("cien años!", ["cien"])],
    [("¡Señora,", ["¡Señora,"]), ("esta noche", ["noche"]), ("pasa un barco", ["barco"]), ("y necesitamos", []), ("la luz!", ["luz!"])],
    [("La lámpara", []), ("se rompió", ["rompió"]), ("en la tormenta.", []), ("Solo me queda", []), ("una velita", ["velita"])],
    [("¿Una velita?", ["¿Una", "velita?"]), ("¡Eso no lo ve", []), ("ni Don Pinzas!", ["Pinzas!"])],
    [("Ay, muchacho.", []), ("Mira bien", ["Mira"]), ("ese vidrio", ["vidrio"]), ("gigante", ["gigante"])],
    [("Dato real:", ["real:"]), ("una llama sola", ["llama"]), ("pierde casi", []), ("el 97 %", ["97", "%"]), ("de su luz.", []), ("Pero el lente", []), ("de Fresnel,", ["Fresnel,"]), ("inventado en 1822,", ["1822,"]), ("la junta toda", ["junta"]), ("y la lanza", []), ("a más de 30 km", ["30", "km"])],
    [("¡Es como", []), ("una lupa gigante", ["lupa"]), ("para velitas!", ["velitas!"])],
    [("Encienden", []), ("la vela…", ["vela…"]), ("y el faro", []), ("brilla otra vez.", ["brilla"]), ("Pero la ruleta", ["ruleta"]), ("gira por", []), ("última vez…", ["última"])],
    [("¡NIEBLA!", ["¡NIEBLA!"]), ("Una niebla espesa", ["espesa"]), ("tapa todo el mar.", ["mar."]), ("Ni la luz", []), ("del faro", ["faro"]), ("la atraviesa", ["atraviesa"])],
    [("Perfecto.", []), ("Ahora el barco", ["barco"]), ("no ve ni", []), ("su propia nariz", ["nariz"])],
    [("¡Si no nos ve,", ["ve,"]), ("que nos oiga!", ["oiga!"]), ("¡Hagamos el ruido", ["ruido"]), ("más grande", ["grande"]), ("del mundo!", [])],
    [("Doña Lechuza", ["Lechuza"]), ("ulula,", ["ulula,"]), ("Don Pinzas golpea", ["golpea"]), ("su lata", ["lata"]), ("como una campana,", ["campana,"]), ("y los delfines", ["delfines"]), ("chillan", ["chillan"]), ("desde el agua", [])],
    [("¿Una lechuza,", ["lechuza,"]), ("un cangrejo", ["cangrejo"]), ("y unos delfines?", ["delfines?"]), ("¡Timón a babor!", ["babor!"]), ("¡Hay alguien ahí!", ["ahí!"])],
    [("Día tres.", ["tres."]), ("El barco llega", ["barco"]), ("a la isla.", []), ("¡Nico está", []), ("a salvo!", ["salvo!"])],
    [("¡Vengan conmigo!", ["conmigo!"]), ("¡El barco", []), ("tiene bufé!", ["bufé!"])],
    [("Yo me quedo", []), ("con mi faro.", ["faro."]), ("Ahora tengo", []), ("visitas", ["visitas"])],
    [("Y cuando el barco", []), ("se aleja…", ["aleja…"]), ("algo se mueve", ["mueve"]), ("en el bolsillo", ["bolsillo"]), ("de Nico", [])],
    [("No me mires así.", ["así."]), ("Solo vengo", []), ("por el bufé", ["bufé"])],
    [("La serie terminó.", ["terminó."]), ("¿A dónde mandamos", []), ("a Nico ahora?", ["ahora?"]), ("Uno:", ["Uno:"]), ("a Marte.", ["Marte."]), ("Dos:", ["Dos:"]), ("al Titanic.", ["Titanic."]), ("Comenta", ["Comenta"]), ("uno o dos.", ["uno", "dos."]), ("Nos vemos en otro", []), ("mundo hipotético", ["hipotético"])],
]
RK = 12
DURS[0] += 0.4; DURS[12] += 0.6; DURS[13] += 0.2; DURS[18] += 0.3; DURS[23] += 0.8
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


SEG = [("TIBURONES", (120, 130, 150)), ("NIEBLA", (150, 150, 170)), ("???", (30, 26, 40)), ("TORMENTA", (60, 70, 100)),
       ("PULPO", (200, 80, 150)), ("BALLENA", (50, 90, 160)), ("REMOLINO", (40, 140, 170)), ("PIRATAS", (130, 40, 40))]
SEG_ENC = 1
SEG_SERIE = [("MARTE", (200, 80, 50)), ("TITANIC", (40, 60, 110)), ("???", (30, 26, 40)), ("ROBOT IA", (120, 90, 200)),
             ("SELVA", (60, 140, 70)), ("VOLCÁN", (230, 110, 40)), ("CASTILLO", (130, 120, 110)), ("ZOMBIS", (90, 120, 60))]

# ------------------------------------------------------------ DOÑA LECHUZA (farera, lentes redondos, gorro de dormir)
LZ = (150, 110, 70); LZ_D = (112, 80, 50); LZ_B = (236, 222, 196)
@personaje
def lechuza(dr, x, y, s, t, mouth=0.0, expr="happy", wing=0.0, wing_l=None, look=(0, 0), face=1, vela=False):
    """(x, y) = patas. Alto ≈ 900*s."""
    S = lambda v: v * s
    wl = wing if wing_l is None else wing_l
    by = y - S(330)
    # cuerpo
    dr.ell(x, by, S(250), S(320), LZ, shade=True)
    dr.ell(x, by + S(60), S(170), S(230), LZ_B)
    for k in range(9):   # plumas del pecho (v)
        px = x - S(100) + (k % 3) * S(100); py = by - S(40) + (k // 3) * S(90)
        dr.line([(px - S(22), py - S(10)), (px, py + S(10)), (px + S(22), py - S(10))], (170, 140, 100), S(6), nolin=True)
    # patas
    for dx in (-70, 70):
        for j in (-1, 0, 1): dr.line([(x + S(dx), y - S(20)), (x + S(dx + j * 30), y)], (230, 170, 60), S(12))
    # alas (como brazos): wing 0 = abajo, 1 = arriba
    for side, wg in ((-1, wl), (1, wing)):
        a = math.radians(lerp(100, -20, wg))
        sx0 = x + side * S(200); sy0 = by - S(90)
        tip = (sx0 + side * math.cos(a) * S(260), sy0 + math.sin(a) * S(260) + S(40))
        dr.poly([(sx0, sy0 - S(30)), (sx0 + side * S(60), sy0 + S(10)), tip, (sx0 - side * S(10), sy0 + S(150))], LZ_D, shade=True)
        if vela and side == 1:
            vx, vy = tip
            dr.rrect(vx - S(22), vy - S(120), vx + S(22), vy, S(6), (250, 244, 226))
            fl = S(40) * (1 + 0.15 * math.sin(t * 17))
            dr.poly([(vx - S(16), vy - S(120)), (vx, vy - S(120) - fl * 1.6), (vx + S(16), vy - S(120))], (255, 190, 60), nolin=True)
            dr.ell(vx, vy - S(132), S(9), S(16), (255, 246, 190), nolin=True)
    # cabeza (disco facial)
    hy = by - S(330)
    dr.ell(x, hy, S(250), S(210), LZ, shade=True)
    for sx in (-1, 1):   # orejas/penachos
        dr.poly([(x + sx * S(150), hy - S(150)), (x + sx * S(230), hy - S(290)), (x + sx * S(80), hy - S(190))], LZ_D)
    dr.ell(x - S(95), hy + S(10), S(120), S(130), LZ_B); dr.ell(x + S(95), hy + S(10), S(120), S(130), LZ_B)
    # ojos enormes amarillos con lentes
    for k, sx in enumerate((-1, 1)):
        ex, ey = x + sx * S(95), hy
        if (t % 3.3) < 0.12: dr.line([(ex - S(60), ey), (ex + S(60), ey)], (60, 40, 30), S(10))
        else:
            big = 1.15 if expr == "shock" else 1.0
            dr.ell(ex, ey, S(72) * big, S(72) * big, (255, 214, 50))
            px, py = ex + look[0] * S(20), ey + look[1] * S(20)
            dr.ell(px, py, S(34), S(34), (24, 16, 16)); dr.ell(px - S(12), py - S(12), S(11), S(11), (255, 255, 255), nolin=True)
        if expr in ("angry", "smug"):   # párpado
            dr.chord(ex, ey, S(76), S(76), 180, 360, LZ_B) if expr == "smug" else dr.poly([(ex - S(80), ey - S(80)), (ex + S(80), ey - S(80)), (ex + sx * -S(80), ey - S(20))], LZ_B)
        dr.line([(ex + S(92) * math.cos(math.radians(a)), ey + S(92) * math.sin(math.radians(a))) for a in range(0, 370, 15)], (60, 50, 60), S(10), nolin=True)
    dr.line([(x - S(10), hy - S(10)), (x + S(10), hy - S(10))], (60, 50, 60), S(10), nolin=True)
    # pico (se abre al hablar)
    m = clamp(mouth)
    dr.poly([(x - S(28), hy + S(70)), (x + S(28), hy + S(70)), (x, hy + S(130))], (240, 170, 50))
    if m > 0.08: dr.poly([(x - S(22), hy + S(110)), (x + S(22), hy + S(110)), (x, hy + S(120) + S(50) * m)], (220, 140, 40))
    # gorro de dormir azul con borla
    dr.poly([(x - S(210), hy - S(150)), (x + S(200), hy - S(170)), (x + S(260) + S(10) * math.sin(t * 2), hy - S(420)), (x + S(60), hy - S(300))], (70, 90, 170), shade=True)
    dr.rrect(x - S(220), hy - S(190), x + S(215), hy - S(130), S(26), (240, 240, 250))
    dr.ell(x + S(270) + S(10) * math.sin(t * 2), hy - S(430), S(40), S(40), (240, 240, 250))
    return dict(head=(x, hy))

def lente(dr, x, y, s, t, on=0.0):
    """Lente de Fresnel tipo colmena. (x, y) = base. Alto ≈ 700*s."""
    S = lambda v: v * s
    dr.rrect(x - S(240), y - S(60), x + S(240), y, S(10), (70, 70, 80), shade=True)
    glass = mezcla((150, 190, 200), (255, 240, 170), on)
    dr.poly([(x - S(200), y - S(60)), (x + S(200), y - S(60)), (x + S(230), y - S(380)), (x + S(200), y - S(700)), (x - S(200), y - S(700)), (x - S(230), y - S(380))], glass, shade=True)
    for k in range(9):   # anillos de prismas
        yy = y - S(90) - k * S(70)
        if abs(k - 4) == 0: continue
        dr.line([(x - S(215), yy), (x + S(215), yy)], mezcla((110, 150, 170), (255, 210, 120), on), S(10), nolin=True)
    for r in (170, 120, 70, 30):   # ojo de buey central
        dr.ell(x, y - S(380), S(r), S(r * 0.95), mezcla((170, 210, 220), (255, 250, 210), on) if r % 100 else mezcla((130, 170, 190), (255, 226, 140), on))
    dr.rrect(x - S(210), y - S(720), x + S(210), y - S(690), S(8), (70, 70, 80))
    return (x, y - S(380))

def cuarto_lampara(dr, t, noche_k=1.0):
    """Sala de la lámpara: ventanales con noche y estrellas, marcos de metal, piso de madera."""
    dr.rrect(-800, -800, 1900, 2800, 0, (16, 22, 52))
    for k in range(30):
        sx = (k * 263) % 1800 - 300; sy = 100 + (k * 157) % 1100
        dr.ell(sx, sy, 4 + k % 3, 4 + k % 3, (250, 250, 220), nolin=True)
    dr.ell(860, 420, 60, 60, (250, 246, 214), nolin=True)
    for k in range(-2, 7):
        xx = -100 + k * 260
        dr.rrect(xx - 14, -400, xx + 14, 1500, 4, (54, 58, 70))
    dr.rrect(-800, 1260, 1900, 1320, 0, (54, 58, 70))
    dr.rrect(-800, 1320, 1900, 2800, 0, (110, 74, 48))
    for k in range(8): dr.line([(-800, 1400 + k * 110), (1900, 1400 + k * 110)], (90, 60, 40), 6, nolin=True)

def escalera(dr, t, sube=0.0):
    """Interior del faro: pared curva de ladrillo + escalera de caracol que 'baja' al subir."""
    dr.rrect(-800, -800, 1900, 2800, 0, (150, 120, 100))
    off = (sube * 900) % 120
    for r in range(-10, 30):
        yy = -400 + r * 120 + off
        dr.line([(-800, yy), (1900, yy)], (120, 92, 76), 6, nolin=True)
        for c in range(-4, 12):
            xx = -300 + c * 220 + (110 if r % 2 else 0)
            dr.line([(xx, yy), (xx, yy + 120)], (120, 92, 76), 5, nolin=True)
    for k in range(2):   # ventanitas (rendijas) con noche
        wy = (300 + k * 900 + sube * 900) % 1800 - 200
        dr.rrect(800, wy, 880, wy + 260, 30, (20, 26, 60))
    off2 = (sube * 900) % 150
    for j in range(-2, 16):   # escalones en diagonal
        sx = -200 + j * 110; sy = 2300 - j * 150 + off2
        dr.poly([(sx, sy), (sx + 260, sy - 20), (sx + 260, sy + 40), (sx, sy + 60)], (170, 166, 160), shade=True)
        dr.poly([(sx, sy + 60), (sx + 260, sy + 40), (sx + 260, sy + 130), (sx, sy + 150)], (96, 90, 90))
    dr.line([(-300, 2000 + off2 * 0), (1500, 200)], (60, 50, 50), 14)   # pasamanos

@personaje
def barco(dr, x, y, s, t, cap=False, mouth=0.0):
    """Barco de rescate. (x, y) = línea de flotación al centro. Largo ≈ 1400*s."""
    S = lambda v: v * s
    dr.poly([(x - S(700), y - S(260)), (x + S(620), y - S(260)), (x + S(760), y - S(380)), (x + S(560), y), (x - S(640), y)], (180, 40, 46), shade=True)
    dr.poly([(x - S(700), y - S(260)), (x + S(620), y - S(260)), (x + S(700), y - S(330)), (x - S(690), y - S(330))], (40, 44, 60))
    dr.rrect(x - S(640), y - S(120), x + S(600), y - S(80), 0, TURQ)
    for k in range(7): dr.ell(x - S(500) + k * S(160), y - S(190), S(26), S(26), (220, 236, 250))
    dr.rrect(x - S(420), y - S(560), x + S(180), y - S(330), S(20), (244, 244, 240), shade=True)
    dr.rrect(x - S(320), y - S(720), x + S(80), y - S(560), S(16), (244, 244, 240), shade=True)
    for k in range(4): dr.rrect(x - S(300) + k * S(95), y - S(690), x - S(220) + k * S(95), y - S(610), S(8), (40, 60, 100) if not cap or k != 2 else (250, 230, 160))
    for k in range(6): dr.rrect(x - S(390) + k * S(95), y - S(500), x - S(320) + k * S(95), y - S(430), S(8), (60, 80, 120))
    dr.rrect(x + S(220), y - S(760), x + S(340), y - S(330), S(10), (230, 200, 60), shade=True)
    dr.rrect(x + S(220), y - S(700), x + S(340), y - S(650), 0, (30, 30, 40))
    if cap:   # capitán asomado en la ventana del puente
        cx, cy = x - S(300) + 2 * S(95) + S(40), y - S(650)
        dr.ell(cx, cy, S(36), S(36), SKIN)
        dr.ell(cx, cy + S(26), S(34), S(20), (245, 245, 245))
        dr.rrect(cx - S(40), cy - S(52), cx + S(40), cy - S(26), S(8), (250, 250, 250))
    return dict(head=(x - S(80), y - S(650)))

def capitan_cara(dr, x, y, s, t, mouth=0.0):
    """Primer plano del capitán de rescate (gorra blanca con ancla, barba blanca, pipa no)."""
    S = lambda v: v * s
    dr.rrect(x - S(330), y + S(220), x + S(330), y + S(900), S(80), (30, 40, 80), shade=True)
    for k in range(3): dr.ell(x - S(60) + k * S(60), y + S(400) + k * S(110), S(16), S(16), (230, 200, 80))
    dr.ell(x, y, S(230), S(250), SKIN, shade=True)
    dr.ell(x, y + S(150), S(220), S(150), (245, 245, 245))
    m = clamp(mouth)
    dr.ell(x, y + S(110), S(70), S(14 + 50 * m), (120, 40, 50))
    for sx in (-1, 1): dr.ell(x + sx * S(70), y + S(80), S(80), S(32), (250, 250, 250))
    for sx in (-1, 1):
        dr.ell(x + sx * S(85), y - S(40), S(34), S(38), (255, 255, 255))
        dr.ell(x + sx * S(85), y - S(36), S(16), S(20), (30, 30, 40))
        dr.line([(x + sx * S(40), y - S(100)), (x + sx * S(130), y - S(92))], (230, 230, 230), S(18))
    dr.ell(x, y + S(10), S(34), S(28), (230, 150, 120))
    dr.poly([(x - S(260), y - S(140)), (x + S(260), y - S(140)), (x + S(220), y - S(300)), (x - S(220), y - S(300))], (250, 250, 250), shade=True)
    dr.rrect(x - S(270), y - S(160), x + S(270), y - S(110), S(10), (20, 26, 50))
    dr.rrect(x - S(240), y - S(200), x + S(240), y - S(160), 0, TURQ)

# niebla: campo suave precalculado
_NB = cv2.GaussianBlur(np.random.default_rng(5).random((H // 4, W // 2)).astype(np.float32), (0, 0), 18)
_NB = (_NB - _NB.min()) / (_NB.max() - _NB.min() + 1e-6)
def niebla(f, t, a=0.8, col=(196, 204, 214)):
    sh = int(t * 40) % (W // 2)
    n = np.roll(_NB, sh, axis=1)
    n = cv2.resize(n, (W, H))[..., None]
    yy = (np.arange(H, dtype=np.float32) / H)[:, None, None]
    k = np.clip(a * (0.55 + 0.6 * n) * (0.6 + 0.5 * yy), 0, 0.95)
    return f * (1 - k) + np.array(col, np.float32) * k

# ------------------------------------------------------------ insignias
def badge(img, T):
    d = ImageDraw.Draw(img)
    f = font(36)
    d.rounded_rectangle([36, 110, 36 + f.getlength("LA RULETA DE NICO") + 44, 170], radius=16, fill=(230, 40, 50), outline=INK, width=5)
    d.text((58, 140), "LA RULETA DE NICO", font=f, fill=(255, 255, 255), anchor="lm")
    txt = "CAPÍTULO 3/3 · FINAL"
    x1 = W - 36; x0 = x1 - f.getlength(txt) - 44
    d.rounded_rectangle([x0, 110, x1, 170], radius=16, fill=(255, 214, 10), outline=INK, width=5)
    d.text((x0 + 22, 140), txt, font=f, fill=INK, anchor="lm")
    f2 = font(30); t2 = "¡NÁUFRAGO!"
    d.rounded_rectangle([36, 182, 36 + f2.getlength(t2) + 40, 230], radius=14, fill=(90, 190, 230), outline=INK, width=4)
    d.text((56, 206), t2, font=f2, fill=INK, anchor="lm")
    if T >= STARTS[23]: return
    noche = T < STARTS[18]
    f3 = font(34); t3 = "DÍA 2 DE 3  · NOCHE" if noche else "DÍA 3 DE 3"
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

SHOTS = []
def shot(fn): SHOTS.append(fn); return fn
def tl(k, frac): return LEAD + len(VOZ[k]) / SR * frac
NA = "naufrago"

# ------------------------------------------------------------ planos
@shot
def s01(t, D, T):    # ANTES EN… faro en las rocas, de noche, con los ojos
    u = t / D
    cam = Cam(540, lerp(1300, 1000, ease(u)), 1.0)
    dr = D_(cam); cielo_mar(dr, t, 1700, "noche")
    rocas(dr, 540, 1800, 1.0, t)
    faro(dr, 540, 1640, 1.15, t, ojos=1.0)
    for k in range(3): delfin(dr, 150 + k * 140, 1900 + 20 * math.sin(t * 3 + k), 0.25, t, face=1, tilt=20)
    nico(dr, 330, 1800, 0.25, t, traje=NA, arms=(30, 30), elbows=(40, 40), expr="worried", look=(0.5, -1))
    pinzas(dr, 760, 1800, 0.15, t, face=-1, expr="shock")
    f = tinta(dr); f = noche(f, 0.62)
    X, Y = cam.p(540, 1640 - 1150 - 120 * 1.15); add_glow(f, X, Y, 140, (255, 230, 60), 0.5)
    img = acabado(f, T)
    a = np.asarray(img).astype(np.float32); g = a.mean(axis=2, keepdims=True)
    img = Image.fromarray(np.clip(g * 0.55 + a * 0.45, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    d.polygon([(0, 300), (W, 260), (W, 420), (0, 460)], fill=(230, 40, 50), outline=INK, width=8)
    d.text((540, 360), "ANTES EN LA RULETA…", font=font(70), fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=INK)
    return img, 0

@shot
def s02(t, D, T):    # Nico eligió la 1: subir al faro
    cam = Cam(540, 1000, 1.0)
    dr = D_(cam, bg=(20, 30, 70))
    for k in range(18):
        a = k * math.pi / 9 + t * 0.4
        dr.poly([(540, 1150), (540 + math.cos(a) * 2000, 1150 + math.sin(a) * 2000), (540 + math.cos(a + 0.17) * 2000, 1150 + math.sin(a + 0.17) * 2000)], (30, 46, 96))
    k2 = eob(t / 0.3)
    faro(dr, 780, 1700, 0.75 * k2 + 0.01, t, ojos=1.0)
    nico(dr, 380, 1700, 0.5, t, traje=NA, arms=(150, 30), elbows=(20, 10), expr="happy", look=(0.6, -0.6))
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    r = 120 * (1 + 0.06 * math.sin(t * 8))
    d.ellipse([540 - r, 520 - r, 540 + r, 520 + r], fill=(255, 214, 10), outline=INK, width=12)
    d.text((540, 520), "1", font=font(int(180 * r / 120)), fill=INK, anchor="mm")
    if t > tl(1, 0.5):
        d.rounded_rectangle([140, 690, 940, 800], radius=30, fill=(255, 255, 255), outline=INK, width=8)
        d.text((540, 745), "SUBIR AL FARO", font=font(64), fill=INK, anchor="mm")
    return img, 0

@shot
def s03(t, D, T):    # escalera de caracol: 198… 199… ¡200!
    u = t / D
    cam = Cam(540, 1150, 1.25)
    dr = D_(cam); escalera(dr, t, u * 2)
    bob = abs(math.sin(t * 7)) * 30
    r = nico(dr, 520, 1720 - bob, 0.6, t, traje=NA, arms=(40 + 30 * math.sin(t * 7), 60 - 30 * math.sin(t * 7)), elbows=(50, 50),
             expr="happy" if u > 0.8 else "nervous", mouth=boca(2, t), look=(0.4, -0.5), sweat=u < 0.8)
    hx, hy = r["top"]
    pinzas(dr, hx - 20, hy + 30, 0.24, t, face=1, expr="smug")
    f = tinta(dr); f = noche(f, 0.85, (1.05, 0.95, 0.9)); img = acabado(f, T); d = ImageDraw.Draw(img)
    n = 198 if u < 0.33 else (199 if u < 0.66 else 200)
    col = (255, 214, 10) if n == 200 else (255, 255, 255)
    d.rounded_rectangle([300, 300, 780, 470], radius=40, fill=(30, 36, 70), outline=INK, width=8)
    d.text((540, 385), f"{n}/200", font=font(110), fill=col, anchor="mm", stroke_width=6, stroke_fill=INK)
    if n == 200: burst(img, "¡CIMA!", 820, 560, 100, t - 0.7 * D, col=(110, 230, 110), ang=8)
    return img, 0

@shot
def s04(t, D, T):    # Pinzas en la cabeza de Nico: ni sudé
    cam = Cam(540, 1330, 1.6)
    dr = D_(cam); escalera(dr, 2, 0.4)
    r = nico(dr, 540, 1900, 0.62, t, traje=NA, arms=(20, 20), elbows=(0, 0), expr="nervous", mouth=0.2 * abs(math.sin(t * 9)), look=(0, -0.8), sweat=True)
    hx, hy = r["top"]
    pinzas(dr, hx - 30, hy + 40, 0.28, t, face=1, mouth=boca(3, t), expr="smug", claw=0.5 + 0.3 * math.sin(t * 4), look=(0.5, 0.3))
    f = tinta(dr); f = noche(f, 0.88, (1.05, 0.95, 0.9)); img = acabado(f, T)
    if t > tl(3, 0.6): burst(img, "¡NI SUDÉ!", 540, 480, 100, t - tl(3, 0.6), col=(255, 150, 110), ang=-6)
    return img, 0

@shot
def s05(t, D, T):    # revelación: la lechuza con lentes y gorro de dormir
    u = t / D
    cam = Cam(540, lerp(1000, 950, ease(u)), lerp(1.0, 1.1, ease(u)))
    dr = D_(cam); cuarto_lampara(dr, t)
    lente(dr, 820, 1500, 0.85, t)
    lechuza(dr, 400, 1560, 0.95, t, expr="shock" if u < 0.4 else "happy", wing=0.3, look=(0.5, 0.3))
    nico(dr, 960, 1700, 0.36, t, traje=NA, arms=(70, 70), elbows=(80, 80), expr="shock", look=(-1, 0))
    f = tinta(dr); f = noche(f, 0.8); img = acabado(f, T)
    if u > 0.35: tarjeta_nombre(img, t - 0.35 * D, "DOÑA LECHUZA", "farera · 100 años sin visitas", col=(150, 110, 70))
    return img, 0

@shot
def s06(t, D, T):    # Lechuza: ¿Quién anda en mi faro?
    cam = Cam(540, 860, 1.6)
    dr = D_(cam); cuarto_lampara(dr, t)
    lechuza(dr, 540, 1700, 1.05, t, mouth=boca(5, t), expr="angry", wing=0.6 + 0.3 * math.sin(t * 5), wing_l=0.2, look=(0.4, 0.2))
    f = tinta(dr); f = noche(f, 0.85); img = acabado(f, T)
    if t > tl(5, 0.55): burst(img, "¡100 AÑOS!", 540, 400, 110, t - tl(5, 0.55), col=(255, 222, 40), ang=-5)
    return img, 0

@shot
def s07(t, D, T):    # Nico: ¡Señora, pasa un barco!
    cam = Cam(540, 1080, 1.7)
    dr = D_(cam); cuarto_lampara(dr, t)
    nico(dr, 540, 1680, 0.62, t, traje=NA, arms=(120, 120), elbows=(70, 70), expr="worried", mouth=boca(6, t), look=(-0.4, -0.2))
    f = tinta(dr); f = noche(f, 0.88); img = acabado(f, T)
    if t > tl(6, 0.35): burst(img, "¡UN BARCO!", 540, 470, 110, t - tl(6, 0.35), col=(120, 220, 255), ang=-6)
    return img, 0

@shot
def s08(t, D, T):    # Lechuza: lámpara rota, solo una velita
    cam = Cam(560, 1000, 1.35)
    dr = D_(cam); cuarto_lampara(dr, t)
    dr.rrect(140, 1250, 420, 1300, 10, (70, 70, 80))
    for k in range(5): dr.poly([(170 + k * 50, 1250), (190 + k * 50, 1190 - 20 * (k % 2)), (210 + k * 50, 1250)], (200, 214, 230))   # vidrios rotos
    lechuza(dr, 640, 1640, 0.95, t, mouth=boca(7, t), expr="happy", wing=0.55, look=(0.4, -0.3), vela=t > tl(7, 0.5))
    f = tinta(dr); f = noche(f, 0.8)
    if t > tl(7, 0.5): add_glow(f, *cam.p(640 + 0.95 * 200 + 0.95 * 260 * math.cos(math.radians(lerp(100, -20, 0.55))), 1640 - 0.95 * 330 - 0.95 * 90 + 0.95 * 260 * math.sin(math.radians(lerp(100, -20, 0.55))) + 0.95 * 40 - 0.95 * 150), 160, (255, 200, 100), 0.6)
    img = acabado(f, T)
    burst(img, "ROTA", 300, 700, 90, t - 0.2, col=(255, 90, 90), ang=-8)
    return img, 0

@shot
def s09(t, D, T):    # Nico: ¿Una velita? (incrédulo)
    cam = Cam(540, 1080, 1.8)
    dr = D_(cam); cuarto_lampara(dr, t)
    nico(dr, 540, 1680, 0.62, t, traje=NA, arms=(150, 30), elbows=(-30, 60), expr="shock", mouth=boca(8, t), look=(0.2, 0))
    f = tinta(dr); f = noche(f, 0.88); img = acabado(f, T)
    burst(img, "¿VELITA?", 540, 470, 130, t - 0.1, col=(255, 222, 40), ang=6)
    return img, 2 if t < 0.3 else 0

@shot
def s10(t, D, T):    # Lechuza señala el vidrio gigante
    u = t / D
    cam = Cam(600, 1050, lerp(1.1, 1.2, ease(u)))
    dr = D_(cam); cuarto_lampara(dr, t)
    lente(dr, 760, 1560, 1.15, t)
    lechuza(dr, 400, 1640, 0.8, t, mouth=boca(9, t), expr="smug", wing=0.9, wing_l=0.1, look=(1, -0.2))
    f = tinta(dr); f = noche(f, 0.85); img = acabado(f, T)
    if u > 0.5: burst(img, "¿?", 820, 520, 130, t - 0.5 * D, col=(120, 220, 255), ang=-6)
    return img, 0

@shot
def s11(t, D, T):    # DATO REAL: llama sola 97 % perdido vs lente de Fresnel > 30 km
    cam = Cam(540, 1000, 1.0)
    dr = D_(cam, bg=(16, 22, 52))
    for k in range(18):
        a = k * math.pi / 9 + t * 0.3
        dr.poly([(540, 1150), (540 + math.cos(a) * 2000, 1150 + math.sin(a) * 2000), (540 + math.cos(a + 0.17) * 2000, 1150 + math.sin(a + 0.17) * 2000)], (24, 34, 74))
    second = t > tl(10, 0.42)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    d.polygon([(0, 290), (W, 240), (W, 400), (0, 450)], fill=(255, 214, 10), outline=INK, width=8)
    d.text((540, 345), "DATO REAL", font=font(76), fill=INK, anchor="mm")
    # panel 1: llama sola con rayos que se escapan
    cx, cy = 270 if second else 540, 760
    for k in range(16):
        a = k * math.pi / 8 + t * 0.5; L = 120 + 40 * math.sin(t * 6 + k)
        d.line([(cx + math.cos(a) * 60, cy + math.sin(a) * 60), (cx + math.cos(a) * (60 + L), cy + math.sin(a) * (60 + L))], fill=(255, 200, 90), width=6)
    d.polygon([(cx - 26, cy + 40), (cx, cy - 60), (cx + 26, cy + 40)], fill=(255, 170, 50), outline=INK)
    d.rectangle([cx - 22, cy + 40, cx + 22, cy + 120], fill=(250, 244, 226), outline=INK, width=4)
    d.rounded_rectangle([cx - 200, cy + 170, cx + 200, cy + 260], radius=24, fill=(230, 40, 50), outline=INK, width=6)
    d.text((cx, cy + 215), "PIERDE 97 %", font=font(50), fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=INK)
    if second:
        kx, ky = 760, 760
        k = eob((t - tl(10, 0.42)) / 0.3)
        d.rounded_rectangle([kx - 90, ky - 160, kx + 90, ky + 160], radius=30, fill=(255, 236, 160), outline=INK, width=6)
        for j in range(5): d.line([(kx - 80, ky - 120 + j * 60), (kx + 80, ky - 120 + j * 60)], fill=(220, 180, 90), width=6)
        d.ellipse([kx - 50, ky - 50, kx + 50, ky + 50], fill=(255, 250, 210), outline=INK, width=5)
        d.polygon([(kx + 80, ky - 40), (W, ky - 140 * k), (W, ky + 140 * k), (kx + 80, ky + 40)], fill=(255, 240, 150))
        d.rounded_rectangle([kx - 210, ky + 170, kx + 260, ky + 260], radius=24, fill=(40, 170, 90), outline=INK, width=6)
        d.text((kx + 25, ky + 215), "FRESNEL · 1822", font=font(46), fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=INK)
        if t > tl(10, 0.8):
            d.rounded_rectangle([240, 1110, 840, 1250], radius=36, fill=(255, 255, 255), outline=INK, width=8)
            d.text((540, 1180), "+30 KM", font=font(100), fill=INK, anchor="mm")
    return img, 0

@shot
def s12(t, D, T):    # Nico: ¡lupa gigante! (cara agrandada detrás del lente)
    cam = Cam(540, 1200, 1.5)
    dr = D_(cam); cuarto_lampara(dr, t)
    nico(dr, 540, 1700, 0.62, t, traje=NA, arms=(165, 165), elbows=(0, 0), expr="happy_eyes", mouth=boca(11, t), look=(0, -0.2))
    f = tinta(dr); f = noche(f, 0.9); img = acabado(f, T)
    # "lupa": círculo que agranda el centro
    cx, cy, r = 540, 1150, 230
    box = (cx - r // 2, cy - r // 2, cx + r // 2, cy + r // 2)
    zoom = img.crop(box).resize((2 * r, 2 * r), Image.BICUBIC)
    m = Image.new("L", (2 * r, 2 * r), 0); ImageDraw.Draw(m).ellipse([0, 0, 2 * r, 2 * r], fill=255)
    if t > 0.3:
        img.paste(zoom, (cx - r, cy - r), m)
        d = ImageDraw.Draw(img)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(240, 200, 80), width=22)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=6)
        d.line([(cx + 180, cy + 180), (cx + 330, cy + 330)], fill=(120, 80, 50), width=40)
    return img, 0

@shot
def s13(t, D, T):    # encienden la vela → el faro brilla; luego la ruleta gira
    show_r = t > tl(12, 0.5)
    if not show_r:
        u = t / tl(12, 0.5); on = ease((u - 0.25) / 0.4)
        cam = Cam(540, 1150, 0.95)
        dr = D_(cam); cielo_mar(dr, t, 1700, "noche")
        rocas(dr, 540, 1800, 1.0, t)
        top = faro(dr, 540, 1640, 1.15, t, luz=on > 0.5)
        f = tinta(dr); f = noche(f, 0.65)
        X, Y = cam.p(*top)
        if on > 0:
            ang = t * 1.6
            ex = X + math.cos(ang) * 1400
            add_glow(f, X, Y, 260 * on, (255, 236, 150), 0.8 * on)
            img = acabado(f, T); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
            dl.polygon([(X, Y), (ex, Y - 260 * on), (ex, Y + 260 * on)], fill=(255, 240, 170, int(110 * on)))
            img = Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB")
            if on > 0.6: burst(img, "¡LUZ!", 540, 1300, 120, t - 0.6 * tl(12, 0.5), col=(255, 222, 40), ang=-6)
        else: img = acabado(f, T)
        return img, 0
    stop = T > STARTS[RK] + tl(RK, 0.95)
    cam = Cam(540, 930, lerp(1.0, 1.12, ease(t / D)))
    dr = D_(cam); escenario_ruleta(dr, t); ruleta(dr, 540, 1080, 300, ang_ruleta(T), t, glow_seg=SEG_ENC if stop else None)
    f = tinta(dr)
    for x in (300, 780): add_cono(f, x, -50, 1700, 60, 520, (255, 236, 180), 0.3)
    if stop: add_glow(f, 540, 760, 260, (255, 255, 255), 0.5)
    img = acabado(f, T)
    if stop: burst(img, "¡NIEBLA!", 780, 1460, 110, t - tl(RK, 0.95), col=(220, 230, 240), ang=-5)
    return img, (2 * math.sin(T * 40) if not stop else 6 * math.exp(-(t - tl(RK, 0.95)) * 5))

@shot
def s14(t, D, T):    # ¡NIEBLA! tapa el mar, el haz se pierde
    u = t / D
    cam = Cam(540, 1150, lerp(0.95, 1.05, u))
    dr = D_(cam); cielo_mar(dr, t, 1700, "noche")
    rocas(dr, 540, 1800, 1.0, t)
    top = faro(dr, 540, 1640, 1.15, t, luz=True)
    f = tinta(dr); f = noche(f, 0.65)
    X, Y = cam.p(*top); add_glow(f, X, Y, 220, (255, 236, 150), 0.7)
    f = niebla(f, t, lerp(0.35, 0.9, ease(u / 0.5)))
    img = acabado(f, T)
    burst(img, "¡NIEBLA!", 540, 500, 150, t - 0.05, col=(230, 236, 244), ang=-6)
    return img, 0

@shot
def s15(t, D, T):    # Pinzas sarcástico en la niebla
    cam = Cam(560, 1420, 1.6)
    dr = D_(cam); cuarto_lampara(dr, t)
    dr.rrect(-800, 1900, 1900, 2800, 0, (60, 60, 70))
    pinzas(dr, 560, 1940, 0.8, t, mouth=boca(14, t), face=-1, expr="smug", claw=0.3, look=(-0.6, 0))
    f = tinta(dr); f = noche(f, 0.85); f = niebla(f, t, 0.45); img = acabado(f, T)
    if t > tl(14, 0.6): burst(img, "¿NARIZ?", 560, 520, 120, t - tl(14, 0.6), col=(255, 150, 110), ang=6)
    return img, 0

@shot
def s16(t, D, T):    # Nico: ¡que nos oiga! (idea)
    cam = Cam(540, 1080, 1.7)
    dr = D_(cam); cuarto_lampara(dr, t)
    nico(dr, 540, 1680, 0.62, t, traje=NA, arms=(165, 40), elbows=(0, 40), expr="happy", mouth=boca(15, t), look=(0.2, -0.4))
    f = tinta(dr); f = noche(f, 0.9); f = niebla(f, t, 0.25); img = acabado(f, T); d = ImageDraw.Draw(img)
    k = eob(t / 0.3); r = 90 * k
    if r > 4:
        d.ellipse([780 - r, 420 - r, 780 + r, 420 + r], fill=(255, 236, 90), outline=INK, width=8)
        d.rectangle([780 - r * 0.4, 420 + r * 0.8, 780 + r * 0.4, 420 + r * 1.3], fill=(170, 170, 180), outline=INK, width=6)
    if t > tl(15, 0.45): burst(img, "¡RUIDO!", 400, 470, 120, t - tl(15, 0.45), col=(255, 222, 40), ang=-6)
    return img, 0

@shot
def s17(t, D, T):    # lechuza ulula, Pinzas golpea la lata, delfines chillan
    u = t / D
    cam = Cam(540, 1100, 1.0)
    dr = D_(cam); cielo_mar(dr, t, 1500, "noche", astro=False)
    dr.rrect(-800, 1280, 1900, 1330, 8, (60, 60, 70))   # baranda del balcón
    for k in range(14): dr.line([(-100 + k * 100, 1330), (-100 + k * 100, 1480)], (60, 60, 70), 10)
    dr.rrect(-800, 1480, 1900, 1520, 8, (60, 60, 70))
    lechuza(dr, 300, 1280, 0.55, t, mouth=0.8 * abs(math.sin(t * 6)), expr="happy", wing=0.8 + 0.2 * math.sin(t * 9), wing_l=0.8 + 0.2 * math.sin(t * 9 + 1))
    hit = abs(math.sin(t * 8))
    lata(dr, 760, 1280, 0.8)
    pinzas(dr, 700, 1300 - 200, 0.3, t, face=1, expr="angry", claw=hit)
    for k in range(3):
        j = ((t / 1.2) + k * 0.33) % 1
        delfin(dr, 200 + k * 330, 1900 - 320 * math.sin(math.pi * j), 0.32, t, face=1 if k % 2 else -1, mouth=0.8, tilt=30 * math.cos(math.pi * j))
    agua_frente(dr, 1900, t, (18, 34, 74), 16)
    f = tinta(dr); f = noche(f, 0.8); f = niebla(f, t, 0.4); img = acabado(f, T)
    burst(img, "¡UUH UUH!", 300, 520, 90, t - 0.05, col=(255, 222, 40), ang=-8)
    if u > 0.3: burst(img, "¡CLANG!", 800, 680, 110, t - 0.3 * D, col=(220, 230, 240), ang=8)
    if u > 0.65: burst(img, "¡IIIIH!", 540, 1440, 100, t - 0.65 * D, col=(120, 220, 255), ang=-4)
    return img, (3 * hit if u > 0.3 else 0)

@shot
def s18(t, D, T):    # el barco sale de la niebla → capitán
    u = t / D
    if u < 0.4:
        k = ease(u / 0.4)
        cam = Cam(540, 1300, 1.0)
        dr = D_(cam); cielo_mar(dr, t, 1300, "noche", astro=False)
        barco(dr, lerp(1500, 700, k), 1700, 0.8, t, cap=True)
        agua_frente(dr, 1700, t, (18, 34, 74), 20)
        f = tinta(dr); f = noche(f, 0.75); f = niebla(f, t, lerp(0.85, 0.5, k)); img = acabado(f, T)
        burst(img, "¡FUUUUM!", 540, 500, 110, t - 0.1, col=(255, 222, 40), ang=-6)
        return img, 1
    cam = Cam(540, 1100, 1.0)
    dr = D_(cam, bg=(30, 40, 70)); cielo_mar(dr, t, 1250, "noche", astro=False)
    barco(dr, 540, 2400, 1.5, t)
    capitan_cara(dr, 540, 1000, 1.0, t, mouth=boca(17, t))
    f = tinta(dr); f = noche(f, 0.85); f = niebla(f, t, 0.3); img = acabado(f, T)
    if t > tl(17, 0.6): burst(img, "¡A BABOR!", 540, 470, 120, t - tl(17, 0.6), col=(255, 222, 40), ang=-6)
    return img, 0

@shot
def s19(t, D, T):    # DÍA 3: el barco llega a la isla de día
    u = t / D
    cam = Cam(540, 1150, lerp(0.85, 0.95, ease(u)))
    dr = D_(cam); cielo_mar(dr, t, 1400, "dia")
    rocas(dr, 300, 1560, 0.7, t)
    faro(dr, 260, 1440, 0.6, t)
    barco(dr, 760, 1720, 0.55, t)
    nico(dr, 650, 1720 - 0.55 * 330, 0.22, t, traje=NA, arms=(165, 165), elbows=(0, 0), expr="happy", look=(-0.5, -0.5))
    agua_frente(dr, 1720, t, (40, 120, 170), 16)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    d.polygon([(0, 290), (W, 250), (W, 400), (0, 440)], fill=(255, 190, 70), outline=INK, width=8)
    d.text((540, 345), "DÍA 3 DE 3", font=font(84), fill=INK, anchor="mm")
    if u > 0.55: burst(img, "¡A SALVO!", 540, 560, 120, t - 0.55 * D, col=(110, 230, 110), ang=-6)
    return img, 0

@shot
def s20(t, D, T):    # Nico en la cubierta: ¡el barco tiene bufé!
    cam = Cam(540, 1080, 1.6)
    dr = D_(cam); cielo_mar(dr, t, 1300, "dia", astro=False)
    dr.rrect(-800, 1500, 1900, 2800, 0, (200, 200, 196))
    dr.rrect(-800, 1460, 1900, 1500, 6, (180, 40, 46))
    for k in range(3):   # mesa del bufé detrás
        dr.ell(880 + k * 0, 1420, 120, 30, (250, 250, 250))
    dr.ell(860, 1370, 60, 40, (240, 180, 80)); dr.ell(920, 1380, 40, 30, (230, 80, 80))
    nico(dr, 520, 1700, 0.62, t, traje=NA, arms=(130, 30), elbows=(-10, 40), expr="happy", mouth=boca(19, t), look=(-0.4, 0))
    f = tinta(dr); img = acabado(f, T)
    if t > tl(19, 0.55): burst(img, "¡BUFÉ!", 540, 470, 140, t - tl(19, 0.55), col=(255, 222, 40), ang=-6)
    return img, 0

@shot
def s21(t, D, T):    # Lechuza se queda: ahora tengo visitas (delfines y gaviota)
    cam = Cam(540, 1050, 1.15)
    dr = D_(cam); cielo_mar(dr, t, 1500, "dia", astro=False)
    dr.rrect(-800, 1500, 1900, 1550, 8, (60, 60, 70))
    for k in range(14): dr.line([(-100 + k * 100, 1550), (-100 + k * 100, 1720)], (60, 60, 70), 10)
    lechuza(dr, 440, 1500, 0.85, t, mouth=boca(20, t), expr="happy", wing=0.9 + 0.1 * math.sin(t * 6), look=(0.6, 0.2))
    delfin(dr, 860, 1950 + 20 * math.sin(t * 4), 0.4, t, face=-1, tilt=40, mouth=0.6)
    agua_frente(dr, 1980, t, (40, 120, 170), 16)
    f = tinta(dr); img = acabado(f, T)
    if t > tl(20, 0.6): burst(img, "¡VISITAS!", 760, 520, 110, t - tl(20, 0.6), col=(255, 150, 200), ang=6)
    return img, 0

@shot
def s22(t, D, T):    # el barco se aleja al atardecer → algo se mueve en el bolsillo
    u = t / D
    if u < 0.45:
        cam = Cam(540, 1200, 1.0)
        dr = D_(cam); cielo_mar(dr, t, 1350, "atardecer")
        faro(dr, 220, 1420, 0.35, t)
        barco(dr, lerp(560, 760, u), 1520, 0.35, t)
        f = tinta(dr); img = acabado(f, T)
        return img, 0
    cam = Cam(540, 1150, 1.7)
    dr = D_(cam); cielo_mar(dr, t, 1300, "atardecer", astro=False)
    r = nico(dr, 540, 1760, 0.66, t, traje=NA, arms=(20, 20), elbows=(10, 10), expr="worried", look=(0.3, 1))
    wig = 14 * math.sin(t * 25)
    px, py = 620, 1360
    dr.ell(px + wig, py, 70, 56, (236, 232, 222))
    f = tinta(dr); img = acabado(f, T)
    burst(img, "¿?", 760, 1080, 100, t - 0.5 * D, col=(255, 222, 40), ang=8)
    return img, (2 if u > 0.5 else 0)

@shot
def s23(t, D, T):    # Pinzas asoma del bolsillo con babero
    cam = Cam(540, 1000, 1.0)
    dr = D_(cam); cielo_mar(dr, t, 1300, "atardecer", astro=False)
    dr.rrect(-200, 1200, 1280, 2400, 60, (236, 232, 222), shade=True)   # camiseta gigante (primerísimo plano)
    dr.rrect(-200, 1500, 1280, 1560, 0, TURQ)
    p = pinzas(dr, 560, 1560 + 40 * (1 - eob(t / 0.4)), 0.95, t, mouth=boca(22, t), face=-1, expr="smug", claw=0.5, look=(-0.4, -0.3))
    dr.poly([(380, 1430), (700, 1430), (540, 1580)], (255, 255, 255))   # babero
    dr.rrect(-200, 1500, 1280, 2400, 0, (226, 222, 210))                # borde del bolsillo
    f = tinta(dr); img = acabado(f, T)
    if t > tl(22, 0.6): burst(img, "¡BUFÉ!", 540, 470, 130, t - tl(22, 0.6), col=(255, 150, 110), ang=-6)
    return img, 0

@shot
def s24(t, D, T):    # próxima serie: 1 MARTE / 2 TITANIC + comenta + portal
    cam = Cam(540, 1000, 1.12)
    dr = D_(cam); escenario_ruleta(dr, t)
    global SEG
    old = SEG; SEG = SEG_SERIE; ruleta(dr, 540, 1080, 260, -t * 90, t); SEG = old
    o = ease((t - D + 1.6) / 0.6)
    portal(dr, 540, 1200, 300, t, o)
    nico(dr, 200, 1900, 0.5, t, traje=NA, arms=(100, 170), elbows=(-20, 0), expr="happy")
    f = tinta(dr)
    for x in (300, 780): add_cono(f, x, -50, 1700, 60, 520, (255, 236, 180), 0.3)
    add_glow(f, 540, 1200, 400, (150, 120, 255), 0.5 * o)
    img = acabado(f, T); d = ImageDraw.Draw(img)
    d.text((540, 300), "PRÓXIMA SERIE", font=font(84), fill=(255, 222, 40), anchor="mm", stroke_width=12, stroke_fill=INK)
    o1 = t > tl(23, 0.25); o2 = t > tl(23, 0.38)
    for ok, x, n, nm, col in ((o1, 270, "1", "MARTE", (200, 80, 50)), (o2, 810, "2", "TITANIC", (40, 60, 110))):
        if not ok: continue
        p = 1 + 0.08 * math.sin(t * 8 + int(n) * 3); r = 90 * p
        d.ellipse([x - r, 470 - r, x + r, 470 + r], fill=(255, 214, 10), outline=INK, width=10)
        d.text((x, 470), n, font=font(120 * p), fill=INK, anchor="mm")
        d.rounded_rectangle([x - 190, 580, x + 190, 680], radius=26, fill=col, outline=INK, width=7)
        d.text((x, 630), nm, font=font(60), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=INK)
    if tl(23, 0.52) < t <= D - 2.6:
        d.text((540, 1440), "COMENTA 1 o 2", font=font(80), fill=(255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=INK)
    if t > D - 2.6:
        d.rounded_rectangle([150, 1380, 930, 1540], radius=36, fill=(255, 214, 10), outline=INK, width=8)
        d.text((540, 1435), "SERIE NUEVA", font=font(62), fill=INK, anchor="mm")
        d.text((540, 1500), "MAÑANA · 6 P. M.", font=font(44), fill=(200, 40, 50), anchor="mm")
    return img, 0
assert len(SHOTS) == len(VOZ), (len(SHOTS), len(VOZ))

# ------------------------------------------------------------ cuadro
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
    def ulular(s, g=0.2):
        for o in (0, 0.45):
            x = seg(0.35); f0 = 420 - 60 * x / 0.35
            add(s + o, g * np.sin(2 * np.pi * np.cumsum(f0) / sr) * np.sin(np.pi * x / 0.35))
    def clang(s, g=0.25):
        x = seg(0.5); add(s, g * np.exp(-x * 9) * (np.sin(2 * np.pi * 1180 * x) + 0.6 * np.sin(2 * np.pi * 1730 * x) + 0.4 * np.sin(2 * np.pi * 2610 * x)) / 2)
    def bocina(s, d=1.6, g=0.3):
        x = seg(d); env = np.clip(x / 0.1, 0, 1) * np.clip((d - x) / 0.3, 0, 1)
        add(s, g * env * (np.sin(2 * np.pi * 98 * x) + 0.6 * np.sin(2 * np.pi * 147 * x) + 0.3 * np.sin(2 * np.pi * 196 * x)) / 2)
    # recuerdo
    dron(S_[0], S_[1], 0.07); olas(S_[0], S_[2], 0.06); latido(S_[0], S_[1], 0.15)
    musica(S_[1], S_[2], 0.4)
    # escalera
    for k in range(int(DURS[2] / 0.3)):
        golpe(S_[2] + k * 0.3, 0.12)
    musica(S_[3], S_[5], 0.35, dark=True)
    golpe(S_[4] + 0.1, 0.5); zuup(S_[4] + 0.05, 0.6, 0.15, down=True)
    musica(S_[5], S_[10], 0.4)
    musica(S_[10], S_[12], 0.55)
    x = seg(1.5); add(S_[RK] + tl(RK, 0.3), 0.3 * np.exp(-x * 2) * (np.sin(2 * np.pi * 523 * x) + np.sin(2 * np.pi * 659 * x) + np.sin(2 * np.pi * 784 * x)) / 3)
    dron(S_[RK] + tl(RK, 0.45), S_[RK + 1], 0.09); latido(S_[RK] + tl(RK, 0.45), S_[RK] + tl(RK, 0.55), 0.25)
    # ruleta
    t0 = S_[RK] + tl(RK, 0.55); t1 = S_[RK] + tl(RK, 0.95)
    xr = seg(t1 - t0); add(t0, 0.06 * bp(150, 600)[:len(xr)] * (0.6 + 0.4 * np.sin(2 * np.pi * 18 * xr)))
    prev = int(ang_ruleta(t0) / 22.5)
    for k in range(int((t1 - t0) * FPS) + 2):
        T = t0 + k / FPS; a = ang_ruleta(T)
        if int(a / 22.5) != prev:
            prev = int(a / 22.5); xc = seg(0.03); add(T, 0.25 * np.exp(-xc * 200) * np.sin(2 * np.pi * 2500 * xc))
    x = seg(1.2); add(t1, 0.35 * np.exp(-x * 2.5) * (np.sin(2 * np.pi * 392 * x) + np.sin(2 * np.pi * 466 * x) + np.sin(2 * np.pi * 587 * x)) / 3)
    # niebla: suspenso
    olas(S_[13], S_[18], 0.06); dron(S_[13], S_[16], 0.1); musica(S_[13], S_[16], 0.3, dark=True)
    # el ruido
    for k in range(int(DURS[16] / 0.9)):
        ulular(S_[16] + k * 0.9, 0.15); clang(S_[16] + 0.3 + k * 0.45, 0.2); clang(S_[16] + 0.5 + k * 0.45, 0.15)
    for k in range(4):
        xs = seg(0.35); add(S_[16] + 1.0 + k * 0.8, 0.15 * np.sin(2 * np.pi * np.cumsum(2000 + 1500 * np.sin(xs * 40)) / SR) * np.exp(-xs * 6))
    bocina(S_[17] + 0.05, 1.8, 0.35)
    # rescate y final
    musica(S_[18], TOTAL, 0.8)
    x = seg(1.5); add(S_[18] + 0.1, 0.3 * np.exp(-x * 2) * (np.sin(2 * np.pi * 523 * x) + np.sin(2 * np.pi * 659 * x) + np.sin(2 * np.pi * 784 * x)) / 3)
    bocina(S_[21] + 0.1, 1.2, 0.2)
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
