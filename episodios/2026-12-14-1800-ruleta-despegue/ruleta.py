#!/usr/bin/env python3
"""LA RULETA DE NICO · T8: ¡ATRAPADO EN MARTE! · Capítulo 3/3 FINAL (el túnel, ¡despiertan!, Glup héroe, despegue).
Base: cap. 2/3. Sin votos (el 2/3 aún no sale) → la opción con más tensión: 1 túnel por el nido de los come-metal.
Datos: atardeceres azules en Marte (NASA/JPL, Curiosity 2015); viaje Marte→Tierra ≈ 7 meses (NASA).
Cierre: la ruleta de la próxima serie cae en ??? → el público elige 1 TITANIC / 2 ZOMBIS."""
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
    [("Antes,", []), ("en La Ruleta", ["Ruleta"]), ("de Nico:", []), ("una cueva oscura,", ["cueva"]), ("un marciano", []), ("llamado Glup…", ["Glup…"]), ("y un nido", []), ("de come-metal", ["come-metal"])],
    [("Nico eligió", []), ("la uno:", ["uno:"]), ("¡el túnel corto", ["túnel"]), ("por el nido!", ["nido!"])],
    [("Rovi,", []), ("baja las luces.", ["luces."]), ("Pasamos", []), ("en silencio,", ["silencio,"]), ("de puntitas", ["puntitas"])],
    [("¿En silencio?", ["silencio?"]), ("Muchacho,", []), ("mis ruedas", []), ("rechinan", ["rechinan"]), ("desde hace", []), ("doce años", ["doce"])],
    [("Paso a paso…", []), ("los come-metal", ["come-metal"]), ("roncan", ["roncan"])],
    [("Y entonces…", []), ("a Rovi", []), ("se le cae", []), ("una tuerca", ["tuerca"])],
    [("La ruleta gira", ["ruleta"]), ("para ver", []), ("qué pasa ahora…", ["ahora…"])],
    [("¡Se despiertan!", ["despiertan!"]), ("Y tienen hambre", ["hambre"]), ("de robot", ["robot"])],
    [("¡Corran!", ["¡Corran!"]), ("¡Yo voy", []), ("a cuatro centímetros", ["cuatro"]), ("por segundo!", [])],
    [("¡Glup!", ["¡Glup!"]), ("¿Qué les gusta", []), ("más que", []), ("el metal?", ["metal?"])],
    [("¡Bip!", ["¡Bip!"]), ("Las piedras", []), ("brillantes…", ["brillantes…"]), ("pero son", []), ("MIS piedras", ["MIS"])],
    [("Glup mira", []), ("su colección…", ["colección…"]), ("y la lanza", ["lanza"]), ("al otro lado", []), ("del nido", [])],
    [("Los come-metal", ["come-metal"]), ("se van detrás", []), ("de las piedras.", ["piedras."]), ("¡Ñam, ñam!", ["¡Ñam,", "ñam!"])],
    [("¡Glup,", []), ("eres un héroe!", ["héroe!"])],
    [("Sí.", []), ("Un héroe", []), ("pobre", ["pobre"])],
    [("Salen del túnel", []), ("justo debajo", []), ("de la nave.", ["nave."]), ("Oxígeno:", ["Oxígeno:"]), ("diez por ciento", ["diez"])],
    [("Dato real:", ["real:"]), ("en Marte", ["Marte"]), ("el cielo es rojizo", ["rojizo"]), ("de día…", []), ("pero los atardeceres", ["atardeceres"]), ("son azules", ["azules"])],
    [("¡Rovi,", []), ("vente conmigo", []), ("a la Tierra!", ["Tierra!"])],
    [("No, muchacho.", []), ("Todavía me faltan", []), ("muchas piedras", ["piedras"]), ("por fotografiar", ["fotografiar"])],
    [("Además…", []), ("ahora tengo", []), ("ayudante", ["ayudante"])],
    [("¡Y salgo", []), ("en todas", ["todas"]), ("las fotos!", ["fotos!"])],
    [("Tres,", ["Tres,"]), ("dos,", ["dos,"]), ("uno…", ["uno…"]), ("¡despegue!", ["¡despegue!"])],
    [("Dato real:", ["real:"]), ("un viaje", []), ("de Marte", ["Marte"]), ("a la Tierra", ["Tierra"]), ("dura unos", []), ("siete meses", ["siete", "meses"])],
    [("¿Siete meses?", ["meses?"]), ("¡Mejor tomo", []), ("el portal!", ["portal!"])],
    [("Fin de", []), ("¡Atrapado en Marte!", ["Marte!"]), ("Y ahora,", []), ("la ruleta elige", ["ruleta"]), ("la próxima serie…", ["serie…"])],
    [("Nos vemos", []), ("en otro mundo", ["mundo"]), ("hipotético", ["hipotético"])],
    [("¿Qué serie sigue?", ["serie"]), ("Comenta uno,", ["uno,"]), ("Titanic…", ["Titanic…"]), ("o dos,", ["dos,"]), ("zombis", ["zombis"])],
]
RK = 6
DURS[0] += 0.4; DURS[RK] += 2.4; DURS[7] += 0.3; DURS[21] += 1.2; DURS[24] += 2.6; DURS[26] += 1.8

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
    return lerp(40, 10, clamp((T - STARTS[1]) / (STARTS[15] + 1.0 - STARTS[1])))

def nubes_cara(dr, *a, **k): pass

# ------------------------------------------------------------ insignias
def badge(img, T):
    d = ImageDraw.Draw(img)
    f = font(36)
    d.rounded_rectangle([36, 110, 36 + f.getlength("LA RULETA DE NICO") + 44, 170], radius=16, fill=(230, 40, 50), outline=INK, width=5)
    d.text((58, 140), "LA RULETA DE NICO", font=f, fill=(255, 255, 255), anchor="lm")
    txt = "CAPÍTULO 3/3"
    x1 = W - 36; x0 = x1 - f.getlength(txt) - 44
    d.rounded_rectangle([x0, 110, x1, 170], radius=16, fill=(255, 214, 10), outline=INK, width=5)
    d.text((x0 + 22, 140), txt, font=f, fill=INK, anchor="lm")
    f2 = font(30); t2 = "¡ATRAPADO EN MARTE!"
    d.rounded_rectangle([36, 182, 36 + f2.getlength(t2) + 40, 230], radius=14, fill=(214, 100, 50), outline=INK, width=4)
    d.text((56, 206), t2, font=f2, fill=(255, 255, 255), anchor="lm", stroke_width=3, stroke_fill=INK)
    if T < STARTS[1] or T >= STARTS[21]: return
    f3 = font(34); t3 = "NOCHE 1 · TÚNEL" if T < STARTS[15] else "SOL 2 DE 3"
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

# ------------------------------------------------------------ planos (CAPÍTULO 3/3 · FINAL)
SEG_CAP3 = [("¡DESPIERTAN!", (130, 70, 160)), ("DERRUMBE", (120, 90, 70)), ("???", (30, 26, 40)), ("SIN O2", (60, 150, 210)),
            ("TERREMOTO", (200, 110, 50)), ("NADA", (90, 90, 90)), ("METEORITO", (110, 90, 80)), ("GLUP HUYE", (80, 170, 90))]
GEMAS = ((100, 236, 255), (230, 130, 255), (255, 210, 90))

def gema(dr, x, y, r, c):
    dr.poly([(x - r, y), (x, y - r * 1.7), (x + r, y), (x, y + r * 0.9)], c)

def llama(dr, x, y, s, t):
    for j, (c, w, h) in enumerate((((255, 120, 40), 110, 520), ((255, 200, 60), 70, 380), ((255, 250, 210), 34, 220))):
        hh = h * (0.85 + 0.15 * math.sin(t * 40 + j))
        dr.poly([(x - w * s, y), (x + w * s, y), (x, y + hh * s)], c, nolin=True)

def espacio(dr, t, seed=1):
    dr.rrect(-2000, -2000, 3000, 4000, 0, (14, 16, 40))
    for k in range(90):
        x = (k * 173 + seed * 31) % 1400 - 160; y = (k * 311) % 2300 - 200
        r = 2 + (k % 3) * 1.5
        dr.ell(x, y, r, r, (255, 255, 255) if (k + int(t * 3)) % 7 else (150, 200, 255), nolin=True)

@shot
def s01(t, D, T):    # ANTES: cueva, Glup, nido de come-metal
    u = t / D; part = min(2, int(u * 3)); tp = t - part * D / 3
    cam = Cam(540, 1150, 1.05 + 0.05 * tp)
    dr = D_(cam); cueva_int(dr, t, 1450, seed=2 + part)
    if part == 0:
        r = rovi(dr, 700, 1800, 0.5, t, expr="shock", face=-1)
        nico(dr, 340, 1800, 0.45, t, traje=AS, arms=(60, 60), elbows=(80, 80), expr="nervous", look=(1, 0))
    elif part == 1:
        glup(dr, 540, 1850, 1.5, t, expr="smug", look=(0, 0.2), saluda=True, piedra=False)
    else:
        dr.chord(540, 1500, 420, 520, 180, 360, (18, 8, 14))
        for k, (x, s_) in enumerate(((380, 0.75), (700, 0.8), (540, 0.55))):
            comemetal(dr, x, 1480 - k * 40, s_, t, face=(-1) ** k, k=k, sombra=False)
    f = tinta(dr); f = oscuro(f, [(W / 2, H * 0.6, 650, 0.9)], base=0.35)
    img = sepia(acabado(f, T), 0.5); d = ImageDraw.Draw(img)
    d.polygon([(0, 300), (W, 270), (W, 420), (0, 450)], fill=(30, 26, 40), outline=INK, width=8)
    d.text((540, 362), "ANTES EN LA RULETA…", font=font(70), fill=(255, 214, 10), anchor="mm", stroke_width=6, stroke_fill=INK)
    return img, (4 * math.exp(-tp * 8))

@shot
def s02(t, D, T):    # el dilema del cap. 2 → gana la 1 (túnel)
    cam = Cam(540, 1150, lerp(1.0, 1.12, ease(t / D)))
    dr = D_(cam)
    cueva_int(dr, t, 1450, seed=4)
    dr.rrect(540, -2000, 3000, 4000, 0, (40, 50, 90))
    for k in range(30): dr.ell(560 + (k * 97) % 540, 300 + (k * 173) % 900, 4, 4, (255, 255, 255), nolin=True)
    dr.rrect(540, 1450, 3000, 4000, 0, (90, 90, 130))
    dr.chord(270, 1450, 220, 300, 180, 360, (18, 8, 14))
    comemetal(dr, 270, 1440, 0.32, t, face=1, sombra=False)
    nico(dr, 540, 1880, 0.5, t, traje=AS, arms=(150, 30), elbows=(-20, 0), expr="happy", look=(-1, 0))
    dr.line([(540, -100), (540, 1500)], INK, 10)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    for x, n, l1, col, win in ((270, "1", "TÚNEL", (120, 60, 150), True), (810, "2", "CAMINO LARGO", (40, 90, 180), False)):
        p = (1.25 if win and t > 0.5 else 1.0); r = 80 * p
        dim = (not win) and t > 0.5
        d.ellipse([x - r, 520 - r, x + r, 520 + r], fill=(120, 120, 120) if dim else (255, 214, 10), outline=INK, width=10)
        d.text((x, 520), n, font=font(110 * p), fill=INK, anchor="mm")
        d.rounded_rectangle([x - 240, 620, x + 240, 720], radius=26, fill=(90, 90, 90) if dim else col, outline=INK, width=7)
        d.text((x, 670), l1, font=font(50), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=INK)
    if t > 0.5: burst(img, "¡LA 1!", 270, 880, 120, t - 0.5, col=(255, 222, 40), ang=-8)
    return img, 0

@shot
def s03(t, D, T):    # Nico susurra: baja las luces, de puntitas
    cam = Cam(540, 1080, 1.95)
    dr = D_(cam); cueva_int(dr, t, 1250, seed=4)
    nico(dr, 540, 1660, 0.62, t, traje=AS, arms=(150, 60), elbows=(-60, 90), expr="nervous", mouth=boca(2, t) * 0.6, look=(0.6, 0), sweat=True)
    f = tinta(dr); f = oscuro(f, [(W * 0.55, H * 0.45, 560, 0.9)], base=0.14)
    img = acabado(f, T)
    burst(img, "SHHH…", 540, 470, 120, t - 0.2, col=(150, 230, 255), ang=-5)
    return img, 0

@shot
def s04(t, D, T):    # Rovi: mis ruedas rechinan desde hace 12 años (¡ÑIIIC!)
    cam = Cam(540, 1050, 1.25)
    dr = D_(cam); cueva_int(dr, t, 1350, seed=4)
    r = rovi(dr, 540, 1900, 1.0, t, mouth=boca(3, t), expr="smug", face=-1, look=(-0.3, -0.1), mov=t * 0.6)
    f = tinta(dr); f = oscuro(f, luces_rovi(cam, r, 1.0, fuerza=0.5) + [(W / 2, H * 0.55, 650, 0.5)], base=0.22)
    img = acabado(f, T)
    if t > tl(3, 0.55): burst(img, "¡ÑIIIC!", 300, 1250, 100, t - tl(3, 0.55), col=(255, 150, 80), ang=10)
    return img, (1.5 if t > tl(3, 0.55) else 0)

@shot
def s05(t, D, T):    # de puntitas por el nido: los come-metal roncan
    u = t / D
    cam = Cam(lerp(400, 680, u), 1520, 1.45)
    dr = D_(cam); cueva_int(dr, t, 1500, seed=5, cristales=False)
    for k, (x, s_) in enumerate(((150, 0.5), (430, 0.45), (760, 0.55), (1020, 0.5))):
        comemetal(dr, x, 1560 + (k % 2) * 40, s_, t * 0.15, face=(-1) ** k, k=k, sombra=False)
    bob = 18 * abs(math.sin(t * 5))
    nico(dr, lerp(300, 620, u), 1880 - bob, 0.4, t, traje=AS, arms=(40, 160), elbows=(60, -40), expr="nervous", look=(1, 0.3))
    rovi(dr, lerp(70, 380, u), 1890, 0.26, t, expr="shock", face=1, look=(0.5, 0), mov=t)
    glup(dr, lerp(560, 860, u), 1890 - bob, 0.42, t, expr="shock", look=(-0.5, 0.2), piedra=True)
    f = tinta(dr); f = oscuro(f, [(W * 0.5, H * 0.72, 700, 0.85)], base=0.22)
    img = acabado(f, T); d = ImageDraw.Draw(img)
    for k, x in enumerate((150, 430, 760, 1020)):
        X, Y = cam.p(x, 1420)
        for j in range(3):
            z = ((t * 0.8 + j * 0.33 + k * 0.2) % 1)
            d.text((X + 30 * j + 40 * z, Y - 160 * z - 30 * j), "z", font=font(int(40 + 30 * j)), fill=(220, 200, 255), anchor="mm", stroke_width=4, stroke_fill=INK)
    return img, 0

@shot
def s06(t, D, T):    # ¡CLANG! se le cae una tuerca a Rovi
    u = t / D
    cam = Cam(540, 1500, 2.2)
    dr = D_(cam); cueva_int(dr, t, 1700, seed=5, cristales=False)
    yy = lerp(1100, 1690, min(1, u * 1.8) ** 2)
    dr.ell(540, 1720, 260, 40, (70, 36, 32), nolin=True)
    tuerca(dr, 540, yy, 46, t * 9)
    f = tinta(dr); f = oscuro(f, [(W / 2, H * 0.55, 520, 1.0)], base=0.15)
    img = acabado(f, T)
    hit = u * 1.8 >= 1
    if hit: burst(img, "¡CLANG!", 540, 480, 150, t - D / 1.8, col=(255, 222, 40), ang=-7)
    return img, (8 * math.exp(-(t - D / 1.8) * 6) if hit else 0)

@shot
def s07(t, D, T):    # la ruleta: ¿qué pasa ahora? → ¡DESPIERTAN!
    t0, t1 = spin_t(RK, 0.2, 0.9)
    stop = T > t1
    cam = Cam(540, 930, lerp(1.0, 1.12, ease(t / D)))
    dr = D_(cam); escenario_ruleta(dr, t); ruleta_con(dr, SEG_CAP3, 540, 1080, 300, ang_spin(T, RK, 0, 0.2, 0.9), t, glow_seg=0 if stop else None)
    f = tinta(dr)
    for x in (300, 780): add_cono(f, x, -50, 1700, 60, 520, (255, 236, 180), 0.3)
    if stop: add_glow(f, 540, 760, 260, (200, 120, 255), 0.6)
    img = acabado(f, T)
    if stop: burst(img, "¡DESPIERTAN!", 540, 1500, 120, T - t1, col=(220, 150, 255), ang=-5)
    return img, (2 * math.sin(T * 40) if t0 < T < t1 else (6 * math.exp(-(T - t1) * 5) if stop else 0))

@shot
def s08(t, D, T):    # los come-metal se despiertan: ojos amarillos por todas partes
    u = t / D
    cam = Cam(540, 1300, lerp(1.0, 1.15, ease(u)))
    dr = D_(cam); cueva_int(dr, t, 1600, seed=5, cristales=False)
    for k, (x, y, s_) in enumerate(((200, 1650, 0.7), (540, 1720, 0.9), (880, 1650, 0.7), (360, 1450, 0.45), (720, 1450, 0.45))):
        comemetal(dr, x, y - 60 * ease(min(1, u * 2)), s_, t, face=(-1) ** k, k=k, sombra=False)
    f = tinta(dr)
    luces = [(*cam.p(x, y - 140), 300 * s_, 0.9) for x, y, s_ in ((200, 1650, 0.7), (540, 1720, 0.9), (880, 1650, 0.7))]
    f = oscuro(f, luces + [(W / 2, H * 0.65, 700, 0.5)], base=0.16, tint=(1.1, 0.8, 1.2))
    img = acabado(f, T)
    burst(img, "¡ÑAC ÑAC!", 540, 480, 120, t - 0.2, col=(220, 150, 255), ang=-6)
    return img, 2 * abs(math.sin(t * 20))

@shot
def s09(t, D, T):    # Rovi en pánico: ¡corran! voy a 4 cm/s
    cam = Cam(540, 1080, 1.3)
    dr = D_(cam); cueva_int(dr, t, 1350, seed=6)
    comemetal(dr, 180, 1700, 0.8, t * 1.5, face=1, k=1, sombra=False)
    r = rovi(dr, 620, 1900, 0.95, t, mouth=boca(8, t), expr="shock", face=1, look=(0.5, -0.4), cuello=1.1, mov=t * 3)
    f = tinta(dr); f = oscuro(f, luces_rovi(cam, r, 0.95, face=1) + [(W / 2, H * 0.55, 700, 0.6)], base=0.25)
    img = acabado(f, T); d = ImageDraw.Draw(img)
    for j in range(10):
        y = 700 + j * 110; x = (j * 233 + t * 1600) % (W + 300) - 300
        d.line([(x, y), (x + 160, y)], fill=(255, 255, 255), width=6)
    if t > tl(8, 0.45):
        d.rounded_rectangle([60, 880, 520, 990], radius=28, fill=(255, 214, 10), outline=INK, width=8)
        d.text((290, 935), "4 cm/s", font=font(70), fill=INK, anchor="mm")
    return img, 3 * abs(math.sin(t * 22))

@shot
def s10(t, D, T):    # Nico corre: ¡Glup! ¿qué les gusta más que el metal?
    cam = Cam(540, 1080, 1.85)
    dr = D_(cam); cueva_int(dr, t, 1250, seed=6)
    nico(dr, 540, 1660 - 20 * abs(math.sin(t * 9)), 0.62, t, traje=AS, arms=(20, 160), elbows=(40, -10), expr="worried", mouth=boca(9, t), look=(1, 0.3), sweat=True)
    f = tinta(dr); f = oscuro(f, [(W * 0.5, H * 0.45, 600, 1.0)], base=0.22)
    img = acabado(f, T)
    if t > tl(9, 0.4): burst(img, "¿QUÉ LES GUSTA?", 540, 470, 90, t - tl(9, 0.4), col=(120, 220, 255), ang=6)
    return img, 2 * abs(math.sin(t * 9))

@shot
def s11(t, D, T):    # Glup abraza sus piedras: ¡son MIS piedras!
    u = t / D
    cam = Cam(540, 1150, 1.0)
    dr = D_(cam); cueva_int(dr, t, 1450, seed=6)
    for k in range(9):
        x = 700 + (k % 4) * 75 - (k // 4) * 40; y = 1840 - (k // 4) * 60
        gema(dr, x, y, 40, GEMAS[k % 3])
    glup(dr, 440, 1880, 1.9, t, mouth=boca(10, t), expr="happy" if u < 0.45 else "angry", look=(0.6, 0.1), brazo=0.6)
    f = tinta(dr)
    for k in range(4): add_glow(f, 700 + k * 75, 1800, 60, (160, 230, 255), 0.45)
    f = oscuro(f, [(W * 0.5, H * 0.55, 700, 1.0)], base=0.3)
    img = acabado(f, T)
    if t > tl(10, 0.6): burst(img, "¡MIS PIEDRAS!", 540, 470, 110, t - tl(10, 0.6), col=(130, 240, 110), ang=-6)
    return img, 0

@shot
def s12(t, D, T):    # Glup lanza su colección al otro lado del nido
    u = t / D
    cam = Cam(540, 1250, 1.0)
    dr = D_(cam); cueva_int(dr, t, 1600, seed=5, cristales=False)
    k0 = 0.45
    thr = u > k0
    glup(dr, 260, 1880, 0.9, t, expr="sad" if not thr else "shock", look=(0.8, -0.5), brazo=1.0 if thr else 0.2, piedra=not thr)
    if thr:
        v = (u - k0) / (1 - k0)
        for k in range(9):
            p = clamp(v * 1.3 - k * 0.04)
            x = lerp(320, 980, p); y = 1600 - 900 * 4 * p * (1 - p) + k * 12
            gema(dr, x + (k % 3) * 30, y, 26, GEMAS[k % 3])
    f = tinta(dr)
    f = oscuro(f, [(W * 0.25, H * 0.75, 500, 0.9), (W * 0.65, H * 0.45, 650, 0.7)], base=0.25)
    img = acabado(f, T)
    if thr: burst(img, "¡FIUUU!", 700, 460, 110, t - k0 * D, col=(255, 222, 40), ang=8)
    return img, 0

@shot
def s13(t, D, T):    # los come-metal se van detrás de las piedras: ¡ÑAM ÑAM!
    u = t / D
    cam = Cam(540, 1300, 1.0)
    dr = D_(cam); cueva_int(dr, t, 1600, seed=5, cristales=False)
    for k in range(5): gema(dr, 940 + (k % 3) * 40, 1700 - (k // 3) * 50, 30, GEMAS[k % 3])
    for k in range(4):
        comemetal(dr, lerp(100 + k * 120, 760 + k * 50, ease(u)), 1720 - (k % 2) * 90, 0.5, t * 2, face=1, k=k, sombra=False)
    nico(dr, 140, 1880, 0.32, t, traje=AS, arms=(150, 150), elbows=(0, 0), expr="happy_eyes", look=(1, 0))
    f = tinta(dr)
    for k in range(3): add_glow(f, *cam.p(960 + k * 40, 1680), 70, (160, 230, 255), 0.5)
    f = oscuro(f, [(W * 0.75, H * 0.75, 600, 0.9), (W * 0.2, H * 0.8, 400, 0.7)], base=0.28)
    img = acabado(f, T)
    if u > 0.5: burst(img, "¡ÑAM ÑAM!", 540, 480, 130, t - 0.5 * D, col=(220, 150, 255), ang=-6)
    return img, 0

@shot
def s14(t, D, T):    # Nico: ¡Glup, eres un héroe!
    cam = Cam(540, 1080, 1.75)
    dr = D_(cam); cueva_int(dr, t, 1300, seed=7)
    nico(dr, 540, 1680, 0.62, t, traje=AS, arms=(165, 165), elbows=(-10, 10), expr="happy_eyes", mouth=boca(13, t), look=(0, -0.3))
    f = tinta(dr); brillos_cristales(f, cam, 1300)
    f = oscuro(f, [(W * 0.5, H * 0.45, 650, 1.0)], base=0.32)
    img = acabado(f, T)
    burst(img, "¡HÉROE!", 540, 470, 140, t - 0.25, col=(255, 222, 40), ang=-6)
    return img, 0

@shot
def s15(t, D, T):    # Glup sin piedras: un héroe pobre
    cam = Cam(540, 1150, 1.0)
    dr = D_(cam); cueva_int(dr, t, 1450, seed=7)
    glup(dr, 540, 1880, 2.0, t, mouth=boca(14, t), expr="sad", look=(0, 0.6), brazo=0.0, piedra=False)
    f = tinta(dr); f = oscuro(f, [(W * 0.5, H * 0.6, 640, 1.0)], base=0.3)
    img = acabado(f, T); d = ImageDraw.Draw(img)
    ty = 1180 + ((t * 300) % 300)
    d.ellipse([600, ty, 630, ty + 44], fill=(140, 210, 255), outline=INK, width=4)
    if t > 0.3: burst(img, "…POBRE", 540, 470, 120, t - 0.3, col=(200, 200, 210), ang=5)
    return img, 0

@shot
def s16(t, D, T):    # salen del túnel justo debajo de la nave · oxígeno 10 %
    u = t / D
    cam = Cam(540, lerp(1300, 1050, ease(u)), lerp(1.15, 1.0, ease(u)))
    dr = D_(cam); marte(dr, t, 1400, seed=5)
    nave(dr, 540, 1520, 1.25, t)
    dr.chord(220, 1700, 200, 170, 180, 360, (40, 18, 20))
    nico(dr, 300, 1820, 0.4, t, traje=AS, arms=(165, 30), elbows=(-10, 20), expr="happy", look=(1, -1))
    rovi(dr, 760, 1830, 0.28, t, expr="happy", face=-1, look=(-0.4, -0.8))
    glup(dr, 520, 1840, 0.36, t, expr="happy", look=(0, -0.8), saluda=True, piedra=False)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    if t > tl(15, 0.55):
        d.rounded_rectangle([200, 470, 880, 690], radius=40, fill=(30, 36, 60), outline=INK, width=10)
        d.text((540, 530), "OXÍGENO", font=font(54), fill=(150, 236, 255), anchor="mm")
        d.rounded_rectangle([250, 580, 830, 650], radius=20, fill=(10, 14, 30))
        col = (230, 60, 60) if int(t * 5) % 2 else (255, 120, 60)
        d.rounded_rectangle([256, 586, 256 + 568 * 0.1, 644], radius=16, fill=col)
        d.text((540, 615), "10 %", font=font(44), fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=INK)
    return img, 0

@shot
def s17(t, D, T):    # DATO: cielo rojizo de día, atardeceres azules
    u = t / D
    blue = u > 0.42
    cam = Cam(540, 1150, 1.0)
    dr = D_(cam); marte(dr, t, 1350, modo="atardecer" if blue else "dia", seed=6, lunas=False)
    nave(dr, 860, 1500, 0.55, t)
    nico(dr, 300, 1800, 0.42, t, traje=AS, arms=(60, 60), elbows=(60, 60), expr="happy_eyes", look=(0.2, -1))
    glup(dr, 520, 1810, 0.38, t, expr="happy", look=(-0.2, -1), piedra=False)
    f = tinta(dr)
    if blue: add_glow(f, *cam.p(540, 1310), 320, (120, 190, 255), 0.7)
    img = acabado(f, T); d = ImageDraw.Draw(img)
    card_dato(d, 300)
    lab = "ATARDECER AZUL" if blue else "DE DÍA: ROJIZO"
    k = eob(min(1, (t - (0.42 * D if blue else 0.15)) / 0.3)) if t > (0.42 * D if blue else 0.15) else 0
    if k > 0:
        d.rounded_rectangle([170, 560, 910, 670], radius=30, fill=(60, 120, 220) if blue else (200, 100, 60), outline=INK, width=8)
        d.text((540, 615), lab, font=font(int(62 * k) + 1), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=INK)
    return img, 0

@shot
def s18(t, D, T):    # Nico: ¡Rovi, vente conmigo a la Tierra!
    cam = Cam(560, 1300, 1.4)
    dr = D_(cam); marte(dr, t, 1250, modo="atardecer", seed=6, lunas=False)
    nave(dr, 160, 1700, 0.7, t)
    nico(dr, 430, 1860, 0.6, t, traje=AS, arms=(100, 20), elbows=(10, 10), expr="happy", mouth=boca(17, t), look=(1, 0))
    rovi(dr, 860, 1880, 0.42, t, expr="sad", face=-1, look=(-0.6, -0.3))
    f = tinta(dr); add_glow(f, *cam.p(540, 1210), 260, (120, 190, 255), 0.4)
    img = acabado(f, T)
    if t > tl(17, 0.5): burst(img, "¡A LA TIERRA!", 540, 470, 100, t - tl(17, 0.5), col=(120, 220, 255), ang=-5)
    return img, 0

@shot
def s19(t, D, T):    # Rovi: me faltan muchas piedras por fotografiar
    cam = Cam(540, 1050, 1.25)
    dr = D_(cam); marte(dr, t, 1100, modo="atardecer", seed=7, lunas=False)
    for k in range(5): roca(dr, 120 + k * 220, 1300 + (k % 2) * 30, 0.18 + (k % 3) * 0.05)
    r = rovi(dr, 540, 1900, 1.0, t, mouth=boca(18, t), expr="sad", face=-1, look=(-0.2, 0.2))
    f = tinta(dr); add_glow(f, *cam.p(540, 1060), 200, (120, 190, 255), 0.35)
    img = acabado(f, T)
    if t > tl(18, 0.55):
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([210, 450, 870, 560], radius=28, fill=(255, 255, 255), outline=INK, width=8)
        d.text((540, 505), "FOTOS: 384.220…", font=font(58), fill=INK, anchor="mm")
    return img, 0

@shot
def s20(t, D, T):    # Rovi: ahora tengo ayudante (Glup sube a su cabeza)
    u = t / D
    cam = Cam(540, 1050, 1.2)
    dr = D_(cam); marte(dr, t, 1100, modo="atardecer", seed=7, lunas=False)
    r = rovi(dr, 540, 1900, 0.95, t, mouth=boca(19, t), expr="happy", face=-1, look=(-0.1, -0.6))
    hx, hy = r["head"]
    jy = hy - 95 - 260 * max(0, math.sin(math.pi * min(1, u * 1.6))) if u < 0.62 else hy - 95
    glup(dr, hx + 10, jy, 0.62, t, expr="happy", look=(0, 0.4), saluda=u > 0.62, piedra=False, sombra=False)
    f = tinta(dr); add_glow(f, *cam.p(540, 1060), 200, (120, 190, 255), 0.35)
    img = acabado(f, T)
    if u > 0.62: burst(img, "AYUDANTE", 540, 470, 110, t - 0.62 * D, col=(130, 240, 110), ang=-5)
    return img, 0

@shot
def s21(t, D, T):    # Glup: ¡y salgo en todas las fotos! (flash)
    u = t / D
    cam = Cam(540, 1200, 1.0)
    dr = D_(cam); marte(dr, t, 1300, modo="atardecer", seed=8, lunas=False)
    glup(dr, 540, 1840, 1.6, t, mouth=boca(20, t), expr="happy", look=(0, -0.2), saluda=True, piedra=False)
    f = tinta(dr)
    fl = max(0, 1 - abs(u - 0.55) * 8)
    f = f * (1 - fl) + 255 * fl
    img = acabado(f, T); d = ImageDraw.Draw(img)
    if u > 0.6:
        lay = Image.new("RGBA", (360, 380), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        dl.rectangle([10, 10, 350, 370], fill=(250, 248, 240), outline=INK, width=6)
        dl.rectangle([30, 30, 330, 290], fill=(120, 110, 140))
        dl.ellipse([120, 110, 240, 250], fill=GL, outline=INK, width=4)
        dl.ellipse([155, 140, 205, 185], fill=(255, 255, 255), outline=INK, width=3)
        dl.text((180, 330), "FOTO N.º 384.221", font=font(26), fill=INK, anchor="mm")
        lay = lay.rotate(-8, expand=True, resample=Image.BICUBIC)
        img.paste(lay, (620, 330), lay)
    if u > 0.55: burst(img, "¡CLIC!", 300, 480, 110, t - 0.55 * D, col=(255, 222, 40), ang=-8)
    return img, 0

@shot
def s22(t, D, T):    # 3, 2, 1… ¡despegue!
    u = t / D
    lift = max(0, u - 0.55) / 0.45
    cam = Cam(540, lerp(1150, 900, lift), 1.0)
    dr = D_(cam); marte(dr, t, 1400, modo="atardecer", seed=5, lunas=True)
    ny = 1560 - 1800 * lift ** 2
    if lift > 0: llama(dr, 540, ny, 0.9, t)
    nave(dr, 540, ny, 1.0, t)
    r = rovi(dr, 860, 1900, 0.3, t, expr="happy", face=-1, look=(-0.6, -1))
    glup(dr, r["head"][0], r["head"][1] - 30, 0.24, t, expr="happy", look=(-0.5, -1), saluda=True, piedra=False, sombra=False)
    f = tinta(dr)
    if lift > 0:
        add_glow(f, *cam.p(540, ny + 200), 420, (255, 170, 60), 0.8)
        f = polvo(f, t, 0.35 * min(1, lift * 3), col=(200, 130, 90))
    img = acabado(f, T); d = ImageDraw.Draw(img)
    n = 3 - int(u / 0.55 * 3)
    if u < 0.55 and n >= 1:
        p = 1 + 0.4 * (1 - ((u / 0.55 * 3) % 1))
        d.text((540, 560), str(n), font=font(int(260 * p)), fill=(255, 222, 40), anchor="mm", stroke_width=14, stroke_fill=INK)
    if lift > 0: burst(img, "¡DESPEGUE!", 540, 520, 130, t - 0.55 * D, col=(255, 150, 60), ang=-6)
    return img, (6 * min(1, lift * 3) * abs(math.sin(t * 30)) if lift > 0 else 0)

@shot
def s23(t, D, T):    # DATO: de Marte a la Tierra ≈ 7 meses
    u = t / D
    cam = Cam(540, 960, 1.0)
    dr = D_(cam); espacio(dr, t)
    dr.ell(180, 1350, 110, 110, (200, 90, 50))
    dr.ell(900, 950, 120, 120, (60, 120, 220)); dr.ell(870, 920, 50, 36, (80, 180, 90), nolin=True); dr.ell(930, 1000, 40, 30, (80, 180, 90), nolin=True)
    p = ease(min(1, u * 1.1))
    pts = [(lerp(180, 900, q / 30), 1350 - 400 * (q / 30) - 260 * math.sin(math.pi * q / 30)) for q in range(31)]
    for q in range(0, 31, 2):
        if q / 30 <= p: dr.ell(*pts[q], 7, 7, (255, 255, 255), nolin=True)
    i = min(30, int(p * 30)); x, y = pts[i]
    dr.rrect(x - 26, y - 70, x + 26, y + 30, 20, (240, 240, 246))
    f = tinta(dr); add_glow(f, *cam.p(900, 950), 200, (120, 180, 255), 0.4)
    img = acabado(f, T); d = ImageDraw.Draw(img)
    card_dato(d, 300)
    if t > tl(22, 0.5):
        d.rounded_rectangle([290, 1500, 790, 1620 - 0], radius=30, fill=(255, 255, 255), outline=INK, width=8)
        mes = 1 + int(min(6, (t - tl(22, 0.5)) / max(0.1, D - tl(22, 0.5)) * 7))
        d.text((540, 1560), f"MES {mes} DE 7", font=font(64), fill=(214, 80, 40), anchor="mm")
    return img, 0

@shot
def s24(t, D, T):    # Nico: ¿siete meses? ¡mejor tomo el portal!
    u = t / D
    cam = Cam(540, 1080, 1.6)
    dr = D_(cam); espacio(dr, t, seed=3)
    o = ease(max(0, u - 0.45) / 0.35)
    portal(dr, 820, 1000, 330, t, o)
    nico(dr, 450, 1640, 0.62, t, traje=AS, arms=(70, 165) if u > 0.5 else (60, 60), elbows=(80, -10) if u > 0.5 else (90, 90),
         expr="smug" if u > 0.5 else "shock", mouth=boca(23, t), look=(1, -0.2) if u > 0.5 else (0, 0))
    f = tinta(dr); add_glow(f, *cam.p(820, 1000), 420, (150, 120, 255), 0.6 * o)
    img = acabado(f, T)
    if u < 0.45: burst(img, "¿7 MESES?", 540, 470, 120, t - 0.1, col=(255, 150, 80), ang=-6)
    else: burst(img, "¡PORTAL!", 540, 470, 130, t - 0.45 * D, col=(150, 230, 255), ang=6)
    return img, 0

@shot
def s25(t, D, T):    # FIN + la ruleta elige la próxima serie → ???
    t0, t1 = spin_t(24, 0.25, 0.9)
    stop = T > t1
    cam = Cam(540, 930, lerp(1.0, 1.1, ease(t / D)))
    dr = D_(cam); escenario_ruleta(dr, t); ruleta_con(dr, SEG_SERIE, 540, 1080, 300, ang_spin(T, 24, 2, 0.25, 0.9), t, glow_seg=2 if stop else None)
    f = tinta(dr)
    for x in (300, 780): add_cono(f, x, -50, 1700, 60, 520, (255, 236, 180), 0.3)
    if stop: add_glow(f, 540, 760, 260, (255, 255, 255), 0.5)
    img = acabado(f, T); d = ImageDraw.Draw(img)
    if T < t0 + 0.6:
        d.rounded_rectangle([110, 1420, 970, 1560], radius=36, fill=(214, 100, 50), outline=INK, width=8)
        d.text((540, 1490), "FIN · ¡ATRAPADO EN MARTE!", font=font(50), fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=INK)
    if stop: burst(img, "¿¿¿???", 540, 1480, 130, T - t1, col=(255, 222, 40), ang=-5)
    return img, (2 * math.sin(T * 40) if t0 < T < t1 else (6 * math.exp(-(T - t1) * 5) if stop else 0))

@shot
def s26(t, D, T):    # Nico se despide en el portal
    u = t / D
    cam = Cam(540, 1000, 1.0)
    dr = D_(cam); escenario_ruleta(dr, t)
    portal(dr, 540, 1050, 380, t, 1.0)
    nico(dr, 540, 1540, 0.6, t, traje=AS, arms=(20, 165), elbows=(20, -10 + 25 * math.sin(t * 12)), expr="happy", mouth=boca(25, t), look=(0, -0.1))
    f = tinta(dr); add_glow(f, 540, 1050, 450, (150, 120, 255), 0.3)
    for x in (300, 780): add_cono(f, x, -50, 1700, 60, 520, (255, 236, 180), 0.25)
    img = acabado(f, T)
    return img, 0

@shot
def s27(t, D, T):    # ¿qué serie sigue? COMENTA 1 TITANIC o 2 ZOMBIS
    cam = Cam(540, 1000, 1.12)
    dr = D_(cam); escenario_ruleta(dr, t)
    ruleta_con(dr, SEG_SERIE, 540, 1150, 220, -t * 60, t)
    nico(dr, 200, 1900, 0.44, t, traje=AS, arms=(100, 170), elbows=(-20, 0), expr="happy", look=(0.6, -0.3))
    glup(dr, 540, 1900, 0.45, t, expr="happy", look=(0, -0.3), saluda=True, piedra=False)
    rovi(dr, 880, 1880, 0.33, t, expr="smug", face=-1, look=(-0.6, -0.2))
    f = tinta(dr)
    for x in (300, 780): add_cono(f, x, -50, 1700, 60, 520, (255, 236, 180), 0.3)
    img = acabado(f, T); d = ImageDraw.Draw(img)
    d.text((540, 330), "COMENTA", font=font(110), fill=(255, 255, 255), anchor="mm", stroke_width=12, stroke_fill=INK)
    for x, n, lab, col in ((270, "1", "TITANIC", (40, 60, 110)), (810, "2", "ZOMBIS", (90, 120, 60))):
        p = 1 + 0.1 * math.sin(t * 8 + int(n) * 3); r = 90 * p
        d.ellipse([x - r, 520 - r, x + r, 520 + r], fill=(255, 214, 10), outline=INK, width=10)
        d.text((x, 520), n, font=font(120 * p), fill=INK, anchor="mm")
        d.rounded_rectangle([x - 210, 630, x + 210, 730], radius=26, fill=col, outline=INK, width=7)
        d.text((x, 680), lab, font=font(56), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=INK)
    d.text((540, 520), "o", font=font(90), fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=INK)
    if t > D - 3.0:
        d.rounded_rectangle([150, 1380, 930, 1540], radius=36, fill=(255, 214, 10), outline=INK, width=8)
        d.text((540, 1435), "NUEVA SERIE", font=font(58), fill=INK, anchor="mm")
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
    dron(S_[0], S_[2], 0.07)
    for k in range(3): zuup(S_[0] + k * DURS[0] / 3, 0.4, 0.12)
    golpe(S_[1] + 0.5, 0.5)
    # sigilo en el nido
    dron(S_[2], S_[RK], 0.08); latido(S_[2], S_[5], 0.16)
    for k in range(3):   # ñiiic de ruedas
        x = seg(0.35); add(S_[3] + DURS[3] * 0.55 + k * 0.4, 0.08 * np.sin(2 * np.pi * np.cumsum(2200 + 600 * np.sin(2 * np.pi * 9 * x)) / sr) * np.sin(np.pi * x / 0.35))
    for k in range(int(DURS[4] / 0.9) + 1):   # ronquidos
        x = seg(0.6); add(S_[4] + k * 0.9, 0.12 * low[:len(x)] * np.sin(np.pi * x / 0.6) * (0.5 + 0.5 * np.sin(2 * np.pi * 30 * x)))
    xc = seg(0.5); add(S_[5] + DURS[5] / 1.8, 0.4 * np.exp(-xc * 9) * (np.sin(2 * np.pi * 1650 * xc) + 0.6 * np.sin(2 * np.pi * 2470 * xc)))
    golpe(S_[5] + DURS[5] / 1.8, 0.3)
    # ruleta → ¡DESPIERTAN!
    x = seg(1.5); add(S_[RK] + 0.1, 0.3 * np.exp(-x * 2) * (np.sin(2 * np.pi * 523 * x) + np.sin(2 * np.pi * 659 * x) + np.sin(2 * np.pi * 784 * x)) / 3)
    dron(S_[RK], S_[RK + 1], 0.09); girar(RK, 0.2, 0.9, 0)
    golpe(S_[7] + 0.05, 0.6)
    for k in range(14):   # ñac ñac
        xc = seg(0.06); add(S_[7] + 0.2 + k * 0.15, 0.22 * np.exp(-xc * 60) * low[:len(xc)])
    musica(S_[8], S_[11], 0.5, dark=True); latido(S_[8], S_[11], 0.2)
    for k in range(int(DURS[8] / 0.5)): bip(S_[8] + k * 0.5, 2400, 0.1, 0.1)
    zuup(S_[11] + DURS[11] * 0.45, 1.2, 0.22, down=False)
    for k in range(10):
        xc = seg(0.06); add(S_[12] + DURS[12] * 0.4 + k * 0.14, 0.2 * np.exp(-xc * 60) * low[:len(xc)])
    musica(S_[13], S_[15], 0.45)
    for k in range(2): bip(S_[14] + 0.2 + k * 0.35, 700 - k * 200, 0.25, 0.12)
    # afuera: la nave
    musica(S_[15], S_[21], 0.4)
    for k in range(8): bip(S_[15] + DURS[15] * 0.55 + k * 0.25, 1500, 0.08, 0.12)
    xc = seg(0.2); add(S_[20] + DURS[20] * 0.55, 0.3 * np.exp(-xc * 30) * wh[:len(xc)])
    # despegue
    for k in range(3): bip(S_[21] + k * DURS[21] * 0.55 / 3, 900, 0.18, 0.2)
    t_l = S_[21] + DURS[21] * 0.55
    xr = seg(S_[23] - t_l); add(t_l, 0.35 * low[:len(xr)] * np.clip(xr / 0.3, 0, 1) * np.clip((S_[23] - t_l - xr) / 1.0, 0, 1))
    golpe(t_l, 0.7)
    musica(S_[22], S_[24], 0.4)
    zuup(S_[23] + DURS[23] * 0.45, 1.3, 0.25, down=True)
    # ruleta de la próxima serie
    dron(S_[24], S_[25], 0.08); girar(24, 0.25, 0.9, 2)
    musica(S_[25], TOTAL, 0.55)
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

