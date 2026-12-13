#!/usr/bin/env python3
"""LA RULETA DE NICO · T8: ¡ATRAPADO EN MARTE! · Capítulo 2/3 (cueva de lava, Glup, come-metal). Base: cap. 1/3.
Pidieron MARTE en los comentarios → la ruleta cae en MARTE. Nico cruza el portal con traje de astronauta; gravedad 38 %
(salta casi 3 veces más alto, NASA/JPL); regla: 3 soles para llegar a la nave de regreso antes de que el oxígeno llegue a 0
(un sol = 24 h 39 min). Rovi (nuevo): robot explorador viejito y gruñón, 12 años tomándole fotos a piedras; la nave está a
300 km y Rovi va a ~4 cm/s (Curiosity: 0,1 mph). La ruleta cae en TORMENTA DE POLVO (2018: tormenta global, Opportunity no
despertó más). Dilema: 1 cueva de lava oscura con ruidos raros / 2 correr a saltos hacia la nave con 60 % de oxígeno."""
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
NOMBRE = {"C": ("NICO", TURQ), "R": ("ROVI", (226, 120, 50)), "G": ("GLUP", (110, 190, 60))}

CHUNKS = [
    [("Antes,", []), ("en La Ruleta", ["Ruleta"]), ("de Nico:", []), ("Nico cayó", []), ("en Marte,", ["Marte,"]), ("conoció a Rovi…", ["Rovi…"]), ("y llegó una", []), ("tormenta de polvo", ["tormenta"])],
    [("Nico eligió", []), ("la uno:", ["uno:"]), ("¡la cueva", ["cueva"]), ("de lava oscura!", ["lava"])],
    [("¡Rovi,", []), ("adentro,", ["adentro,"]), ("rápido!", ["rápido!"])],
    [("¡Mis ruedas", ["ruedas"]), ("no son", []), ("para cuevas,", ["cuevas,"]), ("muchacho!", [])],
    [("Adentro", []), ("todo es negro.", ["negro."]), ("Solo se ven", []), ("las lucecitas", ["lucecitas"]), ("de Rovi", [])],
    [("Dato real:", ["real:"]), ("en Marte", ["Marte"]), ("sí hay cuevas", ["cuevas"]), ("de lava.", ["lava."]), ("Una sonda", []), ("de la NASA", ["NASA"]), ("vio sus entradas", []), ("desde el espacio", ["espacio"]), ("en 2007", ["2007"])],
    [("Y los científicos", ["científicos"]), ("creen que podrían", []), ("ser refugios", ["refugios"]), ("para futuros", []), ("astronautas:", ["astronautas:"]), ("protegen de", []), ("la radiación", ["radiación"]), ("y del polvo", ["polvo"])],
    [("¿Ves, Rovi?", []), ("¡Elegí bien!", ["bien!"])],
    [("Entonces…", []), ("otra vez", []), ("el ruido raro", ["ruido", "raro"])],
    [("Rovi…", []), ("dime que", []), ("fuiste tú", ["tú"])],
    [("Yo no hago", []), ("ruidos raros,", ["raros,"]), ("muchacho.", []), ("Hago ruidos", []), ("elegantes", ["elegantes"])],
    [("La ruleta gira", ["ruleta"]), ("para ver", []), ("quién vive", ["vive"]), ("en la cueva…", ["cueva…"])],
    [("¡MARCIANOS!", ["¡MARCIANOS!"]), ("Bueno… uno.", ["uno."]), ("Del tamaño", []), ("de una papa", ["papa"])],
    [("¡Bip-bop!", ["¡Bip-bop!"]), ("¿Ustedes también", []), ("vienen a robarme", ["robarme"]), ("mis piedras?", ["piedras?"])],
    [("Es Glup,", ["Glup,"]), ("un marciano", ["marciano"]), ("que colecciona", []), ("piedras brillantes", ["brillantes"])],
    [("¡Doce años", ["Doce"]), ("fotografiando", []), ("piedras", ["piedras"]), ("y nadie me dijo", []), ("que aquí", []), ("vivía alguien!", ["alguien!"])],
    [("Salgo en", []), ("todas tus fotos.", ["fotos."]), ("Siempre", []), ("te saludo", ["saludo"])],
    [("Pero el oxígeno", ["oxígeno"]), ("ya va en 40 %", ["40", "%"])],
    [("Glup,", []), ("¿conoces un atajo", ["atajo"]), ("a la nave?", ["nave?"])],
    [("Este túnel", ["túnel"]), ("llega justo debajo", []), ("de la montaña…", ["montaña…"]), ("pero pasa por", []), ("el nido de", []), ("los come-metal", ["come-metal"])],
    [("¿Come-metal?", ["¿Come-metal?"]), ("¡Yo soy", []), ("90 % metal!", ["90", "%", "metal!"])],
    [("Y afuera", []), ("cae la noche.", ["noche."]), ("Dato real:", ["real:"]), ("la temperatura", []), ("promedio en Marte", ["Marte"]), ("es de 60 grados", ["60"]), ("bajo cero", ["cero"])],
    [("Tranquilo, Rovi.", []), ("No te voy", []), ("a dejar aquí", ["dejar"])],
    [("Uno:", ["Uno:"]), ("el túnel corto,", ["túnel"]), ("por el nido", []), ("de los come-metal.", ["come-metal."]), ("Dos:", ["Dos:"]), ("el camino largo", ["largo"]), ("por afuera,", []), ("en la noche helada,", ["helada,"]), ("con el oxígeno", []), ("al 40 %", ["40", "%"])],
    [("¿Qué haría Nico?", ["Nico?"]), ("Comenta", ["Comenta"]), ("uno o dos.", ["uno", "dos."]), ("En la próxima parte", []), ("verás si", []), ("elegiste bien", ["bien"])],
]
RK = 11
DURS[0] += 0.4; DURS[RK] += 2.4; DURS[12] += 0.4; DURS[23] += 1.0; DURS[24] += 1.8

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

# ------------------------------------------------------------ ruletas
SEG_SERIE = [("MARTE", (200, 80, 50)), ("TITANIC", (40, 60, 110)), ("???", (30, 26, 40)), ("ROBOT IA", (120, 90, 200)),
             ("SELVA", (60, 140, 70)), ("VOLCÁN", (230, 110, 40)), ("CASTILLO", (130, 120, 110)), ("ZOMBIS", (90, 120, 60))]
SEG_MARTE = [("CRÁTER", (150, 90, 60)), ("METEORITOS", (110, 90, 80)), ("TORMENTA", (200, 110, 50)), ("???", (30, 26, 40)),
             ("MARCIANOS", (80, 170, 90)), ("FRÍO -60°", (90, 150, 210)), ("VOLCÁN", (230, 110, 40)), ("CUEVA", (90, 60, 50))]
SEG = SEG_SERIE

def ang_spin(T, k, enc, f0=0.3, f1=0.92):
    t0, t1 = STARTS[k] + LEAD + len(VOZ[k]) / SR * f0, STARTS[k] + DURS[k] * f1
    final = -45 * enc - 360 * 4
    if T < t0: return 0.0
    u = clamp((T - t0) / (t1 - t0))
    return final * (1 - (1 - u) ** 3)
def spin_t(k, f0=0.3, f1=0.92): return STARTS[k] + LEAD + len(VOZ[k]) / SR * f0, STARTS[k] + DURS[k] * f1

def ruleta_con(dr, segs, *a, **kw):
    global SEG
    old = SEG; SEG = segs
    try: ruleta(dr, *a, **kw)
    finally: SEG = old

# ------------------------------------------------------------ MARTE: cielo, suelo, rocas
M_SKY = ((206, 140, 104), (244, 196, 150))
M_SUNSET = ((120, 104, 120), (120, 170, 214))   # los atardeceres en Marte son azules
M_GROUND = (196, 96, 52); M_GROUND_D = (150, 66, 36); M_ROCK = (124, 58, 38)

def marte(dr, t, hor=1250, modo="dia", seed=3, lunas=True):
    sk = M_SKY if modo == "dia" else M_SUNSET
    cielo_degradado(dr, -1500, hor + 40, sk[0], sk[1])
    if modo == "dia":
        dr.ell(860, hor - 640, 46, 46, (255, 244, 220), nolin=True)
    else:
        dr.ell(540, hor - 40, 70, 70, (200, 230, 255), nolin=True)
    if lunas:
        dr.ell(200, hor - 820, 22, 16, (180, 160, 150), nolin=True)
        dr.ell(360, hor - 900, 12, 10, (170, 150, 140), nolin=True)
    cols = [(214, 150, 112), (198, 120, 80), (178, 94, 58)] if modo == "dia" else [(140, 110, 120), (120, 84, 86), (100, 62, 58)]
    colinas_capas(dr, hor - 120, cols, t, seed=seed, amp=110)
    dr.rrect(-2000, hor + 60, 3000, 4000, 0, M_GROUND if modo == "dia" else (130, 70, 50))
    for k in range(30):   # piedritas y manchas del suelo
        x = (k * 173 + seed * 91) % 2400 - 600; y = hor + 120 + ((k * 97) % 23) / 23 * 1800
        r = 10 + (k % 5) * 8 * (0.6 + (y - hor) / 1800)
        dr.ell(x, y, r * 1.6, r, M_GROUND_D if modo == "dia" else (100, 54, 40), nolin=True)

@personaje
def roca(dr, x, y, s, col=M_ROCK):
    S = lambda v: v * s
    dr.poly([(x - S(300), y), (x - S(240), y - S(200)), (x - S(60), y - S(300)), (x + S(180), y - S(240)), (x + S(300), y)], col, shade=True)
    dr.poly([(x - S(60), y - S(300)), (x + S(180), y - S(240)), (x + S(300), y), (x + S(40), y)], mezcla(col, (40, 20, 20), 0.35))

def mezcla(a, b, k): return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))

def nave(dr, x, y, s, t, luz=True):
    """Nave de regreso (cohete) a lo lejos. (x, y) = base. Alto ≈ 700*s."""
    S = lambda v: v * s
    dr.poly([(x - S(90), y - S(120)), (x - S(170), y), (x - S(60), y - S(40))], (200, 50, 50))
    dr.poly([(x + S(90), y - S(120)), (x + S(170), y), (x + S(60), y - S(40))], (200, 50, 50))
    dr.rrect(x - S(90), y - S(560), x + S(90), y - S(20), S(40), (240, 240, 246), shade=True)
    dr.poly([(x - S(90), y - S(540)), (x, y - S(720)), (x + S(90), y - S(540))], (200, 50, 50), shade=True)
    dr.rrect(x - S(90), y - S(260), x + S(90), y - S(220), 0, TURQ)
    dr.ell(x, y - S(420), S(44), S(44), (120, 200, 240) if luz else (60, 80, 100))

def cueva(dr, x, y, s, t, ojos=True):
    S = lambda v: v * s
    dr.poly([(x - S(500), y), (x - S(420), y - S(380)), (x - S(150), y - S(560)), (x + S(200), y - S(540)), (x + S(450), y - S(340)), (x + S(520), y)], (150, 70, 42), shade=True)
    dr.chord(x, y, S(300), S(360), 180, 360, (20, 10, 14))
    if ojos and (t % 2.4) > 0.15:
        for dx in (-50, 50): dr.ell(x + S(dx) + S(60), y - S(160), S(22), S(14), (255, 220, 60), nolin=True)

# ------------------------------------------------------------ ROVI (robot explorador viejito y gruñón)
RV = (232, 230, 222); RV_D = (150, 150, 156); RV_M = (90, 90, 100)
@personaje
def rovi(dr, x, y, s, t, mouth=0.0, expr="happy", look=(0, 0), face=1, cuello=1.0, brazo=0.0, flash=False, mov=0.0):
    """(x, y) = ruedas en el suelo. Alto ≈ 900*s (con el mástil). face = hacia dónde mira."""
    S = lambda v: v * s
    F = lambda dx: x + face * S(dx)
    # ruedas (6) con suspensión balancín
    wy = y - S(60)
    for k, dx in enumerate((-230, 0, 230)):
        wx = F(dx)
        dr.line([(wx, wy), (F(dx * 0.5), y - S(180))], RV_M, S(16))
        dr.ell(wx, wy, S(64), S(64), (60, 56, 60), shade=True)
        dr.ell(wx, wy, S(34), S(34), (150, 146, 150))
        a = mov * 3 + k
        dr.line([(wx, wy), (wx + math.cos(a) * S(30), wy + math.sin(a) * S(30))], (70, 70, 76), S(8), nolin=True)
    # cuerpo
    by = y - S(200)
    dr.rrect(F(-300) if face > 0 else F(300), by - S(190), F(300) if face > 0 else F(-300), by, S(24), RV, shade=True)
    x0, x1 = min(F(-300), F(300)), max(F(-300), F(300))
    dr.rrect(x0 + S(20), by - S(150), x1 - S(20), by - S(110), 0, (200, 110, 60))   # franja de polvo/óxido
    dr.rrect(x0 + S(40), by - S(90), x0 + S(120), by - S(30), S(10), TURQ)        # placa turquesa (homenaje a Nico)
    dr.text(F(80), by - S(60), "R-12", S(46), (60, 60, 70))
    # panel solar sucio atrás
    px = F(-240)
    dr.poly([(px - S(130), by - S(210)), (px + S(150), by - S(230)), (px + S(170), by - S(200)), (px - S(110), by - S(185))], (60, 80, 140))
    # brazo robótico
    ba = math.radians(lerp(30, -40, brazo))
    sx_, sy_ = F(290), by - S(120)
    ex_, ey_ = sx_ + face * math.cos(ba) * S(200), sy_ + math.sin(ba) * S(200)
    dr.line([(sx_, sy_), (ex_, ey_)], RV_M, S(22))
    dr.line([(ex_, ey_), (ex_ + face * S(110), ey_ + S(40) - S(140) * brazo)], RV_M, S(18))
    dr.ell(ex_ + face * S(110), ey_ + S(40) - S(140) * brazo, S(30), S(30), RV_D)
    # mástil y cabeza-cámara
    mx = F(150); top = by - S(190) - S(360) * cuello
    dr.line([(mx, by - S(190)), (mx, top + S(60))], RV_M, S(26))
    hx, hy = mx + face * S(30), top
    dr.rrect(hx - S(170), hy - S(90), hx + S(170), hy + S(90), S(30), RV, shade=True)
    # ojos = 2 lentes de cámara
    for k, dx in enumerate((-80, 80)):
        ex, ey = hx + S(dx), hy - S(5)
        dr.ell(ex, ey, S(58), S(58), (50, 50, 60))
        big = 1.25 if expr == "shock" else 1.0
        if (t % 3.7) < 0.1: dr.line([(ex - S(40), ey), (ex + S(40), ey)], (30, 200, 230), S(10))
        else:
            dr.ell(ex, ey, S(40) * big, S(40) * big, (30, 30, 40))
            px_, py_ = ex + (look[0] + face * 0.2) * S(12), ey + look[1] * S(12)
            dr.ell(px_, py_, S(20) * big, S(20) * big, (60, 220, 250) if not flash else (255, 255, 255))
            dr.ell(px_ - S(8), py_ - S(8), S(7), S(7), (255, 255, 255), nolin=True)
        # cejas de metal (expresión)
        inner = (dx > 0)
        ang = {"angry": 1, "smug": 0.4, "sad": -0.9, "shock": -0.5}.get(expr, -0.2)
        y_in, y_out = ey - S(78) + S(26) * ang, ey - S(78) - S(10) * ang
        a_, b_ = (ex - S(50), y_out if inner else y_in), (ex + S(50), y_in if inner else y_out)
        dr.line([a_, b_], (70, 70, 80), S(18))
    # rejilla-boca (luz con la voz)
    m = clamp(mouth)
    gy = hy + S(62)
    for j in range(5):
        h = S(6 + 26 * m * (0.5 + 0.5 * math.sin(j * 1.7 + t * 30)))
        dr.rrect(hx - S(60) + j * S(30) - S(8), gy - h / 2, hx - S(60) + j * S(30) + S(8), gy + h / 2, S(4), (60, 220, 250) if m > 0.05 else (90, 90, 100))
    # antena con lucecita
    dr.line([(hx - face * S(120), hy - S(90)), (hx - face * S(150), hy - S(200))], RV_M, S(8))
    dr.ell(hx - face * S(150), hy - S(205), S(16), S(16), (255, 80, 80) if int(t * 2) % 2 else (140, 40, 40), nolin=True)
    return dict(head=(hx, hy))

# ------------------------------------------------------------ efectos
_NB = cv2.GaussianBlur(np.random.default_rng(5).random((H // 4, W // 2)).astype(np.float32), (0, 0), 14)
_NB = (_NB - _NB.min()) / (_NB.max() - _NB.min() + 1e-6)
def polvo(f, t, a=0.6, col=(176, 92, 52)):
    sh = int(t * 160) % (W // 2)
    n = np.roll(_NB, -sh, axis=1)
    n = cv2.resize(n, (W, H))[..., None]
    yy = (np.arange(H, dtype=np.float32) / H)[:, None, None]
    k = np.clip(a * (0.45 + 0.7 * n) * (0.7 + 0.4 * yy), 0, 0.96)
    return f * (1 - k) + np.array(col, np.float32) * k

def particulas(img, t, n=60, col=(230, 150, 100), v=700):
    d = ImageDraw.Draw(img)
    for j in range(n):
        x = (j * 137 - t * v) % (W + 200) - 100; y = (j * 293 + t * 120) % H
        d.line([(x, y), (x + 30, y - 4)], fill=col, width=3)

def o2(T):
    return lerp(60, 40, clamp((T - STARTS[1]) / (STARTS[17] + 1.0 - STARTS[1])))

def nubes_cara(dr, *a, **k): pass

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
    f2 = font(30); t2 = "¡ATRAPADO EN MARTE!"
    d.rounded_rectangle([36, 182, 36 + f2.getlength(t2) + 40, 230], radius=14, fill=(214, 100, 50), outline=INK, width=4)
    d.text((56, 206), t2, font=f2, fill=(255, 255, 255), anchor="lm", stroke_width=3, stroke_fill=INK)
    if T < STARTS[1] or T >= STARTS[23]: return
    f3 = font(34); t3 = "SOL 1 DE 3" if T < STARTS[21] else "NOCHE 1 · -60 °C"
    x1 = W - 36; x0 = x1 - f3.getlength(t3) - 40
    d.rounded_rectangle([x0, 182, x1, 230], radius=14, fill=(255, 190, 70), outline=INK, width=4)
    d.text((x0 + 20, 206), t3, font=f3, fill=INK, anchor="lm")
    # barra de oxígeno
    v = o2(T); low = v < 50
    bx0, by0, bx1 = W - 336, 244, W - 36
    d.rounded_rectangle([bx0, by0, bx1, by0 + 44], radius=14, fill=(30, 36, 60), outline=INK, width=4)
    col = (230, 60, 60) if (low and int(T * 4) % 2) else ((255, 190, 60) if low else (90, 220, 240))
    d.rounded_rectangle([bx0 + 6, by0 + 6, bx0 + 6 + (bx1 - bx0 - 12) * v / 100, by0 + 38], radius=10, fill=col)
    d.text(((bx0 + bx1) / 2, by0 + 22), f"OXÍGENO {int(round(v))} %", font=font(28), fill=(255, 255, 255), anchor="mm", stroke_width=4, stroke_fill=INK)

SHOTS = []
def shot(fn): SHOTS.append(fn); return fn
def tl(k, frac): return LEAD + len(VOZ[k]) / SR * frac
AS = "astronauta"

def card_dato(d, y=300):
    d.polygon([(0, y - 10), (W, y - 60), (W, y + 100), (0, y + 150)], fill=(255, 214, 10), outline=INK, width=8)
    d.text((540, y + 45), "DATO REAL", font=font(76), fill=INK, anchor="mm")

# ------------------------------------------------------------ CUEVA DE LAVA (interior)
_YS, _XS = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32) * 4
def oscuro(f, luces, base=0.26, tint=(0.8, 0.85, 1.15)):
    """Oscurece el cuadro salvo alrededor de las luces [(x_px, y_px, r_px, fuerza)] (coords de pantalla)."""
    Lm = np.full((H // 4, W // 4), base, np.float32)
    for x, y, r, a in luces:
        Lm += a * np.exp(-((_XS - x) ** 2 + (_YS - y) ** 2) / (2 * r * r))
    Lm = np.clip(Lm, 0, 1.15)
    Lm = cv2.resize(Lm, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    sh = np.array(tint, np.float32) * (1 - Lm) + Lm   # las sombras se van a azul
    return np.clip(f * Lm * sh, 0, 255)

def cueva_int(dr, t, hor=1500, seed=2, cristales=True):
    dr.rrect(-2000, -2000, 3000, 4000, 0, (58, 30, 34))
    for j, col in enumerate(((74, 38, 40), (92, 48, 44), (110, 58, 48))):   # paredes en capas (tubo de lava)
        yb = hor - 900 + j * 260
        pts = [(-800, -400)] + [(-800 + i * 120, yb + 120 * math.sin(i * 1.3 + seed + j)) for i in range(25)] + [(2200, -400)]
        dr.poly(pts, col, nolin=j < 2)
    dr.chord(540, hor - 300, 700, 620, 180, 360, (36, 18, 24))   # boca del túnel al fondo
    dr.rrect(-2000, hor, 3000, 4000, 0, (96, 52, 42))
    for k in range(14):   # piedras del suelo
        x = (k * 211 + seed * 57) % 2200 - 500; y = hor + 80 + (k * 89 % 17) / 17 * 700
        dr.ell(x, y, 40 + k % 4 * 18, 18 + k % 3 * 8, (76, 40, 34), nolin=True)
    for k in range(9):   # estalactitas
        x = -300 + k * 210 + (seed * 37 % 80); L_ = 160 + (k * 53 % 5) * 60
        dr.poly([(x - 50, -300), (x + 50, -300), (x + 6, -300 + L_ + 300)], (84, 44, 42), shade=True)
    if cristales:
        for k, (x, y, c) in enumerate(((120, hor + 40, (90, 230, 255)), (980, hor + 20, (230, 120, 255)), (760, hor - 520, (90, 230, 255)), (260, hor - 640, (255, 200, 90)))):
            for j in range(3):
                a = -0.5 + j * 0.5
                dr.poly([(x + j * 26 - 20, y), (x + j * 26 + math.sin(a) * 90, y - 100 - j % 2 * 40), (x + j * 26 + 20, y)], c, nolin=True)

def brillos_cristales(f, cam, hor=1500):
    for x, y, c in ((120, hor - 20, (90, 230, 255)), (980, hor - 40, (230, 120, 255)), (760, hor - 580, (90, 230, 255)), (260, hor - 700, (255, 200, 90))):
        add_glow(f, *cam.p(x, y), 70 * cam.z, c, 0.45)

def luces_rovi(cam, r, s, face=-1, fuerza=1.0, extra=()):
    hx, hy = r["head"]
    out = [(*cam.p(hx + dx * s, hy), 260 * s * cam.z, 0.9 * fuerza) for dx in (-80, 80)]
    out.append((*cam.p(hx - face * 500 * s, hy + 500 * s), 520 * s * cam.z, 0.7 * fuerza))   # haz hacia delante
    return out + list(extra)

# ------------------------------------------------------------ GLUP (marcianito del tamaño de una papa)
GL = (128, 208, 84); GL_D = (84, 160, 60)
@personaje
def glup(dr, x, y, s, t, mouth=0.0, expr="angry", look=(0, 0), brazo=0.0, piedra=True, saluda=False):
    """(x, y) = pies. Alto ≈ 330*s."""
    S = lambda v: v * s
    b = S(6) * math.sin(t * 7)
    for dx in (-40, 40): dr.ell(x + S(dx), y - S(10), S(34), S(16), GL_D)
    by = y - S(130) + b
    dr.ell(x, by, S(100), S(122), GL, shade=True)
    for dx, dy, r in ((-50, 40, 14), (44, 70, 10), (30, -70, 9), (-30, -20, 7)):
        dr.ell(x + S(dx), by + S(dy), S(r), S(r * 0.8), GL_D, nolin=True)
    # antena con bolita turquesa
    dr.line([(x + S(10), by - S(115)), (x + S(30) + S(10) * math.sin(t * 5), by - S(200))], GL_D, S(9))
    dr.ell(x + S(30) + S(10) * math.sin(t * 5), by - S(205), S(20), S(20), TURQ)
    # ojo único
    ey = by - S(35)
    big = 1.2 if expr == "shock" else 1.0
    dr.ell(x, ey, S(54) * big, S(50) * big, (255, 255, 255))
    if (t % 3.1) < 0.1: dr.line([(x - S(40), ey), (x + S(40), ey)], (40, 40, 40), S(8))
    else:
        px, py = x + look[0] * S(16), ey + look[1] * S(14)
        dr.ell(px, py, S(26), S(26), (60, 40, 120)); dr.ell(px, py, S(13), S(13), (20, 16, 30))
        dr.ell(px - S(8), py - S(9), S(7), S(7), (255, 255, 255), nolin=True)
    ang = {"angry": 1.0, "smug": 0.4, "happy": -0.3, "shock": -0.8, "sad": -0.9}.get(expr, 0)
    dr.line([(x - S(56), ey - S(62) - S(14) * ang), (x + S(56), ey - S(62) + S(14) * ang)] if ang >= 0 else
            [(x - S(50), ey - S(66) + S(12) * ang), (x, ey - S(76)), (x + S(50), ey - S(66) + S(12) * ang)], (40, 90, 30), S(12))
    # boca
    m = clamp(mouth)
    if m > 0.05 or expr in ("shock",):
        dr.ell(x, by + S(48), S(26), S(8 + 22 * max(m, 0.5 if expr == "shock" else 0)), (90, 20, 40))
    else:
        dr.chord(x, by + S(40), S(26), S(14), 0, 180, (90, 20, 40)) if expr == "happy" else dr.line([(x - S(22), by + S(48)), (x + S(22), by + S(44))], (60, 30, 30), S(7))
    # brazos
    ba = math.radians(lerp(40, -60, brazo))
    for sx in (-1, 1):
        a = ba if sx > 0 else math.radians(40 if not saluda else -70 + 25 * math.sin(t * 14))
        x0, y0 = x + sx * S(92), by + S(20)
        x1, y1 = x0 + sx * math.cos(a) * S(80), y0 + math.sin(a) * S(80)
        dr.line([(x0, y0), (x1, y1)], GL_D, S(16)); dr.ell(x1, y1, S(16), S(16), GL)
        if piedra and sx > 0:
            dr.poly([(x1 - S(26), y1), (x1, y1 - S(40)), (x1 + S(26), y1), (x1, y1 + S(22))], (100, 236, 255))

@personaje
def comemetal(dr, x, y, s, t, face=1, k=0):
    """Gusano come-metal (morado, dientes de sierra, ojos amarillos). (x, y) = base."""
    S = lambda v: v * s
    for j in range(5, 0, -1):
        wx = x - face * S(70) * j; wy = y - S(60) - S(20) * math.sin(t * 6 + j + k)
        dr.ell(wx, wy, S(60 - j * 5), S(52 - j * 5), (130, 80, 160) if j % 2 else (110, 64, 140), shade=True)
    hx, hy = x, y - S(80) - S(16) * math.sin(t * 6 + k)
    dr.ell(hx, hy, S(70), S(64), (150, 92, 180), shade=True)
    jaw = 0.5 + 0.5 * math.sin(t * 14 + k)
    dr.ell(hx + face * S(40), hy + S(14), S(34), S(10 + 18 * jaw), (40, 10, 30))
    for i in range(4):
        tx = hx + face * S(18 + i * 15)
        dr.poly([(tx - S(6), hy + S(4)), (tx + S(6), hy + S(4)), (tx, hy + S(18))], (240, 240, 240), nolin=True)
    for dx in (-18, 18): dr.ell(hx + S(dx) - face * S(6), hy - S(30), S(13), S(13), (255, 220, 60), nolin=True)

def tuerca(dr, x, y, r, a=0.0, col=(170, 170, 180)):
    dr.poly([(x + math.cos(a + i * math.pi / 3) * r, y + math.sin(a + i * math.pi / 3) * r) for i in range(6)], col)
    dr.ell(x, y, r * 0.42, r * 0.42, (60, 60, 70))

def ondas(img, x, y, t, col=(255, 230, 120)):
    d = ImageDraw.Draw(img)
    for j in range(4):
        r = ((t * 260 + j * 90) % 360) + 20
        a = int(255 * (1 - r / 380))
        d.arc([x - r, y - r * 0.7, x + r, y + r * 0.7], 200, 340, fill=col, width=8)

SHOTS = []
def shot(fn): SHOTS.append(fn); return fn
def tl(k, frac): return LEAD + len(VOZ[k]) / SR * frac
AS = "astronauta"

def card_dato(d, y=300, txt="DATO REAL"):
    d.polygon([(0, y - 10), (W, y - 60), (W, y + 100), (0, y + 150)], fill=(255, 214, 10), outline=INK, width=8)
    d.text((540, y + 45), txt, font=font(76), fill=INK, anchor="mm")

def sepia(img, k=0.55):
    a = np.asarray(img).astype(np.float32); g = a.mean(axis=2, keepdims=True)
    s_ = np.concatenate([g * 1.08, g * 0.9, g * 0.7], axis=2)
    return Image.fromarray(np.clip(a * (1 - k) + s_ * k, 0, 255).astype(np.uint8))

# ------------------------------------------------------------ planos
@shot
def s01(t, D, T):    # ANTES EN LA RULETA DE NICO: 3 viñetas rápidas (salto, Rovi, tormenta)
    u = t / D; part = min(2, int(u * 3)); tp = t - part * D / 3
    if part == 0:
        cam = Cam(540, 1100, 1.05 + 0.05 * tp)
        dr = D_(cam); marte(dr, t, 1250)
        nico(dr, 540, 1700 - 700 * abs(math.sin(tp * 2.2)), 0.5, t, traje=AS, arms=(165, 20), elbows=(0, 30), expr="happy_eyes", look=(0.3, -0.6))
        f = tinta(dr)
    elif part == 1:
        cam = Cam(540, 1050, 1.2 + 0.05 * tp)
        dr = D_(cam); marte(dr, t, 1050)
        rovi(dr, 540, 1900, 0.95, t, expr="angry", face=-1, look=(-0.4, 0.2))
        f = tinta(dr)
    else:
        cam = Cam(540, 1150, 1.0)
        dr = D_(cam); marte(dr, t, 1300)
        hgt = lerp(700, 1300, tp / (D / 3))
        for j in range(3):
            col = ((170, 86, 50), (150, 72, 42), (130, 60, 36))[j]
            pts = [(-600, 1400)] + [(-600 + i * 90, 1350 - hgt * (1 - j * 0.15) + 80 * math.sin(i * 0.9 + t * 3 + j)) for i in range(26)] + [(1800, 1400)]
            dr.poly(pts, col, nolin=True)
        rovi(dr, 760, 1800, 0.4, t, expr="shock", face=-1, look=(-0.5, -0.4))
        nico(dr, 360, 1820, 0.4, t, traje=AS, arms=(70, 70), elbows=(80, 80), expr="shock", look=(0, -0.8))
        f = tinta(dr); f = polvo(f, t, 0.3)
    img = sepia(acabado(f, T), 0.5); d = ImageDraw.Draw(img)
    d.polygon([(0, 300), (W, 270), (W, 420), (0, 450)], fill=(30, 26, 40), outline=INK, width=8)
    d.text((540, 362), "ANTES EN LA RULETA…", font=font(70), fill=(255, 214, 10), anchor="mm", stroke_width=6, stroke_fill=INK)
    return img, (4 * math.exp(-tp * 8))

@shot
def s02(t, D, T):    # se ve el dilema del cap. 1 y gana la 1 (cueva)
    u = t / D
    cam = Cam(540, 1100, lerp(1.0, 1.15, ease(u)))
    dr = D_(cam); marte(dr, t, 1250)
    cueva(dr, 270, 1540, 0.55, t)
    dr.poly([(700, 1310), (980, 900), (1260, 1310)], (190, 110, 80), nolin=True)
    nave(dr, 900, 1360, 0.26, t)
    nico(dr, 540, 1560, 0.42, t, traje=AS, arms=(150, 30), elbows=(-20, 0), expr="happy", look=(-1, 0))
    f = tinta(dr); f = polvo(f, t, 0.3); img = acabado(f, T); d = ImageDraw.Draw(img)
    for x, n, l1, col, win in ((270, "1", "CUEVA", (90, 60, 50), True), (810, "2", "CORRER", (40, 140, 180), False)):
        p = (1.25 if win and t > 0.5 else 1.0); r = 80 * p
        dim = (not win) and t > 0.5
        d.ellipse([x - r, 520 - r, x + r, 520 + r], fill=(120, 120, 120) if dim else (255, 214, 10), outline=INK, width=10)
        d.text((x, 520), n, font=font(110 * p), fill=INK, anchor="mm")
        d.rounded_rectangle([x - 200, 620, x + 200, 720], radius=26, fill=(90, 90, 90) if dim else col, outline=INK, width=7)
        d.text((x, 670), l1, font=font(56), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=INK)
    if t > 0.5: burst(img, "¡LA 1!", 270, 860, 120, t - 0.5, col=(255, 222, 40), ang=-8)
    return img, 0

@shot
def s03(t, D, T):    # Nico corre en la tormenta hacia la cueva: ¡adentro!
    cam = Cam(540, 1150, 1.55)
    dr = D_(cam); marte(dr, t, 1050)
    cueva(dr, 900, 1500, 0.7, t, ojos=False)
    nico(dr, 420 + 40 * t, 1700, 0.6, t, traje=AS, arms=(20, 160), elbows=(40, -10), expr="worried", mouth=boca(2, t), look=(1, -0.2), sweat=True)
    f = tinta(dr); f = polvo(f, t, 0.55); img = acabado(f, T)
    particulas(img, t, 70)
    burst(img, "¡ADENTRO!", 540, 480, 130, t - tl(2, 0.3), col=(255, 222, 40), ang=-6)
    return img, 3

@shot
def s04(t, D, T):    # Rovi se queja en la entrada (ruedas atascadas)
    cam = Cam(540, 1050, 1.25)
    dr = D_(cam); marte(dr, t, 1050)
    cueva(dr, 540, 1700, 1.3, t, ojos=False)
    rovi(dr, 540, 1900, 0.95, t, mouth=boca(3, t), expr="angry", face=-1, look=(-0.3, 0.1), mov=math.sin(t * 9) * 0.3)
    f = tinta(dr); f = polvo(f, t, 0.4); img = acabado(f, T)
    particulas(img, t, 50)
    if t > tl(3, 0.4): burst(img, "¡GRR!", 860, 560, 110, t - tl(3, 0.4), col=(255, 150, 80), ang=8)
    return img, 2 * abs(math.sin(t * 9))

@shot
def s05(t, D, T):    # adentro todo negro: solo las lucecitas de Rovi
    u = t / D
    cam = Cam(540, 1250, lerp(1.0, 1.1, u))
    dr = D_(cam); cueva_int(dr, t, 1500)
    r = rovi(dr, 680, 1760, 0.5, t, expr="smug", face=-1, look=(-0.6, 0), mov=t * 0.2)
    nico(dr, 330, 1760, 0.42, t, traje=AS, arms=(60, 60), elbows=(70, 70), expr="nervous", look=(1, -0.2), sweat=True)
    f = tinta(dr)
    f = oscuro(f, luces_rovi(cam, r, 0.5, fuerza=min(1, u * 2)) + [(*cam.p(330, 1600), 260, 0.35 * min(1, u * 2))], base=0.16)
    for dx in (-80, 80): add_glow(f, *cam.p(r["head"][0] + dx * 0.5, r["head"][1]), 36, (120, 240, 255), 0.9)
    img = acabado(f, T)
    return img, 0

@shot
def s06(t, D, T):    # DATO: cuevas de lava en Marte; la sonda de la NASA las vio desde el espacio (2007)
    u = t / D
    cam = Cam(540, 960, 1.0)
    dr = D_(cam)
    dr.rrect(-200, -200, 1300, 2200, 0, (188, 98, 58))
    for k in range(40):
        x = (k * 173) % 1200 - 60; y = 500 + (k * 311) % 1500
        dr.ell(x, y, 30 + k % 5 * 14, 22 + k % 4 * 10, (168, 84, 50), nolin=True)
    dr.poly([(-100, 900), (300, 640), (700, 700), (1200, 560), (1200, 1500), (-100, 1600)], (204, 116, 72), nolin=True)
    for x, y, r in ((300, 1050, 70), (480, 1120, 54), (650, 1080, 62), (820, 1180, 44), (380, 1300, 50), (720, 1330, 58), (560, 1440, 40)):
        dr.ell(x, y, r, r * 0.9, (26, 12, 14))   # "ventanas" de cueva vistas desde arriba
    sx = lerp(-200, 1300, u)   # la sonda pasa
    dr.rrect(sx - 60, 560, sx + 60, 640, 10, (230, 220, 200), shade=True)
    dr.rrect(sx - 220, 580, sx - 70, 620, 0, (60, 80, 150)); dr.rrect(sx + 70, 580, sx + 220, 620, 0, (60, 80, 150))
    dr.poly([(sx - 10, 640), (sx + 10, 640), (sx + 160, 1250), (sx - 160, 1250)], (255, 255, 200), nolin=True)
    f = tinta(dr)
    f[:, :] = f * 0.86 + np.array([255, 255, 220], np.float32) * 0.0
    img = acabado(f, T); d = ImageDraw.Draw(img)
    card_dato(d)
    if t > tl(5, 0.55):
        k = eob((t - tl(5, 0.55)) / 0.3)
        d.rounded_rectangle([250, 1520, 830, 1620 - 0], radius=30, fill=(255, 255, 255), outline=INK, width=8)
        d.text((540, 1570), "NASA · 2007", font=font(int(70 * k) + 1), fill=(214, 80, 40), anchor="mm")
    if t > tl(5, 0.2):
        d.text((300, 960), "¡HOYOS!", font=font(54), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=INK)
    return img, 0

@shot
def s07(t, D, T):    # corte: refugio contra radiación y polvo
    u = t / D
    cam = Cam(540, 960, 1.0)
    dr = D_(cam)
    dr.rrect(-200, -200, 1300, 800, 0, (214, 150, 112))
    dr.rrect(-200, 800, 1300, 2200, 0, (150, 72, 44))
    dr.rrect(-200, 800, 1300, 840, 0, (196, 96, 52))
    dr.ell(540, 1300, 520, 230, (40, 18, 22))   # tubo de lava en corte
    nico(dr, 420, 1470, 0.36, t, traje=AS, arms=(150, 150), elbows=(0, 0), expr="happy_eyes")
    rovi(dr, 690, 1470, 0.26, t, expr="happy", face=-1)
    f = tinta(dr)
    add_glow(f, 540, 1340, 260, (255, 200, 120), 0.35)
    img = acabado(f, T); d = ImageDraw.Draw(img)
    for j in range(5):   # rayos de radiación que chocan con la roca
        x = 160 + j * 190; y0 = 240 + ((t * 600 + j * 120) % 560)
        pts = [(x + (14 if i % 2 else -14), y0 - 220 + i * 44) for i in range(6)]
        d.line(pts, fill=(255, 70, 90), width=10)
    if t > tl(6, 0.5):
        for x, txt in ((300, "RADIACIÓN"), (780, "POLVO")):
            d.rounded_rectangle([x - 210, 560, x + 210, 660], radius=26, fill=(255, 255, 255), outline=INK, width=7)
            d.text((x - 30, 610), txt, font=font(48), fill=INK, anchor="mm")
            d.text((x + 165, 610), "✗", font=font(70, F_BLACK), fill=(230, 40, 50), anchor="mm") if False else d.line([(x + 140, 585), (x + 190, 635)], fill=(230, 40, 50), width=12) or d.line([(x + 190, 585), (x + 140, 635)], fill=(230, 40, 50), width=12)
    if t > tl(6, 0.2):
        d.rounded_rectangle([200, 1640 - 120, 880, 1640 - 20], radius=30, fill=(40, 160, 90), outline=INK, width=8)
        d.text((540, 1570), "REFUGIO ✓" if False else "REFUGIO", font=font(64), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=INK)
    return img, 0

@shot
def s08(t, D, T):    # Nico orgulloso: ¡elegí bien!
    cam = Cam(540, 1080, 1.75)
    dr = D_(cam); cueva_int(dr, t, 1300)
    nico(dr, 540, 1680, 0.62, t, traje=AS, arms=(160, 30), elbows=(-10, 40), expr="smug", mouth=boca(7, t), look=(0.5, -0.1))
    f = tinta(dr); brillos_cristales(f, cam, 1300)
    f = oscuro(f, [(W * 0.75, H * 0.45, 600, 0.9), (W * 0.5, H * 0.5, 500, 0.5)], base=0.3)
    img = acabado(f, T)
    if t > tl(7, 0.45): burst(img, "¡BIEN!", 540, 470, 140, t - tl(7, 0.45), col=(120, 236, 120), ang=-6)
    return img, 0

@shot
def s09(t, D, T):    # el ruido raro otra vez (ondas desde el fondo)
    u = t / D
    cam = Cam(540, 1300, lerp(1.15, 1.0, ease(u)))
    dr = D_(cam); cueva_int(dr, t, 1550)
    r = rovi(dr, 760, 1850, 0.42, t, expr="shock", face=1, look=(0.2, -0.6), cuello=1.1)
    nico(dr, 360, 1850, 0.38, t, traje=AS, arms=(70, 70), elbows=(80, 80), expr="shock", look=(0.3, -0.6))
    f = tinta(dr)
    f = oscuro(f, luces_rovi(cam, r, 0.42, face=1) + [(*cam.p(540, 1150), 300, 0.25)], base=0.14)
    img = acabado(f, T)
    ondas(img, *cam.p(540, 1150), t)
    burst(img, "¡CLIC… CLAC!", 540, 520, 110, t - 0.3, col=(255, 222, 40), ang=-5)
    return img, (2 if u > 0.3 else 0)

@shot
def s10(t, D, T):    # Nico susurra: Rovi… dime que fuiste tú
    cam = Cam(540, 1080, 2.0)
    dr = D_(cam); cueva_int(dr, t, 1250)
    nico(dr, 540, 1660, 0.62, t, traje=AS, arms=(60, 60), elbows=(100, 100), expr="nervous", mouth=boca(9, t), look=(1, 0), sweat=True)
    f = tinta(dr)
    f = oscuro(f, [(W * 0.95, H * 0.45, 520, 1.0)], base=0.12)
    img = acabado(f, T)
    return img, 1.5 * math.sin(t * 30)

@shot
def s11(t, D, T):    # Rovi: yo hago ruidos ELEGANTES
    cam = Cam(540, 1050, 1.25)
    dr = D_(cam); cueva_int(dr, t, 1350)
    r = rovi(dr, 540, 1900, 1.0, t, mouth=boca(10, t), expr="smug", face=-1, look=(-0.3, -0.1))
    f = tinta(dr); brillos_cristales(f, cam, 1350)
    f = oscuro(f, luces_rovi(cam, r, 1.0) + [(W / 2, H * 0.55, 700, 0.6)], base=0.28)
    img = acabado(f, T)
    if t > tl(10, 0.62): burst(img, "♪ ELEGANTES ♪" if False else "¡ELEGANTES!", 540, 470, 110, t - tl(10, 0.62), col=(120, 220, 255), ang=-6)
    return img, 0

@shot
def s12(t, D, T):    # la ruleta gira: ¿quién vive en la cueva? → MARCIANOS
    t0, t1 = spin_t(RK, 0.2, 0.9)
    stop = T > t1
    cam = Cam(540, 930, lerp(1.0, 1.12, ease(t / D)))
    dr = D_(cam); escenario_ruleta(dr, t); ruleta_con(dr, SEG_MARTE, 540, 1080, 300, ang_spin(T, RK, 4, 0.2, 0.9), t, glow_seg=4 if stop else None)
    f = tinta(dr)
    for x in (300, 780): add_cono(f, x, -50, 1700, 60, 520, (255, 236, 180), 0.3)
    if stop: add_glow(f, 540, 760, 260, (120, 255, 140), 0.6)
    img = acabado(f, T)
    if stop: burst(img, "¡MARCIANOS!", 540, 1500, 120, T - t1, col=(130, 240, 110), ang=-5)
    return img, (2 * math.sin(T * 40) if t0 < T < t1 else (6 * math.exp(-(T - t1) * 5) if stop else 0))

@shot
def s13(t, D, T):    # sombra GIGANTE en la pared… y era chiquito
    u = t / D
    big = u < 0.45
    cam = Cam(540, lerp(1000, 1450, ease((u - 0.45) / 0.25)) if not big else 1000, lerp(1.0, 1.3, ease((u - 0.45) / 0.3)) if not big else 1.0)
    dr = D_(cam); cueva_int(dr, t, 1600)
    # sombra en la pared
    sh_s = 3.2 if big else lerp(3.2, 0.9, ease((u - 0.45) / 0.2))
    sx, sy = 540, 1550
    dr.ell(sx, sy - 130 * sh_s, 100 * sh_s, 122 * sh_s, (24, 10, 16), nolin=True)
    dr.line([(sx + 10 * sh_s, sy - 245 * sh_s), (sx + 30 * sh_s, sy - 330 * sh_s)], (24, 10, 16), 9 * sh_s, nolin=True)
    dr.ell(sx + 30 * sh_s, sy - 335 * sh_s, 20 * sh_s, 20 * sh_s, (24, 10, 16), nolin=True)
    if not big: glup(dr, 540, 1780, 0.55, t, expr="angry", look=(0, 0.3))
    f = tinta(dr)
    f = oscuro(f, [(*cam.p(540, 1700), 380 * cam.z, 1.0), (*cam.p(540, 1200), 700, 0.35)], base=0.12)
    img = acabado(f, T)
    if big: burst(img, "¡MARCIANOS!", 540, 420, 130, t - 0.05, col=(130, 240, 110), ang=-6)
    else: burst(img, "…uno.", 540, 470, 120, t - 0.45 * D, col=(255, 255, 255), ang=5)
    return img, (5 * math.exp(-t * 5) if big else 0)

@shot
def s14(t, D, T):    # Glup: ¿vienen a robarme mis piedras?
    cam = Cam(540, 1150, 1.0)
    dr = D_(cam); cueva_int(dr, t, 1450)
    for k in range(7):   # su montón de piedras brillantes
        x = 760 + (k % 4) * 70 - (k // 4) * 30; y = 1820 - (k // 4) * 60
        dr.poly([(x - 40, y), (x, y - 70), (x + 40, y), (x, y + 30)], ((100, 236, 255), (230, 130, 255), (255, 210, 90))[k % 3])
    glup(dr, 470, 1880, 2.0, t, mouth=boca(13, t), expr="angry", look=(0.3, 0.1), brazo=0.5)
    f = tinta(dr)
    for k in range(3): add_glow(f, 760 + k * 70, 1790, 60, (140, 230, 255), 0.4)
    f = oscuro(f, [(W * 0.45, H * 0.5, 650, 1.0)], base=0.3)
    img = acabado(f, T)
    if t < tl(13, 0.3): burst(img, "¡BIP-BOP!", 540, 470, 130, t, col=(130, 240, 110), ang=-6)
    return img, 0

@shot
def s15(t, D, T):    # tarjeta: GLUP
    u = t / D
    cam = Cam(540, lerp(1300, 1250, u), 1.0)
    dr = D_(cam); cueva_int(dr, t, 1450)
    r = rovi(dr, 800, 1800, 0.45, t, expr="shock", face=-1, look=(-0.6, 0.4))
    glup(dr, 520, 1820, 0.8, t, expr="smug", look=(-0.3, 0), brazo=1.0)
    nico(dr, 220, 1820, 0.4, t, traje=AS, arms=(40, 40), elbows=(50, 50), expr="shock", look=(1, 0.3))
    f = tinta(dr); brillos_cristales(f, cam, 1450)
    f = oscuro(f, luces_rovi(cam, r, 0.45) + [(W / 2, H * 0.6, 700, 0.6)], base=0.3)
    img = acabado(f, T)
    if u > 0.08: tarjeta_nombre(img, t - 0.08 * D, "GLUP", "marciano · colecciona piedras", col=(90, 170, 60))
    return img, 0

@shot
def s16(t, D, T):    # Rovi indignado: 12 años y nadie me dijo
    u = t / D
    cam = Cam(540, 1050, 1.25 + 0.06 * u)
    dr = D_(cam); cueva_int(dr, t, 1350)
    r = rovi(dr, 540, 1900, 1.0, t, mouth=boca(15, t), expr="angry", face=-1, look=(-0.2, 0.3), flash=(t % 0.7) < 0.08)
    f = tinta(dr)
    f = oscuro(f, luces_rovi(cam, r, 1.0) + [(W / 2, H * 0.55, 700, 0.6)], base=0.28)
    img = acabado(f, T)
    if u > 0.1: burst(img, "¡12 AÑOS!", 540, 470, 130, t - 0.1 * D, col=(255, 150, 80), ang=-6)
    return img, (2 if u > 0.6 else 0)

@shot
def s17(t, D, T):    # Glup sale en todas las fotos (saludando)
    u = t / D
    cam = Cam(540, 1200, 1.0)
    dr = D_(cam); cueva_int(dr, t, 1500)
    glup(dr, 540, 1840, 1.6, t, mouth=boca(16, t), expr="happy", look=(0, -0.2), saluda=True, piedra=False)
    f = tinta(dr); f = oscuro(f, [(W / 2, H * 0.7, 600, 1.0)], base=0.35)
    img = acabado(f, T); d = ImageDraw.Draw(img)
    for k in range(3):
        if u < 0.15 + k * 0.15: continue
        x, y, a = 80 + k * 320, 420 + (k % 2) * 90, (-8, 5, -3)[k]
        lay = Image.new("RGBA", (330, 330), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        dl.rectangle([10, 10, 320, 320], fill=(250, 248, 240), outline=INK, width=6)
        dl.rectangle([30, 30, 300, 250], fill=(206, 120, 80))
        dl.ellipse([80, 120, 240, 230], fill=(130, 64, 44), outline=INK, width=4)
        gx, gy = 250 - k * 60, 210 - k * 70   # Glup chiquito saludando en una esquina
        dl.ellipse([gx - 16, gy - 20, gx + 16, gy + 20], fill=GL, outline=INK, width=3)
        dl.ellipse([gx - 7, gy - 12, gx + 7, gy + 2], fill=(255, 255, 255))
        dl.line([(gx + 14, gy - 4), (gx + 30, gy - 24 + 6 * math.sin(t * 14))], fill=GL_D, width=5)
        dl.text((165, 285), f"FOTO N.º {384219 - k * 1371:,}".replace(",", "."), font=font(24), fill=INK, anchor="mm")
        lay = lay.rotate(a, expand=True, resample=Image.BICUBIC)
        img.paste(lay, (x, y), lay)
    if u > 0.7: burst(img, "¡HOLA!", 860, 1150, 90, t - 0.7 * D, col=(130, 240, 110), ang=8)
    return img, 0

@shot
def s18(t, D, T):    # oxígeno al 40 % (Nico preocupado)
    cam = Cam(540, 1250, 1.9)
    dr = D_(cam); cueva_int(dr, t, 1100)
    nico(dr, 540, 1800, 0.62, t, traje=AS, arms=(60, 20), elbows=(90, 10), expr="worried", look=(0, 0.8), sweat=True)
    f = tinta(dr); f = oscuro(f, [(W / 2, H * 0.6, 600, 0.9)], base=0.3); img = acabado(f, T); d = ImageDraw.Draw(img)
    v = lerp(41.5, 40, min(1, t / D * 1.4))
    d.rounded_rectangle([200, 480, 880, 700], radius=40, fill=(30, 36, 60), outline=INK, width=10)
    d.text((540, 540), "OXÍGENO", font=font(54), fill=(150, 236, 255), anchor="mm")
    d.rounded_rectangle([250, 590, 830, 660], radius=20, fill=(10, 14, 30))
    col = (230, 60, 60) if int(t * 4) % 2 else (255, 190, 60)
    d.rounded_rectangle([256, 596, 256 + 568 * v / 100, 654], radius=16, fill=col)
    d.text((540, 625), f"{v:.0f} %", font=font(44), fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=INK)
    burst(img, "¡BIP! ¡BIP!", 760, 820, 80, t - 0.2, col=(255, 90, 90), ang=6)
    return img, 0

@shot
def s19(t, D, T):    # Nico le pregunta a Glup por un atajo
    cam = Cam(560, 1350, 1.3)
    dr = D_(cam); cueva_int(dr, t, 1400)
    nico(dr, 400, 1820, 0.55, t, traje=AS, arms=(100, 20), elbows=(10, 10), expr="happy", mouth=boca(18, t), look=(1, 0.4))
    glup(dr, 800, 1820, 0.75, t, expr="smug", look=(-0.6, -0.4), brazo=0.2)
    f = tinta(dr); brillos_cristales(f, cam, 1400)
    f = oscuro(f, [(W * 0.6, H * 0.6, 650, 0.9)], base=0.32); img = acabado(f, T)
    if t > tl(18, 0.4): burst(img, "¿ATAJO?", 540, 470, 120, t - tl(18, 0.4), col=(120, 220, 255), ang=6)
    return img, 0

@shot
def s20(t, D, T):    # el túnel… y el nido de los come-metal
    u = t / D
    cam = Cam(540, lerp(1200, 1250, u), lerp(1.0, 1.3, ease(max(0, u - 0.45) / 0.55)))
    dr = D_(cam); cueva_int(dr, t, 1500, seed=4)
    dr.chord(540, 1500, 420, 520, 180, 360, (18, 8, 14))   # túnel
    if u > 0.45:
        for k, (x, s_) in enumerate(((380, 0.75), (700, 0.8), (540, 0.55))):
            comemetal(dr, x, 1480 - k * 40, s_, t, face=(-1) ** k, k=k, sombra=False)
        tuerca(dr, 470, 1440, 26, t * 3)
    glup(dr, 860, 1820, 0.7, t, mouth=boca(19, t), expr="happy" if u < 0.45 else "shock", look=(-0.8, -0.3), brazo=0.9)
    f = tinta(dr)
    luces = [(*cam.p(860, 1650), 400, 0.8)]
    if u > 0.45:
        for k, x in enumerate((380, 700, 540)): luces.append((*cam.p(x, 1400 - k * 40), 300, 0.8))
    f = oscuro(f, luces, base=0.2)
    img = acabado(f, T); d = ImageDraw.Draw(img)
    if u > 0.55:
        d.rounded_rectangle([170, 360, 910, 480], radius=24, fill=(120, 60, 150), outline=INK, width=8)
        d.text((540, 420), "NIDO DE COME-METAL", font=font(54), fill=(255, 222, 60), anchor="mm", stroke_width=5, stroke_fill=INK)
        burst(img, "¡ÑAC ÑAC!", 540, 620, 100, t - 0.6 * D, col=(220, 150, 255), ang=-5)
    return img, 0

@shot
def s21(t, D, T):    # Rovi en pánico: ¡soy 90 % metal! (se le cae una tuerca)
    u = t / D
    cam = Cam(540, 1050, 1.25)
    dr = D_(cam); cueva_int(dr, t, 1350)
    r = rovi(dr, 540, 1900, 1.0, t, mouth=boca(20, t), expr="shock", face=-1, look=(-0.1, -0.3), cuello=1.15)
    tuerca(dr, 380, lerp(1100, 1880, min(1, u * 1.6) ** 2), 34, t * 8)
    f = tinta(dr)
    f = oscuro(f, luces_rovi(cam, r, 1.0) + [(W / 2, H * 0.55, 700, 0.6)], base=0.28)
    img = acabado(f, T); d = ImageDraw.Draw(img)
    if t > tl(20, 0.45):
        d.rounded_rectangle([290, 470, 790, 590], radius=30, fill=(255, 214, 10), outline=INK, width=8)
        d.text((540, 530), "90 % METAL", font=font(70), fill=INK, anchor="mm")
    return img, 4 * abs(math.sin(t * 25))

@shot
def s22(t, D, T):    # afuera cae la noche: -60 °C de promedio
    u = t / D
    cam = Cam(540, 1150, 1.0)
    dr = D_(cam); marte(dr, t, 1300, modo="atardecer", lunas=True)
    cueva(dr, 540, 1650, 0.9, t, ojos=False)
    f = tinta(dr); f = noche(f, 0.55)
    add_glow(f, *cam.p(540, 1550), 120, (120, 220, 255), 0.5)
    img = acabado(f, T); d = ImageDraw.Draw(img)
    for j in range(40):   # escarcha que cae
        x = (j * 97 + t * 40) % W; y = (j * 211 + t * 160) % H
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(220, 240, 255))
    if t > tl(21, 0.3):
        card_dato(d, 330)
        # termómetro
        d.rounded_rectangle([470, 560, 610, 1060], radius=60, fill=(255, 255, 255), outline=INK, width=8)
        k = ease(min(1, (t - tl(21, 0.3)) / (D * 0.4)))
        lvl = lerp(700, 1000, k)
        d.rounded_rectangle([510, lvl, 570, 1000], radius=30, fill=(90, 180, 255))
        d.ellipse([460, 980, 620, 1140], fill=(90, 180, 255), outline=INK, width=8)
        d.rounded_rectangle([640, 760, 1000, 880], radius=30, fill=(40, 90, 180), outline=INK, width=8)
        d.text((820, 820), "-60 °C", font=font(80), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=INK)
    return img, 0

@shot
def s23(t, D, T):    # Nico firme: no te voy a dejar aquí
    cam = Cam(600, 1250, 1.45)
    dr = D_(cam); cueva_int(dr, t, 1300)
    r = rovi(dr, 860, 1850, 0.6, t, expr="sad", face=-1, look=(-0.6, -0.4))
    nico(dr, 470, 1850, 0.62, t, traje=AS, arms=(20, 100), elbows=(0, -20), expr="happy", mouth=boca(22, t), look=(1, -0.2))
    f = tinta(dr); f = oscuro(f, luces_rovi(cam, r, 0.6) + [(W * 0.45, H * 0.55, 600, 0.8)], base=0.3)
    img = acabado(f, T)
    if t > tl(22, 0.6): burst(img, "♥" if False else "¡AMIGOS!", 540, 470, 110, t - tl(22, 0.6), col=(255, 140, 170), ang=-5)
    return img, 0

@shot
def s24(t, D, T):    # dilema 1 túnel come-metal / 2 camino largo de noche
    u = t / D
    cam = Cam(540, 1150, 1.0)
    dr = D_(cam)
    # izquierda: túnel con come-metal; derecha: noche helada
    cueva_int(dr, t, 1450, seed=4)
    dr.rrect(540, -2000, 3000, 4000, 0, (40, 50, 90))
    for k in range(30): dr.ell(560 + (k * 97) % 540, 300 + (k * 173) % 900, 4, 4, (255, 255, 255), nolin=True)
    dr.poly([(540, 1450), (700, 1150), (860, 1300), (1100, 1050), (1300, 1450)], (70, 60, 90), nolin=True)
    dr.rrect(540, 1450, 3000, 4000, 0, (90, 90, 130))
    nave(dr, 960, 1250, 0.18, t)
    dr.chord(270, 1450, 220, 300, 180, 360, (18, 8, 14))
    comemetal(dr, 270, 1440, 0.32, t, face=1, sombra=False)
    nico(dr, 540, 1880, 0.48, t, traje=AS, arms=(100, 100), elbows=(0, 0), expr="nervous", look=(-1 if u < 0.5 else 1, 0))
    rovi(dr, 790, 1880, 0.3, t, expr="shock", face=-1, look=(-0.6, 0))
    glup(dr, 330, 1880, 0.45, t, expr="smug", look=(0.6, 0))
    dr.line([(540, -100), (540, 1500)], INK, 10)
    f = tinta(dr); add_glow(f, *cam.p(960, 1250 - 0.18 * 420), 40, (120, 220, 255), 0.6)
    img = acabado(f, T); d = ImageDraw.Draw(img)
    d.text((540, 330), "¿QUÉ HACE NICO?", font=font(84), fill=(255, 222, 40), anchor="mm", stroke_width=12, stroke_fill=INK)
    o1 = t > 0.1; o2_ = t > tl(23, 0.45)
    for ok, x, n, l1, l2, col in ((o1, 270, "1", "TÚNEL CORTO", "COME-METAL", (120, 60, 150)), (o2_, 810, "2", "CAMINO LARGO", "NOCHE -60 °C", (40, 90, 180))):
        if not ok: continue
        p = 1 + 0.08 * math.sin(t * 8 + int(n) * 3); r = 80 * p
        d.ellipse([x - r, 500 - r, x + r, 500 + r], fill=(255, 214, 10), outline=INK, width=10)
        d.text((x, 500), n, font=font(110 * p), fill=INK, anchor="mm")
        d.rounded_rectangle([x - 250, 600, x + 250, 760], radius=26, fill=col, outline=INK, width=7)
        d.text((x, 650), l1, font=font(48), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=INK)
        d.text((x, 715), l2, font=font(40), fill=(255, 222, 60), anchor="mm", stroke_width=5, stroke_fill=INK)
    return img, 0

@shot
def s25(t, D, T):    # COMENTA 1 o 2 + capítulo 3 (final) mañana
    u = t / D
    cam = Cam(540, 1000, 1.12)
    dr = D_(cam); escenario_ruleta(dr, t)
    ruleta_con(dr, SEG_MARTE, 540, 1080, 240, -t * 70, t)
    o = ease((t - D + 1.8) / 0.6)
    portal(dr, 540, 1200, 300, t, o)
    nico(dr, 200, 1900, 0.48, t, traje=AS, arms=(100, 170), elbows=(-20, 0), expr="happy", look=(0.6, -0.3))
    glup(dr, 540, 1900, 0.5, t, expr="happy", look=(0, -0.3), saluda=True, piedra=False)
    rovi(dr, 880, 1880, 0.36, t, expr="smug", face=-1, look=(-0.6, -0.2))
    f = tinta(dr)
    for x in (300, 780): add_cono(f, x, -50, 1700, 60, 520, (255, 236, 180), 0.3)
    add_glow(f, 540, 1200, 400, (150, 120, 255), 0.5 * o)
    img = acabado(f, T); d = ImageDraw.Draw(img)
    d.text((540, 330), "COMENTA", font=font(110), fill=(255, 255, 255), anchor="mm", stroke_width=12, stroke_fill=INK)
    for x, n in ((330, "1"), (750, "2")):
        p = 1 + 0.1 * math.sin(t * 8 + int(n) * 3); r = 95 * p
        d.ellipse([x - r, 520 - r, x + r, 520 + r], fill=(255, 214, 10), outline=INK, width=10)
        d.text((x, 520), n, font=font(130 * p), fill=INK, anchor="mm")
    d.text((540, 520), "o", font=font(90), fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=INK)
    if t > D - 2.8:
        d.rounded_rectangle([150, 1380, 930, 1540], radius=36, fill=(255, 214, 10), outline=INK, width=8)
        d.text((540, 1435), "CAPÍTULO 3 · FINAL", font=font(58), fill=INK, anchor="mm")
        d.text((540, 1500), "MAÑANA · 6 P. M.", font=font(44), fill=(200, 40, 50), anchor="mm")
    return img, 0
assert len(SHOTS) == len(VOZ), (len(SHOTS), len(VOZ))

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
    rng = np.random.default_rng(31)
    def add(s, sig, g=1.0):
        i0 = int(s * sr); i1 = min(n, i0 + len(sig))
        if 0 <= i0 < n: out[i0:i1] += g * sig[:i1 - i0]
    def seg(d): return np.arange(int(max(0.01, d) * sr)) / sr
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    noise = rng.standard_normal(n)
    bp = lambda lo, hi: sosfilt(butter(2, [lo, hi], btype="band", fs=sr, output="sos"), noise)
    wh = bp(400, 3500); low = sosfilt(butter(2, 160, btype="low", fs=sr, output="sos"), noise)
    viento_n = sosfilt(butter(2, [150, 900], btype="band", fs=sr, output="sos"), noise)
    S_ = STARTS
    def musica(s, tend, g=1.0, dark=False):   # sintetizador espacial: arpegio + bajo + pad
        e = 0.16
        prog = [[57, 60, 64, 69], [53, 57, 60, 65], [55, 59, 62, 67], [52, 55, 59, 64]] if not dark else [[50, 53, 57, 62], [49, 52, 56, 61]]
        pat = [0, 1, 2, 3, 2, 1, 0, 2]
        k = 0
        while s < tend:
            ch = prog[(k // 16) % len(prog)]; m = ch[pat[k % 8]] + 12
            x = seg(e * 1.8)
            add(s, g * 0.045 * (np.sign(np.sin(2 * np.pi * hz(m) * x)) * 0.3 + np.sin(2 * np.pi * hz(m) * x)) * np.exp(-x * 9))
            if k % 16 == 0:
                xp = seg(e * 16)
                pad = sum(np.sin(2 * np.pi * hz(c) * xp + 0.3 * np.sin(2 * np.pi * 0.5 * xp)) for c in ch) / 4
                add(s, g * 0.035 * pad * np.clip(xp / 0.6, 0, 1) * np.clip((e * 16 - xp) / 0.6, 0, 1))
            if k % 4 == 0:
                xb = seg(e * 3); add(s, g * 0.08 * np.sin(2 * np.pi * hz(ch[0] - 24) * xb) * np.exp(-xb * 3))
            if k % 4 == 2: add(s, g * 0.02 * rng.standard_normal(len(seg(0.05))) * np.exp(-seg(0.05) * 70))
            k += 1; s += e
    def dron(s, tend, g=0.08):
        xd = seg(tend - s); add(s, g * (np.sin(2 * np.pi * 41 * xd) + 0.5 * np.sin(2 * np.pi * 61.7 * xd)) * np.clip(xd / 1.5, 0, 1))
    def golpe(s, g=0.5):
        x = seg(0.6); add(s, g * (np.sin(2 * np.pi * (40 + 30 * np.exp(-x * 12)) * x) * np.exp(-x * 6) + 0.4 * low[:len(x)] * np.exp(-x * 8)))
    def viento(s, tend, g=0.05):
        i0 = int(s * sr); x = seg(tend - s); add(s, g * viento_n[i0:i0 + len(x)] * (0.6 + 0.4 * np.sin(2 * np.pi * x / 3.1)))
    def zuup(s, d=1.2, g=0.25, down=True):
        x = seg(d); f0 = (1200 * np.exp(-x * 2.5) + 150) if down else (150 + 900 * x / d)
        add(s, g * np.sin(2 * np.pi * np.cumsum(f0) / sr) * np.sin(np.pi * x / d))
    def bip(s, f=1800, d=0.08, g=0.12):
        x = seg(d); add(s, g * np.sin(2 * np.pi * f * x) * np.exp(-x * 20))
    def motor(s, tend, g=0.05):
        x = seg(tend - s); add(s, g * np.sin(2 * np.pi * np.cumsum(90 + 15 * np.sin(2 * np.pi * 3 * x)) / sr) * np.clip(x / 0.2, 0, 1))
    def latido(s, tend, g=0.2):
        k = 0
        while s + k * 0.8 < tend:
            for o in (0, 0.18):
                x = seg(0.15); add(s + k * 0.8 + o, g * np.sin(2 * np.pi * 55 * x) * np.exp(-x * 25))
            k += 1
    def girar(k, f0, f1, enc):
        t0, t1 = spin_t(k, f0, f1)
        xr = seg(t1 - t0); add(t0, 0.06 * bp(150, 600)[:len(xr)] * (0.6 + 0.4 * np.sin(2 * np.pi * 18 * xr)))
        prev = int(ang_spin(t0, k, enc, f0, f1) / 22.5)
        for j in range(int((t1 - t0) * FPS) + 2):
            T = t0 + j / FPS; a = ang_spin(T, k, enc, f0, f1)
            if int(a / 22.5) != prev:
                prev = int(a / 22.5); xc = seg(0.03); add(T, 0.25 * np.exp(-xc * 200) * np.sin(2 * np.pi * 2500 * xc))
        x = seg(1.2); add(t1, 0.35 * np.exp(-x * 2.5) * (np.sin(2 * np.pi * 392 * x) + np.sin(2 * np.pi * 466 * x) + np.sin(2 * np.pi * 587 * x)) / 3)
    # recuerdo + decisión
    dron(S_[0], S_[2], 0.07); viento(S_[0], S_[4], 0.08)
    for k in range(3): zuup(S_[0] + k * DURS[0] / 3, 0.4, 0.12)
    golpe(S_[1] + 0.5, 0.5)
    golpe(S_[3] + 0.1, 0.3)
    # cueva oscura
    dron(S_[4], S_[RK], 0.09); musica(S_[5], S_[8], 0.35, dark=True)
    for k in range(4): bip(S_[5] + 0.3 + k * 0.5, 900 + k * 120, 0.12, 0.08)
    for k in range(3): bip(S_[7] + 0.2 + k * 0.12, 1400 + k * 300)
    latido(S_[8], S_[11], 0.22)
    for k in range(6):   # clic-clac
        xc = seg(0.04); add(S_[8] + 0.3 + k * 0.22, 0.3 * np.exp(-xc * 120) * np.sin(2 * np.pi * (900 + 400 * (k % 2)) * xc))
    # ruleta → MARCIANOS
    x = seg(1.5); add(S_[RK] + 0.1, 0.3 * np.exp(-x * 2) * (np.sin(2 * np.pi * 523 * x) + np.sin(2 * np.pi * 659 * x) + np.sin(2 * np.pi * 784 * x)) / 3)
    dron(S_[RK], S_[RK + 1], 0.09); girar(RK, 0.2, 0.9, 4)
    golpe(S_[12] + 0.05, 0.6); zuup(S_[12] + DURS[12] * 0.45, 0.8, 0.2, down=True)
    musica(S_[13], S_[17], 0.45)
    for k in range(2): bip(S_[13] + 0.05 + k * 0.18, 2600 - k * 800, 0.1, 0.15)
    for k in range(int(DURS[15] / 0.7)): bip(S_[15] + k * 0.7, 3000, 0.05, 0.1)
    for k in range(8): bip(S_[17] + k * 0.25, 1500, 0.08, 0.12)
    musica(S_[18], S_[19], 0.35)
    dron(S_[19], S_[21], 0.1); latido(S_[19] + DURS[19] * 0.45, S_[21], 0.25)
    for k in range(10):   # ñac ñac
        xc = seg(0.06); add(S_[19] + DURS[19] * 0.5 + k * 0.15, 0.2 * np.exp(-xc * 60) * low[:len(xc)])
    golpe(S_[20] + DURS[20] * 0.6, 0.35)
    viento(S_[21], S_[23], 0.1); dron(S_[21], S_[24], 0.08)
    musica(S_[22], S_[23], 0.3)
    latido(S_[23], S_[24], 0.22)
    musica(S_[24], TOTAL, 0.55)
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

