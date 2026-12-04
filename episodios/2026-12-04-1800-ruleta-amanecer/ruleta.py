#!/usr/bin/env python3
"""LA RULETA DE NICO · T5: ¡ENCOGIDO! · Capítulo 3/3 (FINAL).
Votos del cap. 2 sin leer (vidIQ 5 créditos) → Nico eligió la 2: la aspiradora robot. La aspiradora abre la puerta del cuarto;
Michi se sube "al taxi". La ruleta cae en ??? = AMANECER: el portal bajo la cama se encoge. Hormi casi es aspirada y Nico la salva;
Michi bloquea el portal y Nico usa la regla (persigue lo que se mueve): 100 hormigas corren y Michi las sigue. Nico entra al portal
en el último segundo, despierta en su cama y Hormi le cobra el azucarero. Dato: la Roomba salió en 2002.
Próxima serie: 1 VIDEOJUEGO / 2 NÁUFRAGO."""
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

# quién habla en cada frase (para la etiqueta con el nombre junto al subtítulo)
QUIEN = [f.split("_")[1][0] for f in VOZ_F]
NOMBRE = {"C": ("NICO", TURQ), "H": ("HORMI", (230, 90, 60)), "G": ("MICHI", (130, 200, 110))}

CHUNKS = [
    [("Antes en", []), ("La Ruleta de Nico:", ["Ruleta"]), ("Nico, del tamaño", []), ("de una hormiga,", ["hormiga,"]), ("quedó frente a", []), ("la puerta", ["puerta"]), ("de su cuarto…", []), ("y el portal", ["portal"]), ("se cierra", []), ("al amanecer", ["amanecer"])],
    [("Nico eligió", []), ("la DOS:", ["DOS:"]), ("¡subirse a la", []), ("aspiradora robot!", ["aspiradora", "robot!"])],
    [("¿Estás loco,", ["loco,"]), ("enano?", []), ("¡Esa cosa", []), ("se traga", ["traga"]), ("a mis primas!", ["primas!"])],
    [("¡Tranquila!", ["¡Tranquila!"]), ("¡Esta cosa limpia", ["limpia"]), ("mi cuarto", ["cuarto"]), ("todas las noches!", ["noches!"])],
    [("Saltan encima…", ["Saltan"]), ("la aspiradora", ["aspiradora"]), ("empuja la puerta…", ["empuja"]), ("¡y la puerta", []), ("se abre!", ["abre!"])],
    [("¡Siguiente parada:", ["parada:"]), ("mi cuarto!", ["cuarto!"])],
    [("Pero alguien más", ["alguien"]), ("se subió atrás…", []), ("Michi", ["Michi"])],
    [("Miau.", ["Miau."]), ("Este taxi", ["taxi"]), ("es mío", ["mío"])],
    [("Dato real:", ["real:"]), ("la primera", []), ("aspiradora robot", ["robot"]), ("famosa para la casa,", []), ("la Roomba,", ["Roomba,"]), ("salió a la venta", []), ("en el año 2002", ["2002"])],
    [("Y la ruleta", ["ruleta"]), ("gira por", []), ("última vez…", ["última"]), ("gira…", ["gira…"]), ("y cae en…", []), ("¡AMANECER!", ["¡AMANECER!"])],
    [("¡No, no, no!", ["no!"]), ("¡Ya está saliendo", []), ("el sol!", ["sol!"])],
    [("El primer rayo", ["rayo"]), ("de sol entra", ["sol"]), ("por la ventana…", []), ("y el portal,", ["portal,"]), ("debajo de la cama,", []), ("empieza a", []), ("encogerse", ["encogerse"])],
    [("La aspiradora", []), ("empieza a aspirar…", ["aspirar…"]), ("¡y Hormi", ["Hormi"]), ("sale volando", ["volando"]), ("hacia el cepillo!", ["cepillo!"])],
    [("¡Te tengo!", ["tengo!"]), ("¡Aquí nadie", []), ("se queda atrás!", ["atrás!"])],
    [("Enano…", []), ("me salvaste", ["salvaste"]), ("las antenas", ["antenas"])],
    [("Pero Michi", ["Michi"]), ("salta al piso…", []), ("y se sienta", ["sienta"]), ("justo frente", []), ("al portal", ["portal"])],
    [("¡Hormi!", []), ("¡Michi persigue", ["persigue"]), ("todo lo que", []), ("se mueve!", ["mueve!"])],
    [("¡Entendido!", ["¡Entendido!"]), ("¡Colonia,", ["¡Colonia,"]), ("a correr!", ["correr!"])],
    [("Cien hormigas", ["Cien"]), ("corren en fila", ["fila"]), ("por el piso…", []), ("y Michi sale", ["Michi"]), ("detrás de ellas", [])],
    [("¡Cosas que", []), ("se mueven!", ["mueven!"]), ("¡Todas mías!", ["mías!"])],
    [("El camino", []), ("queda libre.", ["libre."]), ("Nico corre…", ["corre…"]), ("salta…", ["salta…"]), ("¡y entra al portal", ["portal"]), ("en el último", ["último"]), ("segundo!", ["segundo!"])],
    [("Nico despierta", ["despierta"]), ("en su cama,", []), ("de tamaño normal.", ["normal."]), ("¿Fue todo", []), ("un sueño?", ["sueño?"])],
    [("¿Y mi azucarero,", ["azucarero,"]), ("enano?", [])],
    [("¡Trato es trato!", ["trato!"]), ("¡Todo tuyo!", ["tuyo!"])],
    [("Fin de", ["Fin"]), ("¡Encogido!", ["¡Encogido!"]), ("Y la ruleta ya gira", ["ruleta"]), ("para la próxima serie:", ["próxima"]), ("Uno:", ["Uno:"]), ("Nico atrapado en", []), ("un videojuego.", ["videojuego."]), ("Dos:", ["Dos:"]), ("Nico náufrago", ["náufrago"]), ("en una isla desierta", ["isla"])],
    [("¿Uno o dos?", ["Uno", "dos?"]), ("Comenta,", ["Comenta,"]), ("y la ganadora", []), ("empieza en la", []), ("próxima serie.", ["serie."]), ("Nos vemos en otro", []), ("mundo hipotético", ["hipotético"])],
]
RK = 9
DURS[0] += 0.3; DURS[9] += 0.7; DURS[8] += 0.3; DURS[20] += 0.3; DURS[21] += 0.3; DURS[24] += 0.3; DURS[25] += 0.6
def reloj_min(T):   # 4:40 → 5:59 al girar la ruleta → 6:00 cuando entra al portal
    if T < STARTS[9]: return int(280 + 60 * clamp(T / STARTS[9]))
    if T < STARTS[20]: return int(340 + 19 * clamp((T - STARTS[9]) / (STARTS[20] - STARTS[9])))
    return 360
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

# ------------------------------------------------------------ escenario de la ruleta (fijo de la serie)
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

SEG = [("ESTORNUDO", (90, 150, 110)), ("RATÓN", (150, 120, 100)), ("???", (30, 26, 40)), ("ARAÑA", (120, 60, 160)),
       ("LUZ ON", (230, 190, 40)), ("PERRO", (190, 120, 60)), ("TRAMPA", (200, 50, 50)), ("MAMÁ", (220, 110, 170))]
SEG_ENC = 2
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

# ------------------------------------------------------------ COCINA (escala humana)
def cocina_humana(dr, t, hor=1500):
    dr.rrect(-600, -900, 1700, hor, 0, (60, 74, 110))     # pared
    for k in range(12): dr.rrect(-560 + k * 190, -900, -470 + k * 190, hor, 0, (66, 80, 118), nolin=True)   # papel de colgadura a rayas
    dr.rrect(620, 120, 980, 560, 20, (24, 30, 64))           # ventana
    dr.ell(860, 240, 60, 60, (250, 246, 210)); dr.ell(840, 228, 52, 52, (24, 30, 64), nolin=True)   # luna
    dr.rrect(610, 330, 990, 345, 0, (230, 230, 240)); dr.rrect(792, 120, 808, 560, 0, (230, 230, 240))
    dr.rrect(-300, 120, 480, 520, 16, (150, 96, 70))       # alacena
    dr.rrect(-300, 120, 90, 520, 16, (170, 112, 80)); dr.ell(70, 330, 10, 10, (230, 200, 120))
    dr.rrect(-600, hor - 480, 560, hor - 440, 10, (226, 220, 210))   # mesón
    dr.rrect(-600, hor - 440, 560, hor, 0, (176, 116, 82))
    for k in range(4): dr.rrect(-560 + k * 280, hor - 400, -320 + k * 280, hor - 40, 14, (196, 132, 92))
    tostadora(dr, 300, hor - 480, 0.55)
    azucarero(dr, -100, hor - 480, 0.5)
    dr.rrect(1010, hor - 1050, 1500, hor, 26, (220, 228, 236), shade=True)   # nevera
    dr.rrect(1030, hor - 640, 1060, hor - 440, 10, (150, 160, 176))
    dr.rrect(-600, hor, 1700, 2700, 0, (200, 182, 150))
    for k in range(7): dr.rrect(-600, hor + k * 120, 1700, hor + k * 120 + 6, 0, (176, 158, 128), nolin=True)

@personaje
def tostadora(dr, x, y, s):
    S = lambda v: v * s
    dr.rrect(x - S(170), y - S(240), x + S(170), y, S(50), (200, 206, 216), shade=True)
    for dx in (-70, 70): dr.rrect(x + S(dx) - S(50), y - S(248), x + S(dx) + S(50), y - S(220), S(10), (60, 60, 70))
    dr.rrect(x + S(150), y - S(150), x + S(200), y - S(110), S(10), (40, 40, 50))

@personaje
def azucarero(dr, x, y, s):
    S = lambda v: v * s
    dr.ell(x, y - S(140), S(190), S(150), (236, 240, 250), shade=True)
    dr.rrect(x - S(120), y - S(30), x + S(120), y, S(10), (210, 216, 230))
    dr.ell(x, y - S(290), S(150), S(36), (210, 216, 230))
    dr.ell(x, y - S(330), S(36), S(26), TURQ)
    for dx in (-60, 0, 60): dr.ell(x + S(dx), y - S(150), S(24), S(24), (110, 170, 220), nolin=True)   # puntitos azules
    dr.text(x, y - S(120), "AZÚCAR", S(44), (60, 90, 150), nolin=True)

# ------------------------------------------------------------ MUNDO DIMINUTO (escala hormiga)
TILE_A = (232, 214, 180); TILE_B = (214, 190, 150); JUNTA = (160, 140, 110)
def piso_baldosas(dr, hor, vx=540, n=9, night=True, rows=7):
    """Baldosas gigantes en perspectiva (cada baldosa ≈ una cancha de fútbol para Nico)."""
    A = TILE_A; B = TILE_B
    ys = [hor + (2400 - hor) * ((k / rows) ** 1.9) for k in range(rows + 1)]
    xs_far = [vx + (k - n / 2) * 260 for k in range(n + 1)]
    for r in range(rows):
        y0, y1 = ys[r], ys[r + 1]; k0 = (y0 - hor) / (2400 - hor); k1 = (y1 - hor) / (2400 - hor)
        for c in range(n):
            def X(xf, kk): return vx + (xf - vx) * (1 + kk * 7)
            p = [(X(xs_far[c], k0), y0), (X(xs_far[c + 1], k0), y0), (X(xs_far[c + 1], k1), y1), (X(xs_far[c], k1), y1)]
            dr.poly(p, A if (r + c) % 2 else B)
    for r in range(rows + 1): dr.line([(-2000, ys[r]), (3000, ys[r])], JUNTA, 10 + r * 4, nolin=True)

def pata_silla(dr, x, hor, w=110):
    dr.rrect(x - w / 2, -900, x + w / 2, hor + 90, 18, (120, 78, 50), shade=True)
    dr.ell(x, hor + 90, w * 0.7, 22, (40, 30, 30), nolin=True)

@personaje
def miga(dr, x, y, s, col=(222, 170, 96)):
    S = lambda v: v * s
    pts = [(x + S(220) * math.cos(a) * (0.8 + 0.25 * math.sin(a * 5 + 1)), y - S(170) - S(170) * math.sin(a) * (0.75 + 0.2 * math.cos(a * 4))) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
    dr.poly(pts, col, shade=True)
    dr.poly([(p[0] * 0.8 + x * 0.2, p[1] * 0.8 + (y - S(170)) * 0.2) for p in pts[2:7]], (240, 210, 150), nolin=True)
    for (dx, dy, r) in ((-60, -150, 26), (50, -220, 20), (90, -120, 16), (-20, -260, 14)): dr.ell(x + S(dx), y + S(dy), S(r), S(r * 0.8), (186, 130, 70), nolin=True)

@personaje(suelo=False)
def cubo_azucar(dr, x, y, s):
    S = lambda v: v * s
    dr.poly([(x - S(100), y - S(40)), (x, y - S(90)), (x + S(100), y - S(40)), (x, y + S(10))], (252, 252, 255))
    dr.poly([(x - S(100), y - S(40)), (x, y + S(10)), (x, y + S(150)), (x - S(100), y + S(100))], (226, 232, 246))
    dr.poly([(x + S(100), y - S(40)), (x, y + S(10)), (x, y + S(150)), (x + S(100), y + S(100))], (200, 210, 232))

def ojos_verdes(dr, x, y, s, t, o=1.0):
    S = lambda v: v * s
    blink = (t % 2.6) < 0.12
    for sx in (-1, 1):
        if blink: dr.line([(x + sx * S(150) - S(70), y), (x + sx * S(150) + S(70), y)], (150, 240, 110), S(10), nolin=True)
        else:
            dr.ell(x + sx * S(150), y, S(80) * o, S(66) * o, (150, 240, 110), nolin=True)
            dr.ell(x + sx * S(150), y, S(16) * o, S(56) * o, (20, 30, 20), nolin=True)

def agujero_raton(dr, x, y, s):
    S = lambda v: v * s
    dr.rrect(x - S(420), y - S(260), x + S(420), y, 0, (236, 232, 224))
    dr.chord(x, y, S(170), S(230), 180, 360, (16, 12, 18))
    dr.rrect(x - S(170), y - S(4), x + S(170), y + S(4), 0, (16, 12, 18))

@personaje
def carrito(dr, x, y, s, t, face=1):
    S = lambda v: v * s
    F = lambda dx: x + face * S(dx)
    dr.poly([(F(-260), y - S(70)), (F(-230), y - S(190)), (F(80), y - S(200)), (F(180), y - S(140)), (F(280), y - S(120)), (F(280), y - S(60))], (40, 140, 220), shade=True)
    dr.poly([(F(-60), y - S(196)), (F(10), y - S(290)), (F(110), y - S(280)), (F(150), y - S(170))], (170, 220, 250))
    dr.rrect(F(-120) - S(40), y - S(150), F(-120) + S(40), y - S(110), S(8), (255, 214, 10))
    dr.line([(F(-200), y - S(190)), (F(-240), y - S(420))], (40, 40, 50), S(8))
    dr.ell(F(-240), y - S(420), S(16), S(16), (230, 40, 50))
    for dx in (-170, 180):
        a = t * 8
        dr.ell(F(dx), y - S(30), S(70), S(70), (30, 30, 36))
        dr.ell(F(dx), y - S(30), S(30), S(30), (200, 200, 210))
        dr.line([(F(dx) - S(26) * math.cos(a), y - S(30) - S(26) * math.sin(a)), (F(dx) + S(26) * math.cos(a), y - S(30) + S(26) * math.sin(a))], (90, 90, 100), S(8), nolin=True)

def mundo_mini(dr, t, hor=1050, sillas=True, ojos=0.0):
    dr.rrect(-2000, -1500, 3000, hor, 0, (40, 46, 84))
    dr.rrect(-2000, hor - 260, 3000, hor, 0, (232, 228, 218))   # zócalo gigante
    dr.rrect(-2000, hor - 270, 3000, hor - 240, 0, (200, 196, 186), nolin=True)
    piso_baldosas(dr, hor)
    if sillas:
        pata_silla(dr, -40, hor - 60, 120); pata_silla(dr, 1180, hor - 20, 150)
    if ojos > 0: ojos_verdes(dr, 560, hor - 600, 0.9, t, ojos)

# ------------------------------------------------------------ HORMI (hormiga obrera)
HR = (196, 62, 44); HR_D = (150, 40, 32); HR_L = (232, 110, 80)
@personaje
def hormi(dr, x, y, s, t, mouth=0.0, face=1, look=(0, 0), expr="smug", step=0.0, carry=None, up=0.0):
    """(x, y) = patas en el suelo. Largo ≈ 900*s, alto ≈ 600*s. Casco amarillo de obrera."""
    S = lambda v: v * s
    F = lambda dx: x + face * S(dx)
    by = y - S(200) - (S(10) * abs(math.sin(step * 6)) if step else 0)
    gx, tx, hx = F(-280), F(-20), F(230)
    hy = by - S(120) - S(160) * up
    # patas (6) en zigzag
    for k, dx in enumerate((-120, -20, 80)):
        for side in (0, 1):
            sw = S(30) * math.sin(step * 6 + k * 2 + side * 3) if step else 0
            col = HR_D if side else (90, 26, 22)
            px = F(dx) + sw
            dr.line([(tx + face * S(dx * 0.4), by + S(20)), (px + face * S(40), by - S(60) - side * S(10)), (px + face * S(70), y - S(4))], col, S(20))
    dr.ell(gx, by - S(30), S(200), S(150), HR, shade=True)                 # abdomen (gáster)
    for k in range(3): dr.line([(gx - S(160) + k * S(50) * face, by - S(150) + k * S(20)), (gx - S(150) + k * S(50) * face, by + S(80) - k * S(10))], HR_D, S(10), nolin=True)
    dr.ell(F(-110), by - S(10), S(50), S(40), HR_D)                         # cintura
    dr.ell(tx, by - S(20), S(120), S(90), HR, shade=True)                   # tórax
    if carry: carry(F(-20), by - S(110))
    # cabeza
    dr.ell(hx, hy, S(150), S(140), HR, shade=True)
    for sx in (-1, 1):   # antenas
        a = math.sin(t * 5 + sx) * 0.25
        dr.line([(hx + face * S(30) + sx * S(50), hy - S(120)), (hx + face * S(60) + sx * S(110), hy - S(300) + S(30) * a), (hx + face * S(150) + sx * S(120), hy - S(330))], (90, 26, 22), S(12))
        dr.ell(hx + face * S(150) + sx * S(120), hy - S(330), S(18), S(18), (90, 26, 22))
    dr.chord(hx, hy - S(60), S(150), S(110), 180, 360, (255, 206, 40))     # casco de obrera
    dr.rrect(hx - S(160), hy - S(70), hx + S(160), hy - S(50), S(8), (230, 180, 30))
    for k, dx in enumerate((-50, 50)):   # ojos grandes
        ex, ey = hx + face * S(30) + S(dx), hy + S(10)
        if (t % 3.3) < 0.12: dr.line([(ex - S(30), ey), (ex + S(30), ey)], (40, 20, 20), S(9)); continue
        big = 1.25 if expr == "shock" else 1.0
        dr.ell(ex, ey, S(38) * big, S(44) * big, (255, 255, 255))
        px, py = ex + (look[0] + face * 0.2) * S(12), ey + look[1] * S(12) + S(3)
        dr.ell(px, py, S(24), S(27), (70, 40, 30))
        dr.ell(px, py, S(13), S(15), (20, 14, 18))
        dr.ell(px - S(8), py - S(10), S(8), S(8), (255, 255, 255), nolin=True)
        dr.ell(px + S(7), py + S(9), S(3.5), S(3.5), (255, 255, 255), nolin=True)
        dr.chord(ex, ey, S(42) * big, S(48) * big, 200, 340, (40, 16, 18))   # párpado / pestañas
        if expr in ("angry", "smug"):
            inner = (dx > 0) == (face > 0)
            dr.line([(ex - S(40), ey - S(54) + (S(14) if inner else 0) * (1 if expr == "angry" else 0.5)), (ex + S(40), ey - S(54) + (0 if inner else S(14)) * (1 if expr == "angry" else 0.5))], (60, 20, 20), S(12))
    for sx in (-1, 1): dr.line([(hx + face * S(90) + sx * S(30), hy + S(110)), (hx + face * S(110) + sx * S(50), hy + S(150))], (90, 26, 22), S(12))   # mandíbulas
    mo = clamp(mouth); mx, my = hx + face * S(40), hy + S(80)
    if mo > 0.06 or expr == "shock": dr.ell(mx, my, S(34), S(8 + 24 * max(mo, 0.5 if expr == "shock" else 0)), (110, 30, 40))
    else: dr.line([(mx - S(30), my - S(4) if expr == "smug" else my), (mx + S(30), my + S(6) if expr == "smug" else my)], (110, 30, 40), S(8))
    return (hx, hy), (F(-20), by - S(110))

# ------------------------------------------------------------ MICHI (gato gris atigrado, gigante)
GT = (150, 152, 164); GT_D = (108, 110, 124); GT_B = (236, 232, 226); GT_S = (84, 84, 98)
@personaje(suelo=False)
def gato_cabeza(dr, hx, hy, s, t, mouth=0.0, look=(0, 0), expr="curious", pupila=0.3, sniff=0.0):
    S = lambda v: v * s
    mo = clamp(mouth)
    for sx in (-1, 1):
        dr.poly([(hx + sx * S(120), hy - S(160)), (hx + sx * S(230), hy - S(330)), (hx + sx * S(250), hy - S(90))], GT)
        dr.poly([(hx + sx * S(150), hy - S(160)), (hx + sx * S(220), hy - S(280)), (hx + sx * S(225), hy - S(130))], (240, 170, 180))
    dr.ell(hx, hy, S(270), S(230), GT, shade=True)
    for sx in (-1, 1): dr.poly([(hx + sx * S(200), hy + S(20)), (hx + sx * S(300), hy + S(90)), (hx + sx * S(190), hy + S(130))], GT)
    for k in range(3): dr.poly([(hx - S(50) + k * S(50), hy - S(230)), (hx - S(30) + k * S(50), hy - S(140)), (hx - S(10) + k * S(50), hy - S(230))], GT_S)
    for sx in (-1, 1): dr.poly([(hx + sx * S(270), hy - S(30)), (hx + sx * S(180), hy - S(10)), (hx + sx * S(265), hy + S(10))], GT_S)
    my = hy + S(90)
    dr.ell(hx, my + S(30), S(150), S(90), GT_B)
    for sx in (-1, 1): dr.ell(hx + sx * S(55), my + S(10), S(70), S(52), GT_B)
    nk = 1 + 0.12 * math.sin(t * 22) * sniff
    dr.poly([(hx - S(34) * nk, my - S(46)), (hx + S(34) * nk, my - S(46)), (hx, my - S(12))], (236, 130, 150))
    if mo > 0.06:
        dr.ell(hx, my + S(50) + S(30) * mo, S(60), S(20 + 40 * mo), (120, 30, 50))
        dr.ell(hx, my + S(60) + S(40) * mo, S(30), S(14 + 10 * mo), (236, 120, 140), nolin=True)
    else:
        dr.line([(hx - S(50), my + S(30)), (hx, my + S(10)), (hx + S(50), my + S(30))], (60, 50, 60), S(8))
    for sx in (-1, 1):   # bigotes
        for k in range(3):
            w = S(10) * math.sin(t * 3 + k) * (1 + sniff)
            dr.line([(hx + sx * S(110), my - S(6) + k * S(24)), (hx + sx * S(380), my - S(40) + k * S(46) + w)], (250, 250, 240), S(5), nolin=True)
    for sx in (-1, 1):   # ojos verdes con pupila que se agranda (modo juego)
        ex, ey = hx + sx * S(100), hy - S(50)
        if (t % 2.9) < 0.12 and expr != "play": dr.line([(ex - S(50), ey), (ex + S(50), ey)], GT_S, S(10)); continue
        dr.ell(ex, ey, S(60), S(54), (150, 230, 100))
        pw = S(10) + S(36) * pupila
        dr.ell(ex + look[0] * S(14), ey + look[1] * S(10), pw, S(44), (20, 26, 20))
        dr.ell(ex - S(18), ey - S(20), S(10), S(10), (255, 255, 255), nolin=True)
    return (hx, hy)

@personaje
def pata_gato(dr, x, y, s, up=0.0):
    S = lambda v: v * s
    yy = y - S(500) * up
    dr.rrect(x - S(150), yy - S(1500), x + S(150), yy, S(120), GT, shade=True)
    for k in range(3): dr.line([(x - S(130), yy - S(500) - k * S(160)), (x + S(130), yy - S(560) - k * S(160))], GT_S, S(26), nolin=True)
    dr.ell(x, yy - S(60), S(190), S(120), GT_B)
    for dx in (-110, 0, 110): dr.ell(x + S(dx), yy - S(40), S(56), S(50), GT_B)
    for dx in (-110, 0, 110): dr.ell(x + S(dx), yy - S(30), S(26), S(20), (236, 140, 160), nolin=True)

def badge(img, T):
    d = ImageDraw.Draw(img)
    f = font(36)
    d.rounded_rectangle([36, 110, 36 + f.getlength("LA RULETA DE NICO") + 44, 170], radius=16, fill=(230, 40, 50), outline=INK, width=5)
    d.text((58, 140), "LA RULETA DE NICO", font=f, fill=(255, 255, 255), anchor="lm")
    txt = "CAPÍTULO 3/3 · FINAL"
    x1 = W - 36; x0 = x1 - f.getlength(txt) - 44
    d.rounded_rectangle([x0, 110, x1, 170], radius=16, fill=(255, 214, 10), outline=INK, width=5)
    d.text((x0 + 22, 140), txt, font=f, fill=INK, anchor="lm")
    if True:
        f2 = font(30); t2 = "¡ENCOGIDO!"
        d.rounded_rectangle([36, 182, 36 + f2.getlength(t2) + 40, 230], radius=14, fill=(255, 150, 110), outline=INK, width=4)
        d.text((56, 206), t2, font=f2, fill=INK, anchor="lm")
    if True:   # reloj: la noche avanza hacia el amanecer (3:50 → 4:00 al apagarse el carrito → 4:40)
        mins = reloj_min(T)
        hh, mm = mins // 60, mins % 60
        f3 = font(34); t3 = f"{hh}:{mm:02d} A. M."
        x1 = W - 36; x0 = x1 - f3.getlength(t3) - 40
        d.rounded_rectangle([x0, 182, x1, 230], radius=14, fill=(30, 36, 70), outline=INK, width=4)
        d.text((x0 + 20, 206), t3, font=f3, fill=(150, 236, 255), anchor="lm")

def ang_ruleta(T):
    t0, t1 = STARTS[RK] + LEAD + len(VOZ[RK]) / SR * 0.55, STARTS[RK] + LEAD + len(VOZ[RK]) / SR * 0.9
    final = -45 * SEG_ENC - 360 * 4
    if T < t0: return 0.0
    u = clamp((T - t0) / (t1 - t0))
    return final * (1 - (1 - u) ** 3)


def ang_ruleta(T):   # frena en ??? hacia el 70 % de la frase ("y cae en…") y luego se revela SIN BATERÍA
    t0, t1 = STARTS[RK] + tl(RK, 0.12), STARTS[RK] + tl(RK, 0.68)
    final = -45 * SEG_ENC - 360 * 4
    if T < t0: return 0.0
    u = clamp((T - t0) / (t1 - t0))
    return final * (1 - (1 - u) ** 3)
T_REVEL = 0.8   # fracción de la frase de la ruleta en la que aparece "SIN BATERÍA"

# ------------------------------------------------------------ objetos y sets nuevos del capítulo 2
@personaje
def calcetin(dr, x, y, s):
    S = lambda v: v * s
    dr.rrect(x - S(170), y - S(1300), x + S(170), y - S(260), S(60), (236, 90, 110), shade=True)
    for k in range(5): dr.rrect(x - S(170), y - S(1240) + k * S(180), x + S(170), y - S(1180) + k * S(180), 0, (255, 236, 120), nolin=True)
    dr.ell(x + S(120), y - S(170), S(330), S(180), (236, 90, 110), shade=True)
    dr.ell(x + S(330), y - S(170), S(110), S(150), (250, 250, 240))      # punta blanca
    dr.ell(x - S(110), y - S(170), S(120), S(150), (250, 250, 240))      # talón

@personaje
def control_tv(dr, x, y, s):
    S = lambda v: v * s
    dr.rrect(x - S(230), y - S(1700), x + S(230), y, S(70), (44, 44, 54), shade=True)
    dr.ell(x, y - S(1540), S(70), S(70), (230, 50, 50))
    for r in range(4):
        for c in range(3):
            dr.ell(x - S(120) + c * S(120), y - S(1300) + r * S(170), S(44), S(44), (120, 124, 140) if (r + c) % 3 else TURQ)
    dr.rrect(x - S(120), y - S(520), x + S(120), y - S(360), S(30), (90, 94, 110))
    dr.text(x, y - S(200), "TV", S(90), (200, 200, 210), nolin=True)

@personaje
def aspiradora(dr, x, y, s, t, on=True):
    S = lambda v: v * s
    dr.ell(x, y - S(70), S(360), S(110), (40, 40, 48), shade=True)
    dr.rrect(x - S(360), y - S(140), x + S(360), y - S(70), S(10), (40, 40, 48))
    dr.ell(x, y - S(140), S(360), S(110), (78, 80, 96))
    dr.ell(x, y - S(150), S(150), S(46), (52, 54, 66))
    c = TURQ if (not on or int(t * 4) % 2) else (150, 240, 255)
    dr.ell(x, y - S(150), S(60), S(20), c, nolin=True)
    dr.chord(x, y - S(140), S(372), S(122), 0, 180, (30, 30, 36))     # parachoques
    dr.text(x, y - S(232), "ROBO-LIMPIO", S(40), (220, 220, 230), nolin=True)

def puerta(dr, x, hor, t, glow=True):
    """Puerta del cuarto vista desde el suelo: enorme, con la rendija de abajo brillando (el portal está detrás)."""
    dr.rrect(x - 1500, -1600, x + 1500, hor - 70, 0, (236, 228, 214))
    for dx in (-1150, -350, 450): dr.rrect(x + dx, -1300, x + dx + 600, hor - 420, 20, (222, 212, 196))
    dr.rrect(x - 1500, hor - 70, x + 1500, hor, 0, (190, 110, 255) if glow else (20, 16, 26), nolin=True)
    if glow:
        for k in range(5): dr.rrect(x - 1500, hor - 70 + k * 14, x + 1500, hor - 64 + k * 14, 0, (90 + k * 30, 230 - k * 20, 255), nolin=True)

def piso_madera(dr, hor, vx=540):
    dr.rrect(-2000, hor, 3000, 2800, 0, (176, 120, 80))
    for k in range(-8, 9):
        dr.line([(vx + k * 60, hor), (vx + k * 900, 2800)], (140, 92, 60), 8, nolin=True)
    for j in range(6):
        yy = hor + (2800 - hor) * (j / 6) ** 1.8
        dr.line([(-2000, yy), (3000, yy)], (150, 100, 66), 4, nolin=True)

def pasillo(dr, t, hor=1100):
    dr.rrect(-2000, -1500, 3000, hor, 0, (64, 58, 92))
    for k in range(10): dr.rrect(-1900 + k * 520, -1500, -1700 + k * 520, hor, 0, (70, 64, 100), nolin=True)
    dr.rrect(-2000, hor - 220, 3000, hor, 0, (232, 228, 218))
    piso_madera(dr, hor)

def sala(dr, t, hor=1050):
    dr.rrect(-2000, -1500, 3000, hor, 0, (54, 50, 86))
    dr.rrect(-2000, hor - 900, 3000, hor - 60, 0, (120, 60, 60))           # base del sofá gigante
    for k in range(-3, 6): dr.ell(-200 + k * 520, hor - 900, 300, 60, (140, 72, 72), nolin=True)
    dr.rrect(-2000, hor - 60, 3000, hor, 0, (30, 20, 26), nolin=True)       # sombra debajo del sofá
    dr.rrect(-2000, hor, 3000, 2800, 0, (176, 60, 70))                      # alfombra
    for j in range(8):
        yy = hor + (2800 - hor) * (j / 8) ** 1.7
        dr.line([(-2000, yy), (3000, yy)], (196, 82, 90), 6 + j, nolin=True)

def hormiguita(dr, x, y, s, t, face=1, ph=0.0):
    S = lambda v: v * s; F = lambda dx: x + face * S(dx)
    for k, dx in enumerate((-30, 10, 50)):
        sw = S(14) * math.sin(t * 14 + ph + k * 2)
        dr.line([(F(dx), y - S(60)), (F(dx) + sw, y)], (90, 26, 22), S(10), nolin=True)
    dr.ell(F(-90), y - S(70), S(70), S(55), HR)
    dr.ell(F(10), y - S(70), S(50), S(40), HR)
    dr.ell(F(95), y - S(90), S(52), S(48), HR)
    dr.ell(F(110), y - S(100), S(14), S(16), (255, 255, 255), nolin=True)
    dr.ell(F(114), y - S(100), S(7), S(9), (20, 14, 18), nolin=True)
    dr.line([(F(110), y - S(130)), (F(150), y - S(190))], (90, 26, 22), S(6), nolin=True)

def carro_con_nico(dr, x, y, s, t, face=1, expr="happy", mouth=0.0, hormi_on=True, hm=0.0, hexpr="angry", arms=(150, 30), look=(0.6, -0.2), sweat=False, wheel=True):
    """Carrito con Nico de pie encima (agarrado de la antena) y Hormi atrás."""
    S = lambda v: v * s
    carrito(dr, x, y, s, t if wheel else 0.0, face=face)
    if hormi_on:
        hormi(dr, x - face * S(150), y - S(190), s * 0.32, t, mouth=hm, face=face, expr=hexpr, look=(face * 0.5, 0))
    return nico(dr, x + face * S(40), y - S(195), s * 0.42, t, traje=SU, arms=arms, elbows=(10, 10), expr=expr, mouth=mouth, look=look, sweat=sweat)

def lineas_vel(img, t, dirx=-1, n=22, col=(255, 255, 255), y0=300, y1=1500):
    d = ImageDraw.Draw(img)
    for j in range(n):
        y = y0 + (j * 137) % (y1 - y0); x = (j * 311 + t * 3200 * -dirx) % (W + 400) - 200
        d.line([(x, y), (x + dirx * 200, y)], fill=col, width=6)

def icono_bateria(img, x, y, k=1.0, nivel=0.1, t=0.0):
    d = ImageDraw.Draw(img); w, h = 260 * k, 120 * k
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], radius=int(18 * k), fill=(255, 255, 255), outline=INK, width=int(10 * k) + 1)
    d.rectangle([x + w / 2, y - h / 5, x + w / 2 + 24 * k, y + h / 5], fill=INK)
    if int(t * 4) % 2 == 0:
        d.rectangle([x - w / 2 + 14 * k, y - h / 2 + 14 * k, x - w / 2 + 14 * k + (w - 28 * k) * nivel, y + h / 2 - 14 * k], fill=(230, 40, 50))


SHOTS = []
def shot(fn): SHOTS.append(fn); return fn
def tl(k, frac): return LEAD + len(VOZ[k]) / SR * frac
SU = "sudadera"

def ang_ruleta(T):   # frena en ??? hacia el 70 % de la frase y luego se revela AMANECER
    t0, t1 = STARTS[RK] + tl(RK, 0.15), STARTS[RK] + tl(RK, 0.72)
    final = -45 * SEG_ENC - 360 * 4
    if T < t0: return 0.0
    u = clamp((T - t0) / (t1 - t0))
    return final * (1 - (1 - u) ** 3)
T_REVEL = 0.82

def amanecer(f, k=1.0):   # tinte cálido naranja de amanecer
    return np.clip(f * (1 - 0.25 * k) + f * np.array([1.18, 0.92, 0.7], np.float32) * 0.25 * k + np.array([30, 10, 0], np.float32) * k, 0, 255)

# ------------------------------------------------------------ sets nuevos del capítulo 3
def cuarto_mini(dr, t, hor=1150, sol=0.0, cama=True):
    """El cuarto de Nico visto desde el suelo (tamaño hormiga): pared, ventana con amanecer, cama gigante."""
    dr.rrect(-2000, -1500, 3000, hor, 0, (70, 96, 130))
    for k in range(10): dr.rrect(-1900 + k * 520, -1500, -1840 + k * 520, hor, 0, (78, 104, 140), nolin=True)
    # ventana con el cielo
    top = tuple(int(v) for v in (lerp(30, 255, sol), lerp(36, 170, sol), lerp(80, 90, sol))); bot = tuple(int(v) for v in (lerp(40, 255, sol), lerp(50, 220, sol), lerp(100, 160, sol)))
    dr.rrect(1150, -500, 2200, hor - 700, 0, top)
    dr.rrect(1150, hor - 1100, 2200, hor - 700, 0, bot, nolin=True)
    if sol > 0.02: dr.chord(1680, hor - 700, 220, 220 * sol, 180, 360, (255, 220, 110))
    dr.rrect(1130, -520, 2220, -480, 0, (236, 230, 220)); dr.rrect(1650, -520, 1700, hor - 700, 0, (236, 230, 220))
    dr.rrect(1100, hor - 720, 2250, hor - 660, 10, (236, 230, 220))
    dr.rrect(-2000, hor - 220, 3000, hor, 0, (232, 228, 218))   # zócalo
    piso_madera(dr, hor)
    if cama:
        dr.rrect(-2000, -1500, 900, hor - 900, 0, (60, 110, 200), shade=True)   # colchón y cobija colgando
        for k in range(6): dr.rrect(-2000 + k * 480, hor - 1000, -1800 + k * 480, hor - 900, 0, (250, 214, 60), nolin=True)
        dr.rrect(-2000, hor - 900, 900, hor - 840, 0, (20, 18, 36), nolin=True)
        dr.rrect(760, hor - 900, 860, hor + 80, 16, (130, 86, 56), shade=True)   # pata de la cama

def rayo_sol(f, k):
    if k <= 0: return f
    add_cono(f, 1500, -200, 2200, 300, 1300, (255, 200, 120), 0.4 * k)
    return f


@personaje
def aspiradora_grande(dr, x, y, s, t, face=1, on=True):
    aspiradora(dr, x, y, s, t, on=on)

def puerta_abriendo(dr, x, hor, t, k):
    """Puerta que se abre (k 0 → 1): la hoja se va hacia la derecha y entra luz morada del portal."""
    dr.rrect(x - 1500, -1600, x + 1500, hor, 0, (130, 90, 220), nolin=True)
    for j in range(6): dr.rrect(x - 1500, hor - 700 + j * 110, x + 1500, hor - 650 + j * 110, 0, (150 + j * 15, 120, 255), nolin=True)
    off = 2600 * ease(k)
    dr.rrect(x - 1500 + off, -1600, x + 1500 + off, hor - 70, 0, (236, 228, 214))
    for dx in (-1150, -350, 450): dr.rrect(x + dx + off, -1300, x + dx + off + 600, hor - 420, 20, (222, 212, 196))

def asp_con_nico(dr, x, y, s, t, face=1, expr="happy", mouth=0.0, arms=(160, 30), look=(0.5, -0.2), hormi_on=True, hexpr="shock", hm=0.0, michi=0.0, on=True):
    """Aspiradora robot con Nico (y Hormi) encima. michi>0 = la cabeza de Michi asomada atrás, montada en el 'taxi'."""
    S = lambda v: v * s
    if michi > 0:
        gato_cabeza(dr, x - face * S(260), y - S(230) - S(260) * michi, s * 0.55, t, look=(face * 0.8, 0.2), pupila=0.3, expr="curious")
    aspiradora(dr, x, y, s, t, on=on)
    if hormi_on: hormi(dr, x + face * S(170), y - S(190), s * 0.14, t, mouth=hm, face=face, expr=hexpr, look=(face * 0.4, -0.2))
    return nico(dr, x - face * S(30), y - S(190), s * 0.2, t, traje=SU, arms=arms, elbows=(10, 10), expr=expr, mouth=mouth, look=look)

def succion(img, cx, cy, t, n=16, r0=420):
    d = ImageDraw.Draw(img)
    for j in range(n):
        a = j * 2 * math.pi / n + t * 1.5; p = (t * 2.2 + j * 0.37) % 1
        r = r0 * (1 - p)
        d.line([(cx + math.cos(a) * r, cy + math.sin(a) * r * 0.6), (cx + math.cos(a) * (r + 90), cy + math.sin(a) * (r + 90) * 0.6)], fill=(230, 240, 255), width=6)

def cuarto_normal(dr, t, hor=1500, sol=1.0):
    """Cuarto de Nico a escala humana, de día: ventana con sol, cama, póster turquesa."""
    dr.rrect(-600, -900, 1700, hor, 0, (110, 150, 190))
    dr.rrect(620, 80, 1020, 520, 16, (255, 200, 120))
    dr.chord(820, 520, 120, 90, 180, 360, (255, 236, 150))
    dr.rrect(600, 280, 1040, 300, 0, (240, 236, 228)); dr.rrect(810, 80, 830, 520, 0, (240, 236, 228))
    dr.rrect(-200, 140, 220, 560, 14, TURQ, shade=True)               # póster
    dr.ell(10, 300, 120, 120, (190, 110, 255)); dr.ell(10, 300, 70, 70, (40, 16, 70), nolin=True)
    dr.text(10, 490, "PORTAL", 50, (255, 255, 255), stroke=4)
    dr.rrect(-600, hor, 1700, 2700, 0, (176, 120, 80))
    for k in range(-8, 9): dr.line([(540 + k * 60, hor), (540 + k * 900, 2700)], (150, 100, 66), 6, nolin=True)

def cama_frente(dr, y, cobija=True):
    dr.rrect(-300, y - 380, 1380, y - 300, 30, (130, 86, 56))        # cabecero
    dr.rrect(-300, y - 300, 1380, y + 200, 40, (236, 236, 246), shade=True)   # colchón
    dr.rrect(260, y - 430, 780, y - 250, 70, (190, 225, 245), shade=True)        # almohada

def cobija(dr, y):
    dr.rrect(-300, y - 40, 1380, y + 420, 60, (60, 110, 200), shade=True)
    for k in range(5): dr.rrect(-260 + k * 340, y + 40, -140 + k * 340, y + 400, 20, (250, 214, 60), nolin=True)

def tarjeta_serie(dr, x, y, s, n, t, pixel=False):
    S = lambda v: v * s
    dr.rrect(x - S(230), y - S(300), x + S(230), y + S(300), S(30), (24, 32, 30) if pixel else (60, 170, 220), shade=True)
    if pixel:   # cuadrícula verde + Nico de píxeles (bloques)
        for k in range(-4, 5): dr.line([(x + k * S(50), y - S(290)), (x + k * S(50), y + S(290))], (40, 110, 60), max(2, S(3)), nolin=True)
        for k in range(-5, 6): dr.line([(x - S(220), y + k * S(50)), (x + S(220), y + k * S(50))], (40, 110, 60), max(2, S(3)), nolin=True)
        for (cx, cy, c) in ((0, -2, (66, 40, 30)), (-1, -2, (66, 40, 30)), (1, -2, (66, 40, 30)), (0, -1, SKIN), (-1, -1, SKIN), (1, -1, SKIN),
                            (0, 0, TURQ), (-1, 0, TURQ), (1, 0, TURQ), (0, 1, TURQ), (-1, 1, (40, 50, 110)), (1, 1, (40, 50, 110))):
            dr.rrect(x + (cx - 0.5) * S(70), y + (cy - 0.5) * S(70) - S(40), x + (cx + 0.5) * S(70), y + (cy + 0.5) * S(70) - S(40), 0, c, nolin=True)
        dr.rrect(x - S(180), y + S(170), x - S(180) + S(360) * (0.3 + 0.7 * ((t * 0.5) % 1)), y + S(210), 0, (170, 240, 60), nolin=True)
    else:       # isla con palmera
        dr.rrect(x - S(220), y + S(60), x + S(220), y + S(290), S(20), (40, 120, 200), nolin=True)
        dr.chord(x, y + S(120), S(170), S(80), 180, 360, (240, 210, 140))
        dr.line([(x + S(10), y + S(60)), (x + S(40), y - S(160))], (130, 86, 56), S(22))
        for a in (-150, -110, -60, -20, 20):
            r = math.radians(a); dr.line([(x + S(40), y - S(160)), (x + S(40) + math.cos(r) * S(140), y - S(160) + math.sin(r) * S(90) + S(40))], (60, 170, 80), S(26))
        dr.ell(x - S(120), y - S(200), S(60), S(60), (255, 214, 80), nolin=True)

# ------------------------------------------------------------ planos
@shot
def s01(t, D, T):    # ANTES EN… frente a la puerta (sepia)
    u = t / D
    cam = Cam(620, lerp(1620, 1580, ease(u)), lerp(1.55, 1.4, ease(u)))
    dr = D_(cam); puerta(dr, 540, 1450, t); piso_madera(dr, 1450)
    nico(dr, 470, 1840, 0.4, t, traje=SU, arms=(30, 30), elbows=(0, 0), expr="worried", look=(0.3, -0.6))
    hormi(dr, 760, 1860, 0.3, t, face=-1, expr="shock", look=(-0.4, -0.6))
    carrito(dr, 1000, 1880, 0.3, 0, face=-1)
    f = tinta(dr); f = noche(f, 0.8); add_glow(f, *cam.p(540, 1420), 380, (170, 120, 255), 0.3)
    g = f.mean(axis=2, keepdims=True); f = np.clip(g * np.array([1.1, 0.92, 0.7], np.float32) * 0.6 + f * 0.4, 0, 255)
    img = acabado(f, T); d = ImageDraw.Draw(img)
    d.polygon([(0, 270), (W, 230), (W, 400), (0, 440)], fill=(230, 40, 50), outline=INK, width=8)
    d.text((540, 335), "ANTES EN LA RULETA…", font=font(70), fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=INK)
    if u > 0.55: burst(img, "¡SE CIERRA AL AMANECER!", 540, 560, 64, t - 0.55 * D, col=(255, 200, 90), ang=-5)
    return img, 0

@shot
def s02(t, D, T):    # eligió la 2: llega la aspiradora robot
    u = t / D
    cam = Cam(540, 1250, 1.05)
    dr = D_(cam); pasillo(dr, t, hor=1100)
    aspiradora(dr, lerp(-400, 620, ease(clamp(u / 0.7))), 1800, 1.1, t)
    nico(dr, 240, 1880, 0.32, t, traje=SU, arms=(160, 30), elbows=(10, 10), expr="happy", look=(1, -0.2))
    f = tinta(dr); f = noche(f, 0.85); img = acabado(f, T); d = ImageDraw.Draw(img)
    k = eob(t / 0.3); r = 110 * k + 1
    d.ellipse([540 - r, 560 - r, 540 + r, 560 + r], fill=(255, 214, 10), outline=INK, width=12)
    d.text((540, 560), "2", font=font(int(160 * k) + 1), fill=INK, anchor="mm")
    if u > 0.2: d.text((540, 750), "ASPIRADORA ROBOT", font=font(64), fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=INK)
    if u > 0.5: burst(img, "¡BZZZ!", 800, 1050, 100, t - 0.5 * D, col=(150, 236, 255), ang=6)
    return img, 1.5

@shot
def s03(t, D, T):    # Hormi: ¿estás loco? se traga a mis primas
    cam = Cam(600, 1300, 1.6)
    dr = D_(cam); pasillo(dr, t, hor=900)
    aspiradora(dr, 1000, 1300, 1.3, t)
    hormi(dr, 600, 1880, 0.76, t, mouth=boca(2, t), face=-1, look=(-0.5, -0.2), expr="angry")
    f = tinta(dr); f = noche(f, 0.85); img = acabado(f, T)
    if t > tl(2, 0.5): burst(img, "¡MIS PRIMAS!", 560, 540, 100, t - tl(2, 0.5), col=(255, 150, 110), ang=-6)
    return img, 2 * boca(2, t)

@shot
def s04(t, D, T):    # Nico: tranquila, limpia mi cuarto todas las noches
    cam = Cam(540, 1080, 1.75)
    dr = D_(cam, bg=(56, 62, 104))
    nico(dr, 540, 1660, 0.62, t, traje=SU, arms=(140, 15), elbows=(30, 0), expr="smug", mouth=boca(3, t), look=(0.5, -0.2))
    f = tinta(dr); img = acabado(f, T)
    if t > tl(3, 0.55): burst(img, "¡TODAS LAS NOCHES!", 540, 520, 86, t - tl(3, 0.55), col=(150, 236, 255), ang=-6)
    return img, 0

@shot
def s05(t, D, T):    # saltan encima; la aspiradora empuja la puerta y se abre
    u = t / D
    cam = Cam(560, lerp(1500, 1350, ease(u)), lerp(1.45, 1.15, ease(u)))
    dr = D_(cam); puerta_abriendo(dr, 540, 1400, t, clamp((u - 0.45) / 0.45)); piso_madera(dr, 1400)
    x = lerp(300, 560, ease(clamp((u - 0.2) / 0.5)))
    if u < 0.2:
        aspiradora(dr, 300, 1840, 0.8, t)
        nico(dr, 700, 1880, 0.3, t, traje=SU, arms=(150, 150), elbows=(0, 0), expr="happy", look=(-1, 0))
        hormi(dr, 860, 1890, 0.2, t, face=-1, expr="shock")
    else:
        asp_con_nico(dr, x, 1900, 1.25, t, expr="happy", arms=(170, 170), hexpr="shock")
    f = tinta(dr); f = noche(f, 0.82)
    k = clamp((u - 0.45) / 0.45)
    if k > 0: add_glow(f, *cam.p(540, 900), 600, (190, 120, 255), 0.45 * k)
    img = acabado(f, T)
    if 0.42 < u < 0.7: burst(img, "¡TOC!", 760, 900, 110, t - 0.42 * D, col=(255, 222, 40), ang=-6)
    if u > 0.7: burst(img, "¡ÑIIIC!", 540, 560, 120, t - 0.7 * D, col=(200, 160, 255), ang=5)
    return img, (5 * math.exp(-(t - 0.42 * D) * 6) if u > 0.42 else 0)

@shot
def s06(t, D, T):    # Nico feliz sobre la aspiradora: ¡siguiente parada!
    cam = Cam(540, 1250, 1.5)
    dr = D_(cam, bg=(110, 80, 190))
    asp_con_nico(dr, 560, 2200, 2.8, t, expr="happy", mouth=boca(5, t), arms=(170, 150), look=(0.4, -0.3), hexpr="smug")
    f = tinta(dr); img = acabado(f, T)
    lineas_vel(img, t, dirx=-1, n=20)
    burst(img, "¡WIIII!", 760, 520, 120, t - 0.1, col=(255, 222, 40), ang=7)
    return img, 2

@shot
def s07(t, D, T):    # alguien más se subió: Michi montado atrás
    u = t / D
    cam = Cam(500, 1480, lerp(1.3, 1.5, ease(u)))
    dr = D_(cam); cuarto_mini(dr, t, hor=1150, sol=0.05)
    asp_con_nico(dr, 600, 1880, 1.15, t, expr="shock" if u > 0.5 else "happy", arms=(60, 60) if u > 0.5 else (170, 30), look=(-0.8, 0) if u > 0.5 else (0.5, -0.2), michi=ease(clamp((u - 0.35) / 0.4)), hexpr="shock")
    f = tinta(dr); f = noche(f, 0.82); img = acabado(f, T)
    if u > 0.65: burst(img, "¡¿MICHI?!", 540, 560, 120, t - 0.65 * D, col=(150, 236, 110), ang=-6)
    return img, 0

@shot
def s08(t, D, T):    # Michi: este taxi es mío (cara gigante, pupilas finas, presumido)
    cam = Cam(540, 1050, 1.0)
    dr = D_(cam, bg=(70, 96, 130))
    gato_cabeza(dr, 540, 1050, 1.6, t, mouth=boca(7, t), look=(0.3, 0.4), pupila=0.1, expr="curious")
    aspiradora(dr, 540, 2150, 1.6, t)
    f = tinta(dr); f = noche(f, 0.85); img = acabado(f, T); d = ImageDraw.Draw(img)
    if t > tl(7, 0.35):
        k = eob((t - tl(7, 0.35)) / 0.3)
        d.rounded_rectangle([340, 430, 740, 540], radius=20, fill=(255, 214, 10), outline=INK, width=8)
        d.text((540, 485), "TAXI", font=font(int(80 * k) + 1), fill=INK, anchor="mm")
    return img, 0

@shot
def s09(t, D, T):    # DATO REAL: Roomba 2002
    cam = Cam(540, 1050, 1.0)
    dr = D_(cam, bg=(16, 22, 40))
    aspiradora(dr, 540, 1480, 1.0 + 0.03 * math.sin(t * 4), t)
    dr.rrect(330, 760, 750, 1040, 30, (250, 250, 250), shade=True)     # calendario
    dr.rrect(330, 760, 750, 850, 30, (230, 40, 50)); dr.rrect(330, 820, 750, 850, 0, (230, 40, 50), nolin=True)
    for x in (420, 660): dr.ell(x, 760, 20, 30, (80, 80, 90))
    f = tinta(dr); add_glow(f, 540, 1350, 380, (120, 220, 255), 0.3); img = acabado(f, T); d = ImageDraw.Draw(img)
    d.polygon([(0, 290), (W, 240), (W, 400), (0, 450)], fill=(255, 214, 10), outline=INK, width=8)
    d.text((540, 345), "DATO REAL", font=font(76), fill=INK, anchor="mm")
    if t > tl(8, 0.4):
        k = eob((t - tl(8, 0.4)) / 0.3)
        d.text((540, 960), "2002", font=font(int(120 * k) + 1), fill=INK, anchor="mm")
    if t > tl(8, 0.15):
        d.rounded_rectangle([170, 520, 910, 640], radius=26, fill=(255, 255, 255), outline=INK, width=6)
        d.text((540, 580), "1.ª ASPIRADORA ROBOT FAMOSA", font=font(46), fill=INK, anchor="mm")
    return img, 0

@shot
def s10(t, D, T):    # LA RULETA gira por última vez → ??? → AMANECER
    stop = T > STARTS[RK] + tl(RK, 0.72)
    rev = t > tl(RK, T_REVEL)
    cam = Cam(540, 1000, lerp(1.0, 1.12, ease(t / D)))
    dr = D_(cam); escenario_ruleta(dr, t); ruleta(dr, 540, 1080, 300, ang_ruleta(T), t, glow_seg=SEG_ENC if stop else None)
    f = tinta(dr)
    for x in (300, 780): add_cono(f, x, -50, 1700, 60, 520, (255, 236, 180), 0.3)
    if stop: add_glow(f, 540, 760, 260, (255, 160, 60), 0.55)
    if rev: f = amanecer(f, ease((t - tl(RK, T_REVEL)) / 0.5))
    img = acabado(f, T)
    if rev:
        k = eob((t - tl(RK, T_REVEL)) / 0.3); d = ImageDraw.Draw(img)
        d.polygon([(0, 1330), (W, 1280), (W, 1560), (0, 1610)], fill=(255, 150, 40), outline=INK, width=10)
        d.text((540, 1440), "¡AMANECER!", font=font(int(110 * k) + 1), fill=(255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=INK)
    return img, (2 * math.sin(T * 40) if not stop else 6 * math.exp(-(t - tl(RK, 0.72)) * 5))

@shot
def s11(t, D, T):    # Nico: ¡ya está saliendo el sol! (primer plano, luz naranja)
    cam = Cam(540, 1080, 1.75)
    dr = D_(cam, bg=(240, 150, 80))
    sh = math.sin(t * 30) * 6
    nico(dr, 540 + sh, 1660, 0.62, t, traje=SU, arms=(165, 160), elbows=(0, 0), expr="shock", mouth=boca(10, t), look=(0.7, -0.3), sweat=True)
    f = tinta(dr); f = amanecer(f, 0.8); add_glow(f, 1000, 500, 500, (255, 200, 90), 0.5); img = acabado(f, T)
    if t > tl(10, 0.5): burst(img, "¡EL SOL!", 540, 520, 130, t - tl(10, 0.5), col=(255, 200, 60), ang=-6)
    return img, 3

@shot
def s12(t, D, T):    # cuarto: rayo de sol por la ventana; el portal bajo la cama se encoge
    u = t / D
    cam = Cam(lerp(760, 560, ease(u)), 1250, 1.0)
    dr = D_(cam); cuarto_mini(dr, t, hor=1150, sol=0.25 + 0.5 * u)
    portal(dr, 300, 1000, lerp(230, 150, u), t, 1.0)
    asp_con_nico(dr, 900, 1820, 0.85, t, expr="shock", arms=(60, 60), look=(-1, 0), michi=1.0)
    f = tinta(dr); f = amanecer(f, 0.4 + 0.4 * u); f = rayo_sol(f, ease(u))
    add_glow(f, *cam.p(300, 1000), 300, (180, 120, 255), 0.5); img = acabado(f, T)
    if u > 0.55:
        d = ImageDraw.Draw(img); X, Y = cam.p(300, 1000); X = max(220, X)
        d.rounded_rectangle([X - 200, Y - 330, X + 200, Y - 240], radius=20, fill=(255, 255, 255), outline=INK, width=6)
        d.text((X, Y - 285), "¡SE ENCOGE!", font=font(48), fill=(200, 40, 60), anchor="mm")
    return img, 0

@shot
def s13(t, D, T):    # la aspiradora aspira; Hormi vuela hacia el cepillo
    u = t / D
    cam = Cam(540, 1150, 1.1)
    dr = D_(cam, bg=(90, 90, 120)); cuarto_mini(dr, t, hor=1000, sol=0.8, cama=False)
    aspiradora(dr, 540, 2300, 2.6, t)
    hx = lerp(820, 560, ease(u)); hy = lerp(1200, 1880, ease(u)) - 120 * math.sin(math.pi * u)
    hormi(dr, hx, hy, 0.3, t, face=-1, expr="shock", up=0.5)
    nico(dr, 250, 1980, 0.4, t, traje=SU, arms=(80, 160), elbows=(0, 0), expr="shock", look=(1, 0))
    f = tinta(dr); f = amanecer(f, 0.6); img = acabado(f, T)
    succion(img, 540, 1880, t)
    burst(img, "¡FSHHHH!", 540, 560, 120, t - 0.05, col=(150, 236, 255), ang=-6)
    return img, 2 + 2 * math.sin(t * 20)

@shot
def s14(t, D, T):    # Nico atrapa a Hormi: ¡te tengo! (primer plano)
    cam = Cam(540, 1080, 1.65)
    dr = D_(cam, bg=(240, 170, 110))
    nico(dr, 470, 1660, 0.62, t, traje=SU, arms=(100, 15), elbows=(-10, 0), expr="angry", mouth=boca(13, t), look=(0.8, -0.2))
    hormi(dr, 830, 1160, 0.24, t, face=-1, expr="shock", look=(-0.6, 0))
    f = tinta(dr); f = amanecer(f, 0.6); img = acabado(f, T)
    succion(img, 1050, 1300, t, n=10, r0=260)
    if t > tl(13, 0.15): burst(img, "¡TE TENGO!", 540, 520, 120, t - tl(13, 0.15), col=(255, 222, 40), ang=-6)
    return img, 2

@shot
def s15(t, D, T):    # Hormi conmovida: me salvaste las antenas
    cam = Cam(600, 1300, 1.6)
    dr = D_(cam, bg=(240, 170, 110)); cuarto_mini(dr, t, hor=900, sol=0.8, cama=False)
    hormi(dr, 640, 1880, 0.74, t, mouth=boca(14, t), face=-1, look=(-0.5, -0.4), expr="happy")
    f = tinta(dr); f = amanecer(f, 0.6); img = acabado(f, T); d = ImageDraw.Draw(img)
    for k in range(3):
        y = 900 - ((t * 120 + k * 180) % 500); x = 300 + k * 230
        d.text((x, y), "♥", font=font(70), fill=(255, 90, 120), anchor="mm", stroke_width=5, stroke_fill=INK)
    return img, 0

@shot
def s16(t, D, T):    # Michi salta al piso y se sienta frente al portal
    u = t / D
    cam = Cam(540, 1100, 0.95)
    dr = D_(cam); cuarto_mini(dr, t, hor=1150, sol=0.85)
    portal(dr, 540, 1000, 140, t, 1.0)
    j = ease(clamp(u / 0.5))
    gato_cabeza(dr, lerp(1300, 540, j), lerp(300, 900, j) - 250 * math.sin(math.pi * j), 1.15, t, look=(0, 1), pupila=0.3, expr="curious")
    pata_gato(dr, lerp(1500, 260, j), 2100, 0.45)
    nico(dr, 880, 1960, 0.26, t, traje=SU, arms=(60, 60), elbows=(50, 50), expr="shock", look=(-1, -1))
    hormi(dr, 1000, 1970, 0.18, t, face=-1, expr="shock", look=(-1, -1))
    f = tinta(dr); f = amanecer(f, 0.7); f = rayo_sol(f, 1.0); img = acabado(f, T)
    if u > 0.5: burst(img, "¡PUM!", 540, 560, 130, t - 0.5 * D, col=(255, 150, 110), ang=-6)
    return img, (6 * math.exp(-(t - 0.5 * D) * 6) if u > 0.5 else 0)

@shot
def s17(t, D, T):    # Nico tiene una idea
    cam = Cam(540, 1080, 1.75)
    dr = D_(cam, bg=(80, 130, 180))
    nico(dr, 540, 1660, 0.62, t, traje=SU, arms=(175, 15), elbows=(0, 0), expr="happy", mouth=boca(16, t), look=(0.3, -0.5))
    f = tinta(dr); f = amanecer(f, 0.5); img = acabado(f, T)
    if t > tl(16, 0.3):
        burst(img, "¡IDEA!", 760, 540, 130, t - tl(16, 0.3), col=(255, 236, 80), ang=8)
    return img, 0

@shot
def s18(t, D, T):    # Hormi sargento: ¡colonia, a correr!
    cam = Cam(600, 1300, 1.6)
    dr = D_(cam); cuarto_mini(dr, t, hor=900, sol=0.9, cama=False)
    for k in range(6): hormiguita(dr, 150 + k * 150, 1450 + (k % 2) * 30, 0.6, t, face=1, ph=k)
    hormi(dr, 640, 1900, 0.76, t, mouth=boca(17, t), face=-1, look=(-0.4, -0.2), expr="angry", up=0.3)
    f = tinta(dr); f = amanecer(f, 0.6); img = acabado(f, T)
    if t > tl(17, 0.4): burst(img, "¡A CORRER!", 560, 540, 120, t - tl(17, 0.4), col=(255, 150, 110), ang=-6)
    return img, 2 * boca(17, t)

@shot
def s19(t, D, T):    # la fila de 100 hormigas corre; Michi las persigue
    u = t / D
    cam = Cam(lerp(500, 900, u), 1150, 0.95)
    dr = D_(cam); cuarto_mini(dr, t, hor=1150, sol=0.9)
    portal(dr, 300, 1000, 130, t, 1.0)
    for k in range(34):
        x = -200 + ((k * 75 + t * 520) % 2600); y = 1700 + 30 * math.sin(k * 0.8 + t * 6)
        hormiguita(dr, x, y, 0.45, t, face=1, ph=k)
    gato_cabeza(dr, lerp(300, 1500, ease(u)), 950, 1.0, t, look=(1, 0.8), pupila=1.0, expr="play")
    pata_gato(dr, lerp(500, 1700, ease(u)), 1950, 0.42, up=0.2 + 0.2 * math.sin(t * 9))
    f = tinta(dr); f = amanecer(f, 0.6); f = rayo_sol(f, 0.8); img = acabado(f, T); d = ImageDraw.Draw(img)
    d.rounded_rectangle([90, 520, 560, 640], radius=26, fill=(230, 90, 60), outline=INK, width=6)
    d.text((325, 580), f"×{min(100, int(100 * ease(u / 0.6)))} HORMIGAS", font=font(52), fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=INK)
    return img, 0

@shot
def s20(t, D, T):    # Michi: ¡cosas que se mueven! ¡todas mías!
    cam = Cam(540, 1050, 1.0)
    dr = D_(cam); cuarto_mini(dr, t, hor=1700, sol=0.9, cama=False)
    gato_cabeza(dr, 540 + 30 * math.sin(t * 7), 1000, 1.6, t, mouth=boca(19, t), look=(0.8 * math.sin(t * 5), 0.8), pupila=1.0, expr="play")
    pata_gato(dr, 880, 2300, 0.55, up=0.4 + 0.3 * math.sin(t * 10))
    f = tinta(dr); f = amanecer(f, 0.6); img = acabado(f, T)
    burst(img, "¡MÍAS!", 540, 470, 160, t - tl(19, 0.5), col=(150, 236, 110), ang=-7) if t > tl(19, 0.5) else None
    return img, 2 + 3 * boca(19, t)

@shot
def s21(t, D, T):    # Nico corre, salta y entra al portal en el último segundo (destello)
    u = t / D
    cam = Cam(lerp(800, 420, ease(u)), lerp(1500, 1250, ease(u)), lerp(1.3, 1.5, ease(u)))
    dr = D_(cam); cuarto_mini(dr, t, hor=1150, sol=1.0)
    pr = lerp(150, 40, ease(u))
    portal(dr, 300, 1000, pr, t, 1.0)
    if u < 0.88:
        j = clamp((u - 0.55) / 0.33)
        x = lerp(1200, 620, clamp(u / 0.55)) if j <= 0 else lerp(620, 300, j)
        y = 1880 if j <= 0 else lerp(1880, 1100, j) - 300 * math.sin(math.pi * j)
        nico(dr, x, y, 0.42, t, traje=SU, arms=(160, 160) if j > 0 else (130, 40 + 60 * math.sin(t * 14)), elbows=(0, 0), expr="angry" if j <= 0 else "shock", look=(-1, 0))
        hormi(dr, x + 40, y - 360, 0.12, t, face=-1, expr="shock")
    f = tinta(dr); f = amanecer(f, 0.8); f = rayo_sol(f, 1.0); add_glow(f, *cam.p(300, 1000), 300, (180, 120, 255), 0.6)
    if u > 0.88: f = np.clip(f + 255 * (1 - (u - 0.88) / 0.12) ** 0.5, 0, 255)
    img = acabado(f, T)
    if 0.55 < u < 0.88: burst(img, "¡SALTA!", 540, 560, 120, t - 0.55 * D, col=(255, 222, 40), ang=-6)
    if u > 0.3:
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([700, 560, 1040, 660], radius=20, fill=(30, 36, 70), outline=INK, width=6)
        d.text((870, 610), "5:59:5" + str(min(9, int(u * 10))), font=font(48), fill=(255, 120, 90), anchor="mm")
    return img, 0

@shot
def s22(t, D, T):    # Nico despierta en su cama, tamaño normal
    u = t / D
    cam = Cam(540, lerp(1050, 1150, ease(u)), lerp(1.0, 1.15, ease(u)))
    dr = D_(cam); cuarto_normal(dr, t, hor=1500)
    cama_frente(dr, 1500)
    up = ease(clamp(u / 0.3))
    nico(dr, 520, lerp(1950, 1690, up), 0.62, t, traje=SU, arms=(60, 60) if u > 0.3 else (20, 20), elbows=(40, 40), expr="shock" if u < 0.5 else "worried", look=(0.6 * math.sin(t * 3), -0.2))
    cobija(dr, 1560)
    f = tinta(dr); f = amanecer(f, 0.35); add_glow(f, *cam.p(820, 300), 420, (255, 220, 130), 0.4); img = acabado(f, T)
    if u > 0.55: burst(img, "¿FUE UN SUEÑO?", 540, 540, 96, t - 0.55 * D, col=(255, 255, 255), ang=-5)
    return img, 0

@shot
def s23(t, D, T):    # en la almohada: Hormi con su casco — ¿y mi azucarero?
    cam = Cam(540, 1150, 1.0)
    dr = D_(cam, bg=(110, 150, 190))
    dr.ell(540, 1700, 900, 380, (250, 250, 255), shade=True)     # almohada gigante en primer plano
    dr.line([(-200, 1500), (1300, 1520)], (226, 226, 240), 14, nolin=True)
    hormi(dr, 560, 1640, 0.7, t, mouth=boca(22, t), face=-1, look=(-0.3, -0.3), expr="smug")
    f = tinta(dr); f = amanecer(f, 0.35); img = acabado(f, T)
    if t > 0.15: burst(img, "¡¿HORMI?!", 540, 560, 120, t - 0.15, col=(255, 150, 110), ang=-6)
    return img, 0

@shot
def s24(t, D, T):    # trato es trato: Nico le da el azucarero; Michi duerme sobre la aspiradora
    u = t / D
    cam = Cam(540, 1150, 1.05)
    dr = D_(cam); cuarto_normal(dr, t, hor=1400)
    aspiradora(dr, 1000, 1850, 0.42, t, on=False)
    gato_cabeza(dr, 1000, 1640, 0.32, t, look=(0, 0), pupila=0.1, expr="curious")
    nico(dr, 380, 1950, 0.5, t, traje=SU, arms=(100, 15), elbows=(-20, 0), expr="happy", mouth=boca(23, t), look=(0.6, 0.2))
    azucarero(dr, 680, 1720, 0.6)
    hormi(dr, 680, 1520, 0.14, t, face=-1, expr="happy", look=(-0.5, -0.5))
    f = tinta(dr); f = amanecer(f, 0.3); img = acabado(f, T); d = ImageDraw.Draw(img)
    d.text((1000, 1260 + 20 * math.sin(t * 2)), "z z z", font=font(56), fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=INK)
    if u > 0.4: burst(img, "¡TODO TUYO!", 540, 560, 110, t - 0.4 * D, col=(255, 222, 40), ang=-6)
    return img, 0

@shot
def s25(t, D, T):    # FIN + la ruleta de la próxima serie: 1 videojuego / 2 náufrago
    u = t / D
    cam = Cam(540, 1000, 1.0)
    dr = D_(cam); escenario_ruleta(dr, t, luces=0.0)
    o1 = t > tl(24, 0.32); o2 = t > tl(24, 0.65)
    if o1: tarjeta_serie(dr, 290, 1150, 0.95 * eob((t - tl(24, 0.32)) / 0.3) + 0.01, 1, t, pixel=True)
    if o2: tarjeta_serie(dr, 790, 1150, 0.95 * eob((t - tl(24, 0.65)) / 0.3) + 0.01, 2, t, pixel=False)
    f = tinta(dr)
    for x in (290, 790): add_cono(f, x, -50, 1600, 60, 480, (255, 236, 180), 0.3)
    img = acabado(f, T); d = ImageDraw.Draw(img)
    if t < tl(24, 0.3):
        k = eob(t / 0.3)
        d.text((540, 900), "FIN", font=font(int(230 * k) + 1), fill=(255, 222, 40), anchor="mm", stroke_width=14, stroke_fill=INK)
        d.text((540, 1080), "DE ¡ENCOGIDO!", font=font(80), fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=INK)
    else:
        d.text((540, 420), "PRÓXIMA SERIE", font=font(84), fill=(255, 222, 40), anchor="mm", stroke_width=10, stroke_fill=INK)
    for ok, x, n, a in ((o1, 290, "1", "VIDEOJUEGO"), (o2, 790, "2", "NÁUFRAGO")):
        if not ok: continue
        d.ellipse([x - 75, 600, x + 75, 750], fill=(255, 255, 255), outline=INK, width=9)
        d.text((x, 676), n, font=font(110), fill=INK, anchor="mm")
        d.text((x, 1500), a, font=font(58), fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=INK)
    return img, 0

@shot
def s26(t, D, T):    # comenta 1 o 2 + portal
    cam = Cam(540, 1100, 1.15)
    dr = D_(cam, bg=(200, 80, 60))
    for k in range(18):
        a = k * math.pi / 9 - t * 0.6
        dr.poly([(540, 1100), (540 + math.cos(a) * 2000, 1100 + math.sin(a) * 2000), (540 + math.cos(a + 0.17) * 2000, 1100 + math.sin(a + 0.17) * 2000)], (230, 110, 80))
    o = ease((t - D + 1.5) / 0.6)
    portal(dr, 540, 1150, 340, t, o)
    if t < D - 0.5:
        nico(dr, 470, 1900, 0.72, t, traje=SU, arms=(100, 170), elbows=(-20, 0), expr="happy", mouth=0)
        hormi(dr, 830, 1920, 0.36, t, face=-1, expr="smug", look=(-0.5, -0.3))
    f = tinta(dr); add_glow(f, *cam.p(540, 1150), 450, (150, 120, 255), 0.5 * o); img = acabado(f, T)
    d = ImageDraw.Draw(img)
    for k, (x, n, lab) in enumerate(((330, "1", "VIDEOJUEGO"), (750, "2", "NÁUFRAGO"))):
        p = 1 + 0.08 * math.sin(t * 8 + k * 3); r = 95 * p
        d.ellipse([x - r, 420 - r, x + r, 420 + r], fill=(255, 214, 10), outline=INK, width=10)
        d.text((x, 420), n, font=font(130 * p), fill=INK, anchor="mm")
        d.text((x, 560), lab, font=font(46), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=INK)
    d.text((540, 680), "COMENTA", font=font(84), fill=(255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=INK)
    if t > D - 2.8:
        d.rounded_rectangle([130, 760, 950, 900], radius=36, fill=(255, 214, 10), outline=INK, width=8)
        d.text((540, 810), "NUEVA SERIE", font=font(62), fill=INK, anchor="mm")
        d.text((540, 868), "MAÑANA · 6 P. M.", font=font(44), fill=(200, 40, 50), anchor="mm")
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


def make_audio(path):
    from scipy.signal import butter, sosfilt
    sr = SR; n = int(TOTAL * sr) + sr; out = np.zeros(n)
    rng = np.random.default_rng(23)
    def add(s, sig, g=1.0):
        i0 = int(s * sr); i1 = min(n, i0 + len(sig))
        if 0 <= i0 < n: out[i0:i1] += g * sig[:i1 - i0]
    def seg(d): return np.arange(int(max(0.01, d) * sr)) / sr
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    noise = rng.standard_normal(n)
    bp = lambda lo, hi: sosfilt(butter(2, [lo, hi], btype="band", fs=sr, output="sos"), noise)
    wh = bp(400, 3500); low = sosfilt(butter(2, 160, btype="low", fs=sr, output="sos"), noise)
    S_ = STARTS
    def musica(s, tend, g=1.0, dark=False, epic=False):
        e = 0.16 if not epic else 0.14
        prog = [[60, 64, 67, 72], [62, 65, 69, 74], [57, 60, 64, 69], [55, 59, 62, 67]] if not dark else [[50, 53, 57, 62], [49, 52, 56, 61]]
        if epic: prog = [[60, 64, 67, 72], [65, 69, 72, 77], [67, 71, 74, 79], [64, 67, 71, 76]]
        k = 0
        while s < tend:
            ch = prog[(k // 16) % len(prog)]; m = ch[[0, 2, 1, 3, 2, 1][k % 6]] + 12
            if k % 3 != 2:
                x = seg(e * 1.5)
                add(s, g * 0.05 * (np.sin(2 * np.pi * hz(m) * x) + 0.4 * np.sin(2 * np.pi * hz(m) * 2 * x)) * np.exp(-x * 14))
            if k % 8 == 0:
                xb = seg(e * 4); add(s, g * 0.09 * np.sin(2 * np.pi * hz(ch[0] - 24) * xb) * np.exp(-xb * 2))
            if k % 4 == 0:
                xt = seg(0.2); add(s, g * 0.12 * np.exp(-xt * 18) * np.sin(2 * np.pi * (90 + 60 * np.exp(-xt * 25)) * xt))
            if k % 4 == 2: add(s, g * 0.02 * rng.standard_normal(len(seg(0.05))) * np.exp(-seg(0.05) * 80))
            k += 1; s += e
    def dron(s, tend, g=0.08):
        xd = seg(tend - s); add(s, g * (np.sin(2 * np.pi * 41 * xd) + 0.5 * np.sin(2 * np.pi * 61.7 * xd)) * np.clip(xd / 1.5, 0, 1))
    def golpe(s, g=0.5):
        x = seg(0.6); add(s, g * (np.sin(2 * np.pi * (40 + 30 * np.exp(-x * 12)) * x) * np.exp(-x * 6) + 0.4 * low[:len(x)] * np.exp(-x * 8)))
    def zuup(s, d=1.2, g=0.25, down=True):
        x = seg(d); f0 = (1200 * np.exp(-x * 2.5) + 150) if down else (150 + 900 * x / d)
        add(s, g * np.sin(2 * np.pi * np.cumsum(f0) / sr) * np.sin(np.pi * x / d))
    def maullido(s, g=0.3):
        x = seg(0.7); f0 = 500 + 300 * np.sin(np.pi * x / 0.7)
        add(s, g * np.sign(np.sin(2 * np.pi * np.cumsum(f0) / sr)) * 0.3 * np.sin(np.pi * x / 0.7) ** 2)
    def tictac(s, tend, g=0.06, step=0.5):
        k = 0
        while s + k * step < tend:
            xc = seg(0.03); add(s + k * step, g * np.exp(-xc * 300) * np.sin(2 * np.pi * (3000 if k % 2 else 2200) * xc)); k += 1
    def zumbido(s, d, g=0.05):   # motor de la aspiradora
        x = seg(d); add(s, g * (bp(150, 900)[:len(x)] * 0.6 + 0.4 * np.sin(2 * np.pi * 120 * x)) * np.clip(x / 0.3, 0, 1) * np.clip((d - x) / 0.3, 0, 1))
    # recuerdo + elección
    dron(S_[0], S_[1], 0.05); musica(S_[0], S_[1], 0.35, dark=True); tictac(S_[0], S_[1], 0.05)
    musica(S_[1], S_[9], 0.75)
    zumbido(S_[1], S_[9] - S_[1], 0.04)
    golpe(S_[4] + DURS[4] * 0.42, 0.4); zuup(S_[4] + DURS[4] * 0.7, 0.9, 0.15, down=False)
    maullido(S_[6] + DURS[6] * 0.7, 0.18); maullido(S_[7] + 0.05, 0.15)
    # ruleta
    t0 = S_[RK] + tl(RK, 0.15); t1 = S_[RK] + tl(RK, 0.72)
    xr = seg(t1 - t0); add(t0, 0.06 * bp(150, 600)[:len(xr)] * (0.6 + 0.4 * np.sin(2 * np.pi * 18 * xr)))
    prev = int(ang_ruleta(t0) / 22.5)
    for k in range(int((t1 - t0) * FPS) + 2):
        T = t0 + k / FPS; a = ang_ruleta(T)
        if int(a / 22.5) != prev:
            prev = int(a / 22.5); xc = seg(0.03); add(T, 0.25 * np.exp(-xc * 200) * np.sin(2 * np.pi * 2500 * xc))
    dron(S_[RK], S_[RK + 1], 0.06)
    tr = S_[RK] + tl(RK, T_REVEL)
    x = seg(1.6); add(tr, 0.12 * np.exp(-x * 1.5) * (np.sin(2 * np.pi * 523 * x) + np.sin(2 * np.pi * 659 * x) + np.sin(2 * np.pi * 784 * x)) / 3)   # acorde de amanecer
    golpe(tr, 0.4)
    # carrera contra el sol
    dron(S_[10], S_[20], 0.07); tictac(S_[10], S_[21], 0.08, step=0.25)
    musica(S_[10], S_[20], 0.55, dark=True)
    x = seg(DURS[12]); add(S_[12], 0.12 * wh[:len(x)] * np.clip(x / 0.3, 0, 1))   # succión
    golpe(S_[13] + 0.1, 0.3)
    golpe(S_[15] + DURS[15] * 0.5, 0.5); maullido(S_[15] + DURS[15] * 0.45, 0.2)
    x = seg(0.6); add(S_[16] + tl(16, 0.3), 0.1 * np.sin(2 * np.pi * np.cumsum(600 + 1200 * x / 0.6) / sr) * np.exp(-x * 3))   # ¡idea!
    for k in range(50):
        xs = seg(0.04); add(S_[18] + 0.1 + k * 0.06, 0.03 * bp(2000, 6000)[:len(xs)] * np.exp(-xs * 60))
    maullido(S_[19] + 0.05, 0.25)
    zuup(S_[20] + DURS[20] * 0.55, 1.0, 0.2, down=False)
    xp = seg(1.2); add(S_[20] + DURS[20] * 0.86, 0.25 * wh[:len(xp)] * np.exp(-xp * 3))   # destello del portal
    # despertar y final
    musica(S_[21], S_[24], 0.6)
    for k in range(3):   # pajaritos
        xb = seg(0.12); add(S_[21] + 0.3 + k * 0.4, 0.05 * np.sin(2 * np.pi * np.cumsum(3000 + 1500 * np.sin(np.pi * xb / 0.12)) / sr))
    musica(S_[24], TOTAL, 0.8, epic=True)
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
