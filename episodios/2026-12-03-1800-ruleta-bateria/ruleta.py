#!/usr/bin/env python3
"""LA RULETA DE NICO · T5: ¡ENCOGIDO! · Capítulo 2/3.
Votos del cap. 1 sin leer (vidIQ 5 créditos) → Nico eligió la 2: el carrito de control remoto. Persecución de Michi por la
sala (calcetín gigante, control de TV). La ruleta cae en ??? = SIN BATERÍA: el carrito se apaga en el pasillo a las 4 a. m.
Dato real: un gato necesita ≈ 6 veces menos luz que una persona para ver. Hormi llama a 100 hormigas de su colonia, empujan el
carrito; Michi da un zarpazo y el carrito sale volando hasta la puerta (cerrada) del cuarto, con el portal brillando al otro
lado. Dilema: 1 rendija debajo de la puerta / 2 aspiradora robot que va a entrar al cuarto."""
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
    [("Antes en", []), ("La Ruleta de Nico:", ["Ruleta"]), ("Nico, del tamaño", []), ("de una hormiga,", ["hormiga,"]), ("le estornudó", ["estornudó"]), ("en la cara", []), ("a su gato Michi", ["Michi"])],
    [("Nico eligió", []), ("la DOS:", ["DOS:"]), ("¡saltar al carrito", ["carrito"]), ("de control remoto!", ["remoto!"])],
    [("¡Hormi,", ["¡Hormi,"]), ("súbete!", ["súbete!"]), ("¡Yo manejo!", ["manejo!"])],
    [("El carrito", ["carrito"]), ("arranca…", ["arranca…"]), ("y Michi sale", ["Michi"]), ("disparado detrás", ["disparado"])],
    [("¡Enano,", []), ("acelera!", ["acelera!"]), ("¡Ese gato es", []), ("un tren", ["tren"]), ("con bigotes!", ["bigotes!"])],
    [("¡Es un carrito", []), ("de juguete,", ["juguete,"]), ("no un", []), ("cohete!", ["cohete!"])],
    [("Cruzan la sala", ["sala"]), ("esquivando un", []), ("calcetín gigante…", ["calcetín"]), ("y un control", ["control"]), ("de televisión", []), ("del tamaño de", []), ("un edificio", ["edificio"])],
    [("Pero la ruleta", ["ruleta"]), ("vuelve a girar…", ["girar…"]), ("gira…", ["gira…"]), ("y cae en…", []), ("¡SIN BATERÍA!", ["¡SIN", "BATERÍA!"])],
    [("No, no, no…", []), ("¡batería", ["¡batería"]), ("baja!", ["baja!"])],
    [("El carrito", []), ("se apaga", ["apaga"]), ("en medio", []), ("del pasillo.", ["pasillo."]), ("Y el reloj", ["reloj"]), ("ya marca", []), ("las 4 de la mañana", ["4"])],
    [("Miau…", ["Miau…"]), ("¿se le acabó", []), ("la pila", ["pila"]), ("al juguete?", ["juguete?"])],
    [("Dato real:", ["real:"]), ("un gato necesita", ["gato"]), ("unas 6 veces", ["6"]), ("menos luz", ["luz"]), ("que una persona", []), ("para ver.", []), ("En la oscuridad…", ["oscuridad…"]), ("Michi los ve", []), ("perfecto", ["perfecto"])],
    [("¡Quietos!", ["¡Quietos!"]), ("Si no nos", []), ("movemos…", ["movemos…"]), ("no nos ve", ["ve"])],
    [("Enano…", []), ("las hormigas", ["hormigas"]), ("nunca trabajamos", []), ("solas", ["solas"])],
    [("Hormi silba…", ["silba…"]), ("y del zócalo", []), ("salen 100 hormigas", ["100"]), ("de su colonia", ["colonia"])],
    [("¡Parecen", []), ("un equipo de", []), ("Fórmula 1!", ["Fórmula", "1!"])],
    [("Empujan el carrito", ["Empujan"]), ("todas juntas…", ["juntas…"]), ("¡y vuelve", []), ("a rodar!", ["rodar!"])],
    [("¡Ese juguete", ["juguete"]), ("es mío!", ["mío!"])],
    [("Michi lanza", []), ("un zarpazo…", ["zarpazo…"]), ("y el carrito", []), ("sale volando", ["volando"]), ("por el aire", [])],
    [("Nico aterriza", ["aterriza"]), ("frente a la puerta", ["puerta"]), ("de su cuarto…", ["cuarto…"]), ("pero está", []), ("cerrada.", ["cerrada."]), ("Y el portal brilla", ["portal"]), ("al otro lado", [])],
    [("¡Ya casi!", ["casi!"]), ("Pero…", []), ("¿cómo entro?", ["entro?"])],
    [("¿Qué hace Nico?", ["Nico?"]), ("Uno:", ["Uno:"]), ("la rendija", ["rendija"]), ("debajo de la puerta.", ["puerta."]), ("Dos:", ["Dos:"]), ("subirse a la", []), ("aspiradora robot", ["aspiradora", "robot"]), ("que va a entrar", []), ("al cuarto", ["cuarto"])],
    [("¿Uno o dos?", ["Uno", "dos?"]), ("Comenta,", ["Comenta,"]), ("y en el gran final", ["final"]), ("verás si", []), ("elegiste bien.", ["bien."]), ("Nos vemos en otro", []), ("mundo hipotético", ["hipotético"])],
]
RK = 7
DURS[0] += 0.3; DURS[7] += 0.6; DURS[11] += 0.3; DURS[18] += 0.3; DURS[21] += 0.35; DURS[22] += 0.4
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

SEG = [("ASPIRADORA", (90, 90, 110)), ("RATÓN", (150, 120, 100)), ("???", (30, 26, 40)), ("ARAÑA", (120, 60, 160)),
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
    txt = "CAPÍTULO 2/3"
    x1 = W - 36; x0 = x1 - f.getlength(txt) - 44
    d.rounded_rectangle([x0, 110, x1, 170], radius=16, fill=(255, 214, 10), outline=INK, width=5)
    d.text((x0 + 22, 140), txt, font=f, fill=INK, anchor="lm")
    if True:
        f2 = font(30); t2 = "¡ENCOGIDO!"
        d.rounded_rectangle([36, 182, 36 + f2.getlength(t2) + 40, 230], radius=14, fill=(255, 150, 110), outline=INK, width=4)
        d.text((56, 206), t2, font=f2, fill=INK, anchor="lm")
    if True:   # reloj: la noche avanza hacia el amanecer (3:50 → 4:00 al apagarse el carrito → 4:40)
        mins = int(230 + 10 * clamp(T / STARTS[9])) if T < STARTS[9] else int(240 + 40 * clamp((T - STARTS[9]) / (TOTAL - STARTS[9])))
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

# ------------------------------------------------------------ planos
SHOTS = []
def shot(fn): SHOTS.append(fn); return fn
def tl(k, frac): return LEAD + len(VOZ[k]) / SR * frac
SU = "sudadera"

@shot
def s01(t, D, T):    # ANTES EN… : Michi gigante y Nico estornudando (recuerdo, tono sepia)
    u = t / D
    cam = Cam(540, lerp(1100, 1180, ease(u)), lerp(1.0, 1.08, ease(u)))
    dr = D_(cam); mundo_mini(dr, t, hor=1600, sillas=False)
    gato_cabeza(dr, 560, 960, 1.45, t, look=(-0.3, 1), pupila=1.0 if u > 0.6 else 0.4, expr="play", sniff=1.0 if u < 0.6 else 0)
    nico(dr, 380, 1700, 0.36, t, traje=SU, arms=(60, 60), elbows=(60, 60), expr="shock" if u > 0.6 else "nervous", look=(0.4, -1))
    hormi(dr, 720, 1710, 0.26, t, face=-1, expr="shock", look=(0, -1))
    f = tinta(dr); f = noche(f, 0.8)
    g = f.mean(axis=2, keepdims=True); f = np.clip(g * np.array([1.1, 0.92, 0.7], np.float32) * 0.6 + f * 0.4, 0, 255)   # sepia de recuerdo
    img = acabado(f, T); d = ImageDraw.Draw(img)
    d.polygon([(0, 270), (W, 230), (W, 400), (0, 440)], fill=(230, 40, 50), outline=INK, width=8)
    d.text((540, 335), "ANTES EN LA RULETA…", font=font(70), fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=INK)
    if u > 0.6: burst(img, "¡ACHÚ!", 380, 1120, 130, t - 0.6 * D, col=(255, 222, 40), ang=-8)
    return img, (5 * math.exp(-(t - 0.6 * D) * 5) if u > 0.6 else 0)

@shot
def s02(t, D, T):    # Nico eligió la 2: tarjeta "2" y salto al carrito
    u = t / D
    cam = Cam(540, 1250, 1.2)
    dr = D_(cam); mundo_mini(dr, t, hor=1050, sillas=False)
    carrito(dr, 700, 1760, 0.75, 0)
    j = ease(clamp((u - 0.35) / 0.45))
    nico(dr, lerp(240, 720, j), lerp(1800, 1610, j) - 260 * math.sin(math.pi * j), 0.32, t, traje=SU, arms=(150, 150) if 0 < j < 1 else (40, 160), elbows=(10, 10), expr="happy" if j > 0 else "smug", look=(1, -0.3))
    gato_cabeza(dr, 120, 820, 0.8, t, look=(1, 0.6), pupila=1.0, expr="play")
    f = tinta(dr); f = noche(f, 0.85); img = acabado(f, T); d = ImageDraw.Draw(img)
    k = eob(t / 0.3); r = 110 * k + 1
    d.ellipse([540 - r, 600 - r, 540 + r, 600 + r], fill=(255, 214, 10), outline=INK, width=12)
    d.text((540, 600), "2", font=font(int(160 * k) + 1), fill=INK, anchor="mm")
    if u > 0.2: d.text((540, 790), "CARRITO A CONTROL", font=font(60), fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=INK)
    if j >= 1: burst(img, "¡TOING!", 820, 1000, 100, t - 0.8 * D, col=(110, 230, 110), ang=-6)
    return img, 0

@shot
def s03(t, D, T):    # Nico: ¡Hormi, súbete! ¡Yo manejo! (plano medio sobre el carrito)
    cam = Cam(560, 1360, 1.55)
    dr = D_(cam); mundo_mini(dr, t, hor=950, sillas=False)
    hj = ease(clamp(t / 0.6))
    carro_con_nico(dr, 600, 1880, 0.95, t, face=1, expr="happy", mouth=boca(2, t), hormi_on=hj > 0.9, arms=(160, 40), look=(-0.5, -0.1), wheel=False)
    if hj <= 0.9: hormi(dr, lerp(200, 380, hj), 1880 - 200 * math.sin(math.pi * hj), 0.3, t, face=1, expr="angry")
    f = tinta(dr); f = noche(f, 0.88); img = acabado(f, T)
    if t > tl(2, 0.5): burst(img, "¡YO MANEJO!", 560, 560, 110, t - tl(2, 0.5), col=(255, 222, 40), ang=-6)
    return img, 0

@shot
def s04(t, D, T):    # arranca; Michi sale detrás (plano general, cámara sigue)
    u = t / D
    cam = Cam(lerp(500, 700, u), 1150, 1.0)
    dr = D_(cam); mundo_mini(dr, t, hor=1000, sillas=True)
    x = lerp(300, 1050, ease(u))
    carro_con_nico(dr, x, 1720, 0.5, t, face=1, expr="shock", hm=0, hexpr="shock", arms=(170, 30), look=(-1, 0))
    pata_gato(dr, lerp(-500, 420, ease(clamp((u - 0.35) / 0.65))), 1760, 0.45, up=0.3 + 0.3 * math.sin(t * 9))
    gato_cabeza(dr, lerp(-600, 200, ease(clamp((u - 0.3) / 0.7))), 900, 1.0, t, look=(1, 0.4), pupila=1.0, expr="play")
    f = tinta(dr); f = noche(f, 0.82); img = acabado(f, T)
    lineas_vel(img, t, dirx=-1, n=14, y0=1300, y1=1800)
    burst(img, "¡BRRRUM!", 760, 560, 110, t - 0.1, col=(255, 150, 110), ang=-7)
    return img, 3

@shot
def s05(t, D, T):    # Hormi: ¡acelera! tren con bigotes (primer plano; detrás la cara del gato)
    cam = Cam(560, 1250, 1.5)
    dr = D_(cam, bg=(40, 46, 84))
    gato_cabeza(dr, 300 + 40 * math.sin(t * 3), 900, 1.05, t, look=(1, 0.5), pupila=1.0, expr="play", mouth=0.4)
    hormi(dr, 640, 1900 + 10 * math.sin(t * 30), 0.78, t, mouth=boca(4, t), face=-1, look=(-0.6, -0.1), expr="angry")
    f = tinta(dr); f = noche(f, 0.85); img = acabado(f, T)
    lineas_vel(img, t, dirx=-1, n=18)
    if t > tl(4, 0.45): burst(img, "¡CHU CHUU!", 600, 520, 110, t - tl(4, 0.45), col=(255, 222, 40), ang=7)
    return img, 3

@shot
def s06(t, D, T):    # Nico: ¡no es un cohete! (primer plano, sudando)
    cam = Cam(540, 1080, 1.75)
    dr = D_(cam, bg=(50, 60, 110))
    sh = math.sin(t * 30) * 8
    nico(dr, 540 + sh, 1660, 0.62, t, traje=SU, arms=(160, 165), elbows=(0, 0), expr="worried", mouth=boca(5, t), look=(-0.6, -0.2), sweat=True)
    f = tinta(dr); img = acabado(f, T)
    lineas_vel(img, t, dirx=-1, n=24)
    if t > tl(5, 0.6): burst(img, "¡COHETE NO!", 540, 520, 110, t - tl(5, 0.6), col=(255, 150, 110), ang=-6)
    return img, 3

@shot
def s07(t, D, T):    # la sala: calcetín gigante y control de TV del tamaño de un edificio
    u = t / D
    cam = Cam(lerp(300, 1100, u), 1000, 0.85)
    dr = D_(cam); sala(dr, t, hor=1000)
    calcetin(dr, 560, 1620, 0.7)
    control_tv(dr, 1500, 1700, 0.75)
    x = lerp(-200, 1800, u); y = 1880 + 120 * math.sin(u * math.pi * 3)
    carro_con_nico(dr, x, y - 120, 0.62, t, face=1, expr="shock", hexpr="shock", arms=(170, 170))
    gato_cabeza(dr, x - 900, 860, 0.9, t, look=(1, 0.6), pupila=1.0, expr="play")
    f = tinta(dr); f = noche(f, 0.8); img = acabado(f, T)
    if u > 0.15 and u < 0.55: burst(img, "¡UN CALCETÍN!", 400, 520, 90, t - 0.15 * D, col=(255, 222, 40), ang=-6)
    if u > 0.55: burst(img, "¡EL CONTROL!", 680, 520, 90, t - 0.55 * D, col=(150, 236, 255), ang=6)
    return img, 2

@shot
def s08(t, D, T):    # LA RULETA vuelve a girar → ??? → SIN BATERÍA
    stop = T > STARTS[RK] + tl(RK, 0.68)
    rev = t > tl(RK, T_REVEL)
    cam = Cam(540, 1000, lerp(1.0, 1.12, ease(t / D)))
    dr = D_(cam); escenario_ruleta(dr, t); ruleta(dr, 540, 1080, 300, ang_ruleta(T), t, glow_seg=SEG_ENC if stop else None)
    f = tinta(dr)
    for x in (300, 780): add_cono(f, x, -50, 1700, 60, 520, (255, 236, 180), 0.3)
    if stop: add_glow(f, 540, 760, 260, (255, 60, 60), 0.5)
    img = acabado(f, T)
    if rev:
        k = eob((t - tl(RK, T_REVEL)) / 0.3); d = ImageDraw.Draw(img)
        d.polygon([(0, 1330), (W, 1280), (W, 1560 * 1), (0, 1610)], fill=(230, 40, 50), outline=INK, width=10)
        d.text((540, 1400), "¡SIN BATERÍA!", font=font(int(96 * k) + 1), fill=(255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=INK)
        icono_bateria(img, 540, 1520, 0.6 * k + 0.01, 0.12, t)
    return img, (2 * math.sin(T * 40) if not stop else 6 * math.exp(-(t - tl(RK, 0.68)) * 5))

@shot
def s09(t, D, T):    # Nico: ¡batería baja! (primer plano, el carrito se apaga debajo)
    cam = Cam(540, 1200, 1.55)
    dr = D_(cam); mundo_mini(dr, t, hor=950, sillas=False)
    slow = max(0.0, 1 - t / D)
    carro_con_nico(dr, 560, 1900, 1.05, t * slow, face=1, expr="shock" if t > tl(8, 0.4) else "worried", mouth=boca(8, t), arms=(60, 60), look=(0, 0.6), sweat=True, hormi_on=False)
    f = tinta(dr); f = noche(f, 0.88); img = acabado(f, T)
    icono_bateria(img, 540, 560, 1.3, 0.12, t)
    if t > tl(8, 0.5): burst(img, "¡NOOO!", 540, 760, 100, t - tl(8, 0.5), col=(255, 150, 110), ang=-6)
    return img, 0

@shot
def s10(t, D, T):    # el carrito apagado en medio del pasillo; reloj 4:00
    u = t / D
    cam = Cam(540, lerp(1150, 1100, u), lerp(1.05, 0.95, ease(u)))
    dr = D_(cam); pasillo(dr, t, hor=1050)
    carro_con_nico(dr, 540, 1640, 0.45, 0, face=1, expr="worried", hexpr="shock", arms=(30, 30), look=(0, 0), wheel=False)
    f = tinta(dr); f = noche(f, 0.72); img = acabado(f, T); d = ImageDraw.Draw(img)
    if t > tl(9, 0.45):
        k = eob((t - tl(9, 0.45)) / 0.3)
        d.rounded_rectangle([340, 520, 740, 700], radius=30, fill=(30, 36, 70), outline=INK, width=8)
        d.text((540, 610), "4:00", font=font(int(120 * k) + 1), fill=(150, 236, 255), anchor="mm")
        burst(img, "TIC TAC", 540, 800, 70, t - tl(9, 0.45), col=(255, 255, 255), ang=-5)
    return img, 0

@shot
def s11(t, D, T):    # Michi: ¿se le acabó la pila al juguete? (cara gigante, curiosa)
    cam = Cam(540, 1050, 1.0)
    dr = D_(cam); pasillo(dr, t, hor=1700)
    gato_cabeza(dr, 540, 1000, 1.6, t, mouth=boca(10, t), look=(0, 0.8), pupila=0.7, expr="play")
    pata_gato(dr, 260, 2300, 0.5, up=0.25 + 0.1 * math.sin(t * 4))
    f = tinta(dr); f = noche(f, 0.75); img = acabado(f, T)
    burst(img, "¿MIAU?", 540, 470, 140, t - 0.05, col=(150, 236, 110), ang=-7)
    return img, 0

@shot
def s12(t, D, T):    # DATO REAL: el gato ve con 6 veces menos luz
    cam = Cam(540, 1000, 1.0)
    dr = D_(cam, bg=(10, 12, 24))
    second = t > tl(11, 0.6)
    if not second:
        for k, (x, nm, lvl) in enumerate(((290, "PERSONA", 6), (790, "GATO", 1))):
            dr.ell(x, 1150, 170, 110, (250, 250, 240))
            if nm == "GATO":
                dr.ell(x, 1150, 130, 100, (150, 230, 100)); dr.ell(x, 1150, 60, 96, (20, 26, 20))
            else:
                dr.ell(x, 1150, 80, 80, (110, 80, 60)); dr.ell(x, 1150, 36, 36, (20, 14, 18))
            for j in range(lvl): dr.ell(x - 150 + j * 60, 1420, 24, 24, (255, 230, 90), nolin=True)   # bombillos = luz que necesita
    else:
        ojos_verdes(dr, 540, 1150, 1.2, t, 1.0)
        nico(dr, 360, 1560, 0.2, t, traje=SU, arms=(15, 15), expr="nervous", look=(0.3, -1))
        hormi(dr, 720, 1570, 0.16, t, face=-1, expr="shock", look=(0, -1))
    f = tinta(dr)
    if second: add_glow(f, 540, 1150, 360, (120, 255, 100), 0.45)
    img = acabado(f, T); d = ImageDraw.Draw(img)
    d.polygon([(0, 290), (W, 240), (W, 400), (0, 450)], fill=(255, 214, 10), outline=INK, width=8)
    d.text((540, 345), "DATO REAL", font=font(76), fill=INK, anchor="mm")
    if t > tl(11, 0.12):
        d.rounded_rectangle([110, 490, 970, 600], radius=26, fill=(255, 255, 255), outline=INK, width=6)
        d.text((540, 545), "×6 MENOS LUZ PARA VER", font=font(56), fill=INK, anchor="mm")
    if not second:
        for x, nm in ((290, "PERSONA"), (790, "GATO")):
            d.text((x, 900), nm, font=font(52), fill=(255, 255, 255), anchor="mm", stroke_width=7, stroke_fill=INK)
    else: burst(img, "TE VE", 540, 820, 110, t - tl(11, 0.6), col=(150, 236, 110), ang=-5)
    return img, 0

@shot
def s13(t, D, T):    # Nico susurra: ¡quietos! (primer plano oscuro, ojos verdes atrás)
    cam = Cam(540, 1150, 1.6)
    dr = D_(cam, bg=(14, 16, 30))
    ojos_verdes(dr, 540, 760, 0.7, t, 1.0)
    nico(dr, 470, 1700, 0.6, t, traje=SU, arms=(15, 15), elbows=(0, 0), expr="nervous", mouth=boca(12, t) * 0.6, look=(0.3, -0.2), sweat=True)
    hormi(dr, 820, 1730, 0.4, t, face=-1, expr="shock", look=(-0.6, 0))
    f = tinta(dr); f = noche(f, 0.7); add_glow(f, *cam.p(540, 760), 300, (120, 255, 100), 0.3); img = acabado(f, T); d = ImageDraw.Draw(img)
    d.rounded_rectangle([300, 520, 780, 620], radius=24, fill=(150, 236, 255), outline=INK, width=6)
    d.text((540, 570), "¡CONGELADOS!", font=font(48), fill=INK, anchor="mm")
    return img, 0

@shot
def s14(t, D, T):    # Hormi: las hormigas nunca trabajamos solas (primer plano, pícara)
    cam = Cam(600, 1300, 1.6)
    dr = D_(cam); pasillo(dr, t, hor=900)
    hormi(dr, 640, 1880, 0.74, t, mouth=boca(13, t), face=-1, look=(-0.6, -0.3), expr="smug")
    f = tinta(dr); f = noche(f, 0.8); img = acabado(f, T)
    if t > tl(13, 0.6): burst(img, "¡NUNCA SOLAS!", 560, 540, 100, t - tl(13, 0.6), col=(255, 150, 110), ang=-6)
    return img, 0

@shot
def s15(t, D, T):    # Hormi silba → salen 100 hormigas del zócalo
    u = t / D
    cam = Cam(540, 1150, 1.0)
    dr = D_(cam); pasillo(dr, t, hor=1150)
    dr.chord(140, 1150, 120, 70, 180, 360, (16, 12, 18))     # grieta del zócalo
    n = int(40 * ease(clamp((u - 0.25) / 0.7)))
    for k in range(n):
        p = (k * 0.9 + t * 3) % 40
        x = 140 + p * 26; y = 1240 + 90 * math.sin(k * 1.7) + (k % 5) * 70
        hormiguita(dr, x, y, 0.55, t, face=1, ph=k)
    hormi(dr, 860, 1860, 0.42, t, face=-1, expr="smug", look=(-1, 0), mouth=0.5 if u < 0.35 else 0)
    carrito(dr, 760, 1640, 0.35, 0)
    f = tinta(dr); f = noche(f, 0.78); img = acabado(f, T)
    burst(img, "¡FIIIU!", 820, 1300, 100, t - 0.05, col=(255, 255, 255), ang=8)
    if u > 0.4:
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([90, 520, 560, 640], radius=26, fill=(230, 90, 60), outline=INK, width=6)
        d.text((325, 580), f"×{min(100, int(100 * ease((u - 0.4) / 0.5)))} HORMIGAS", font=font(52), fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=INK)
    return img, 0

@shot
def s16(t, D, T):    # Nico: ¡parecen un equipo de Fórmula 1! (primer plano feliz, hormigas detrás con llaves)
    cam = Cam(540, 1150, 1.55)
    dr = D_(cam); pasillo(dr, t, hor=1000)
    for k in range(7): hormiguita(dr, 120 + k * 140, 1380 + (k % 2) * 40, 0.6, t, face=1 if k % 2 else -1, ph=k)
    nico(dr, 540, 1720, 0.6, t, traje=SU, arms=(170, 40), elbows=(0, 30), expr="happy", mouth=boca(15, t), look=(-0.3, -0.2))
    f = tinta(dr); f = noche(f, 0.85); img = acabado(f, T)
    if t > tl(15, 0.4): burst(img, "¡PITS!", 540, 520, 130, t - tl(15, 0.4), col=(255, 222, 40), ang=-7)
    return img, 0

@shot
def s17(t, D, T):    # empujan el carrito todas juntas → vuelve a rodar
    u = t / D
    cam = Cam(lerp(500, 640, u), 1150, 1.0)
    dr = D_(cam); pasillo(dr, t, hor=1050)
    x = lerp(450, 760, ease(clamp((u - 0.3) / 0.7)))
    for k in range(9): hormiguita(dr, x - 330 - (k % 3) * 70, 1720 - (k // 3) * 40, 0.5, t, face=1, ph=k)
    carro_con_nico(dr, x, 1720, 0.55, t, face=1, expr="happy", hexpr="smug", arms=(170, 30), look=(1, -0.2))
    f = tinta(dr); f = noche(f, 0.8); img = acabado(f, T)
    burst(img, "¡1, 2, 3… EMPUJEN!", 540, 560, 80, t - 0.05, col=(255, 150, 110), ang=-5)
    if u > 0.6: burst(img, "¡RUEDA!", 760, 760, 110, t - 0.6 * D, col=(110, 230, 110), ang=6)
    return img, 0

@shot
def s18(t, D, T):    # Michi: ¡ese juguete es mío! (pupilas enormes, pata arriba)
    u = t / D
    cam = Cam(540, 1050, 1.0)
    dr = D_(cam); pasillo(dr, t, hor=1600)
    gato_cabeza(dr, 540, 1000, 1.6, t, mouth=boca(17, t), look=(0, 0.6), pupila=1.0, expr="play")
    pata_gato(dr, 880, 2300, 0.55, up=ease(u))
    f = tinta(dr); f = noche(f, 0.75); img = acabado(f, T)
    burst(img, "¡MÍO!", 540, 470, 160, t - 0.05, col=(150, 236, 110), ang=-7)
    return img, 2 + 3 * boca(17, t)

@shot
def s19(t, D, T):    # ¡ZARPAZO! el carrito vuela por el aire
    u = t / D
    cam = Cam(540, 1100, 1.0)
    dr = D_(cam); pasillo(dr, t, hor=1250)
    hit = 0.3
    sw = ease(clamp(u / hit))
    pata_gato(dr, lerp(-300, 300, sw), 1900, 0.5, up=0.1)
    if u < hit: carro_con_nico(dr, 520, 1880, 0.5, t, face=1, expr="shock", hexpr="shock")
    else:
        v = (u - hit) / (1 - hit)
        x = lerp(520, 1000, v); y = 1880 - 850 * math.sin(math.pi * v * 0.9)
        carrito(dr, x, y, 0.42, t * 3, face=1 if int(v * 6) % 2 else -1)
        nico(dr, x - 120 + 100 * math.sin(v * 9), y - 380, 0.22, t, traje=SU, arms=(170, 170), elbows=(0, 0), expr="shock", look=(0, 0.5))
        hormi(dr, x + 140, y - 260, 0.16, t, face=-1, expr="shock", up=0.4)
    f = tinta(dr); f = noche(f, 0.8); img = acabado(f, T)
    if u > hit: burst(img, "¡ZAS!", 360, 900, 150, t - hit * D, col=(255, 150, 110), ang=-8)
    return img, (9 * math.exp(-(t - hit * D) * 5) if u > hit else 0)

@shot
def s20(t, D, T):    # aterriza frente a la puerta cerrada; la rendija brilla
    u = t / D
    cam = Cam(540, lerp(1250, 1150, ease(u)), lerp(1.15, 1.0, ease(u)))
    dr = D_(cam); puerta(dr, 540, 1500, t)
    piso_madera(dr, 1500)
    land = ease(clamp(u / 0.3))
    nico(dr, 470, lerp(1000, 1840, land), 0.4, t, traje=SU, arms=(150, 150) if land < 1 else (30, 30), elbows=(0, 0), expr="shock" if land < 1 else "worried", look=(0.3, -0.6) if land >= 1 else (0, 0))
    hormi(dr, 760, lerp(900, 1860, ease(clamp((u - 0.1) / 0.3))), 0.3, t, face=-1, expr="shock", look=(-0.4, -0.6))
    carrito(dr, 1000, 1880, 0.3, 0, face=-1)
    f = tinta(dr); f = noche(f, 0.8); add_glow(f, *cam.p(540, 1460), 380, (170, 120, 255), 0.32); img = acabado(f, T)
    if u > 0.3 and u < 0.55: burst(img, "¡PLOF!", 470, 1250, 110, t - 0.3 * D, col=(255, 222, 40), ang=-6)
    if u > 0.55:
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([280, 520, 800, 620], radius=24, fill=(255, 255, 255), outline=INK, width=6)
        d.text((540, 570), "CUARTO DE NICO", font=font(48), fill=INK, anchor="mm")
    return img, (6 * math.exp(-(t - 0.3 * D) * 6) if u > 0.3 else 0)

@shot
def s21(t, D, T):    # Nico: ¡ya casi! pero… ¿cómo entro? (primer plano iluminado por la rendija)
    cam = Cam(540, 1150, 1.6)
    dr = D_(cam); puerta(dr, 540, 1050, t)
    piso_madera(dr, 1050)
    nico(dr, 540, 1720, 0.6, t, traje=SU, arms=(30, 140) if t > tl(20, 0.4) else (150, 150), elbows=(0, 60), expr="worried" if t > tl(20, 0.4) else "happy", mouth=boca(20, t), look=(0.2, -0.3))
    f = tinta(dr); f = noche(f, 0.85); add_glow(f, *cam.p(540, 1020), 380, (170, 120, 255), 0.3); img = acabado(f, T)
    if t > tl(20, 0.5): burst(img, "¿?", 820, 600, 150, t - tl(20, 0.5), col=(255, 222, 40), ang=8)
    return img, 0

@shot
def s22(t, D, T):    # dilema: 1 rendija debajo de la puerta · 2 aspiradora robot
    cam = Cam(540, 960, 1.0)
    dr = D_(cam, bg=(40, 46, 84))
    dr.poly([(470, -100), (610, -100), (610, 2600), (470, 2600)], (20, 16, 26))
    o1 = t > tl(21, 0.12); o2 = t > tl(21, 0.5)
    if o1:
        k = eob((t - tl(21, 0.12)) / 0.3)
        sc = 0.4 * k + 0.01
        dr.rrect(270 - 230 * k, 1260 - 340 * k, 270 + 230 * k, 1260 - 30 * k, 10, (236, 228, 214))
        dr.rrect(270 - 230 * k, 1260 - 30 * k, 270 + 230 * k, 1260, 0, (190, 110, 255), nolin=True)
    if o2:
        k = eob((t - tl(21, 0.5)) / 0.3)
        aspiradora(dr, 810, 1260, 0.6 * k + 0.01, t)
    nico(dr, 540, 1560, 0.5, t, traje=SU, arms=(70, 70), elbows=(60, 60), expr="worried", look=(-0.8 if t < tl(21, 0.5) else 0.8, -0.3))
    hormi(dr, 760, 1580, 0.22, t, face=-1, expr="shock", look=(-0.5, -0.3))
    gato_cabeza(dr, 540, 2050, 0.55, t, look=(0, -1), pupila=1.0, expr="play")
    f = tinta(dr)
    if o1: add_glow(f, 270, 1250, 200, (170, 120, 255), 0.4)
    img = acabado(f, T); d = ImageDraw.Draw(img)
    d.text((540, 300), "¿QUÉ HACE NICO?", font=font(92), fill=(255, 222, 40), anchor="mm", stroke_width=12, stroke_fill=INK)
    for ok, x, n, a, b in ((o1, 270, "1", "LA RENDIJA", "DE LA PUERTA"), (o2, 810, "2", "ASPIRADORA", "ROBOT")):
        if not ok: continue
        d.ellipse([x - 90, 440, x + 90, 620], fill=(255, 255, 255), outline=INK, width=10)
        d.text((x, 532), n, font=font(130), fill=INK, anchor="mm")
        d.text((x, 700), a, font=font(50), fill=(255, 255, 255), anchor="mm", stroke_width=7, stroke_fill=INK)
        d.text((x, 760), b, font=font(44), fill=(255, 255, 255), anchor="mm", stroke_width=7, stroke_fill=INK)
    if o1: d.text((270, 1360), "¿y la pata de Michi?", font=font(36), fill=(200, 200, 230), anchor="mm", stroke_width=5, stroke_fill=INK)
    if o2: d.text((810, 1360), "¿y si te aspira?", font=font(38), fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=INK)
    return img, 0

@shot
def s23(t, D, T):    # comenta 1 o 2 + portal + capítulo 3 mañana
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
    for k, (x, n) in enumerate(((330, "1"), (750, "2"))):
        p = 1 + 0.08 * math.sin(t * 8 + k * 3); r = 95 * p
        d.ellipse([x - r, 420 - r, x + r, 420 + r], fill=(255, 214, 10), outline=INK, width=10)
        d.text((x, 420), n, font=font(130 * p), fill=INK, anchor="mm")
    d.text((540, 610), "COMENTA", font=font(84), fill=(255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=INK)
    if t > D - 2.6:
        d.rounded_rectangle([130, 690, 950, 850], radius=36, fill=(255, 214, 10), outline=INK, width=8)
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
    rng = np.random.default_rng(22)
    def add(s, sig, g=1.0):
        i0 = int(s * sr); i1 = min(n, i0 + len(sig))
        if 0 <= i0 < n: out[i0:i1] += g * sig[:i1 - i0]
    def seg(d): return np.arange(int(max(0.01, d) * sr)) / sr
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    noise = rng.standard_normal(n)
    bp = lambda lo, hi: sosfilt(butter(2, [lo, hi], btype="band", fs=sr, output="sos"), noise)
    wh = bp(400, 3500); low = sosfilt(butter(2, 160, btype="low", fs=sr, output="sos"), noise)
    S_ = STARTS
    def musica(s, tend, g=1.0, dark=False):   # pizzicato travieso (mundo diminuto) + bajo + tambor
        e = 0.16
        prog = [[60, 64, 67, 72], [62, 65, 69, 74], [57, 60, 64, 69], [55, 59, 62, 67]] if not dark else [[50, 53, 57, 62], [49, 52, 56, 61]]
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
    def tictac(s, tend, g=0.06):
        k = 0
        while s + k * 0.5 < tend:
            xc = seg(0.03); add(s + k * 0.5, g * np.exp(-xc * 300) * np.sin(2 * np.pi * (3000 if k % 2 else 2200) * xc)); k += 1
    # recuerdo + elección
    dron(S_[0], S_[1], 0.05); musica(S_[0], S_[1], 0.35, dark=True); golpe(S_[0] + DURS[0] * 0.6, 0.35)
    # persecución (carrito)
    musica(S_[1], S_[7], 0.8)
    def motor(s, d, g=0.05):
        x = seg(d); add(s, g * np.sign(np.sin(2 * np.pi * (70 + 30 * np.sin(2 * np.pi * 3 * x)) * x)) * np.clip(x / 0.2, 0, 1) * np.clip((d - x) / 0.2, 0, 1))
    motor(S_[3], S_[7] - S_[3], 0.05)
    zuup(S_[3] + 0.1, 0.8, 0.15, down=False)
    maullido(S_[4] + 0.2, 0.15)
    # ruleta
    t0 = S_[RK] + tl(RK, 0.12); t1 = S_[RK] + tl(RK, 0.68)
    xr = seg(t1 - t0); add(t0, 0.06 * bp(150, 600)[:len(xr)] * (0.6 + 0.4 * np.sin(2 * np.pi * 18 * xr)))
    prev = int(ang_ruleta(t0) / 22.5)
    for k in range(int((t1 - t0) * FPS) + 2):
        T = t0 + k / FPS; a = ang_ruleta(T)
        if int(a / 22.5) != prev:
            prev = int(a / 22.5); xc = seg(0.03); add(T, 0.25 * np.exp(-xc * 200) * np.sin(2 * np.pi * 2500 * xc))
    dron(S_[RK], S_[RK + 1], 0.06)
    tr = S_[RK] + tl(RK, T_REVEL)
    x = seg(1.4); add(tr, 0.3 * np.exp(-x * 2) * (np.sin(2 * np.pi * 392 * x * (1 - 0.3 * x)) + np.sin(2 * np.pi * 311 * x * (1 - 0.3 * x))) / 2)   # bajón "sin batería"
    golpe(tr, 0.4)
    # se apaga
    zuup(S_[8] + 0.1, 1.4, 0.2, down=True)
    tictac(S_[9], S_[13], 0.08)
    dron(S_[9], S_[14], 0.09); musica(S_[10], S_[14], 0.3, dark=True)
    maullido(S_[10] + 0.05, 0.2)
    # hormigas al rescate
    x = seg(0.9); add(S_[14] + 0.05, 0.12 * np.sin(2 * np.pi * np.cumsum(1800 + 600 * np.sin(np.pi * x / 0.9)) / sr) * np.sin(np.pi * x / 0.9))   # silbido
    for k in range(40):
        xs = seg(0.04); add(S_[14] + 0.8 + k * 0.05, 0.03 * bp(2000, 6000)[:len(xs)] * np.exp(-xs * 60))   # patitas
    musica(S_[14], S_[17], 0.8); motor(S_[16] + DURS[16] * 0.4, DURS[16] * 0.6, 0.05)
    # zarpazo y vuelo
    dron(S_[17], S_[19], 0.08); maullido(S_[17] + 0.05, 0.25)
    golpe(S_[18] + DURS[18] * 0.3, 0.5); zuup(S_[18] + DURS[18] * 0.3, 1.2, 0.2, down=False)
    golpe(S_[19] + DURS[19] * 0.3, 0.4)
    xp = seg(DURS[19] + DURS[20]); add(S_[19], 0.06 * wh[:len(xp)] * (0.5 + 0.5 * np.sin(2 * np.pi * 5 * xp)))   # zumbido del portal
    # dilema + cierre
    for k in range(int(DURS[21] / 0.5)):
        xh = seg(0.2); add(S_[21] + k * 0.5, 0.18 * np.exp(-xh * 14) * np.sin(2 * np.pi * 60 * xh))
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
