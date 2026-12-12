#!/usr/bin/env python3
"""LA RULETA DE NICO · T8: ¡ATRAPADO EN MARTE! · Capítulo 1/3.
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
NOMBRE = {"C": ("NICO", TURQ), "R": ("ROVI", (226, 120, 50))}

CHUNKS = [
    [("En los comentarios", ["comentarios"]), ("pidieron Marte…", ["Marte…"]), ("y la ruleta", ["ruleta"]), ("de Nico", []), ("empieza a girar", ["girar"])],
    [("¡MARTE!", ["¡MARTE!"]), ("Nico cruza", []), ("el portal", ["portal"]), ("y aparece con", []), ("traje de astronauta", ["astronauta"])],
    [("¡Wow!", ["¡Wow!"]), ("¡Todo es rojo!", ["rojo!"]), ("¿Y por qué", []), ("salto tan alto?", ["alto?"])],
    [("Dato real:", ["real:"]), ("en Marte", ["Marte"]), ("la gravedad", ["gravedad"]), ("es solo el 38 %", ["38", "%"]), ("de la de la Tierra.", ["Tierra."]), ("Nico salta", []), ("casi tres veces", ["tres"]), ("más alto", ["alto"])],
    [("¡Soy un", []), ("superhéroe!", ["superhéroe!"])],
    [("Pero su tanque", []), ("de oxígeno", ["oxígeno"]), ("empieza a bajar", ["bajar"])],
    [("La regla:", ["regla:"]), ("Nico tiene", []), ("tres días marcianos", ["tres", "marcianos"]), ("para llegar", []), ("a la nave", ["nave"]), ("de regreso.", []), ("Si el oxígeno", ["oxígeno"]), ("llega a cero,", ["cero,"]), ("se queda en Marte", []), ("para siempre", ["siempre"])],
    [("Y un día en Marte", ["Marte"]), ("dura 24 horas", ["24"]), ("y 39 minutos.", ["39"]), ("Sol uno", ["uno"])],
    [("De pronto,", []), ("algo se mueve", ["mueve"]), ("detrás de una roca…", ["roca…"])],
    [("¡Alto ahí!", ["¡Alto", "ahí!"]), ("¡Identifíquese,", []), ("piedra parlante!", ["parlante!"])],
    [("Es Rovi,", ["Rovi,"]), ("un robot explorador", ["robot"]), ("viejito", ["viejito"]), ("que lleva años", []), ("solo en Marte", ["solo"])],
    [("Doce años", ["Doce"]), ("tomándole fotos", ["fotos"]), ("a piedras.", ["piedras."]), ("¡Por fin", []), ("algo nuevo!", ["nuevo!"])],
    [("¿Sabes dónde", []), ("hay una nave", ["nave"]), ("para volver", []), ("a la Tierra?", ["Tierra?"])],
    [("Claro.", []), ("Detrás de", []), ("esa montaña.", ["montaña."]), ("A solo…", []), ("trescientos", ["trescientos"]), ("kilómetros", ["kilómetros"])],
    [("¡¿Trescientos", ["¡¿Trescientos"]), ("kilómetros?!", ["kilómetros?!"])],
    [("Súbete.", ["Súbete."]), ("Voy a toda", []), ("velocidad", ["velocidad"])],
    [("Dato real:", ["real:"]), ("el robot Curiosity", ["Curiosity"]), ("va a unos", []), ("4 centímetros", ["4"]), ("por segundo", ["segundo"])],
    [("¡Rovi,", []), ("una tortuga", ["tortuga"]), ("va más rápido", ["rápido"]), ("que tú!", [])],
    [("La tortuga", ["tortuga"]), ("no tiene", []), ("seis ruedas,", ["seis", "ruedas,"]), ("muchacho", [])],
    [("Pero la ruleta", ["ruleta"]), ("gira otra vez…", ["otra"])],
    [("¡TORMENTA", ["¡TORMENTA"]), ("DE POLVO!", ["POLVO!"]), ("Una pared roja", ["roja"]), ("gigante", ["gigante"]), ("viene directo", []), ("hacia ellos", [])],
    [("En 2018", ["2018"]), ("una tormenta así", []), ("tapó todo", []), ("el planeta.", ["planeta."]), ("Mi amiga", []), ("Opportunity", ["Opportunity"]), ("se quedó sin luz…", ["luz…"]), ("y no despertó más", ["despertó"])],
    [("¡Rovi,", []), ("piensa rápido!", ["rápido!"]), ("¿Qué hacemos?", ["hacemos?"])],
    [("Uno:", ["Uno:"]), ("esconderse", []), ("en una cueva", ["cueva"]), ("de lava oscura…", ["lava"]), ("con ruidos raros.", ["raros."]), ("Dos:", ["Dos:"]), ("correr a saltos", ["saltos"]), ("gigantes", []), ("hacia la nave,", ["nave,"]), ("con el oxígeno", []), ("al 60 %", ["60", "%"])],
    [("¿Qué haría Nico?", ["Nico?"]), ("Comenta", ["Comenta"]), ("uno o dos.", ["uno", "dos."]), ("En la próxima parte", []), ("verás si", []), ("elegiste bien", ["bien"])],
]
RK0 = 0; RK = 19
DURS[0] += 0.9; DURS[RK] += 1.6; DURS[23] += 0.6; DURS[24] += 1.6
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
    return lerp(100, 60, clamp((T - STARTS[5]) / (STARTS[22] - STARTS[5])))

def nubes_cara(dr, *a, **k): pass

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
    f2 = font(30); t2 = "¡ATRAPADO EN MARTE!"
    d.rounded_rectangle([36, 182, 36 + f2.getlength(t2) + 40, 230], radius=14, fill=(214, 100, 50), outline=INK, width=4)
    d.text((56, 206), t2, font=f2, fill=(255, 255, 255), anchor="lm", stroke_width=3, stroke_fill=INK)
    if T < STARTS[5] or T >= STARTS[23]: return
    f3 = font(34); t3 = "SOL 1 DE 3"
    x1 = W - 36; x0 = x1 - f3.getlength(t3) - 40
    d.rounded_rectangle([x0, 182, x1, 230], radius=14, fill=(255, 190, 70), outline=INK, width=4)
    d.text((x0 + 20, 206), t3, font=f3, fill=INK, anchor="lm")
    # barra de oxígeno
    v = o2(T); low = v < 70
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

# ------------------------------------------------------------ planos
@shot
def s01(t, D, T):    # comentarios piden Marte → la ruleta gira y cae en MARTE
    t0, t1 = spin_t(0)
    stop = T > t1
    cam = Cam(540, 930, lerp(1.0, 1.12, ease(t / D)))
    dr = D_(cam); escenario_ruleta(dr, t); ruleta_con(dr, SEG_SERIE, 540, 1080, 300, ang_spin(T, 0, 0), t, glow_seg=0 if stop else None)
    f = tinta(dr)
    for x in (300, 780): add_cono(f, x, -50, 1700, 60, 520, (255, 236, 180), 0.3)
    if stop: add_glow(f, 540, 760, 260, (255, 140, 90), 0.6)
    img = acabado(f, T); d = ImageDraw.Draw(img)
    if t < tl(0, 0.45):   # burbuja de comentario
        k = eob(t / 0.25)
        d.rounded_rectangle([120, 1240 - 60 * k, 960, 1420 - 60 * k], radius=40, fill=(255, 255, 255), outline=INK, width=8)
        d.polygon([(260, 1410 - 60 * k), (330, 1410 - 60 * k), (240, 1480 - 60 * k)], fill=(255, 255, 255), outline=INK)
        d.text((180, 1290 - 60 * k), "COMENTARIO:", font=font(40), fill=(120, 120, 130), anchor="lm")
        d.text((180, 1360 - 60 * k), "«MARTE»", font=font(76), fill=(200, 80, 50), anchor="lm", stroke_width=3, stroke_fill=INK)
    if stop: burst(img, "¡MARTE!", 540, 1500, 150, T - t1, col=(255, 140, 80), ang=-5)
    return img, (2 * math.sin(T * 40) if t0 < T < t1 else (6 * math.exp(-(T - t1) * 5) if stop else 0))

@shot
def s02(t, D, T):    # portal en Marte → sale Nico astronauta
    u = t / D
    cam = Cam(540, lerp(1200, 1100, ease(u)), lerp(0.95, 1.08, ease(u)))
    dr = D_(cam); marte(dr, t, 1250)
    roca(dr, 120, 1560, 0.5); roca(dr, 960, 1460, 0.35)
    portal(dr, 540, 1180, 300, t, 1.0 if u < 0.7 else 1 - ease((u - 0.7) / 0.3))
    k = ease((u - 0.25) / 0.35)
    if k > 0: nico(dr, 540, lerp(1350, 1720, k), lerp(0.2, 0.55, k), t, traje=AS, arms=(150, 150), elbows=(20, 20), expr="shock" if u < 0.6 else "happy", look=(0, -0.3))
    f = tinta(dr)
    add_glow(f, *cam.p(540, 1180), 380, (160, 120, 255), 0.5 * (1 - ease((u - 0.7) / 0.3)))
    img = acabado(f, T)
    if u < 0.4: burst(img, "¡MARTE!", 540, 480, 150, t - 0.05, col=(255, 140, 80), ang=-6)
    return img, (3 if u < 0.25 else 0)

@shot
def s03(t, D, T):    # Nico: ¡todo es rojo! (rebota alto)
    cam = Cam(540, 1180, 1.45)
    dr = D_(cam); marte(dr, t, 1200)
    hop = abs(math.sin(t * 2.6)) * 140
    nico(dr, 540, 1760 - hop, 0.62, t, traje=AS, arms=(120 + 30 * math.sin(t * 5), 120), elbows=(30, 30), expr="happy" if t < D * 0.5 else "shock", mouth=boca(2, t), look=(0.2, -0.4))
    f = tinta(dr); img = acabado(f, T)
    if t > tl(2, 0.25): burst(img, "¡ROJO!", 820, 520, 110, t - tl(2, 0.25), col=(255, 120, 80), ang=7)
    return img, 0

@shot
def s04(t, D, T):    # DATO: gravedad 38 % → salta casi 3 veces más alto
    u = t / D
    cam = Cam(540, 1000, 1.0)
    dr = D_(cam); marte(dr, t, 1500, lunas=False)
    # dos Nicos: Tierra (izq) y Marte (der)
    j1 = abs(math.sin(t * 3.0)); j2 = abs(math.sin(t * 3.0 * 0.62))
    nico(dr, 300, 1560 - 140 * j1, 0.42, t, traje="sudadera", arms=(160, 160), elbows=(0, 0), expr="happy")
    nico(dr, 780, 1560 - 380 * j2, 0.42, t, traje=AS, arms=(160, 160), elbows=(0, 0), expr="happy_eyes")
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    card_dato(d)
    if t > tl(3, 0.3):
        k = eob((t - tl(3, 0.3)) / 0.3)
        d.rounded_rectangle([230, 470, 850, 570], radius=30, fill=(255, 255, 255), outline=INK, width=8)
        d.text((540, 520), "GRAVEDAD: 38 %", font=font(int(66 * k) + 1), fill=(214, 80, 40), anchor="mm")
    for x, nm, col in ((300, "TIERRA", (60, 140, 220)), (780, "MARTE", (214, 100, 50))):
        d.rounded_rectangle([x - 130, 1440, x + 130, 1510], radius=22, fill=col, outline=INK, width=6)
        d.text((x, 1475), nm, font=font(44), fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=INK)
    if t > tl(3, 0.75):
        burst(img, "x3", 900, 760, 130, t - tl(3, 0.75), col=(255, 222, 40), ang=-6)
    return img, 0

@shot
def s05(t, D, T):    # ¡Soy un superhéroe! salto gigante → ¡PLAF! de cara
    u = t / D
    if u < 0.62:
        k = u / 0.62
        cam = Cam(540, lerp(1300, 700, ease(k)), 1.0)
        dr = D_(cam); marte(dr, t, 1250)
        nico(dr, 540, 1700 - 1400 * math.sin(math.pi * min(1, k * 1.1) / 2), 0.5, t, traje=AS, arms=(165, 20), elbows=(0, 30), expr="happy_eyes", mouth=boca(4, t), look=(0.3, -0.6))
        f = tinta(dr); img = acabado(f, T)
        burst(img, "¡SUPER!", 540, 470, 140, t - 0.1, col=(255, 222, 40), ang=-6)
        particulas(img, t, 30, (255, 255, 255), -900)
        return img, 0
    k = (u - 0.62) / 0.38
    cam = Cam(540, 1500, 1.3)
    dr = D_(cam); marte(dr, t, 1200)
    nico(dr, 540, 1920, 0.62, t, traje=AS, arms=(70, 70), elbows=(80, 80), expr="shock", look=(0, 1), squash=0.25 * (1 - k))
    f = tinta(dr); img = acabado(f, T)
    burst(img, "¡PLAF!", 540, 600, 150, t - 0.62 * D, col=(255, 150, 110), ang=8)
    return img, (8 * math.exp(-k * 6))

@shot
def s06(t, D, T):    # el tanque de oxígeno empieza a bajar (primer plano del panel)
    cam = Cam(540, 1250, 1.9)
    dr = D_(cam); marte(dr, t, 1100)
    nico(dr, 540, 1800, 0.62, t, traje=AS, arms=(60, 20), elbows=(90, 10), expr="worried", look=(0, 0.8), sweat=True)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    v = lerp(100, 97, t / D)
    d.rounded_rectangle([200, 480, 880, 700], radius=40, fill=(30, 36, 60), outline=INK, width=10)
    d.text((540, 540), "OXÍGENO", font=font(54), fill=(150, 236, 255), anchor="mm")
    d.rounded_rectangle([250, 590, 830, 660], radius=20, fill=(10, 14, 30))
    d.rounded_rectangle([256, 596, 256 + 568 * v / 100, 654], radius=16, fill=(90, 220, 240))
    d.text((540, 625), f"{v:.1f} %", font=font(44), fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=INK)
    if t > tl(5, 0.6): burst(img, "▼", 900, 620, 120, t - tl(5, 0.6), col=(255, 90, 90), ang=0)
    return img, 0

@shot
def s07(t, D, T):    # LA REGLA: 3 soles para llegar a la nave; si O2 = 0, se queda
    u = t / D
    cam = Cam(540, 1100, 1.0)
    dr = D_(cam); marte(dr, t, 1300)
    nave(dr, 900, 1180, 0.22, t)
    nico(dr, 280, 1560, 0.42, t, traje=AS, arms=(100, 20), elbows=(-20, 10), expr="nervous", look=(1, -0.3))
    f = tinta(dr); add_glow(f, *cam.p(900, 1180 - 0.22 * 420), 60, (120, 220, 255), 0.6); img = acabado(f, T); d = ImageDraw.Draw(img)
    d.polygon([(0, 300), (W, 260), (W, 420), (0, 460)], fill=(230, 40, 50), outline=INK, width=8)
    d.text((540, 360), "LA REGLA", font=font(84), fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=INK)
    if t > tl(6, 0.12):
        d.rounded_rectangle([140, 520, 940, 640], radius=30, fill=(255, 255, 255), outline=INK, width=8)
        d.text((540, 580), "3 DÍAS → LA NAVE", font=font(64), fill=INK, anchor="mm")
    if t > tl(6, 0.2):
        for k in range(3):
            if t > tl(6, 0.2 + k * 0.06):
                cx = 380 + k * 160
                d.ellipse([cx - 50, 690, cx + 50, 790], fill=(255, 190, 70), outline=INK, width=6)
                d.text((cx, 740), str(k + 1), font=font(60), fill=INK, anchor="mm")
    if t > tl(6, 0.6):
        d.rounded_rectangle([170, 840, 910, 960], radius=30, fill=(230, 40, 50), outline=INK, width=8)
        d.text((540, 900), "O₂ = 0 → PARA SIEMPRE", font=font(54), fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=INK)
    return img, 0

@shot
def s08(t, D, T):    # un sol = 24 h 39 min; atardecer azul → SOL 1
    u = t / D
    cam = Cam(540, 1150, 1.0)
    dr = D_(cam); marte(dr, t, 1300, modo="atardecer" if u > 0.55 else "dia", lunas=u > 0.55)
    nico(dr, 540, 1820, 0.36, t, traje=AS, arms=(20, 20), elbows=(0, 0), expr="happy", look=(0, -0.5))
    f = tinta(dr)
    if u > 0.55: add_glow(f, *cam.p(540, 1260), 260, (120, 180, 255), 0.6)
    img = acabado(f, T); d = ImageDraw.Draw(img)
    cx, cy, r = 540, 640, 190
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255), outline=INK, width=10)
    for k in range(12):
        a = math.radians(k * 30)
        d.line([(cx + math.cos(a) * r * 0.82, cy + math.sin(a) * r * 0.82), (cx + math.cos(a) * r * 0.94, cy + math.sin(a) * r * 0.94)], fill=INK, width=6)
    a = math.radians(-90 + 360 * ease(min(1, u / 0.5)) * 2)
    d.line([(cx, cy), (cx + math.cos(a) * r * 0.75, cy + math.sin(a) * r * 0.75)], fill=(230, 60, 60), width=10)
    d.line([(cx, cy), (cx + math.cos(a / 12) * r * 0.5, cy + math.sin(a / 12) * r * 0.5)], fill=INK, width=14)
    d.rounded_rectangle([260, 860, 820, 980], radius=30, fill=(214, 100, 50), outline=INK, width=8)
    d.text((540, 920), "24 H 39 MIN", font=font(70), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=INK)
    if u > 0.6: burst(img, "SOL 1", 540, 1120, 130, t - 0.6 * D, col=(255, 190, 70), ang=-5)
    return img, 0

@shot
def s09(t, D, T):    # algo se mueve detrás de una roca
    u = t / D
    cam = Cam(lerp(500, 640, ease(u)), 1350, lerp(1.0, 1.25, ease(u)))
    dr = D_(cam); marte(dr, t, 1150)
    # antena de Rovi asomando detrás de la roca
    ay = 1300 - 120 * abs(math.sin(t * 3))
    dr.line([(820, 1500), (820, ay)], RV_M, 10); dr.ell(820, ay - 10, 18, 18, (255, 80, 80), nolin=True)
    roca(dr, 820, 1700, 1.0)
    nico(dr, 300, 1820, 0.42, t, traje=AS, arms=(60, 60), elbows=(70, 70), expr="nervous", look=(1, 0), sweat=True)
    f = tinta(dr); img = acabado(f, T)
    if u > 0.45: burst(img, "¿?", 820, 760, 140, t - 0.45 * D, col=(255, 222, 40), ang=8)
    return img, 0

@shot
def s10(t, D, T):    # Rovi asoma: ¡Alto ahí!
    k = eob(t / 0.35)
    cam = Cam(540, 1000, 1.25)
    dr = D_(cam); marte(dr, t, 1050)
    rovi(dr, 540, 1900 + 300 * (1 - k), 1.0, t, mouth=boca(9, t), expr="angry", face=-1, cuello=1.0, look=(-0.4, 0.2))
    f = tinta(dr); img = acabado(f, T)
    if t > 0.25: burst(img, "¡ALTO!", 540, 470, 150, t - 0.25, col=(255, 90, 90), ang=-6)
    return img, (5 * math.exp(-t * 6))

@shot
def s11(t, D, T):    # Es Rovi (tarjeta de nombre)
    u = t / D
    cam = Cam(540, lerp(1250, 1200, u), 1.0)
    dr = D_(cam); marte(dr, t, 1200)
    rovi(dr, 640, 1760, 0.55, t, expr="smug", face=-1, look=(-0.6, 0.2), mov=t)
    nico(dr, 210, 1780, 0.38, t, traje=AS, arms=(40, 40), elbows=(50, 50), expr="shock", look=(1, 0))
    f = tinta(dr); img = acabado(f, T)
    if u > 0.12: tarjeta_nombre(img, t - 0.12 * D, "ROVI", "robot explorador · años solo en Marte", col=(214, 100, 50))
    return img, 0

@shot
def s12(t, D, T):    # 12 años tomándole fotos a piedras → ¡algo nuevo!
    u = t / D
    cam = Cam(560, 1150, 1.35)
    dr = D_(cam); marte(dr, t, 1150)
    for k in range(5): roca(dr, 80 + k * 70, 1760 - k * 8, 0.16 + 0.02 * (k % 2))
    flash = (t % 0.8) < 0.1 and u < 0.5
    rovi(dr, 720, 1780, 0.65, t, mouth=boca(11, t), expr="sad" if u < 0.5 else "shock", face=-1 if u < 0.5 else 1, look=(-0.6, 0.5) if u < 0.5 else (0.5, -0.2), flash=flash, cuello=0.8 if u < 0.5 else 1.1)
    f = tinta(dr)
    if flash: f = f * 0.6 + 255 * 0.4
    img = acabado(f, T); d = ImageDraw.Draw(img)
    if u < 0.5:   # pila de fotos de piedras
        for k in range(4):
            x, y = 180 + k * 40, 560 + k * 30
            d.rectangle([x, y, x + 220, y + 180], fill=(255, 255, 255), outline=INK, width=5)
            d.ellipse([x + 50, y + 60, x + 170, y + 150], fill=(150, 80, 50), outline=INK, width=4)
        d.text((330, 860), "FOTO N.º 384.219", font=font(40), fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=INK)
    else: burst(img, "¡ALGO NUEVO!", 540, 500, 110, t - 0.5 * D, col=(120, 230, 255), ang=-6)
    return img, 0

@shot
def s13(t, D, T):    # Nico: ¿Sabes dónde hay una nave?
    cam = Cam(540, 1080, 1.7)
    dr = D_(cam); marte(dr, t, 1050)
    nico(dr, 540, 1680, 0.62, t, traje=AS, arms=(110, 20), elbows=(20, 10), expr="happy", mouth=boca(12, t), look=(0.6, -0.1))
    f = tinta(dr); img = acabado(f, T)
    if t > tl(12, 0.4): burst(img, "¿NAVE?", 540, 470, 120, t - tl(12, 0.4), col=(120, 220, 255), ang=6)
    return img, 0

@shot
def s14(t, D, T):    # Rovi señala la montaña: a solo 300 km
    u = t / D
    cam = Cam(lerp(500, 700, ease(u)), 1100, 1.0)
    dr = D_(cam); marte(dr, t, 1250)
    dr.poly([(700, 1200), (1000, 800), (1300, 1200)], (190, 110, 80), nolin=True)
    nave(dr, 1000, 820, 0.08, t)
    rovi(dr, 380, 1760, 0.6, t, mouth=boca(13, t), expr="smug", face=1, brazo=0.9, look=(0.8, -0.4))
    f = tinta(dr); add_glow(f, *cam.p(1000, 790), 40, (120, 220, 255), 0.6); img = acabado(f, T); d = ImageDraw.Draw(img)
    if t > tl(13, 0.62):
        k = eob((t - tl(13, 0.62)) / 0.3)
        d.rounded_rectangle([560, 520, 1020, 660], radius=34, fill=(255, 214, 10), outline=INK, width=8)
        d.text((790, 590), "300 KM", font=font(int(90 * k) + 1), fill=INK, anchor="mm")
    return img, 0

@shot
def s15(t, D, T):    # Nico en shock: ¡¿300 km?!
    cam = Cam(540, 1150, 2.1)
    dr = D_(cam); marte(dr, t, 1000)
    nico(dr, 540, 1640, 0.62, t, traje=AS, arms=(150, 150), elbows=(-40, -40), expr="shock", mouth=boca(14, t), look=(0, 0))
    f = tinta(dr); img = acabado(f, T)
    burst(img, "¡¿300?!", 540, 480, 170, t - 0.05, col=(255, 90, 90), ang=-7)
    return img, (6 * math.exp(-t * 3))

@shot
def s16(t, D, T):    # Súbete, voy a toda velocidad (velocímetro 0,16 km/h)
    u = t / D
    cam = Cam(540, 1300, 1.15)
    dr = D_(cam); marte(dr, t, 1150)
    x = 540 + 6 * t
    r = rovi(dr, x, 1800, 0.6, t, mouth=boca(15, t), expr="smug", face=1, look=(0.6, 0), mov=t * 0.2)
    nico(dr, x - 60, 1800 - 0.6 * 390, 0.36, t, traje=AS, arms=(60, 165), elbows=(40, 0), expr="happy" if u < 0.5 else "worried", look=(0.5, 0))
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    for j in range(8):   # líneas de velocidad "épicas" (irónicas)
        y = 900 + j * 90
        d.line([(60 + (j * 77) % 200, y), (320 + (j * 77) % 200, y)], fill=(255, 255, 255), width=6)
    if u > 0.45:
        d.rounded_rectangle([600, 520, 1000, 700], radius=30, fill=(30, 36, 60), outline=INK, width=8)
        d.text((800, 580), "VELOCIDAD", font=font(40), fill=(150, 236, 255), anchor="mm")
        d.text((800, 645), "0,16 km/h", font=font(58), fill=(255, 222, 40), anchor="mm")
    return img, 0

@shot
def s17(t, D, T):    # DATO: Curiosity ~4 cm/s (carrera con caracol)
    u = t / D
    cam = Cam(540, 1000, 1.0)
    dr = D_(cam); marte(dr, t, 1350, lunas=False)
    rovi(dr, 300 + 20 * u, 1700, 0.38, t, expr="happy", face=1, mov=t * 0.3, sombra=True)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    card_dato(d)
    # regla de 4 cm
    d.rounded_rectangle([140, 560, 940, 760], radius=30, fill=(255, 255, 255), outline=INK, width=8)
    for k in range(9):
        x = 200 + k * 85; d.line([(x, 620), (x, 660 if k % 2 else 690)], fill=INK, width=6)
    k = ease(min(1, u / 0.6))
    d.rectangle([200, 600, 200 + 340 * k, 610], fill=(230, 60, 60))
    d.text((540, 720), "4 cm / segundo", font=font(56), fill=INK, anchor="mm")
    d.text((540, 850), "CURIOSITY", font=font(70), fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=INK)
    return img, 0

@shot
def s18(t, D, T):    # Nico: ¡una tortuga va más rápido! (pasa una tortuga con casco)
    u = t / D
    cam = Cam(540, 1500, 1.6)
    dr = D_(cam); marte(dr, t, 1100)
    rovi(dr, 560, 1820, 0.55, t, expr="happy", face=1, mov=t * 0.2)
    nico(dr, 500, 1820 - 0.55 * 390, 0.36, t, traje=AS, arms=(150, 30), elbows=(-30, 50), expr="angry", mouth=boca(17, t), look=(1, 0.3))
    # tortuga astronauta que los adelanta
    tx = lerp(-150, 1100, u)
    with dr.actor():
        dr.ell(tx, 1850, 110, 70, (90, 150, 70), shade=True)
        dr.ell(tx + 120, 1830, 44, 38, (150, 200, 110))
        dr.ell(tx + 132, 1822, 10, 10, (30, 30, 30))
        for dx in (-60, 60): dr.ell(tx + dx, 1910, 26, 16, (150, 200, 110))
    f = tinta(dr); img = acabado(f, T)
    burst(img, "¡FIUUU!", 540, 520, 110, t - 0.3, col=(110, 230, 110), ang=-6)
    return img, 0

@shot
def s19(t, D, T):    # Rovi ofendido: no tiene seis ruedas
    cam = Cam(540, 1050, 1.25)
    dr = D_(cam); marte(dr, t, 1050)
    rovi(dr, 540, 1900, 1.0, t, mouth=boca(18, t), expr="angry", face=-1, look=(-0.3, 0), mov=t)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    if t > tl(18, 0.4):
        d.rounded_rectangle([290, 1320, 790, 1440], radius=30, fill=(255, 214, 10), outline=INK, width=8)
        d.text((540, 1380), "6 RUEDAS", font=font(70), fill=INK, anchor="mm")
    return img, 0

@shot
def s20(t, D, T):    # la ruleta gira otra vez → TORMENTA
    t0, t1 = spin_t(RK, 0.2, 0.9)
    stop = T > t1
    cam = Cam(540, 930, lerp(1.0, 1.12, ease(t / D)))
    dr = D_(cam); escenario_ruleta(dr, t); ruleta_con(dr, SEG_MARTE, 540, 1080, 300, ang_spin(T, RK, 2, 0.2, 0.9), t, glow_seg=2 if stop else None)
    f = tinta(dr)
    for x in (300, 780): add_cono(f, x, -50, 1700, 60, 520, (255, 236, 180), 0.3)
    if stop: add_glow(f, 540, 760, 260, (255, 160, 90), 0.6)
    img = acabado(f, T)
    if stop: burst(img, "¡TORMENTA!", 540, 1500, 120, T - t1, col=(255, 150, 80), ang=-5)
    return img, (2 * math.sin(T * 40) if t0 < T < t1 else (6 * math.exp(-(T - t1) * 5) if stop else 0))

@shot
def s21(t, D, T):    # la pared de polvo avanza
    u = t / D
    cam = Cam(540, 1150, lerp(0.95, 1.05, u))
    dr = D_(cam); marte(dr, t, 1300)
    # muro de polvo (ondas grandes) que crece desde el horizonte
    hgt = lerp(300, 1500, ease(u))
    for j in range(3):
        col = ((170, 86, 50), (150, 72, 42), (130, 60, 36))[j]
        pts = [(-600, 1400)] + [(-600 + i * 90, 1350 - hgt * (1 - j * 0.15) + 80 * math.sin(i * 0.9 + t * 3 + j)) for i in range(26)] + [(1800, 1400)]
        dr.poly(pts, col, nolin=True)
    rovi(dr, 760, 1800, 0.4, t, expr="shock", face=-1, look=(-0.5, -0.4))
    nico(dr, 360, 1820, 0.4, t, traje=AS, arms=(70, 70), elbows=(80, 80), expr="shock", look=(0, -0.8))
    f = tinta(dr); f = polvo(f, t, 0.15 + 0.25 * u); img = acabado(f, T)
    particulas(img, t, 50)
    burst(img, "¡TORMENTA!", 540, 470, 130, t - 0.05, col=(255, 150, 80), ang=-6)
    return img, (2 + 3 * u)

@shot
def s22(t, D, T):    # Rovi nostálgico: 2018, Opportunity
    u = t / D
    cam = Cam(540, 1050, 1.25)
    dr = D_(cam); marte(dr, t, 1050)
    rovi(dr, 540, 1900, 1.0, t, mouth=boca(21, t), expr="sad", face=-1, look=(-0.2, 0.4), cuello=0.85)
    f = tinta(dr); f = polvo(f, t, 0.35); img = acabado(f, T); d = ImageDraw.Draw(img)
    if t > tl(21, 0.35):   # foto de Opportunity
        k = eob((t - tl(21, 0.35)) / 0.3)
        lay = Image.new("RGBA", (420, 360), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        dl.rectangle([10, 10, 410, 350], fill=(250, 248, 240), outline=INK, width=6)
        dl.rectangle([40, 40, 380, 260], fill=(200, 130, 90))
        dl.rectangle([120, 170, 300, 220], fill=(220, 220, 220), outline=INK, width=4)
        dl.polygon([(80, 160), (340, 160), (300, 130), (120, 130)], fill=(60, 80, 140), outline=INK)
        for wx in (140, 210, 280): dl.ellipse([wx - 18, 210, wx + 18, 246], fill=(60, 56, 60), outline=INK, width=3)
        dl.text((210, 300), "OPPORTUNITY 2004–2018", font=font(30), fill=INK, anchor="mm")
        lay = lay.rotate(6 * k, expand=True, resample=Image.BICUBIC)
        if k > 0.05: img.paste(lay, (int(560 + 400 * (1 - k)), 420), lay)
    if t < tl(21, 0.35): burst(img, "2018", 300, 560, 120, t - 0.1, col=(255, 190, 70), ang=-6)
    return img, 0

@shot
def s23(t, D, T):    # Nico asustado: ¿qué hacemos? (O2 parpadea)
    cam = Cam(540, 1080, 1.75)
    dr = D_(cam); marte(dr, t, 1000)
    nico(dr, 540, 1680, 0.62, t, traje=AS, arms=(150, 150), elbows=(-30, -30), expr="worried", mouth=boca(22, t), look=(-0.6, -0.2), sweat=True)
    f = tinta(dr); f = polvo(f, t, 0.5); img = acabado(f, T)
    particulas(img, t, 60)
    burst(img, "¿Y AHORA?", 540, 480, 120, t - tl(22, 0.5), col=(255, 222, 40), ang=6)
    return img, 3

@shot
def s24(t, D, T):    # dilema 1 cueva / 2 correr a la nave
    u = t / D
    cam = Cam(540, 1100, 1.0)
    dr = D_(cam); marte(dr, t, 1250)
    cueva(dr, 270, 1540, 0.55, t)
    dr.poly([(700, 1310), (980, 900), (1260, 1310)], (190, 110, 80), nolin=True)
    nave(dr, 900, 1360, 0.26, t)
    nico(dr, 540, 1560, 0.42, t, traje=AS, arms=(100, 100), elbows=(0, 0), expr="nervous", look=(-1 if u < 0.5 else 1, 0))
    f = tinta(dr); f = polvo(f, t, 0.3); add_glow(f, *cam.p(900, 1360 - 0.26 * 420), 50, (120, 220, 255), 0.6); img = acabado(f, T); d = ImageDraw.Draw(img)
    d.text((540, 330), "¿QUÉ HACE NICO?", font=font(84), fill=(255, 222, 40), anchor="mm", stroke_width=12, stroke_fill=INK)
    o1 = t > 0.1; o2_ = t > tl(23, 0.48)
    for ok, x, n, l1, l2, col in ((o1, 270, "1", "CUEVA", "DE LAVA", (90, 60, 50)), (o2_, 810, "2", "CORRER", "A LA NAVE", (40, 140, 180))):
        if not ok: continue
        p = 1 + 0.08 * math.sin(t * 8 + int(n) * 3); r = 80 * p
        d.ellipse([x - r, 500 - r, x + r, 500 + r], fill=(255, 214, 10), outline=INK, width=10)
        d.text((x, 500), n, font=font(110 * p), fill=INK, anchor="mm")
        d.rounded_rectangle([x - 220, 600, x + 220, 760], radius=26, fill=col, outline=INK, width=7)
        d.text((x, 650), l1, font=font(56), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=INK)
        d.text((x, 715), l2, font=font(44), fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=INK)
    return img, 0

@shot
def s25(t, D, T):    # COMENTA 1 o 2 + capítulo 2 mañana
    u = t / D
    cam = Cam(540, 1000, 1.12)
    dr = D_(cam); escenario_ruleta(dr, t)
    ruleta_con(dr, SEG_MARTE, 540, 1080, 240, -t * 70, t)
    o = ease((t - D + 1.8) / 0.6)
    portal(dr, 540, 1200, 300, t, o)
    nico(dr, 220, 1900, 0.5, t, traje=AS, arms=(100, 170), elbows=(-20, 0), expr="happy", look=(0.6, -0.3))
    rovi(dr, 860, 1880, 0.38, t, expr="smug", face=-1, look=(-0.6, -0.2))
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
        d.text((540, 1435), "CAPÍTULO 2", font=font(62), fill=INK, anchor="mm")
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
    # 1: ruleta → MARTE
    dron(S_[0], S_[1], 0.07); girar(0, 0.3, 0.92, 0)
    zuup(S_[1] + 0.05, 1.4, 0.3, down=True)
    musica(S_[1] + 0.8, S_[8], 0.5); viento(S_[1], S_[9], 0.04)
    for k in range(4): golpe(S_[2] + 0.4 + k * 1.2, 0.12)
    zuup(S_[4], 1.0, 0.2, down=False); golpe(S_[4] + DURS[4] * 0.62, 0.6)
    for k in range(5): bip(S_[5] + 0.3 + k * 0.3, 1400 - k * 100)
    # Rovi
    dron(S_[8], S_[10], 0.08); latido(S_[8], S_[9] + 0.3, 0.2)
    golpe(S_[9] + 0.05, 0.5); bip(S_[9] + 0.1, 2200, 0.1, 0.15); bip(S_[9] + 0.25, 1600, 0.1, 0.15)
    musica(S_[10], S_[RK], 0.45)
    for k in range(int(DURS[11] / 0.8)): bip(S_[11] + k * 0.8, 3000, 0.05, 0.1)
    golpe(S_[14] + 0.05, 0.4)
    motor(S_[15], S_[19], 0.04)
    zuup(S_[17] + 0.2, 0.8, 0.15, down=False)
    # ruleta → TORMENTA
    x = seg(1.5); add(S_[RK] + 0.1, 0.3 * np.exp(-x * 2) * (np.sin(2 * np.pi * 523 * x) + np.sin(2 * np.pi * 659 * x) + np.sin(2 * np.pi * 784 * x)) / 3)
    dron(S_[RK], S_[RK + 1], 0.09); girar(RK, 0.2, 0.9, 2)
    # tormenta
    viento(S_[20], S_[24], 0.12); dron(S_[20], S_[24], 0.1); musica(S_[20], S_[23], 0.3, dark=True)
    golpe(S_[20] + 0.05, 0.6); latido(S_[22], S_[24], 0.22)
    musica(S_[23], TOTAL, 0.55)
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

