#!/usr/bin/env python3
"""LA RULETA DE NICO · T6: ¡ATRAPADO EN EL JUEGO! · Capítulo 2/3.
Votos 1 plataformas / 2 cueva sin leer (vidIQ 5 créditos) → Nico eligió la 2 (cueva secreta NO ENTRAR). Nivel 2: cueva oscura,
Bit hace de linterna; un cofre dorado resulta ser Cofri (cofre monstruo) y lo persigue. La ruleta cae en ??? = ¡BUG!: la gravedad
se invierte (regla: cada glitch cambia la gravedad). Cofri queda clavado en una estalactita; Nico junta 100 monedas = vida extra
(vuelve a 3). Dato: el nivel 256 de Pac-Man tiene un bug (media pantalla de símbolos) y no se puede pasar. Otro glitch: todos caen.
Salida: castillo del nivel 3 flotando sobre un abismo. Dilema: 1 darle las 100 monedas al cofre / 2 esperar el glitch y caer hacia arriba."""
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
NOMBRE = {"C": ("NICO", TURQ), "B": ("BIT", (120, 190, 30)), "M": ("COFRI", (210, 150, 20))}

CHUNKS = [
    [("Antes en", []), ("La Ruleta de Nico:", ["Ruleta"]), ("Nico quedó atrapado", ["atrapado"]), ("en un videojuego,", ["videojuego,"]), ("perdió una vida…", ["vida…"]), ("y ocho slimes", ["ocho"]), ("lo rodearon", [])],
    [("Nico tenía", []), ("que elegir.", []), ("Y eligió la dos:", ["dos:"]), ("¡la cueva secreta", ["cueva"]), ("que dice", []), ("NO ENTRAR!", ["NO", "ENTRAR!"])],
    [("Si dice", []), ("no entrar…", ["entrar…"]), ("es porque adentro", []), ("hay algo bueno", ["bueno"])],
    [("Adentro está", []), ("oscurísimo…", ["oscurísimo…"]), ("hasta que Bit", []), ("se prende como", []), ("una linterna", ["linterna"])],
    [("¡Hola, viajero!", ["viajero!"]), ("Soy tu linterna…", ["linterna…"]), ("digo,", []), ("soy Bit", ["Bit"])],
    [("Nivel dos.", ["dos."]), ("Al fondo", []), ("de la cueva", []), ("brilla un", []), ("cofre dorado", ["cofre", "dorado"])],
    [("¡Un cofre!", ["cofre!"]), ("¡Seguro adentro", []), ("hay una espada", ["espada"]), ("de verdad!", [])],
    [("Nico lo abre…", ["abre…"]), ("y el cofre", []), ("tiene dientes.", ["dientes."]), ("¡Es un", []), ("cofre monstruo!", ["monstruo!"])],
    [("¡Ñam!", ["¡Ñam!"]), ("¡Por fin alguien", []), ("entra donde dice", []), ("no entrar!", ["entrar!"])],
    [("El cofre", []), ("lo persigue", ["persigue"]), ("a saltos…", ["saltos…"])],
    [("Y la ruleta gira…", ["ruleta"]), ("gira…", []), ("y cae en…", []), ("¡BUG!", ["¡BUG!"])],
    [("¡El juego", []), ("se rompe…", ["rompe…"]), ("y la gravedad", ["gravedad"]), ("se pone", []), ("al revés!", ["revés!"])],
    [("¡Estoy parado", []), ("en el techo!", ["techo!"])],
    [("Regla del bug:", ["bug:"]), ("cada vez que", []), ("suena el glitch,", ["glitch,"]), ("la gravedad", ["gravedad"]), ("cambia", ["cambia"])],
    [("El cofre cae", []), ("hacia arriba…", ["arriba…"]), ("y se queda", []), ("clavado en una", []), ("estalactita", ["estalactita"])],
    [("¡Oigan!", []), ("¡Bájenme", ["Bájenme"]), ("de aquí!", [])],
    [("Y en el techo,", ["techo,"]), ("Nico encuentra", []), ("cien monedas", ["cien", "monedas"])],
    [("¡Cien monedas!", ["Cien"]), ("¡Vida extra!", ["Vida", "extra!"])],
    [("Dato real:", ["real:"]), ("en el Pac-Man", []), ("original,", []), ("el nivel 256", ["256"]), ("tiene un bug.", ["bug."]), ("Media pantalla", []), ("se llena de", []), ("símbolos raros…", ["símbolos"]), ("y no se", []), ("puede pasar", ["pasar"])],
    [("Pero el glitch", ["glitch"]), ("suena otra vez…", []), ("y todos caen", ["caen"]), ("al piso.", []), ("Cofre incluido", ["Cofre"])],
    [("¡Ahora sí!", []), ("¡A comer!", ["comer!"])],
    [("Nico corre", []), ("hasta la salida…", ["salida…"]), ("y ve el castillo", ["castillo"]), ("del nivel tres,", ["tres,"]), ("flotando al otro", ["flotando"]), ("lado de un abismo", ["abismo"])],
    [("Tengo tres vidas,", ["tres"]), ("cien monedas…", ["monedas…"]), ("¡y un cofre que", []), ("me quiere comer!", ["comer!"])],
    [("Uno:", ["Uno:"]), ("darle las", []), ("cien monedas", ["monedas"]), ("al cofre", ["cofre"]), ("para que sea", []), ("su amigo.", ["amigo."]), ("Dos:", ["Dos:"]), ("esperar el", []), ("próximo glitch", ["glitch"]), ("y caer", []), ("hacia arriba", ["arriba"]), ("hasta el castillo", ["castillo"])],
    [("¿Qué hago?", []), ("¡Ayúdenme!", ["¡Ayúdenme!"])],
    [("¿Qué haría Nico?", []), ("Comenta", ["Comenta"]), ("uno o dos,", ["uno", "dos,"]), ("y en el", []), ("capítulo final", ["final"]), ("verás si", []), ("elegiste bien.", ["bien."]), ("Nos vemos en otro", []), ("mundo hipotético", ["hipotético"])],
]
RK = 10
DURS[0] += 0.3; DURS[1] += 0.4; DURS[7] += 0.4; DURS[10] += 0.9; DURS[11] += 0.4; DURS[19] += 0.4; DURS[23] += 0.5; DURS[25] += 0.8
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

SEG = [("LAVA", (230, 90, 30)), ("???", (60, 40, 90)), ("JEFE", (150, 30, 60)), ("TRAMPA", (30, 120, 200))] * 2
SEG_ENC = 1
GM = "gamer"; SU = "sudadera"
SHOTS = []
def shot(fn): SHOTS.append(fn); return fn
def tl(k, frac): return LEAD + len(VOZ[k]) / SR * frac

def ang_ruleta(T):
    t0, t1 = STARTS[RK] + tl(RK, 0.35), STARTS[RK] + tl(RK, 0.85)
    final = -45 * SEG_ENC - 360 * 4
    if T < t0: return 0.0
    u = clamp((T - t0) / (t1 - t0))
    return final * (1 - (1 - u) ** 3)
T_REVEL = 0.86

# ------------------------------------------------------------ efecto PIXEL ART (mundo del videojuego)
def pixelar(img, b=7, colores=40):
    sm = img.resize((W // b, H // b), Image.BILINEAR)
    sm = sm.quantize(colores, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    big = sm.resize((W // b * b, H // b * b), Image.NEAREST)
    out = Image.new("RGB", (W, H), (0, 0, 0)); out.paste(big, (0, 0))
    a = np.asarray(out).astype(np.float32)
    a[::b, :, :] *= 0.9; a[:, ::b, :] *= 0.9            # cuadrícula sutil de píxeles
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def corazon(d, x, y, k, lleno=True):
    pat = ["01100110", "11111111", "11111111", "11111111", "01111110", "00111100", "00011000"]
    for r, row in enumerate(pat):
        for c, ch in enumerate(row):
            if ch == "1":
                d.rectangle([x + c * k, y + r * k, x + c * k + k - 1, y + r * k + k - 1], fill=(236, 40, 60) if lleno else (60, 50, 70))
    d.rectangle([x + k, y + k, x + 2 * k - 1, y + 2 * k - 1], fill=(255, 200, 210) if lleno else (60, 50, 70))

def vidas(T):
    return 2 if T < STARTS[17] + tl(17, 0.55) else 3
def monedas(T):
    t0, t1 = STARTS[16] + tl(16, 0.35), STARTS[16] + tl(16, 1.0)
    return 1 + int(100 * clamp((T - t0) / (t1 - t0)))

def hud(img, T, pix=True):
    if not pix: return
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([30, 246, 1050, 330], radius=12, fill=(14, 20, 18), outline=(170, 240, 60), width=4)
    n = vidas(T)
    for k in range(3):
        corazon(d, 56 + k * 92, 258, 8, lleno=k < n)
    f = font(42)
    d.ellipse([430, 266, 474, 310], fill=(255, 214, 40), outline=INK, width=4)
    d.text((490, 288), f"× {monedas(T)}", font=f, fill=(255, 255, 255), anchor="lm")
    d.text((1026, 288), "NIVEL 2-1", font=f, fill=(170, 240, 60), anchor="rm")

def badge(img, T):
    d = ImageDraw.Draw(img)
    f = font(36)
    d.rounded_rectangle([36, 110, 36 + f.getlength("LA RULETA DE NICO") + 44, 170], radius=16, fill=(230, 40, 50), outline=INK, width=5)
    d.text((58, 140), "LA RULETA DE NICO", font=f, fill=(255, 255, 255), anchor="lm")
    txt = "CAPÍTULO 2/3"
    x1 = W - 36; x0 = x1 - f.getlength(txt) - 44
    d.rounded_rectangle([x0, 110, x1, 170], radius=16, fill=(255, 214, 10), outline=INK, width=5)
    d.text((x0 + 22, 140), txt, font=f, fill=INK, anchor="lm")
    f2 = font(30); t2 = "¡ATRAPADO EN EL JUEGO!"
    d.rounded_rectangle([36, 182, 36 + f2.getlength(t2) + 40, 230], radius=14, fill=(170, 240, 60), outline=INK, width=4)
    d.text((56, 206), t2, font=f2, fill=INK, anchor="lm")

# ------------------------------------------------------------ MUNDO DEL VIDEOJUEGO (formas de bloque)
SKY = (98, 150, 250); BRICK = (196, 96, 52); BRICK_D = (140, 60, 34); GRASS = (90, 200, 70)
def nube(dr, x, y, s):
    for dx, dy, w, h in ((0, 0, 260, 80), (60, -60, 140, 70), (-60, -30, 120, 60)):
        dr.rrect(x + (dx - w / 2) * s, y + (dy - h / 2) * s, x + (dx + w / 2) * s, y + (dy + h / 2) * s, 6, (250, 252, 255), nolin=True)

def suelo_ladrillo(dr, y0, x0=-2000, x1=3200, cell=120):
    dr.rrect(x0, y0, x1, y0 + 40, 0, GRASS)
    dr.rrect(x0, y0 + 40, x1, 3000, 0, BRICK)
    for r in range(12):
        yy = y0 + 40 + r * cell / 2
        dr.line([(x0, yy), (x1, yy)], BRICK_D, 6, nolin=True)
        off = (r % 2) * cell / 2
        for c in range(int((x1 - x0) / cell) + 1):
            xx = x0 + off + c * cell
            dr.line([(xx, yy), (xx, yy + cell / 2)], BRICK_D, 6, nolin=True)

def bloque(dr, x, y, s=1.0, col=BRICK, brillo=False, t=0.0):
    w = 120 * s
    c = (255, 200, 40) if brillo else col
    dr.rrect(x - w / 2, y - w / 2, x + w / 2, y + w / 2, 6, c)
    dr.rrect(x - w / 2, y - w / 2, x + w / 2, y - w / 2 + 14 * s, 0, tuple(min(255, v + 40) for v in c), nolin=True)
    if brillo:
        dr.text(x, y, "★", 80 * s, (255, 255, 255) if int(t * 4) % 2 else (255, 240, 160), stroke=3)
    else:
        dr.line([(x - w / 2, y), (x + w / 2, y)], BRICK_D, 5 * s, nolin=True)
        dr.line([(x, y - w / 2), (x, y)], BRICK_D, 5 * s, nolin=True)

def colinas_juego(dr, hor):
    for k, (x, r, col) in enumerate(((-200, 420, (60, 160, 90)), (500, 300, (70, 180, 100)), (1200, 480, (60, 160, 90)), (1900, 340, (70, 180, 100)))):
        dr.chord(x, hor, r, r * 0.9, 180, 360, col)
        dr.ell(x - r * 0.3, hor - r * 0.5, 14, 14, (40, 120, 60), nolin=True)

def castillo(dr, x, y, s):
    S = lambda v: v * s
    dr.rrect(x - S(200), y - S(260), x + S(200), y, 0, (150, 150, 170))
    for k in range(5): dr.rrect(x - S(200) + k * S(90), y - S(300), x - S(150) + k * S(90), y - S(250), 0, (150, 150, 170))
    dr.rrect(x - S(60), y - S(420), x + S(60), y - S(250), 0, (130, 130, 150))
    dr.poly([(x - S(80), y - S(420)), (x + S(80), y - S(420)), (x, y - S(540))], (200, 60, 70))
    dr.chord(x, y, S(60), S(110), 180, 360, (30, 20, 30))
    dr.line([(x, y - S(540)), (x, y - S(640))], (60, 50, 50), S(8))
    dr.poly([(x, y - S(640)), (x + S(80), y - S(615)), (x, y - S(590))], TURQ)

def mundo(dr, t, hor=1500, cam_x=540, bloques=True, castle=False):
    dr.rrect(-2000, -1500, 3200, hor, 0, SKY)
    nube(dr, 120 + 20 * math.sin(t * 0.5), 520, 1.0); nube(dr, 860, 380, 0.8); nube(dr, 1500, 600, 1.1)
    colinas_juego(dr, hor)
    if castle: castillo(dr, 1500, hor, 0.5)
    suelo_ladrillo(dr, hor)
    if bloques:
        for k, x in enumerate((200, 320, 440)): bloque(dr, x, hor - 520, 1.0, brillo=(k == 1), t=t)

def lava(dr, y0, t, x0=-2000, x1=3200):
    dr.rrect(x0, y0, x1, 3000, 0, (240, 90, 30))
    for k in range(14):
        xx = x0 + ((k * 260 + t * 60) % (x1 - x0)); yy = y0 + 40 + (k % 3) * 70
        dr.ell(xx, yy, 40 + (k % 2) * 20, 18, (255, 190, 60), nolin=True)
    for k in range(5):
        r = 18 + 10 * math.sin(t * 3 + k)
        dr.ell(x0 + 300 + k * 520, y0 + 10, r, r, (255, 160, 50), nolin=True)

def puente(dr, x0, x1, y):
    dr.rrect(x0, y, x1, y + 50, 6, (150, 100, 56))
    for k in range(int((x1 - x0) / 70)): dr.line([(x0 + k * 70, y), (x0 + k * 70, y + 50)], (110, 72, 40), 5, nolin=True)
    dr.line([(x0, y - 120), (x1, y - 120)], (120, 80, 46), 10)
    for k in range(int((x1 - x0) / 210) + 1): dr.line([(x0 + k * 210, y - 120), (x0 + k * 210, y)], (120, 80, 46), 10)

def cueva(dr, x, y, s, t):
    S = lambda v: v * s
    dr.chord(x, y, S(420), S(520), 180, 360, (110, 110, 130))
    for dx, dy in ((-260, -200), (120, -360), (240, -160), (-60, -420)): dr.rrect(x + S(dx), y + S(dy), x + S(dx) + S(90), y + S(dy) + S(70), 4, (90, 90, 110), nolin=True)
    dr.chord(x, y, S(220), S(330), 180, 360, (12, 8, 18))
    for sx in (-1, 1):   # ojitos en la oscuridad
        if int(t * 1.3) % 3 != 0: dr.ell(x + sx * S(40), y - S(180), S(12), S(8), (255, 240, 90), nolin=True)
    dr.line([(x + S(300), y), (x + S(300), y - S(260))], (110, 72, 40), S(14))
    dr.rrect(x + S(170), y - S(380), x + S(430), y - S(240), S(10), (190, 140, 80))
    dr.text(x + S(300), y - S(330), "NO", S(56), (200, 30, 40))
    dr.text(x + S(300), y - S(280), "ENTRAR", S(42), (200, 30, 40))

def plataformas(dr, x, y, t):
    for k in range(4):
        px = x + k * 230; py = y - k * 110 + 20 * math.sin(t * 2 + k)
        dr.rrect(px - 90, py - 26, px + 90, py + 26, 6, (150, 150, 170))
        dr.rrect(px - 90, py - 26, px + 90, py - 14, 0, (190, 190, 210), nolin=True)

def moneda(dr, x, y, t, s=1.0):
    w = abs(math.cos(t * 6)) * 40 * s + 6
    dr.ell(x, y, w, 50 * s, (255, 214, 40))
    dr.ell(x, y, w * 0.55, 32 * s, (240, 170, 20), nolin=True)

# ------------------------------------------------------------ BIT (NPC guía: cubito de píxeles que flota)
LIME = (170, 240, 60); LIME_D = (110, 180, 30); LIME_L = (210, 255, 130)
@personaje(suelo=False)
def bit(dr, x, y, s, t, mouth=0.0, expr="happy", look=(0, 0), glitch=0.0):
    S = lambda v: v * s
    y = y + S(14) * math.sin(t * 3)
    gx = S(30) * glitch * math.sin(t * 60)
    x = x + gx
    for sx in (-1, 1):   # alitas
        fl = math.sin(t * 18) * S(30)
        dr.poly([(x + sx * S(150), y - S(40)), (x + sx * S(290), y - S(120) - fl), (x + sx * S(270), y + S(20) - fl * 0.5)], (236, 250, 255))
    dr.poly([(x - S(150), y - S(150)), (x, y - S(220)), (x + S(150), y - S(150)), (x, y - S(80))], LIME_L)    # cara de arriba
    dr.poly([(x - S(150), y - S(150)), (x, y - S(80)), (x, y + S(150)), (x - S(150), y + S(80))], LIME)      # izquierda
    dr.poly([(x + S(150), y - S(150)), (x, y - S(80)), (x, y + S(150)), (x + S(150), y + S(80))], LIME_D)    # derecha
    dr.line([(x, y - S(200)), (x + S(20), y - S(320))], (60, 70, 80), S(10))   # antena
    dr.ell(x + S(20), y - S(330), S(22), S(22), TURQ)
    for sx in (-1, 1):   # ojos (pantallita)
        ex, ey = x + sx * S(62) - S(10), y - S(10)
        if (t % 3.1) < 0.1: dr.line([(ex - S(26), ey), (ex + S(26), ey)], INK, S(9)); continue
        big = 1.25 if expr == "shock" else 1.0
        dr.rrect(ex - S(28) * big, ey - S(36) * big, ex + S(28) * big, ey + S(36) * big, S(8), (255, 255, 255))
        dr.rrect(ex - S(14) + look[0] * S(10), ey - S(18) + look[1] * S(10), ex + S(14) + look[0] * S(10), ey + S(18) + look[1] * S(10), S(4), INK)
    mo = clamp(mouth); my = y + S(70)
    if mo > 0.06: dr.rrect(x - S(40) - S(10), my - S(10), x + S(30), my + S(10) + S(36) * mo, S(8), (60, 30, 40))
    else: dr.chord(x - S(10), my - S(6), S(40), S(26), 0, 180, (60, 30, 40))
    return (x, y)

# ------------------------------------------------------------ GLUP (slime verde gigante)
SL = (80, 200, 90); SL_D = (50, 150, 64); SL_L = (170, 240, 160)
@personaje
def slime(dr, x, y, s, t, mouth=0.0, expr="angry", look=(0, 0), squash=None, corona=False, ph=0.0):
    S = lambda v: v * s
    sq = squash if squash is not None else 1 + 0.06 * math.sin(t * 5 + ph)
    w, h = S(300) / math.sqrt(sq), S(260) * sq
    dr.chord(x, y, w, h * 1.7, 180, 360, SL)
    dr.rrect(x - w, y - S(20), x + w, y, S(10), SL_D)
    dr.ell(x - w * 0.45, y - h * 1.25, w * 0.18, h * 0.16, SL_L, nolin=True)   # brillo
    dr.ell(x - w * 0.62, y - h * 0.9, w * 0.07, h * 0.06, SL_L, nolin=True)
    for k in range(3): dr.ell(x + w * (0.2 + k * 0.18), y - h * (0.35 + 0.2 * k), S(14), S(14), SL_D, nolin=True)   # burbujas
    ey = y - h * 0.95
    for sx in (-1, 1):
        ex = x + sx * w * 0.32
        if (t + ph) % 2.7 < 0.1: dr.line([(ex - S(40), ey), (ex + S(40), ey)], INK, S(10)); continue
        dr.ell(ex, ey, S(46), S(52), (255, 255, 255))
        dr.ell(ex + look[0] * S(14), ey + look[1] * S(14) + S(6), S(22), S(26), INK)
        dr.ell(ex + look[0] * S(14) - S(8), ey + look[1] * S(14) - S(4), S(7), S(7), (255, 255, 255), nolin=True)
        if expr == "angry":
            dr.line([(ex - sx * S(56), ey - S(46)), (ex + sx * S(46), ey - S(80))], INK, S(14))
        elif expr == "smug":
            dr.chord(ex, ey, S(50), S(56), 180, 360, SL)
    mo = clamp(mouth); my = y - h * 0.45
    if mo > 0.06 or expr == "smug":
        dr.chord(x, my - S(10), S(110), S(40 + 80 * max(mo, 0.3)), 0, 180, (40, 70, 40))
        dr.chord(x, my - S(10), S(110), S(26), 0, 180, (255, 255, 255))
    else:
        dr.line([(x - S(80), my), (x + S(80), my - S(10) if expr == "angry" else my)], (40, 70, 40), S(12))
    if corona:
        dr.poly([(x - S(90), y - h * 1.6), (x - S(90), y - h * 1.95), (x - S(45), y - h * 1.75), (x, y - h * 2.0), (x + S(45), y - h * 1.75), (x + S(90), y - h * 1.95), (x + S(90), y - h * 1.6)], (255, 214, 40))
        dr.ell(x, y - h * 1.75, S(14), S(14), TURQ, nolin=True)

def espada(dr, hand, ang, s):
    hx, hy = hand; a = math.radians(ang); S = lambda v: v * s
    tip = (hx + math.cos(a) * S(420), hy + math.sin(a) * S(420))
    dr.line([hand, tip], (196, 150, 90), S(46))
    dr.line([(hx + math.cos(a) * S(60), hy + math.sin(a) * S(60)), (hx + math.cos(a) * S(400), hy + math.sin(a) * S(400))], (226, 186, 120), S(14), nolin=True)
    px, py = -math.sin(a), math.cos(a)
    dr.line([(hx + px * S(70), hy + py * S(70)), (hx - px * S(70), hy - py * S(70))], TURQ, S(28))

# ------------------------------------------------------------ cuarto de noche con la tele
def tele(dr, x, y, s, t, glow=0.0):
    S = lambda v: v * s
    dr.rrect(x - S(340), y - S(230), x + S(340), y + S(230), S(24), (30, 30, 36), shade=True)
    scr = tuple(int(lerp(a, b, glow)) for a, b in zip((60, 110, 220), (200, 140, 255)))
    dr.rrect(x - S(300), y - S(196), x + S(300), y + S(196), S(10), scr)
    if glow < 0.6:   # juego en la pantalla: suelo, bloques y Nico de píxeles
        dr.rrect(x - S(300), y + S(110), x + S(300), y + S(196), 0, BRICK, nolin=True)
        for k in range(3): dr.rrect(x - S(120) + k * S(60), y - S(40), x - S(70) + k * S(60), y + S(10), 0, (255, 200, 40) if k == 1 else BRICK, nolin=True)
        dr.rrect(x + S(120), y + S(40), x + S(170), y + S(110), 0, (238, 118, 40), nolin=True)
    else:
        for k in range(5):
            r = S(40 + k * 50) * (1 + 0.2 * math.sin(t * 6 + k))
            dr.ell(x, y, r, r * 0.7, (90, 230, 255) if k % 2 else (190, 110, 255), nolin=True)
    dr.rrect(x - S(60), y + S(230), x + S(60), y + S(300), 0, (40, 40, 46))
    dr.rrect(x - S(200), y + S(300), x + S(200), y + S(330), S(10), (40, 40, 46))

def cuarto_noche(dr, t, hor=1500):
    cuarto_normal(dr, t, hor)

def control(dr, hand, s):
    hx, hy = hand; S = lambda v: v * s
    dr.rrect(hx - S(80), hy - S(36), hx + S(80), hy + S(36), S(30), (50, 50, 60))
    dr.ell(hx + S(40), hy - S(6), S(12), S(12), (230, 60, 60), nolin=True); dr.ell(hx - S(40), hy, S(14), S(14), TURQ, nolin=True)

def lineas_vel(img, t, dirx=-1, n=22, col=(255, 255, 255), y0=300, y1=1500):
    d = ImageDraw.Draw(img)
    for j in range(n):
        y = y0 + (j * 137) % (y1 - y0); x = (j * 311 + t * 3200 * -dirx) % (W + 400) - 200
        d.line([(x, y), (x + dirx * 200, y)], fill=col, width=6)

def texto_pix(img, txt, x, y, size, col=(255, 255, 255), k=1.0):
    d = ImageDraw.Draw(img)
    d.text((x, y), txt, font=font(int(size * k) + 1), fill=col, anchor="mm", stroke_width=int(10 * k) + 1, stroke_fill=INK)

# ------------------------------------------------------------ NUEVO EN EL CAP. 2: cueva, Cofri, glitch, castillo flotante
ROCA = (78, 70, 104); ROCA_D = (52, 46, 74); ROCA_L = (112, 104, 140); CRIS = [(90, 236, 255), (190, 110, 255)]
def cueva_int(dr, t, hor=1500, x0=-1500, x1=2600):
    dr.rrect(x0, -1500, x1, hor, 0, ROCA_D)
    for k in range(-6, 16):                       # bloques de roca de la pared
        for r in range(9):
            xx = k * 190 + (r % 2) * 95; yy = hor - 160 - r * 170
            dr.rrect(xx, yy, xx + 170, yy + 150, 10, ROCA if (k + r) % 3 else ROCA_L, nolin=True)
    for k in range(-5, 14):                       # estalactitas
        xx = k * 200 + (k % 3) * 40; ln = 160 + (k % 4) * 70
        dr.poly([(xx - 60, -200), (xx + 60, -200), (xx, -200 + ln + 300)], ROCA)
    for k, (xx, yy) in enumerate(((-100, hor - 40), (260, hor - 20), (880, hor - 30), (1250, hor - 40), (1700, hor - 30))):   # cristales
        c = CRIS[k % 2]
        dr.poly([(xx - 40, yy), (xx - 10, yy - 170), (xx + 20, yy)], c); dr.poly([(xx + 10, yy), (xx + 40, yy - 110), (xx + 70, yy)], c)
    dr.rrect(x0, hor, x1, 3000, 0, (60, 54, 80))
    for r in range(10):
        yy = hor + r * 70; dr.line([(x0, yy), (x1, yy)], (44, 40, 60), 6, nolin=True)
        for c in range(int((x1 - x0) / 140) + 1):
            xx = x0 + (r % 2) * 70 + c * 140; dr.line([(xx, yy), (xx, yy + 70)], (44, 40, 60), 6, nolin=True)

ORO = (255, 196, 40); ORO_D = (200, 130, 20); MAD = (150, 80, 40); MAD_D = (110, 56, 28)
@personaje
def cofre(dr, x, y, s, t, open_=0.0, mouth=0.0, expr="angry", look=(0, 0), brillo=False, ph=0.0):
    """Cofri: cofre del tesoro con dientes. open_ 0 = cerrado (cofre normal), 1 = boca abierta."""
    S = lambda v: v * s
    o = clamp(max(open_, mouth * 0.9))
    w = S(200); hb = S(170); yt = y - hb                        # cuerpo
    dr.rrect(x - w, yt, x + w, y, S(18), MAD)
    for xx in (x - w * 0.62, x + w * 0.62): dr.rrect(xx - S(22), yt, xx + S(22), y, S(6), ORO)
    dr.rrect(x - w, y - S(26), x + w, y, S(10), ORO_D)
    gap = S(150) * o
    if o > 0.05:                                                # boca: interior, lengua y dientes
        dr.rrect(x - w * 0.92, yt - gap, x + w * 0.92, yt + S(10), S(12), (90, 20, 34))
        dr.ell(x + S(20), yt - gap * 0.2, w * 0.45, gap * 0.35 + S(10), (236, 90, 120), nolin=True)
        n = 7
        for k in range(n):
            xx = x - w * 0.85 + k * (w * 1.7 / (n - 1))
            dr.poly([(xx - S(18), yt), (xx + S(18), yt), (xx, yt - S(34))], (255, 255, 250))
            dr.poly([(xx - S(18), yt - gap), (xx + S(18), yt - gap), (xx, yt - gap + S(34))], (255, 255, 250))
    ylid = yt - gap                                             # tapa curva
    dr.rrect(x - w * 1.04, ylid - S(40), x + w * 1.04, ylid + S(4), S(8), ORO_D)
    dr.chord(x, ylid - S(36), w * 1.04, S(110), 180, 360, MAD)
    for xx in (x - w * 0.62, x + w * 0.62): dr.rrect(xx - S(22), ylid - S(140), xx + S(22), ylid - S(36), S(6), ORO)
    dr.rrect(x - S(40), yt + S(16), x + S(40), yt + S(96), S(14), ORO)          # cerradura con gema turquesa
    dr.ell(x, yt + S(52), S(20), S(22), TURQ)
    if o > 0.05 or expr != "closed":                            # ojos en la tapa
        ey = ylid - S(80)
        for sx in (-1, 1):
            ex = x + sx * S(70)
            if (t + ph) % 2.9 < 0.1: dr.line([(ex - S(28), ey), (ex + S(28), ey)], INK, S(9)); continue
            dr.ell(ex, ey, S(30), S(34), (255, 250, 220))
            dr.ell(ex + look[0] * S(10), ey + look[1] * S(10) + S(4), S(14), S(17), INK)
            if expr == "angry": dr.line([(ex - sx * S(38), ey - S(30)), (ex + sx * S(30), ey - S(54))], INK, S(10))
            elif expr == "smug": dr.chord(ex, ey, S(32), S(36), 180, 360, MAD)
    if brillo:
        for k in range(6):
            a = t * 2 + k * math.pi / 3; r = S(260 + 30 * math.sin(t * 5 + k))
            dr.text(x + math.cos(a) * r, yt - S(40) + math.sin(a) * r * 0.6, "✦", S(46), (255, 250, 180), stroke=2)

def glitch(img, k, T):
    """Glitch de videojuego: canales RGB corridos y franjas desplazadas. k = intensidad 0..1."""
    if k <= 0.01: return img
    a = np.asarray(img).copy()
    rng = np.random.default_rng(int(T * 30))
    off = int(30 * k)
    a[:, :, 0] = np.roll(a[:, :, 0], off, axis=1); a[:, :, 2] = np.roll(a[:, :, 2], -off, axis=1)
    for _ in range(int(14 * k)):
        y0 = rng.integers(0, H - 40); hh = rng.integers(10, 90)
        a[y0:y0 + hh] = np.roll(a[y0:y0 + hh], int(rng.integers(-160, 160) * k), axis=1)
    return Image.fromarray(a)

def voltear(img): return img.transpose(Image.FLIP_TOP_BOTTOM)

def isla_castillo(dr, x, y, s, t):
    S = lambda v: v * s
    yy = y + S(18) * math.sin(t * 1.5)
    dr.poly([(x - S(380), yy), (x + S(380), yy), (x + S(200), yy + S(220)), (x + S(40), yy + S(420)), (x - S(160), yy + S(240))], ROCA)
    dr.rrect(x - S(380), yy - S(30), x + S(380), yy + S(10), S(10), GRASS)
    castillo(dr, x, yy - S(10), 0.9 * s)

def abismo(dr, hor):
    dr.rrect(-2000, hor, 3200, 3000, 0, (24, 16, 44))
    for k in range(40):
        dr.ell(-600 + (k * 173) % 2600, hor + 60 + (k * 97) % 900, 5, 5, (200, 200, 255), nolin=True)

def cielo_atardecer(dr, hor):
    cielo_degradado(dr, -1500, hor, (60, 50, 140), (255, 140, 90))

# ------------------------------------------------------------ planos
@shot
def s01(t, D, T):    # ANTES: Nico con 2 vidas, 8 slimes, dos caminos
    u = t / D
    cam = Cam(540, 1250, lerp(0.8, 0.9, u))
    dr = D_(cam, bg=SKY); mundo(dr, t, hor=1150, bloques=False); lava(dr, 1500, t)
    plataformas(dr, -150, 1350, t); cueva(dr, 1150, 1500, 0.8, t)
    dr.rrect(-2000, 1500, 3200, 1560, 0, GRASS); dr.rrect(-2000, 1560, 3200, 3000, 0, BRICK)
    nico(dr, 560, 1500, 0.45, t, traje=GM, arms=(30, 30), elbows=(10, 10), expr="nervous", look=(0.6, -0.2), sweat=True)
    for k in range(8): slime(dr, 700 + k * 40, 1500 + (k % 2) * 40, 0.2, t, expr="smug", ph=k)
    f = tinta(dr); f = np.clip(f * 0.85 + np.array([20, 10, -10], np.float32), 0, 255); img = acabado(f, T)
    d = ImageDraw.Draw(img)
    d.polygon([(0, 520), (W, 480), (W, 620), (0, 660)], fill=(230, 40, 50), outline=INK, width=8)
    d.text((540, 570), "ANTES EN LA RULETA…", font=font(64), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=INK)
    return img, 0, True

@shot
def s02(t, D, T):    # Nico eligió la 2: la cueva
    u = t / D
    o2 = t > tl(1, 0.4)
    cam = Cam(lerp(540, 820, ease(clamp((u - 0.6) / 0.4))), 1250, lerp(1.0, 1.5, ease(clamp((u - 0.6) / 0.4))))
    dr = D_(cam, bg=SKY)
    dr.rrect(-100, -100, 540, 2100, 0, (255, 150, 70)); lava(dr, 1500, t, -100, 540); plataformas(dr, 40, 1350, t)
    dr.rrect(540, -100, 1180, 2100, 0, (60, 60, 80)); cueva(dr, 820, 1520, 0.6, t)
    dr.rrect(530, -100, 550, 2100, 0, (255, 255, 255))
    if o2: nico(dr, lerp(700, 820, ease(clamp((u - 0.6) / 0.4))), 1520, 0.32, t, traje=GM, arms=(30, 150), elbows=(0, 0), expr="smug", look=(1, -0.3))
    f = tinta(dr)
    if o2: f[:, :W // 2] *= 0.45
    img = acabado(f, T); d = ImageDraw.Draw(img)
    for x, n, lab in ((270, "1", "PLATAFORMAS"), (810, "2", "CUEVA")):
        X, Y = cam.p(x, 900)
        if not (0 < X < W): continue
        sel = o2 and n == "2"
        r = 80 * (1.25 if sel else 1)
        d.ellipse([X - r, Y - r, X + r, Y + r], fill=(255, 214, 10) if (sel or not o2) else (120, 110, 90), outline=INK, width=10)
        d.text((X, Y), n, font=font(int(120 * r / 80)), fill=INK, anchor="mm")
    if o2:
        burst(img, "¡LA 2!", 760, 560, 130, t - tl(1, 0.4), col=(170, 240, 60), ang=-6)
    return img, 0, True

@shot
def s03(t, D, T):    # Nico pícaro frente al letrero NO ENTRAR
    cam = Cam(540, 1080, 1.7)
    dr = D_(cam, bg=(60, 60, 80)); cueva(dr, 300, 1900, 1.2, t)
    nico(dr, 600, 1660, 0.62, t, traje=GM, arms=(20, 150), elbows=(0, -40), expr="smug" if t > tl(2, 0.4) else "happy", mouth=boca(2, t), look=(-0.6, -0.1))
    f = tinta(dr); img = acabado(f, T)
    if t > tl(2, 0.6): burst(img, "¡ALGO BUENO!", 600, 520, 100, t - tl(2, 0.6), col=(255, 214, 40), ang=-5)
    return img, 0, True

@shot
def s04(t, D, T):    # cueva oscura… Bit se prende como linterna
    u = t / D
    luz = ease(clamp((u - 0.45) / 0.25))
    cam = Cam(540, 1150, lerp(1.0, 1.08, u))
    dr = D_(cam); cueva_int(dr, t, 1600)
    nico(dr, 420, 1620, 0.5, t, traje=GM, arms=(40, 40), elbows=(30, 30), expr="nervous" if luz < 0.5 else "shock", look=(0.6, -0.4), sweat=luz < 0.5)
    bit(dr, 720, 1050, 0.6, t, expr="happy", look=(-0.6, 0.3))
    f = tinta(dr); f = noche(f, lerp(0.18, 0.8, luz), (0.9, 0.95, 1.15))
    add_glow(f, *cam.p(720, 1050), 300 + 300 * luz, (220, 255, 140), 0.15 + 0.6 * luz)
    if luz < 0.3:   # ojitos de Nico en la oscuridad
        pass
    img = acabado(f, T)
    if luz > 0.1: burst(img, "¡CLIC!", 760, 620, 120, t - 0.45 * D, col=LIME_L, ang=6)
    return img, 0, True

@shot
def s05(t, D, T):    # Bit: soy tu linterna… digo, Bit
    cam = Cam(540, 1100, 1.4)
    dr = D_(cam, bg=ROCA_D); cueva_int(dr, t, 2200)
    rep = tl(4, 0.55) < t < tl(4, 0.75)
    bit(dr, 540, 1250, 1.1, t, mouth=boca(4, t), expr="shock" if rep else "happy", look=(0, 0), glitch=1.0 if rep else 0.0)
    f = tinta(dr); f = noche(f, 0.7); add_glow(f, 540, 1150, 620, (220, 255, 140), 0.7); img = acabado(f, T)
    if rep: burst(img, "*ERROR*", 540, 640, 100, t - tl(4, 0.55), col=(255, 90, 90), ang=8)
    return img, (3 if rep else 0), True

@shot
def s06(t, D, T):    # nivel 2: al fondo brilla un cofre dorado
    u = t / D
    cam = Cam(lerp(420, 640, ease(u)), 1250, lerp(1.0, 1.15, ease(u)))
    dr = D_(cam); cueva_int(dr, t, 1600)
    cofre(dr, 880, 1600, 0.8, t, open_=0, expr="closed", brillo=True)
    nico(dr, 380, 1620, 0.5, t, traje=GM, arms=(30, 30), elbows=(10, 10), expr="happy", look=(1, -0.2))
    bit(dr, 560, 1100, 0.4, t, look=(1, 0))
    f = tinta(dr); f = noche(f, 0.75); add_glow(f, *cam.p(880, 1450), 360, (255, 220, 120), 0.6); add_glow(f, *cam.p(560, 1100), 260, (220, 255, 140), 0.4)
    img = acabado(f, T)
    if u < 0.4:
        k = eob(t / 0.3); d = ImageDraw.Draw(img)
        d.rectangle([0, 520, W, 680], fill=(14, 20, 18)); d.text((540, 600), "NIVEL 2", font=font(int(110 * k) + 1), fill=(170, 240, 60), anchor="mm", stroke_width=6, stroke_fill=INK)
    return img, 0, True

@shot
def s07(t, D, T):    # Nico emocionado: ¡un cofre! ¡una espada de verdad!
    cam = Cam(540, 1080, 1.75)
    dr = D_(cam, bg=(110, 80, 50))
    for k in range(14):
        a = k * math.pi / 7 + t * 0.4
        dr.poly([(540, 1000), (540 + math.cos(a) * 2000, 1000 + math.sin(a) * 2000), (540 + math.cos(a + 0.2) * 2000, 1000 + math.sin(a + 0.2) * 2000)], (150, 110, 60), nolin=True)
    nico(dr, 540, 1660, 0.62, t, traje=GM, arms=(160, 160), elbows=(-20, -20), expr="happy_eyes" if t > tl(6, 0.4) else "happy", mouth=boca(6, t), look=(0.2, -0.3))
    f = tinta(dr); add_glow(f, 540, 900, 600, (255, 220, 120), 0.4); img = acabado(f, T)
    if t > tl(6, 0.5): burst(img, "¡ESPADA!", 560, 520, 120, t - tl(6, 0.5), col=(255, 214, 40), ang=-6)
    return img, 0, True

@shot
def s08(t, D, T):    # lo abre… ¡dientes! cofre monstruo
    u = t / D
    op = ease(clamp((u - 0.35) / 0.2))
    cam = Cam(620, 1300, lerp(1.0, 1.2, op))
    dr = D_(cam); cueva_int(dr, t, 1650)
    cofre(dr, 760, 1650, 1.0, t, open_=op, expr="angry" if op > 0.3 else "closed", look=(-0.7, 0.2))
    nico(dr, 300, 1660, 0.5 if op < 0.5 else 0.5, t, traje=GM, arms=(60, 60) if op < 0.3 else (160, 160), elbows=(20, 20) if op < 0.3 else (0, 0), expr="happy" if op < 0.3 else "shock", look=(1, 0))
    f = tinta(dr); f = noche(f, 0.8); img = acabado(f, T)
    if op > 0.4: burst(img, "¡ÑAM!", 760, 640, 150, t - 0.45 * D, col=(255, 90, 90), ang=-6)
    if u > 0.6: tarjeta_nombre(img, t - 0.6 * D, "COFRI", "COFRE MONSTRUO", col=(210, 150, 20))
    return img, (6 * math.exp(-(t - 0.4 * D) * 6) if u > 0.4 else 0), True

@shot
def s09(t, D, T):    # Cofri habla: por fin alguien entra
    cam = Cam(540, 1150, 1.0)
    dr = D_(cam, bg=(70, 30, 40))
    for k in range(12):
        a = k * math.pi / 6 - t * 0.5
        dr.poly([(540, 1100), (540 + math.cos(a) * 2000, 1100 + math.sin(a) * 2000), (540 + math.cos(a + 0.25) * 2000, 1100 + math.sin(a + 0.25) * 2000)], (100, 40, 50), nolin=True)
    m = boca(8, t)
    cofre(dr, 540, 1560, 1.55, t, open_=0.35 + 0.65 * m, expr="angry", look=(0, 0.2))
    f = tinta(dr); img = acabado(f, T)
    return img, 3 * m, True

@shot
def s10(t, D, T):    # persecución a saltos por el túnel
    u = t / D
    cam = Cam(500 + 600 * u, 1300, 1.15)
    dr = D_(cam); cueva_int(dr, t, 1600)
    nx = 720 + 900 * u
    nico(dr, nx, 1600 - abs(math.sin(t * 9)) * 30, 0.55, t, traje=GM, arms=(70 + 50 * math.sin(t * 18), 70 - 50 * math.sin(t * 18)), elbows=(60, 60), expr="shock", look=(-1, 0), sweat=True)
    bit(dr, nx + 200, 1100, 0.4, t, expr="shock", look=(-1, 0))
    hop = abs(math.sin(t * 6)); cx = nx - 420
    cofre(dr, cx, 1600 - hop * 180, 0.8, t, open_=0.3 + 0.6 * hop, expr="angry", look=(1, 0))
    f = tinta(dr); f = noche(f, 0.8); img = acabado(f, T)
    lineas_vel(img, t, dirx=1, n=14, col=(200, 200, 230))
    burst(img, "¡ÑAM! ¡ÑAM!", 420, 640, 90, (t % 0.9), col=(255, 214, 40), ang=-6)
    return img, (2 if hop < 0.1 else 0), True

@shot
def s11(t, D, T):    # la ruleta: cae en ??? = ¡BUG!
    stop = T > STARTS[RK] + tl(RK, 0.85)
    rev = t > tl(RK, T_REVEL)
    cam = Cam(540, 1000, lerp(1.0, 1.12, ease(t / D)))
    dr = D_(cam); escenario_ruleta(dr, t); ruleta(dr, 540, 1080, 300, ang_ruleta(T), t, glow_seg=SEG_ENC if stop else None)
    f = tinta(dr)
    for x in (300, 780): add_cono(f, x, -50, 1700, 60, 520, (255, 236, 180), 0.3)
    if stop: add_glow(f, 540, 760, 260, (120, 255, 160), 0.55)
    img = acabado(f, T)
    if rev:
        k = eob((t - tl(RK, T_REVEL)) / 0.3); d = ImageDraw.Draw(img)
        d.polygon([(0, 1330), (W, 1280), (W, 1560), (0, 1610)], fill=(20, 20, 30), outline=INK, width=10)
        d.text((540, 1440), "¡BUG!", font=font(int(150 * k) + 1), fill=(120, 255, 160), anchor="mm", stroke_width=10, stroke_fill=INK)
        img = glitch(img, 0.6 * (0.5 + 0.5 * math.sin(t * 20)), T)
    return img, (2 * math.sin(T * 40) if not stop else 6 * math.exp(-(t - tl(RK, 0.85)) * 5)), False

def escena_techo(dr, t, nx, ny, s, expr="shock", arms=(160, 160), look=(0, 0), mouth=0.0, monedas_=False, tt=0.0):
    """Se dibuja como si el techo fuera el piso; luego la imagen se voltea (gravedad al revés)."""
    cueva_int(dr, t, 1600)
    if monedas_:
        for k in range(12):
            if k / 12 > tt: moneda(dr, -100 + k * 120, 1500 - (k % 3) * 60, t + k * 0.2, 0.8)
    return nico(dr, nx, ny, s, t, traje=GM, arms=arms, elbows=(0, 0), expr=expr, look=look, mouth=mouth)

@shot
def s12(t, D, T):    # el juego se rompe y la gravedad se invierte
    u = t / D
    flip = u > 0.45
    cam = Cam(540, 1250, 1.0)
    dr = D_(cam)
    if not flip:
        cueva_int(dr, t, 1600)
        nico(dr, 460, 1600, 0.6, t, traje=GM, arms=(40, 40), elbows=(20, 20), expr="shock", look=(0, -1))
        cofre(dr, 860, 1600, 0.7, t, open_=0.5, expr="angry", look=(-1, 0))
        f = tinta(dr); f = noche(f, 0.85); img = acabado(f, T)
    else:
        k = clamp((u - 0.45) / 0.3)
        cueva_int(dr, t, 1600)
        nico(dr, 520, lerp(400, 1600, ease(k)), 0.6, t, traje=GM, arms=(160, 160), elbows=(0, 0), expr="shock", look=(0, 1), squash=1.0 if k < 1 else 1 - 0.2 * math.exp(-(u - 0.75) * 30))
        f = tinta(dr); f = noche(f, 0.85); img = voltear(acabado(f, T))
    img = glitch(img, clamp(1 - abs(u - 0.45) / 0.15), T)
    if flip: burst(img, "¡AL REVÉS!", 540, 1250, 110, t - 0.5 * D, col=(120, 255, 160), ang=-6)
    return img, (5 * math.exp(-(t - 0.75 * D) * 6) if u > 0.75 else 0), True

@shot
def s13(t, D, T):    # Nico de cabeza: ¡estoy parado en el techo!
    cam = Cam(540, 1150, 1.7)
    dr = D_(cam, bg=ROCA_D)
    for k in range(-3, 8): dr.rrect(k * 190, 1660, k * 190 + 170, 1800, 10, ROCA, nolin=True)
    nico(dr, 540, 1660, 0.62, t, traje=GM, arms=(150, 160), elbows=(-20, 0), expr="shock", mouth=boca(12, t), look=(0, 0.3))
    f = tinta(dr); f = noche(f, 0.9); img = voltear(acabado(f, T))
    if t > tl(12, 0.4): burst(img, "¡EL TECHO!", 540, 1350, 120, t - tl(12, 0.4), col=(255, 214, 40), ang=6)
    return img, 0, True

@shot
def s14(t, D, T):    # Bit: regla del bug
    cam = Cam(540, 1100, 1.35)
    dr = D_(cam, bg=(30, 40, 60)); bit(dr, 700, 1150, 1.0, t, mouth=boca(13, t), expr="happy", look=(-0.6, 0))
    dr.rrect(140, 950, 470, 1380, 20, (230, 60, 60), shade=True)   # manual
    dr.rrect(170, 980, 440, 1350, 10, (250, 246, 230))
    dr.text(305, 1050, "MANUAL", 52, (60, 30, 30))
    dr.text(305, 1170, "⇅", 120, (60, 160, 90))
    dr.text(305, 1290, "GLITCH", 44, (200, 30, 40))
    f = tinta(dr); img = acabado(f, T)
    if t > tl(13, 0.15):
        d = ImageDraw.Draw(img); k = eob((t - tl(13, 0.15)) / 0.3)
        d.polygon([(0, 500), (W, 460), (W, 640), (0, 680)], fill=(120, 255, 160), outline=INK, width=8)
        d.text((540, 570), "REGLA DEL BUG", font=font(int(84 * k) + 1), fill=INK, anchor="mm")
    if t > tl(13, 0.6): img = glitch(img, 0.35, T)
    return img, 0, True

@shot
def s15(t, D, T):    # el cofre cae hacia arriba y queda clavado en una estalactita
    u = t / D
    k = ease(clamp(u / 0.45))
    cam = Cam(540, 900, 1.0)
    dr = D_(cam); cueva_int(dr, t, 1700)
    dr.poly([(470, 0), (610, 0), (540, 760)], ROCA_L)            # estalactita grande
    yy = lerp(1700, 860, k) + (0 if k < 1 else 10 * math.sin(t * 30) * math.exp(-(u - 0.45) * 5))
    with dr.actor(): pass
    cofre(dr, 540, yy, 1.0, t, open_=0.6 if k < 1 else 0.3 + 0.2 * math.sin(t * 8), expr="angry" if k < 1 else "smug" * 0 + "angry", look=(0, -1 if k < 1 else 0.6))
    dr.poly([(510, 600), (570, 600), (540, 760)], ROCA_L)          # la punta queda delante (clavado)
    f = tinta(dr); f = noche(f, 0.85); img = acabado(f, T)
    if u > 0.45: burst(img, "¡TOING!", 780, 1250, 130, t - 0.45 * D, col=(255, 214, 40), ang=-8)
    return img, (6 * math.exp(-(t - 0.45 * D) * 8) if u > 0.45 else 0), True

@shot
def s16(t, D, T):    # Cofri colgado: ¡bájenme!
    cam = Cam(540, 1150, 1.25)
    dr = D_(cam, bg=ROCA_D)
    dr.poly([(470, -400), (610, -400), (540, 880)], ROCA_L)
    m = boca(15, t)
    cofre(dr, 540 + 8 * math.sin(t * 14), 1450, 1.2, t, open_=0.25 + 0.7 * m, expr="angry", look=(0, 0.5))
    dr.poly([(505, 700), (575, 700), (540, 880)], ROCA_L)
    f = tinta(dr); f = noche(f, 0.9); img = acabado(f, T)
    if t > tl(15, 0.3): burst(img, "¡BÁJENME!", 540, 560, 110, t - tl(15, 0.3), col=(255, 255, 255), ang=-5)
    return img, 2 * m, True

@shot
def s17(t, D, T):    # en el techo: cien monedas (Nico de cabeza corriendo)
    u = t / D
    cam = Cam(540 + 300 * u, 1250, 1.0)
    dr = D_(cam)
    nx = -100 + 1450 * u
    escena_techo(dr, t, nx, 1600 - abs(math.sin(t * 9)) * 30, 0.55, expr="happy_eyes", arms=(150, 30), look=(1, 0), monedas_=True, tt=u * 0.999 * 0 + clamp((nx + 100) / 1450))
    f = tinta(dr); f = noche(f, 0.9); img = voltear(acabado(f, T))
    for k in range(3):
        burst(img, "+1", 300 + k * 250, 600 + 80 * k, 80, ((t + k * 0.3) % 0.8), col=(255, 214, 40), ang=-6)
    return img, 0, True

@shot
def s18(t, D, T):    # ¡vida extra! (de cabeza) → tercer corazón
    cam = Cam(540, 1080, 1.75)
    dr = D_(cam, bg=(80, 60, 140))
    nico(dr, 540, 1660, 0.62, t, traje=GM, arms=(165, 165), elbows=(0, 0), expr="happy", mouth=boca(17, t), look=(0, -0.3))
    f = tinta(dr); img = voltear(acabado(f, T))
    d = ImageDraw.Draw(img)
    if t > tl(17, 0.5):
        k = eob((t - tl(17, 0.5)) / 0.3)
        corazon(d, 300, 1300, int(16 * k) + 1); d.text((680, 1360), "+1", font=font(int(150 * k) + 1), fill=(236, 40, 60), anchor="mm", stroke_width=10, stroke_fill=INK)
    return img, 0, True

@shot
def s19(t, D, T):    # DATO REAL: nivel 256 de Pac-Man (pantalla rota)
    cam = Cam(540, 1050, 1.0)
    dr = D_(cam, bg=(16, 22, 40))
    dr.rrect(230, 640, 850, 1700, 30, (40, 40, 120), shade=True)        # máquina arcade genérica
    dr.rrect(270, 700, 810, 760, 10, (255, 214, 40))
    dr.rrect(290, 800, 790, 1230, 14, (8, 8, 14))
    dr.rrect(260, 1290, 820, 1420, 14, (60, 60, 150))
    dr.ell(400, 1350, 26, 26, (230, 60, 60)); dr.ell(560, 1350, 22, 22, TURQ); dr.ell(650, 1350, 22, 22, (255, 214, 40))
    dr.line([(400, 1350), (400, 1300)], (30, 30, 30), 14)
    f = tinta(dr); add_glow(f, 540, 1010, 400, (120, 160, 255), 0.25); img = acabado(f, T); d = ImageDraw.Draw(img)
    # pantalla: mitad izquierda laberinto con puntos, mitad derecha símbolos al azar
    x0, y0, x1, y1 = 300, 810, 780, 1220; xm = (x0 + x1) // 2
    for r in range(8):
        d.line([(x0 + 10, y0 + 20 + r * 50), (xm - 10, y0 + 20 + r * 50)], fill=(40, 60, 230), width=6)
        for c in range(6): d.ellipse([x0 + 25 + c * 38, y0 + 40 + r * 50, x0 + 33 + c * 38, y0 + 48 + r * 50], fill=(255, 220, 180))
    if t > tl(18, 0.45):
        rng = np.random.default_rng(int(t * 8)); fs = font(30)
        for r in range(11):
            for c in range(6):
                ch = "#%&@?!$*0Z7K"[rng.integers(0, 12)]
                d.text((xm + 20 + c * 38, y0 + 25 + r * 36), ch, font=fs, fill=tuple(int(v) for v in rng.integers(80, 255, 3)), anchor="mm")
    d.polygon([(0, 290), (W, 240), (W, 400), (0, 450)], fill=(255, 214, 10), outline=INK, width=8)
    d.text((540, 345), "DATO REAL", font=font(76), fill=INK, anchor="mm")
    if t > tl(18, 0.2):
        k = eob((t - tl(18, 0.2)) / 0.3)
        d.rounded_rectangle([200, 480, 880, 610], radius=26, fill=(255, 255, 255), outline=INK, width=6)
        d.text((540, 545), "NIVEL 256", font=font(int(80 * k) + 1), fill=(230, 40, 50), anchor="mm")
    if t > tl(18, 0.85): burst(img, "¡IMPOSIBLE!", 540, 1560, 100, t - tl(18, 0.85), col=(255, 120, 120), ang=-5)
    if tl(18, 0.45) < t < tl(18, 0.55): img = glitch(img, 0.5, T)
    return img, 0, False

@shot
def s20(t, D, T):    # otro glitch: todos caen al piso, cofre incluido
    u = t / D
    cam = Cam(540, 1250, 1.0)
    dr = D_(cam)
    if u < 0.3:
        escena_techo(dr, t, 420, 1600, 0.58, expr="happy", arms=(40, 40), look=(0.5, 0))
        f = tinta(dr); f = noche(f, 0.85); img = voltear(acabado(f, T))
    else:
        k = clamp((u - 0.3) / 0.3)
        cueva_int(dr, t, 1600)
        land = k >= 1
        nico(dr, 400, lerp(300, 1600, ease(k)), 0.58, t, traje=GM, arms=(160, 160), elbows=(0, 0), expr="shock", look=(0, -1), squash=1.0 if not land else 1 - 0.25 * math.exp(-(u - 0.6) * 25))
        bit(dr, 640, lerp(200, 1100, ease(k)), 0.35, t, expr="shock")
        kc = clamp((u - 0.45) / 0.3)
        cofre(dr, 820, lerp(200, 1600, ease(kc)), 0.75, t, open_=0.5, expr="angry", look=(-1, 0.5))
        f = tinta(dr); f = noche(f, 0.85); img = acabado(f, T)
        if land: burst(img, "¡PUM!", 420, 1100, 130, t - 0.6 * D, col=(255, 222, 40), ang=-6)
        if kc >= 1: burst(img, "¡PUM!", 820, 1000, 130, t - 0.75 * D, col=(255, 222, 40), ang=6)
    img = glitch(img, clamp(1 - abs(u - 0.3) / 0.12), T)
    return img, (6 * math.exp(-(t - 0.6 * D) * 6) if u > 0.6 else 0), True

@shot
def s21(t, D, T):    # Cofri: ¡ahora sí! ¡a comer!
    cam = Cam(540, 1150, 1.0)
    dr = D_(cam, bg=(70, 30, 40))
    for k in range(12):
        a = k * math.pi / 6 + t * 0.6
        dr.poly([(540, 1100), (540 + math.cos(a) * 2000, 1100 + math.sin(a) * 2000), (540 + math.cos(a + 0.25) * 2000, 1100 + math.sin(a + 0.25) * 2000)], (110, 40, 50), nolin=True)
    m = boca(20, t)
    cofre(dr, 540, 1560, 1.55, t, open_=0.4 + 0.6 * m, expr="smug" if m < 0.3 else "angry", look=(0, 0.2))
    f = tinta(dr); img = acabado(f, T)
    if t > tl(20, 0.45): burst(img, "¡A COMER!", 540, 560, 130, t - tl(20, 0.45), col=(255, 90, 90), ang=-6)
    return img, 3 * m, True

@shot
def s22(t, D, T):    # salida: el castillo del nivel 3 flota al otro lado de un abismo
    u = t / D
    cam = Cam(lerp(420, 760, ease(u)), 1150, lerp(1.05, 0.8, ease(u)))
    dr = D_(cam); cielo_atardecer(dr, 1500)
    for k, (x, y, s_) in enumerate(((200, 500, 0.8), (1100, 380, 0.6), (1700, 620, 0.9))): nube(dr, x + 15 * math.sin(t * 0.6 + k), y, s_)
    abismo(dr, 1500)
    isla_castillo(dr, 1150, 1250, 0.9, t)
    dr.rrect(-2000, 1500, 520, 3000, 0, ROCA); dr.rrect(-2000, 1480, 520, 1520, 8, ROCA_L)
    nico(dr, 380, 1500, 0.45, t, traje=GM, arms=(30, 120), elbows=(10, -30), expr="shock", look=(1, -0.3))
    hop = abs(math.sin(t * 6))
    cofre(dr, 20, 1500 - hop * 120, 0.45, t, open_=0.3 + 0.5 * hop, expr="angry", look=(1, 0))
    f = tinta(dr); add_glow(f, *cam.p(1150, 900), 420, (255, 200, 140), 0.35); img = acabado(f, T)
    X, Y = cam.p(1150, 560)
    if u > 0.45 and 120 < X < W - 120: burst(img, "NIVEL 3", X, Y, 90, t - 0.45 * D, col=(170, 240, 60), ang=-6)
    return img, 0, True

@shot
def s23(t, D, T):    # Nico: tres vidas, cien monedas… y un cofre que me quiere comer
    cam = Cam(540, 1080, 1.75)
    dr = D_(cam, bg=(255, 140, 90))
    nico(dr, 540 + math.sin(t * 25) * 4, 1660, 0.62, t, traje=GM, arms=(40, 40), elbows=(60, 60), expr="nervous", mouth=boca(22, t), look=(-0.6, -0.1), sweat=True)
    f = tinta(dr); img = acabado(f, T)
    if t > tl(22, 0.6): burst(img, "¡ME QUIERE COMER!", 540, 520, 90, t - tl(22, 0.6), col=(255, 255, 255), ang=-5)
    return img, 0, True

@shot
def s24(t, D, T):    # dilema: 1 monedas al cofre / 2 caer hacia arriba con el glitch
    o2 = t > tl(23, 0.5)
    cam = Cam(540, 1150, 1.0)
    dr = D_(cam, bg=(40, 40, 56))
    dr.rrect(-100, -100, 540, 2100, 0, (110, 60, 50)); dr.rrect(-100, 1500, 540, 2100, 0, ROCA)
    r = nico(dr, 150, 1500, 0.32, t, traje=GM, arms=(20, 80), elbows=(0, 0), expr="happy", look=(1, 0))
    for k in range(4): moneda(dr, 250 + k * 30, 1300 - k * 50 - (t * 120 % 60), t + k * 0.4, 0.6)
    cofre(dr, 420, 1500, 0.38, t, open_=0.4, expr="smug", look=(-1, 0))
    dr.rrect(540, -100, 1180, 2100, 0, (60, 50, 130) if o2 else (40, 40, 70)); abismo(dr, 1700)
    isla_castillo(dr, 860, 900, 0.5, t)
    nico(dr, 820, lerp(1500, 1200, 0.5 + 0.5 * math.sin(t * 2)), 0.3, t, traje=GM, arms=(160, 160), elbows=(0, 0), expr="shock", look=(0, -1))
    dr.rrect(530, -100, 550, 2100, 0, (255, 255, 255))
    f = tinta(dr); img = acabado(f, T)
    if o2:
        a = np.asarray(img).copy(); half = Image.fromarray(a[:, 545:]); half = glitch(half.resize((W, H)), 0.25, T).resize((W - 545, H))
        img.paste(half, (545, 0))
    d = ImageDraw.Draw(img)
    for x, n, lab, ok in ((270, "1", "MONEDAS AL COFRE", True), (810, "2", "CAER HACIA ARRIBA", o2)):
        if not ok: continue
        d.ellipse([x - 80, 560, x + 80, 720], fill=(255, 214, 10), outline=INK, width=10)
        d.text((x, 640), n, font=font(120), fill=INK, anchor="mm")
        d.text((x, 790), lab, font=font(42), fill=(255, 255, 255), anchor="mm", stroke_width=7, stroke_fill=INK)
    return img, 0, True

@shot
def s25(t, D, T):    # Nico a cámara: ¡ayúdenme!
    cam = Cam(540, 1080, 1.75)
    dr = D_(cam, bg=(110, 70, 200))
    nico(dr, 540, 1660, 0.62, t, traje=GM, arms=(100, 100), elbows=(-50, -50), expr="worried", mouth=boca(24, t), look=(0, 0), sweat=True)
    f = tinta(dr); img = acabado(f, T)
    if t > tl(24, 0.4): burst(img, "¡AYÚDENME!", 540, 520, 120, t - tl(24, 0.4), col=(255, 255, 255), ang=-6)
    return img, 0, True

@shot
def s26(t, D, T):    # COMENTA 1 o 2 + portal + capítulo final mañana
    cam = Cam(540, 1100, 1.15)
    dr = D_(cam, bg=(30, 40, 30))
    for k in range(-12, 13): dr.line([(540 + k * 90, -200), (540 + k * 90, 2400)], (40, 110, 60), 4, nolin=True)
    for k in range(-2, 26): dr.line([(-200, k * 90 + (t * 60) % 90), (1300, k * 90 + (t * 60) % 90)], (40, 110, 60), 4, nolin=True)
    o = ease((t - D + 1.5) / 0.6)
    portal(dr, 540, 1150, 340, t, o)
    if t < D - 0.5:
        nico(dr, 400, 1900, 0.72, t, traje=GM, arms=(100, 170), elbows=(-20, 0), expr="happy", mouth=0)
        cofre(dr, 860, 1900, 0.42, t, open_=0.3 + 0.2 * math.sin(t * 5), expr="smug", look=(-0.6, 0))
        bit(dr, 860, 1250, 0.4, t, expr="happy", look=(-0.5, 0))
    f = tinta(dr); add_glow(f, *cam.p(540, 1150), 450, (150, 120, 255), 0.5 * o); img = acabado(f, T)
    d = ImageDraw.Draw(img)
    for k, (x, n, lab) in enumerate(((300, "1", "MONEDAS"), (780, "2", "CAER ARRIBA"))):
        p = 1 + 0.08 * math.sin(t * 8 + k * 3); r = 95 * p
        d.ellipse([x - r, 470 - r, x + r, 470 + r], fill=(255, 214, 10), outline=INK, width=10)
        d.text((x, 470), n, font=font(130 * p), fill=INK, anchor="mm")
        d.text((x, 610), lab, font=font(46), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=INK)
    d.text((540, 730), "COMENTA", font=font(84), fill=(255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=INK)
    if t > D - 2.8:
        d.rounded_rectangle([110, 810, 970, 950], radius=36, fill=(170, 240, 60), outline=INK, width=8)
        d.text((540, 860), "CAPÍTULO FINAL", font=font(62), fill=INK, anchor="mm")
        d.text((540, 918), "MAÑANA · 6 P. M.", font=font(44), fill=(200, 40, 50), anchor="mm")
    return img, 0, False
assert len(SHOTS) == len(VOZ), (len(SHOTS), len(VOZ))
def frame(T):
    i = max(j for j in range(len(SHOTS)) if STARTS[j] <= T) if T < TOTAL else len(SHOTS) - 1
    t = T - STARTS[i]
    res, sh, pix = SHOTS[i](t, DURS[i], T)
    img = res if isinstance(res, Image.Image) else acabado(res, T)
    if sh:
        dx, dy = sh * math.sin(T * 63), sh * math.cos(T * 51)
        img = img.transform(img.size, Image.AFFINE, (1, 0, dx, 0, 1, dy), resample=Image.BILINEAR)
    zk = 1 + 0.04 * (1 - ease(t / 0.25))
    if zk > 1.001 and i > 0:
        w2, h2 = int(W / zk), int(H / zk)
        img = img.crop(((W - w2) // 2, (H - h2) // 2, (W - w2) // 2 + w2, (H - h2) // 2 + h2)).resize((W, H), Image.BILINEAR)
    if pix: img = pixelar(img)
    badge(img, T)
    hud(img, T, pix)
    caption(img, T)
    return img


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
    S_ = STARTS
    sq = lambda f, x: np.sign(np.sin(2 * np.pi * f * x))
    def chip(s, tend, g=1.0, dark=False):   # música chiptune (onda cuadrada) de videojuego
        e = 0.14
        prog = [[60, 64, 67, 72], [65, 69, 72, 77], [67, 71, 74, 79], [64, 67, 71, 76]] if not dark else [[57, 60, 64, 69], [53, 57, 60, 65], [55, 59, 62, 67], [52, 56, 59, 64]]
        k = 0
        while s < tend:
            ch = prog[(k // 16) % len(prog)]; m = ch[[0, 1, 2, 3, 2, 1, 2, 0][k % 8]] + 12
            if k % 4 != 3:
                x = seg(e * 0.9); add(s, g * 0.025 * sq(hz(m), x) * np.exp(-x * 6))
            if k % 2 == 0:
                xb = seg(e * 1.8); add(s, g * 0.04 * sq(hz(ch[0] - 24), xb) * np.exp(-xb * 3) * 0.6)
            if k % 4 == 0:
                xt = seg(0.12); add(s, g * 0.1 * np.exp(-xt * 25) * np.sin(2 * np.pi * (100 + 80 * np.exp(-xt * 30)) * xt))
            if k % 4 == 2: add(s, g * 0.025 * rng.standard_normal(len(seg(0.04))) * np.exp(-seg(0.04) * 90))
            k += 1; s += e
    def piano_noche(s, tend, g=1.0):
        e = 0.3; k = 0; notas = [64, 67, 71, 67, 62, 66, 69, 66]
        while s < tend:
            x = seg(1.0); add(s, g * 0.04 * np.sin(2 * np.pi * hz(notas[k % 8]) * x) * np.exp(-x * 3)); k += 1; s += e
    def dron(s, tend, g=0.08):
        xd = seg(tend - s); add(s, g * (np.sin(2 * np.pi * 41 * xd) + 0.5 * np.sin(2 * np.pi * 61.7 * xd)) * np.clip(xd / 1.5, 0, 1))
    def golpe(s, g=0.5):
        x = seg(0.6); add(s, g * (np.sin(2 * np.pi * (40 + 30 * np.exp(-x * 12)) * x) * np.exp(-x * 6) + 0.4 * low[:len(x)] * np.exp(-x * 8)))
    def zuup(s, d=1.2, g=0.25, down=True):
        x = seg(d); f0 = (1200 * np.exp(-x * 2.5) + 150) if down else (150 + 900 * x / d)
        add(s, g * np.sin(2 * np.pi * np.cumsum(f0) / sr) * np.sin(np.pi * x / d))
    def salto(s, g=0.08):
        x = seg(0.18); add(s, g * sq(1, x) * 0 + g * np.sign(np.sin(2 * np.pi * np.cumsum(300 + 900 * x / 0.18) / sr)) * np.exp(-x * 8))
    def coin(s, g=0.1):
        x1 = seg(0.08); add(s, g * sq(hz(83), x1)); x2 = seg(0.35); add(s + 0.08, g * sq(hz(88), x2) * np.exp(-x2 * 8))
    def plop(s, g=0.15):
        x = seg(0.25); add(s, g * np.sin(2 * np.pi * np.cumsum(500 * np.exp(-x * 12) + 80) / sr) * np.exp(-x * 10))
    def herida(s, g=0.12):
        for k in range(4):
            x = seg(0.1); add(s + k * 0.1, g * sq(hz(70 - k * 4), x))
    def tilin(s, g=0.08):   # glitch: ráfaga de notas cuadradas al azar
        for k in range(8):
            xs = seg(0.04); add(s + k * 0.045, g * sq(hz(int(rng.integers(60, 100))), xs))
        add(s, 0.06 * wh[:int(0.4 * sr)] * np.exp(-seg(0.4) * 6))
    # recap + elección
    chip(S_[0], S_[2], 0.6, dark=True)
    coin(S_[1] + tl(1, 0.4), 0.12)
    # cueva (oscura)
    dron(S_[2], S_[10], 0.06)
    chip(S_[2], S_[7], 0.55, dark=True)
    x = seg(0.08); add(S_[3] + DURS[3] * 0.45, 0.15 * sq(hz(84), x))                       # clic de linterna
    for k in range(6): xs = seg(0.05); add(S_[4] + tl(4, 0.55) + k * 0.07, 0.04 * sq(hz(90 - k * 5), xs))
    for k in range(5): coin(S_[5] + 0.3 + k * 0.35, 0.04)                                    # brillo del cofre
    # cofre monstruo
    golpe(S_[7] + DURS[7] * 0.4, 0.5); plop(S_[7] + DURS[7] * 0.42, 0.3)
    x = seg(0.9); add(S_[7] + DURS[7] * 0.45, 0.08 * sq(hz(40), x) * np.exp(-x * 3))
    chip(S_[7], S_[10], 0.85, dark=True)
    for k in range(int(DURS[9] / 0.52) + 1): golpe(S_[9] + k * 0.52, 0.25); plop(S_[9] + k * 0.52 + 0.05, 0.12)
    # ruleta
    t0 = S_[RK] + tl(RK, 0.35); t1 = S_[RK] + tl(RK, 0.85)
    xr = seg(t1 - t0); add(t0, 0.06 * bp(150, 600)[:len(xr)] * (0.6 + 0.4 * np.sin(2 * np.pi * 18 * xr)))
    prev = int(ang_ruleta(t0) / 22.5)
    for k in range(int((t1 - t0) * FPS) + 2):
        T = t0 + k / FPS; a = ang_ruleta(T)
        if int(a / 22.5) != prev:
            prev = int(a / 22.5); xc = seg(0.03); add(T, 0.25 * np.exp(-xc * 200) * np.sin(2 * np.pi * 2500 * xc))
    tr = S_[RK] + tl(RK, T_REVEL); golpe(tr, 0.45); tilin(tr, 0.1)
    # bug: gravedad al revés
    tilin(S_[11] + DURS[11] * 0.4, 0.12); zuup(S_[11] + DURS[11] * 0.45, 0.9, 0.2, down=False); golpe(S_[11] + DURS[11] * 0.75, 0.4)
    chip(S_[11], S_[18], 0.8)
    tilin(S_[13] + tl(13, 0.6), 0.06)
    zuup(S_[14] + 0.05, DURS[14] * 0.45, 0.2, down=False); golpe(S_[14] + DURS[14] * 0.45, 0.45)
    x = seg(0.6); add(S_[14] + DURS[14] * 0.45, 0.1 * np.sin(2 * np.pi * (300 + 60 * np.sin(2 * np.pi * 12 * x)) * x) * np.exp(-x * 4))   # toing
    t0 = S_[16] + tl(16, 0.35); t1 = S_[16] + tl(16, 1.0)
    for k in range(14): coin(t0 + (t1 - t0) * k / 14, 0.05)
    x1 = seg(0.6)
    for k, m in enumerate((72, 76, 79, 84)): xs = seg(0.12); add(S_[17] + tl(17, 0.55) + k * 0.1, 0.07 * sq(hz(m), xs))   # power-up
    # dato
    piano_noche(S_[18], S_[19], 0.6); tilin(S_[18] + tl(18, 0.45), 0.06)
    # vuelve la gravedad
    tilin(S_[19] + DURS[19] * 0.28, 0.12); zuup(S_[19] + DURS[19] * 0.3, 0.8, 0.2, down=True)
    golpe(S_[19] + DURS[19] * 0.6, 0.45); golpe(S_[19] + DURS[19] * 0.75, 0.5)
    chip(S_[20], S_[23], 0.8, dark=True)
    # dilema
    dron(S_[23], S_[25], 0.07); chip(S_[23], S_[25], 0.5, dark=True)
    chip(S_[25], TOTAL, 0.8)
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
