#!/usr/bin/env python3
"""LA RULETA DE NICO · T5: ¡ENCOGIDO! · Capítulo 1/3.
La ruleta cae en ENCOGIDO: Nico (sudadera turquesa) queda del tamaño de una hormiga en su propia cocina a las 3 a. m.
Regla: el portal de regreso está en su cuarto, al otro lado de la casa, y se cierra al amanecer. Conoce a Hormi
(hormiga obrera mandona). Dato real: una hormiga carga entre 10 y 50 veces su peso. Bajan en tirolesa por el cable de
la tostadora, cruzan el "desierto" de baldosas y aparece Michi, el gato de Nico. Regla del gato: persigue lo que se
mueve. Nico estornuda. Dilema: 1 agujero del ratón / 2 carrito de control remoto."""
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
    [("¿Y si la ruleta", ["ruleta"]), ("te encoge…", ["encoge…"]), ("al tamaño de", []), ("una HORMIGA?", ["HORMIGA?"])],
    [("Nueva serie de", ["Nueva"]), ("La Ruleta de Nico.", ["Ruleta"]), ("Ustedes eligieron", []), ("videojuego", ["videojuego"]), ("o encogido…", ["encogido…"]), ("y la ruleta gira,", ["gira,"]), ("gira…", ["gira…"]), ("¡ENCOGIDO!", ["¡ENCOGIDO!"])],
    [("Nico cruza", []), ("el portal…", ["portal…"]), ("y aparece en", []), ("su propia cocina,", ["cocina,"]), ("a las 3 a. m.…", ["3"]), ("¡del tamaño de", []), ("una hormiga!", ["hormiga!"])],
    [("¡¿Qué?!", ["¡¿Qué?!"]), ("¡Esta miga", ["miga"]), ("de pan es más", []), ("grande que", ["grande"]), ("mi cama!", ["cama!"])],
    [("Regla de la ruleta:", ["Regla"]), ("el portal de regreso", ["portal"]), ("está en su cuarto,", ["cuarto,"]), ("al otro lado", []), ("de la casa.", ["casa."]), ("Y se cierra", []), ("al amanecer", ["amanecer"])],
    [("¿Al otro lado", []), ("de la casa?", ["casa?"]), ("¡Eso es como", []), ("cruzar un país!", ["país!"])],
    [("¡Oye, enano!", ["enano!"]), ("Esa miga", ["miga"]), ("es mía.", ["mía."]), ("Yo la vi", []), ("primero", ["primero"])],
    [("Es Hormi,", ["Hormi,"]), ("una hormiga obrera…", ["obrera…"]), ("y es más fuerte", ["fuerte"]), ("de lo que parece", [])],
    [("Dato real:", ["real:"]), ("una hormiga", ["hormiga"]), ("puede cargar entre", []), ("10 y 50 veces", ["10", "50"]), ("su propio peso.", ["peso."]), ("Como si Nico", []), ("levantara un carro", ["carro"]), ("con una mano", ["mano"])],
    [("¡Hormi!", ["¡Hormi!"]), ("Llévame a mi cuarto", ["cuarto"]), ("y te regalo…", []), ("¡el azucarero", ["azucarero"]), ("entero!", ["entero!"])],
    [("¿Entero?", ["¿Entero?"]), ("¡Trato hecho,", ["Trato"]), ("enano!", []), ("Súbete", ["Súbete"])],
    [("Bajan del mesón", ["mesón"]), ("por el cable", ["cable"]), ("de la tostadora…", ["tostadora…"]), ("como en", []), ("una tirolesa", ["tirolesa"])],
    [("¡Wiiiii!", ["¡Wiiiii!"]), ("¡Esto es mejor", ["mejor"]), ("que una", []), ("montaña rusa!", ["rusa!"])],
    [("El piso de la cocina", ["piso"]), ("parece un desierto", ["desierto"]), ("de baldosas gigantes…", ["gigantes…"]), ("y todavía falta", []), ("muchísimo", ["muchísimo"])],
    [("Pero en la", []), ("oscuridad…", ["oscuridad…"]), ("se encienden", []), ("dos ojos verdes", ["verdes"]), ("enormes", ["enormes"])],
    [("Es Michi…", ["Michi…"]), ("¡mi gato!", ["gato!"])],
    [("¿Tu gato?", ["gato?"]), ("¡Pues ahora tú", []), ("eres su juguete!", ["juguete!"])],
    [("Regla del gato:", ["Regla"]), ("persigue todo", ["persigue"]), ("lo que se mueve.", ["mueve."]), ("Si te quedas quieto…", ["quieto…"]), ("no te ve", ["ve"])],
    [("Se quedan", []), ("congelados.", ["congelados."]), ("Michi acerca", []), ("la nariz…", ["nariz…"]), ("y sus bigotes", ["bigotes"]), ("le hacen cosquillas", ["cosquillas"]), ("a Nico…", [])],
    [("No estornudes…", ["estornudes…"]), ("no estornudes…", []), ("¡ACHÚ!", ["¡ACHÚ!"])],
    [("¡Miau!", ["¡Miau!"]), ("¡Un juguete", ["juguete"]), ("que estornuda!", ["estornuda!"])],
    [("¿Qué hace Nico?", ["Nico?"]), ("Uno:", ["Uno:"]), ("el agujero", ["agujero"]), ("del ratón,", ["ratón,"]), ("debajo del mueble.", []), ("Dos:", ["Dos:"]), ("saltar al carrito", ["carrito"]), ("de control remoto", ["remoto"]), ("y escapar", ["escapar"]), ("a toda velocidad", [])],
    [("¿Uno o dos?", ["Uno", "dos?"]), ("Comenta,", ["Comenta,"]), ("y en la próxima parte", []), ("verás si", []), ("elegiste bien.", ["bien."]), ("Nos vemos en otro", []), ("mundo hipotético", ["hipotético"])],
]
RK = 1
DURS[0] += 0.3; DURS[1] += 0.4; DURS[21] += 0.35; DURS[22] += 0.4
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

SEG = [("VIDEOJUEGO", (60, 200, 90)), ("ENCOGIDO", (230, 90, 60)), ("???", (30, 26, 40)), ("NÁUFRAGO", (60, 150, 210)),
       ("MARTE", (200, 80, 50)), ("TITANIC", (40, 60, 110)), ("ROBOT IA", (120, 90, 200)), ("SELVA", (60, 140, 70))]
SEG_ENC = 1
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
    txt = "CAPÍTULO 1/3"
    x1 = W - 36; x0 = x1 - f.getlength(txt) - 44
    d.rounded_rectangle([x0, 110, x1, 170], radius=16, fill=(255, 214, 10), outline=INK, width=5)
    d.text((x0 + 22, 140), txt, font=f, fill=INK, anchor="lm")
    if T > STARTS[2]:
        f2 = font(30); t2 = "¡ENCOGIDO!"
        d.rounded_rectangle([36, 182, 36 + f2.getlength(t2) + 40, 230], radius=14, fill=(255, 150, 110), outline=INK, width=4)
        d.text((56, 206), t2, font=f2, fill=INK, anchor="lm")
    if T > STARTS[4]:   # reloj: la noche avanza hacia el amanecer
        u = clamp((T - STARTS[4]) / (TOTAL - STARTS[4]))
        mins = int(180 + 50 * u); hh, mm = mins // 60, mins % 60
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

# ------------------------------------------------------------ planos
SHOTS = []
def shot(fn): SHOTS.append(fn); return fn
def tl(k, frac): return LEAD + len(VOZ[k]) / SR * frac
SU = "sudadera"

@shot
def s01(t, D, T):    # gancho: Nico se encoge en su cocina (¡ZUUUP!)
    u = t / D
    sh = ease(clamp((u - 0.25) / 0.5))
    s = lerp(0.62, 0.05, sh)
    z = lerp(1.0, 2.6, sh)
    cam = Cam(lerp(540, 470, sh), lerp(1150, 1940, sh), z)
    dr = D_(cam); cocina_humana(dr, t, hor=1500)
    nico(dr, 470, 2000, s, t, traje=SU, arms=(150, 150) if sh > 0.2 else (30, 30), elbows=(10, 10), expr="shock" if sh > 0.1 else "happy", look=(0, -0.6) if sh > 0.3 else (0, 0))
    f = tinta(dr); f = noche(f, 0.8); add_glow(f, *cam.p(860, 240), 200, (200, 210, 255), 0.25); img = acabado(f, T)
    if 0.25 < u < 0.8:
        d = ImageDraw.Draw(img)
        for k in range(14):
            a = k * math.pi / 7 + t
            d.line([(540 + math.cos(a) * 900, 1000 + math.sin(a) * 900), (540 + math.cos(a) * 420, 1000 + math.sin(a) * 420)], fill=(255, 255, 255), width=8)
    k2 = eob(t / 0.3); d = ImageDraw.Draw(img)
    d.polygon([(0, 270), (W, 230), (W, 400), (0, 440)], fill=(230, 40, 50), outline=INK, width=8)
    d.text((540, 335), "NUEVA SERIE", font=font(int(84 * k2) + 1), fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=INK)
    if u > 0.3: burst(img, "¡ZUUUP!", 540, 620, 130, t - 0.3 * D, col=(255, 150, 110), ang=-8)
    return img, (3 if 0.25 < u < 0.75 else 0)

@shot
def s02(t, D, T):    # la ruleta → ENCOGIDO
    stop = T > STARTS[RK] + tl(RK, 0.9)
    cam = Cam(540, 1000, lerp(1.0, 1.12, ease(t / D)))
    dr = D_(cam); escenario_ruleta(dr, t); ruleta(dr, 540, 1080, 300, ang_ruleta(T), t, glow_seg=SEG_ENC if stop else None)
    f = tinta(dr)
    for x in (300, 780): add_cono(f, x, -50, 1700, 60, 520, (255, 236, 180), 0.3)
    if stop: add_glow(f, 540, 760, 260, (255, 160, 120), 0.5)
    img = acabado(f, T)
    if t < tl(RK, 0.55):
        d = ImageDraw.Draw(img)
        for k, (n, txt, col) in enumerate((("1", "VIDEOJUEGO", (60, 200, 90)), ("2", "ENCOGIDO", (230, 90, 60)))):
            if t > tl(RK, 0.3 + 0.08 * k):
                x = 290 + k * 500
                d.rounded_rectangle([x - 220, 1400, x + 220, 1510], radius=30, fill=col, outline=INK, width=8)
                d.text((x, 1455), f"{n} · {txt}", font=font(46), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=INK)
    if stop: burst(img, "¡ZAS!", 820, 1460, 100, t - tl(RK, 0.9), col=(255, 150, 110), ang=-5)
    return img, (2 * math.sin(T * 40) if not stop else 6 * math.exp(-(t - tl(RK, 0.9)) * 5))

@shot
def s03(t, D, T):    # portal en el piso de la cocina → aparece Nico diminuto
    u = t / D
    cam = Cam(lerp(540, 600, ease(u)), lerp(1300, 1900, ease(u)), lerp(1.0, 2.2, ease(u)))
    dr = D_(cam); cocina_humana(dr, t, hor=1500)
    o = 1 - ease((u - 0.6) / 0.3)
    portal(dr, 600, 1880, 70, t, max(0.0, o) * min(1, u * 4))
    tt = t - 0.35 * D
    if tt > 0:
        land = clamp(tt / 0.4)
        nico(dr, 600, lerp(1800, 1960, land ** 2), 0.075, t, traje=SU, arms=(140, 140) if land < 1 else (30, 160), elbows=(0, 15), expr="shock")
    f = tinta(dr); f = noche(f, 0.8); add_glow(f, *cam.p(600, 1880), 160, (150, 120, 255), 0.5 * max(0, o)); img = acabado(f, T)
    if u > 0.55:   # flecha "AQUÍ ESTÁ NICO"
        d = ImageDraw.Draw(img); X, Y = cam.p(600, 1900)
        d.line([(X + 200, Y - 330), (X + 40, Y - 120)], fill=(255, 214, 10), width=18)
        d.polygon([(X + 20, Y - 90), (X + 90, Y - 150), (X + 30, Y - 180)], fill=(255, 214, 10))
        d.text((X + 210, Y - 380), "NICO", font=font(70), fill=(255, 214, 10), anchor="mm", stroke_width=8, stroke_fill=INK)
    return img, 0

@shot
def s04(t, D, T):    # Nico al lado de una miga gigante
    cam = Cam(540, 1150, lerp(1.25, 1.35, ease(t / D)))
    dr = D_(cam); mundo_mini(dr, t, hor=950)
    miga(dr, 760, 1700, 1.25)
    nico(dr, 300, 1720, 0.58, t, traje=SU, arms=(120, 140), elbows=(30, 10), expr="shock", mouth=boca(3, t), look=(1, -0.4))
    f = tinta(dr); f = noche(f, 0.85); img = acabado(f, T)
    burst(img, "¡¿QUÉ?!", 300, 560, 120, t - 0.05, col=(255, 222, 40), ang=-8)
    if t > tl(3, 0.5): burst(img, "> MI CAMA", 760, 640, 80, t - tl(3, 0.5), col=(255, 255, 255), ang=6)
    return img, 2 * math.exp(-t * 3)

@shot
def s05(t, D, T):    # REGLA DE LA RULETA: mapa de la casa + amanecer
    cam = Cam(540, 1000, 1.0)
    dr = D_(cam, bg=(30, 36, 70))
    dr.rrect(120, 600, 960, 1420, 30, (236, 226, 200))
    for (x0, y0, x1, y1, nm) in ((140, 1020, 500, 1400, "COCINA"), (520, 1020, 940, 1400, "SALA"), (140, 620, 940, 1000, "PASILLO"), (620, 620, 940, 860, "CUARTO")):
        dr.rrect(x0, y0, x1, y1, 16, (250, 244, 228)); dr.text((x0 + x1) / 2, y0 + 50, nm, 40, (120, 100, 80))
    k = ease((t - tl(4, 0.15)) / 1.6)
    path = [(320, 1300), (320, 1180), (700, 1180), (700, 920), (780, 760)]
    seg = [path[0]]
    for i in range(len(path) - 1):
        a = i / (len(path) - 1); b = (i + 1) / (len(path) - 1)
        if k >= b: seg.append(path[i + 1])
        elif k > a:
            w = (k - a) / (b - a); seg.append((lerp(path[i][0], path[i + 1][0], w), lerp(path[i][1], path[i + 1][1], w))); break
    if len(seg) > 1: dr.line(seg, (230, 40, 50), 14, nolin=True)
    dr.ell(320, 1300, 22, 22, TURQ)
    portal(dr, 780, 740, 60, t, 1.0)
    f = tinta(dr); add_glow(f, 780, 740, 120, (150, 120, 255), 0.5); img = acabado(f, T); d = ImageDraw.Draw(img)
    d.polygon([(0, 290), (W, 240), (W, 470), (0, 520)], fill=(255, 140, 40), outline=INK, width=8)
    d.text((540, 340), "REGLA DE LA RULETA", font=font(62), fill=INK, anchor="mm")
    d.text((540, 430), "EL PORTAL SE CIERRA AL AMANECER", font=font(40), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=INK)
    if t > tl(4, 0.75):   # sol que asoma
        kk = ease((t - tl(4, 0.75)) / 0.6)
        d.pieslice([380, 1480 - 160 * kk, 700, 1800 - 160 * kk], 180, 360, fill=(255, 190, 60), outline=INK, width=8)
        d.rectangle([300, 1480, 780, 1520], fill=(30, 36, 70))
    return img, 0

@shot
def s06(t, D, T):    # Nico: ¡eso es como cruzar un país! (primer plano)
    cam = Cam(540, 1080, 1.75)
    dr = D_(cam); mundo_mini(dr, t, hor=900, sillas=False)
    sh = math.sin(t * 10) * 20
    nico(dr, 540, 1660, 0.62, t, traje=SU, arms=(100 + sh, 100 - sh), elbows=(-40, -40), expr="worried", mouth=boca(5, t), look=(0, -0.2), sweat=True)
    f = tinta(dr); f = noche(f, 0.85); img = acabado(f, T)
    if t > tl(5, 0.5): burst(img, "¡UN PAÍS!", 540, 520, 120, t - tl(5, 0.5), col=(255, 222, 40), ang=-6)
    return img, 0

@shot
def s07(t, D, T):    # Hormi aparece cargando la miga: ¡oye, enano!
    u = t / D
    cam = Cam(560, 1250, 1.3)
    dr = D_(cam); mundo_mini(dr, t, hor=950)
    xh = lerp(1200, 700, ease(u / 0.35))
    def carga(cx, cy): miga(dr, cx, cy + 40, 0.55)
    hormi(dr, xh, 1820, 0.62, t, mouth=boca(6, t), face=-1, look=(-0.8, 0.2), expr="angry", step=t if u < 0.35 else 0, carry=carga)
    nico(dr, 230, 1840, 0.42, t, traje=SU, arms=(60, 60), elbows=(80, 80), expr="nervous", look=(1, -0.2), sweat=True)
    f = tinta(dr); f = noche(f, 0.88); img = acabado(f, T)
    if u > 0.3: burst(img, "¡ES MÍA!", 700, 540, 110, t - 0.3 * D, col=(255, 150, 110), ang=6)
    return img, 0

@shot
def s08(t, D, T):    # tarjeta: HORMI
    cam = Cam(600, 1300, 1.55)
    dr = D_(cam); mundo_mini(dr, t, hor=900, sillas=False)
    def carga(cx, cy): miga(dr, cx, cy + 40, 0.55)
    hormi(dr, 640, 1880, 0.7, t, mouth=0, face=-1, look=(-0.3, 0), expr="smug", carry=carga)
    f = tinta(dr); f = noche(f, 0.9); img = acabado(f, T)
    tarjeta_nombre(img, t - 0.1, "HORMI", "hormiga obrera · mandona", col=(230, 90, 60))
    if t > tl(7, 0.6): burst(img, "¡FUERTE!", 760, 1400, 90, t - tl(7, 0.6), col=(255, 222, 40), ang=-8)
    return img, 0

@shot
def s09(t, D, T):    # DATO REAL: carga 10–50 veces su peso → Nico levantando un carro
    cam = Cam(540, 1000, 1.0)
    dr = D_(cam, bg=(40, 30, 60))
    for k in range(18):
        a = k * math.pi / 9 + t * 0.3
        dr.poly([(540, 1150), (540 + math.cos(a) * 2000, 1150 + math.sin(a) * 2000), (540 + math.cos(a + 0.17) * 2000, 1150 + math.sin(a + 0.17) * 2000)], (56, 42, 80))
    second = t > tl(8, 0.55)
    if not second:
        def carga(cx, cy): cubo_azucar(dr, cx, cy - 170, 1.6)
        hormi(dr, 560, 1600, 0.55, t, face=1, expr="smug", look=(0.3, -0.3), carry=carga)
    else:
        r = nico(dr, 540, 1640, 0.55, t, traje=SU, arms=(170, 30), elbows=(0, 20), expr="smug", look=(0.3, -0.6))
        hx, hy = r["hands"][0]
        cx, cy = hx + 60, min(hy - 120, r["head"][1] - 330)
        dr.rrect(cx - 260, cy - 60, cx + 260, cy + 60, 40, (230, 60, 60), shade=True)
        dr.rrect(cx - 150, cy - 150, cx + 140, cy - 40, 40, (230, 60, 60))
        dr.rrect(cx - 120, cy - 130, cx + 110, cy - 60, 20, (170, 220, 250))
        for dx in (-160, 160): dr.ell(cx + dx, cy + 60, 60, 60, (30, 30, 36))
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    d.polygon([(0, 290), (W, 240), (W, 400), (0, 450)], fill=(255, 214, 10), outline=INK, width=8)
    d.text((540, 345), "DATO REAL", font=font(76), fill=INK, anchor="mm")
    if t > tl(8, 0.15):
        d.rounded_rectangle([140, 490, 940, 600], radius=26, fill=(255, 255, 255), outline=INK, width=6)
        d.text((540, 545), "×10 A ×50 SU PESO", font=font(60), fill=INK, anchor="mm")
    if second: burst(img, "¡UN CARRO!", 540, 1500, 100, t - tl(8, 0.55), col=(255, 150, 110), ang=-5)
    return img, 0

@shot
def s10(t, D, T):    # Nico ofrece el azucarero (atrás, el azucarero gigante en la cima)
    cam = Cam(540, 1150, 1.35)
    dr = D_(cam); mundo_mini(dr, t, hor=1000, sillas=False)
    azucarero(dr, 860, 1010, 0.95)
    offer = t > tl(9, 0.5)
    nico(dr, 420, 1800, 0.62, t, traje=SU, arms=(70, 120) if not offer else (40, 150), elbows=(60, 0), expr="smug" if offer else "happy", mouth=boca(9, t), look=(1, -0.3) if offer else (0.6, 0))
    hormi(dr, 900, 1830, 0.38, t, face=-1, expr="shock" if offer else "smug", look=(-0.5, -0.3))
    f = tinta(dr); f = noche(f, 0.88); img = acabado(f, T)
    if offer: burst(img, "¡ENTERO!", 820, 520, 110, t - tl(9, 0.5), col=(255, 222, 40), ang=7)
    return img, 0

@shot
def s11(t, D, T):    # Hormi: ¡trato hecho! súbete (Nico se sube)
    u = t / D
    cam = Cam(560, 1520, 1.4)
    dr = D_(cam); mundo_mini(dr, t, hor=1150, sillas=False)
    jump = ease(clamp((t - tl(10, 0.6)) / 0.35))
    sp = {}
    def carga(cx, cy): sp["p"] = (cx, cy)
    hormi(dr, 640, 1880, 0.66, t, mouth=boca(10, t), face=-1, look=(-0.6, 0), expr="happy" if False else "smug", carry=carga)
    cx, cy = sp["p"]
    nx = lerp(330, cx, jump); ny = lerp(1880, cy + 20, jump) - 160 * math.sin(math.pi * jump)
    nico(dr, nx, ny, 0.4, t, traje=SU, arms=(150, 150) if 0 < jump < 1 else (40, 160), elbows=(10, 10), expr="happy", look=(0.6, -0.2))
    f = tinta(dr); f = noche(f, 0.9); img = acabado(f, T)
    burst(img, "¡TRATO!", 600, 520, 120, t - 0.2, col=(110, 230, 110), ang=-6)
    return img, 0

@shot
def s12(t, D, T):    # tirolesa por el cable de la tostadora
    u = t / D
    cam = Cam(540, 1100, 1.0)
    dr = D_(cam, bg=(40, 46, 84))
    dr.rrect(-300, -500, 700, 700, 0, (176, 116, 82)); dr.rrect(-300, 680, 700, 720, 0, (226, 220, 210))   # borde del mesón
    tostadora(dr, 150, 680, 1.3)
    dr.rrect(-500, 1700, 1600, 2600, 0, TILE_B)
    for k in range(5): dr.line([(-500 + k * 500, 1700), (-900 + k * 700, 2600)], JUNTA, 10, nolin=True)
    p0, p1 = (420, 520), (1100, 1760)
    dr.line([p0, ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 + 60), p1], (30, 30, 36), 24)
    k = ease(u)
    px = lerp(p0[0] + 40, p1[0] - 220, k); py = lerp(p0[1] + 40, p1[1] - 400, k) + 60 * math.sin(math.pi * k)
    hormi(dr, px, py + 420, 0.48, t, face=1, expr="shock", look=(0.6, 0.6), up=0.3)
    nico(dr, px - 40, py + 240, 0.34, t, traje=SU, arms=(170, 170), elbows=(0, 0), expr="happy", look=(0.6, 0.4))
    f = tinta(dr); f = noche(f, 0.85); img = acabado(f, T)
    d = ImageDraw.Draw(img)
    for j in range(6):
        X, Y = cam.p(px - 120 - j * 40, py + 120 - j * 70)
        d.line([(X, Y), (X - 140, Y - 220)], fill=(255, 255, 255), width=6)
    burst(img, "¡ZIIIP!", 760, 560, 110, t - 0.2, col=(255, 222, 40), ang=-10)
    return img, 2

@shot
def s13(t, D, T):    # Nico: ¡wiii! mejor que una montaña rusa (primer plano con líneas de velocidad)
    cam = Cam(540, 1080, 1.7)
    dr = D_(cam, bg=(50, 60, 110))
    nico(dr, 540, 1660, 0.62, t, traje=SU, arms=(170, 165), elbows=(0, 0), expr="happy", mouth=boca(12, t), look=(0.4, -0.3), squash=1 + 0.05 * math.sin(t * 20))
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    for j in range(26):
        y = (j * 97 + t * 2600) % 2100 - 100; x = (j * 233) % W
        d.line([(x, y), (x + 60, y - 260)], fill=(255, 255, 255), width=5)
    burst(img, "¡WIIII!", 540, 480, 140, t - 0.05, col=(255, 222, 40), ang=-8)
    return img, 3

@shot
def s14(t, D, T):    # el desierto de baldosas (plano general, muy abierto)
    u = t / D
    cam = Cam(540, lerp(1000, 1060, ease(u)), lerp(0.9, 1.0, ease(u)))
    dr = D_(cam); mundo_mini(dr, t, hor=900)
    for (x, y, s) in ((180, 1250, 0.25), (880, 1150, 0.2), (380, 1500, 0.35)): miga(dr, x, y, s)
    x = lerp(200, 640, u)
    hormi(dr, x, 1560, 0.16, t, face=1, step=t * 2, expr="smug")
    nico(dr, x - 10, 1490, 0.1, t, traje=SU, arms=(60, 60), elbows=(40, 40), expr="worried")
    f = tinta(dr); f = noche(f, 0.8); img = acabado(f, T); d = ImageDraw.Draw(img)
    d.rounded_rectangle([600, 560, 1040, 680], radius=24, fill=(255, 255, 255), outline=INK, width=6)
    m = 12 - 0.4 * u
    d.text((820, 620), f"CUARTO: {m:.1f} m", font=font(44), fill=INK, anchor="mm")
    burst(img, "= 12 KM", 820, 760, 70, t - 0.6, col=(255, 150, 110), ang=-5)
    return img, 0

@shot
def s15(t, D, T):    # en la oscuridad… dos ojos verdes enormes
    u = t / D
    cam = Cam(540, 1100, lerp(1.0, 1.2, ease(u)))
    dr = D_(cam, bg=(8, 10, 22))
    on = t > tl(14, 0.55)
    pata_silla(dr, 120, 1600, 120); pata_silla(dr, 980, 1650, 140)
    if on: ojos_verdes(dr, 560, 1050, 1.0, t, ease((t - tl(14, 0.55)) / 0.3))
    hormi(dr, 560, 1760, 0.2, t, face=1, expr="shock", look=(0, -1))
    nico(dr, 545, 1700, 0.13, t, traje=SU, arms=(60, 60), elbows=(40, 40), expr="shock", look=(0, -1))
    f = tinta(dr); f = noche(f, 0.5)
    if on: add_glow(f, *cam.p(560, 1050), 300, (120, 255, 100), 0.35)
    img = acabado(f, T)
    return img, 0

@shot
def s16(t, D, T):    # revelación: Michi gigante; Nico: ¡es mi gato! (alivio)
    u = t / D
    cam = Cam(540, 1150, 1.0)
    dr = D_(cam); mundo_mini(dr, t, hor=1500, sillas=False)
    gato_cabeza(dr, 540, lerp(900, 980, ease(u)), 1.55, t, look=(0, 0.8), pupila=0.35)
    pata_gato(dr, 1000, 1700, 0.5)
    nico(dr, 440, 1840, 0.22, t, traje=SU, arms=(30, 170) if t > tl(15, 0.4) else (50, 50), elbows=(0, 0), expr="happy" if t > tl(15, 0.4) else "nervous", mouth=boca(15, t), look=(0, -1))
    hormi(dr, 640, 1850, 0.16, t, face=-1, expr="shock", look=(0, -1))
    f = tinta(dr); f = noche(f, 0.75); img = acabado(f, T)
    tarjeta_nombre(img, t - 0.3, "MICHI", "el gato de Nico · 4 kg", col=(90, 160, 80))
    return img, 0

@shot
def s17(t, D, T):    # Hormi: ¿tu gato? ¡ahora tú eres su juguete! (primer plano)
    cam = Cam(600, 1300, 1.6)
    dr = D_(cam); mundo_mini(dr, t, hor=900, sillas=False, ojos=0.9)
    sh = math.sin(t * 40) * 6
    hormi(dr, 640 + sh, 1880, 0.72, t, mouth=boca(16, t), face=-1, look=(-0.8, -0.3), expr="shock")
    f = tinta(dr); f = noche(f, 0.75); img = acabado(f, T)
    if t > tl(16, 0.45): burst(img, "¡JUGUETE!", 540, 520, 120, t - tl(16, 0.45), col=(255, 150, 110), ang=-6)
    return img, 0

@shot
def s18(t, D, T):    # REGLA DEL GATO: persigue lo que se mueve
    cam = Cam(540, 1100, 1.0)
    dr = D_(cam); mundo_mini(dr, t, hor=1400, sillas=False)
    gato_cabeza(dr, 540, 1000, 1.25, t, look=(math.sin(t * 6) * 0.9, 0.5), pupila=0.8, expr="play")
    # bolita de papel que rueda: la pupila la sigue
    bx = 540 + 380 * math.sin(t * 6)
    dr.ell(bx, 1720, 60, 60, (240, 240, 230))
    f = tinta(dr); f = noche(f, 0.8); img = acabado(f, T); d = ImageDraw.Draw(img)
    d.polygon([(0, 280), (W, 240), (W, 470), (0, 510)], fill=(140, 220, 110), outline=INK, width=8)
    d.text((540, 330), "REGLA DEL GATO", font=font(64), fill=INK, anchor="mm")
    d.text((540, 420), "PERSIGUE LO QUE SE MUEVE", font=font(46), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=INK)
    if t > tl(17, 0.6):
        d.rounded_rectangle([210, 1480, 870, 1580], radius=26, fill=(255, 255, 255), outline=INK, width=6)
        d.text((540, 1530), "QUIETO = INVISIBLE", font=font(56), fill=INK, anchor="mm")
    return img, 0

@shot
def s19(t, D, T):    # congelados; la nariz se acerca; bigotes le hacen cosquillas
    u = t / D
    cam = Cam(540, 1200, lerp(1.0, 1.15, ease(u)))
    dr = D_(cam); mundo_mini(dr, t, hor=1300, sillas=False)
    gato_cabeza(dr, lerp(560, 640, ease(u)), lerp(600, 1100, ease(u)), 1.4, t, look=(-0.4, 1), pupila=0.5, sniff=1.0)
    nico(dr, 420, 1820, 0.36, t, traje=SU, arms=(15, 15), elbows=(0, 0), expr="nervous", look=(0.4, -1), sweat=True)
    hormi(dr, 700, 1840, 0.26, t, face=-1, expr="shock", look=(0, -1))
    f = tinta(dr); f = noche(f, 0.75); img = acabado(f, T)
    burst(img, "SNIF SNIF", 300, 520, 90, t - 0.4, col=(255, 255, 255), ang=-8)
    if u > 0.2:
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([640, 1220, 1020, 1320], radius=24, fill=(150, 236, 255), outline=INK, width=6)
        d.text((830, 1270), "¡CONGELADOS!", font=font(42), fill=INK, anchor="mm")
    return img, 0

@shot
def s20(t, D, T):    # Nico: no estornudes… ¡ACHÚ! (primer plano)
    ach = t > tl(19, 0.72)
    cam = Cam(540, 1080, 1.75 if not ach else 1.6)
    dr = D_(cam); mundo_mini(dr, t, hor=900, sillas=False)
    r = nico(dr, 540, 1660, 0.62, t, traje=SU, arms=(15, 15) if not ach else (60, 60), elbows=(0, 0) if not ach else (60, 60), expr="nervous" if not ach else "shock", mouth=boca(19, t), look=(0, -0.3), squash=1.0 if not ach else 1 - 0.1 * math.exp(-(t - tl(19, 0.72)) * 6))
    if not ach:   # bigote que hace cosquillas
        hx, hy = r["head"]
        w = 30 * math.sin(t * 8)
        dr.line([(1100, hy - 200 + w), (hx + 30, hy + 40)], (250, 250, 240), 10, nolin=True)
    f = tinta(dr); f = noche(f, 0.85); img = acabado(f, T)
    if ach: burst(img, "¡ACHÚ!", 540, 540, 170, t - tl(19, 0.72), col=(255, 222, 40), ang=-8)
    return img, (8 * math.exp(-(t - tl(19, 0.72)) * 5) if ach else 0)

@shot
def s21(t, D, T):    # Michi: ¡miau! ¡un juguete que estornuda! (pupilas enormes, pata arriba)
    u = t / D
    cam = Cam(540, 1050, 1.0)
    dr = D_(cam); mundo_mini(dr, t, hor=1600, sillas=False)
    gato_cabeza(dr, 540, 1000, 1.6, t, mouth=boca(20, t), look=(0, 0.6), pupila=1.0, expr="play")
    pata_gato(dr, 900, 2300, 0.55, up=ease(u))
    f = tinta(dr); f = noche(f, 0.8); img = acabado(f, T)
    burst(img, "¡MIAU!", 540, 480, 150, t - 0.05, col=(150, 236, 110), ang=-7)
    return img, 2 + 3 * boca(20, t)

@shot
def s22(t, D, T):    # dilema: 1 agujero del ratón · 2 carrito de control remoto
    cam = Cam(540, 960, 1.0)
    dr = D_(cam, bg=(40, 46, 84))
    dr.poly([(470, -100), (610, -100), (610, 2600), (470, 2600)], (20, 16, 26))
    o1 = t > tl(21, 0.12); o2 = t > tl(21, 0.55)
    if o1:
        k = eob((t - tl(21, 0.12)) / 0.3)
        agujero_raton(dr, 270, 1260, 0.5 * k + 0.01)
    if o2:
        k = eob((t - tl(21, 0.55)) / 0.3)
        carrito(dr, 810, 1260, 0.6 * k + 0.01, t)
    nico(dr, 540, 1560, 0.5, t, traje=SU, arms=(70, 70), elbows=(60, 60), expr="worried", look=(-0.8 if t < tl(21, 0.5) else 0.8, -0.3))
    gato_cabeza(dr, 540, 2050, 0.55, t, look=(0, -1), pupila=1.0, expr="play")
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    d.text((540, 300), "¿QUÉ HACE NICO?", font=font(92), fill=(255, 222, 40), anchor="mm", stroke_width=12, stroke_fill=INK)
    for ok, x, n, a, b in ((o1, 270, "1", "AGUJERO", "DEL RATÓN"), (o2, 810, "2", "CARRITO", "A CONTROL")):
        if not ok: continue
        d.ellipse([x - 90, 440, x + 90, 620], fill=(255, 255, 255), outline=INK, width=10)
        d.text((x, 532), n, font=font(130), fill=INK, anchor="mm")
        d.text((x, 700), a, font=font(50), fill=(255, 255, 255), anchor="mm", stroke_width=7, stroke_fill=INK)
        d.text((x, 760), b, font=font(44), fill=(255, 255, 255), anchor="mm", stroke_width=7, stroke_fill=INK)
    if o1: d.text((270, 1420), "¿y si hay ratón?", font=font(40), fill=(200, 200, 230), anchor="mm", stroke_width=5, stroke_fill=INK)
    if o2: d.text((810, 1420), "¿y las baterías?", font=font(40), fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=INK)
    return img, 0

@shot
def s23(t, D, T):    # comenta 1 o 2 + portal + capítulo 2 mañana
    cam = Cam(540, 1100, 1.15)
    dr = D_(cam, bg=(200, 80, 60))
    for k in range(18):
        a = k * math.pi / 9 - t * 0.6
        dr.poly([(540, 1100), (540 + math.cos(a) * 2000, 1100 + math.sin(a) * 2000), (540 + math.cos(a + 0.17) * 2000, 1100 + math.sin(a + 0.17) * 2000)], (230, 110, 80))
    o = ease((t - D + 1.5) / 0.6)
    portal(dr, 540, 1150, 340, t, o)
    if t < D - 0.5: nico(dr, 540, 1900, 0.72, t, traje=SU, arms=(100, 170), elbows=(-20, 0), expr="happy", mouth=0)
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
    # gancho
    musica(S_[0], S_[1], 0.5); zuup(S_[0] + DURS[0] * 0.25, DURS[0] * 0.5, 0.3)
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
    # llegada y aventura
    xp = seg(1.4); add(S_[2] + DURS[2] * 0.2, 0.15 * wh[:len(xp)] * np.sin(np.pi * xp / 1.4) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * xp)))
    musica(S_[2], S_[14], 0.75); tictac(S_[4], S_[5], 0.08)
    golpe(S_[6] + 0.1, 0.3)
    xz = seg(DURS[11]); add(S_[11], 0.08 * wh[:len(xz)] * np.clip(xz / 0.3, 0, 1) * (0.6 + 0.4 * np.sin(2 * np.pi * 30 * xz)))   # tirolesa
    zuup(S_[11] + 0.1, DURS[11] * 0.9, 0.12, down=True)
    # gato
    dron(S_[14], S_[22], 0.09); musica(S_[14], S_[21], 0.35, dark=True)
    golpe(S_[14] + tl(14, 0.55), 0.5)
    for k in range(6):
        xs = seg(0.12); add(S_[18] + 0.4 + k * 0.45, 0.06 * bp(800, 3000)[:len(xs)] * np.exp(-xs * 20))   # snif
    golpe(S_[19] + tl(19, 0.72), 0.35)
    maullido(S_[20] + 0.05, 0.25)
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
