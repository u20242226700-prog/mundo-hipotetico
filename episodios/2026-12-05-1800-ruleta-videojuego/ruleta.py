#!/usr/bin/env python3
"""LA RULETA DE NICO · T6: ¡ATRAPADO EN EL JUEGO! · Capítulo 1/3.
Votos 1 VIDEOJUEGO / 2 NÁUFRAGO sin leer (vidIQ 5 créditos) → la ruleta decide: VIDEOJUEGO. Nico es jalado por la tele a un
mundo de píxeles (traje gamer: túnica naranja, cinturón y audífonos turquesa). Bit (NPC guía) le explica la regla: 3 vidas; si
las pierde todas, game over y se queda para siempre; la salida está en el castillo del nivel 3. Glup (slime) se multiplica al
golpearlo (×2, ×4, ×8) y Nico pierde una vida. Dato: la primera consola casera (Magnavox Odyssey, 1972) no tenía sonido.
Dilema: 1 plataformas sobre la lava / 2 cueva secreta NO ENTRAR. Mundo del juego con efecto pixel art (pixelar())."""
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
NOMBRE = {"C": ("NICO", TURQ), "B": ("BIT", (120, 190, 30)), "G": ("GLUP", (60, 160, 70))}

CHUNKS = [
    [("¿Y si quedaras", []), ("atrapado dentro", ["atrapado"]), ("de un videojuego…", ["videojuego…"]), ("con solo", []), ("tres vidas?", ["tres", "vidas?"])],
    [("Ustedes eligieron", []), ("entre videojuego", ["videojuego"]), ("o náufrago.", ["náufrago."]), ("La ruleta gira…", ["ruleta"]), ("gira…", []), ("y cae en…", []), ("¡VIDEOJUEGO!", ["¡VIDEOJUEGO!"])],
    [("Once de la noche.", ["noche."]), ("Nico juega", []), ("en su cuarto…", ["cuarto…"]), ("cuando la tele", ["tele"]), ("empieza a brillar", ["brillar"])],
    [("¿Eh?", []), ("¿Qué le pasa", []), ("a la tele?", ["tele?"])],
    [("¡Un portal", ["portal"]), ("lo jala", ["jala"]), ("hacia adentro!", []), ("Y Nico cae en", []), ("un mundo de píxeles…", ["píxeles…"]), ("vestido de héroe", ["héroe"])],
    [("¡No puede ser!", []), ("¡Estoy dentro", ["dentro"]), ("del juego!", ["juego!"]), ("¡Y tengo audífonos", ["audífonos"]), ("de gamer!", ["gamer!"])],
    [("¡Hola, viajero!", ["viajero!"]), ("Soy Bit,", ["Bit,"]), ("tu guía.", []), ("¡Hola, viajero!…", ["viajero!…"]), ("Perdón,", []), ("siempre me pasa", [])],
    [("Tienes", []), ("tres vidas.", ["tres", "vidas."]), ("Si las pierdes todas:", []), ("game over…", ["game", "over…"]), ("y te quedas aquí", []), ("para siempre", ["siempre"])],
    [("¿Para siempre?", ["siempre?"]), ("¿Y cómo salgo", ["salgo"]), ("de aquí?", [])],
    [("La salida está", ["salida"]), ("en el castillo,", ["castillo,"]), ("al final", []), ("del nivel tres", ["tres"])],
    [("Nivel uno.", ["uno."]), ("Nico salta", []), ("de bloque en bloque…", ["bloque"]), ("y le pega a un", []), ("bloque brillante", ["brillante"])],
    [("¡Una moneda!", ["moneda!"]), ("¡Esto es", []), ("facilísimo!", ["facilísimo!"])],
    [("Pero en el puente", ["puente"]), ("lo espera", []), ("un slime verde…", ["slime"]), ("gigante", ["gigante"])],
    [("¡Glub!", ["¡Glub!"]), ("¡Nadie cruza", ["Nadie"]), ("mi puente!", ["puente!"])],
    [("¡Tranquilo!", []), ("¡Tengo", []), ("una espada!", ["espada!"])],
    [("Nico lo golpea…", ["golpea…"]), ("¡y el slime", []), ("se divide en dos!", ["dos!"]), ("Lo golpea", []), ("otra vez…", []), ("¡cuatro!", ["¡cuatro!"]), ("¡Ocho!", ["¡Ocho!"])],
    [("¡Glub glub!", []), ("¡Gracias por", []), ("los hermanitos!", ["hermanitos!"])],
    [("Los ocho saltan", ["ocho"]), ("encima de Nico…", []), ("¡y pierde", []), ("una vida!", ["vida!"])],
    [("¡Viajero!", []), ("Regla número uno:", ["uno:"]), ("si golpeas un slime,", ["slime,"]), ("se multiplica", ["multiplica"])],
    [("¿¡Y me lo dices", []), ("AHORA!?", ["AHORA!?"])],
    [("Dato real:", ["real:"]), ("la primera consola", ["consola"]), ("para la casa,", ["casa,"]), ("la Magnavox Odyssey,", ["Odyssey,"]), ("salió en 1972…", ["1972…"]), ("y no tenía", []), ("sonido", ["sonido"])],
    [("Ahora Nico", []), ("tiene dos vidas,", ["dos", "vidas,"]), ("ocho slimes enfrente…", ["ocho"]), ("y solo", []), ("dos caminos", ["caminos"])],
    [("Uno:", ["Uno:"]), ("saltar por las", []), ("plataformas", ["plataformas"]), ("sobre la lava.", ["lava."]), ("Dos:", ["Dos:"]), ("entrar a la", []), ("cueva secreta", ["cueva"]), ("que dice NO ENTRAR", ["NO", "ENTRAR"])],
    [("¿Qué hago?", []), ("¡Ayúdenme!", ["¡Ayúdenme!"])],
    [("¿Qué haría Nico?", []), ("Comenta", ["Comenta"]), ("uno o dos,", ["uno", "dos,"]), ("y en el capítulo dos", []), ("verás si", []), ("elegiste bien.", ["bien."]), ("Nos vemos en otro", []), ("mundo hipotético", ["hipotético"])],
]
RK = 1
DURS[0] += 0.3; DURS[1] += 0.8; DURS[4] += 0.3; DURS[15] += 0.4; DURS[17] += 0.3; DURS[20] += 0.3; DURS[22] += 0.4; DURS[24] += 0.8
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

SEG = [("VIDEOJUEGO", (120, 60, 200)), ("NÁUFRAGO", (30, 120, 200))] * 4
SEG_ENC = 0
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
    return 3 if T < STARTS[17] + tl(17, 0.75) else 2
def monedas(T):
    return 0 if T < STARTS[10] + tl(10, 0.8) else 1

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
    d.text((1026, 288), "NIVEL 1-1", font=f, fill=(170, 240, 60), anchor="rm")

def badge(img, T):
    d = ImageDraw.Draw(img)
    f = font(36)
    d.rounded_rectangle([36, 110, 36 + f.getlength("LA RULETA DE NICO") + 44, 170], radius=16, fill=(230, 40, 50), outline=INK, width=5)
    d.text((58, 140), "LA RULETA DE NICO", font=f, fill=(255, 255, 255), anchor="lm")
    txt = "CAPÍTULO 1/3"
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

# ------------------------------------------------------------ planos
@shot
def s01(t, D, T):    # gancho: Nico en el mundo de píxeles, 3 corazones
    u = t / D
    cam = Cam(540, lerp(1200, 1260, ease(u)), lerp(1.0, 1.15, ease(u)))
    dr = D_(cam); mundo(dr, t, hor=1500)
    nico(dr, 560, 1560, 0.66, t, traje=GM, arms=(160, 20), elbows=(10, 0), expr="shock", look=(0, -0.6))
    f = tinta(dr); img = acabado(f, T)
    if u > 0.55: burst(img, "¿GAME OVER?", 540, 1380, 110, t - 0.55 * D, col=(255, 90, 90), ang=-6)
    return img, 0, True

@shot
def s02(t, D, T):    # la ruleta elige: VIDEOJUEGO
    stop = T > STARTS[RK] + tl(RK, 0.85)
    rev = t > tl(RK, T_REVEL)
    cam = Cam(540, 1000, lerp(1.0, 1.12, ease(t / D)))
    dr = D_(cam); escenario_ruleta(dr, t); ruleta(dr, 540, 1080, 300, ang_ruleta(T), t, glow_seg=SEG_ENC if stop else None)
    f = tinta(dr)
    for x in (300, 780): add_cono(f, x, -50, 1700, 60, 520, (255, 236, 180), 0.3)
    if stop: add_glow(f, 540, 760, 260, (170, 120, 255), 0.55)
    img = acabado(f, T)
    if t < tl(RK, 0.3):
        for x, n, a in ((280, "1", "VIDEOJUEGO"), (800, "2", "NÁUFRAGO")):
            d = ImageDraw.Draw(img)
            d.ellipse([x - 60, 1420, x + 60, 1540], fill=(255, 255, 255), outline=INK, width=8); d.text((x, 1480), n, font=font(90), fill=INK, anchor="mm")
    if rev:
        k = eob((t - tl(RK, T_REVEL)) / 0.3); d = ImageDraw.Draw(img)
        d.polygon([(0, 1330), (W, 1280), (W, 1560), (0, 1610)], fill=(120, 60, 200), outline=INK, width=10)
        d.text((540, 1440), "¡VIDEOJUEGO!", font=font(int(110 * k) + 1), fill=(170, 240, 60), anchor="mm", stroke_width=10, stroke_fill=INK)
    return img, (2 * math.sin(T * 40) if not stop else 6 * math.exp(-(t - tl(RK, 0.85)) * 5)), False

@shot
def s03(t, D, T):    # 11 p. m.: Nico juega en su cuarto; la tele empieza a brillar
    u = t / D
    cam = Cam(lerp(620, 560, ease(u)), 1150, lerp(1.0, 1.1, ease(u)))
    dr = D_(cam); cuarto_noche(dr, t, 1500)
    tele(dr, 300, 1200, 0.9, t, glow=clamp((u - 0.55) / 0.4) * 0.5)
    r = nico(dr, 760, 1950, 0.6, t, traje=SU, arms=(70, 70), elbows=(-60, -60), expr="happy", look=(-0.8, -0.1))
    control(dr, ((r["hands"][0][0] + r["hands"][1][0]) / 2, (r["hands"][0][1] + r["hands"][1][1]) / 2), 0.6)
    f = tinta(dr); f = noche(f, 0.7); add_glow(f, *cam.p(300, 1200), 420, (120, 150, 255), 0.35 + 0.4 * clamp((u - 0.55) / 0.4)); img = acabado(f, T)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([700, 560, 1020, 650], radius=18, fill=(30, 36, 70), outline=INK, width=5)
    d.text((860, 605), "11:00 P. M.", font=font(44), fill=(150, 236, 255), anchor="mm")
    return img, 0, False

@shot
def s04(t, D, T):    # Nico: ¿qué le pasa a la tele? (primer plano, luz morada)
    cam = Cam(540, 1080, 1.75)
    dr = D_(cam, bg=(50, 40, 90))
    nico(dr, 540, 1660, 0.62, t, traje=SU, arms=(30, 30), elbows=(20, 20), expr="worried", mouth=boca(3, t), look=(-0.7, 0))
    f = tinta(dr); add_glow(f, 80, 1000, 600, (190, 120, 255), 0.5 + 0.1 * math.sin(t * 9)); img = acabado(f, T)
    if t > tl(3, 0.5): burst(img, "¿¡EH!?", 760, 520, 120, t - tl(3, 0.5), col=(200, 160, 255), ang=6)
    return img, 0, False

@shot
def s05(t, D, T):    # el portal de la tele lo jala → cae al mundo de píxeles vestido de héroe
    u = t / D
    if u < 0.45:
        k = u / 0.45
        cam = Cam(500, 1200, 1.0 + 0.3 * k)
        dr = D_(cam); cuarto_noche(dr, t, 1500)
        tele(dr, 300, 1200, 0.9, t, glow=1.0)
        portal(dr, 300, 1200, 260, t, 1.0)
        x = lerp(760, 360, ease(k)); y = lerp(1950, 1400, ease(k))
        nico(dr, x, y, 0.6 * (1 - 0.6 * ease(k)), t, traje=SU, arms=(160, 150), elbows=(0, 0), expr="shock", look=(-1, 0), squash=1 - 0.3 * k)
        f = tinta(dr); f = noche(f, 0.75); add_glow(f, *cam.p(300, 1200), 500, (190, 120, 255), 0.6); img = acabado(f, T)
        lineas_vel(img, t, dirx=-1, n=18, col=(200, 170, 255))
        burst(img, "¡FSHHHH!", 600, 560, 110, t, col=(200, 160, 255), ang=-6)
        if u > 0.38: img = Image.fromarray(np.clip(np.asarray(img).astype(np.float32) + 255 * (u - 0.38) / 0.07, 0, 255).astype(np.uint8))
        return img, 3, False
    k = (u - 0.45) / 0.55
    cam = Cam(540, 1200, 1.0)
    dr = D_(cam); mundo(dr, t, hor=1500)
    y = lerp(200, 1500, ease(clamp(k / 0.45)))
    sq = 1.0 if k < 0.45 else 1 - 0.25 * math.exp(-(k - 0.45) * 10)
    nico(dr, 560, y, 0.8, t, traje=GM, arms=(150, 150) if k < 0.45 else (120, 40), elbows=(0, 0), expr="shock" if k < 0.45 else "happy", look=(0, 0.3), squash=sq)
    f = tinta(dr); img = acabado(f, T)
    if k > 0.45: burst(img, "¡PLOP!", 540, 620, 120, (k - 0.45) * D * 0.55, col=(255, 222, 40), ang=-6)
    return img, (5 * math.exp(-(k - 0.45) * 12) if k > 0.45 else 0), True

@shot
def s06(t, D, T):    # Nico: ¡estoy dentro del juego! ¡audífonos de gamer!
    cam = Cam(540, 1080, 1.7)
    dr = D_(cam, bg=SKY); nube(dr, 200, 700, 1.0); nube(dr, 900, 520, 0.8)
    nico(dr, 540, 1660, 0.62, t, traje=GM, arms=(165, 165) if t < tl(5, 0.6) else (170, 40), elbows=(0, 20), expr="happy", mouth=boca(5, t), look=(0.2, -0.3))
    f = tinta(dr); img = acabado(f, T)
    if t > tl(5, 0.65): burst(img, "¡GAMER!", 760, 560, 120, t - tl(5, 0.65), col=TURQ, ang=6)
    return img, 0, True

@shot
def s07(t, D, T):    # aparece Bit: ¡hola, viajero! (y se repite)
    u = t / D
    cam = Cam(540, 1150, 1.05)
    dr = D_(cam); mundo(dr, t, hor=1550, bloques=False)
    k = eob(clamp(u / 0.2))
    rep = t > tl(6, 0.48)
    bit(dr, 700, 1000, 0.95 * k + 0.01, t, mouth=boca(6, t), expr="shock" if t > tl(6, 0.75) else "happy", look=(-0.6, 0.2), glitch=1.0 if tl(6, 0.48) < t < tl(6, 0.72) else 0.0)
    nico(dr, 300, 1700, 0.55, t, traje=GM, arms=(30, 30), elbows=(10, 10), expr="shock" if u < 0.3 else "happy", look=(0.8, -0.4))
    f = tinta(dr); img = acabado(f, T)
    if t > 0.2: tarjeta_nombre(img, t - 0.2, "BIT", "TU GUÍA · NPC", col=(110, 180, 30))
    if rep and t < tl(6, 0.75): burst(img, "*ERROR*", 700, 720, 90, t - tl(6, 0.48), col=(255, 90, 90), ang=8)
    return img, (3 if rep and t < tl(6, 0.72) else 0), True

@shot
def s08(t, D, T):    # tres vidas… game over = para siempre
    u = t / D
    cam = Cam(540, 1100, 1.4)
    dr = D_(cam, bg=(30, 30, 50)); bit(dr, 540, 1250, 1.1, t, mouth=boca(7, t), expr="happy" if u < 0.55 else "shock", look=(0, 0))
    f = tinta(dr); img = acabado(f, T)
    d = ImageDraw.Draw(img)
    if t > tl(7, 0.1):
        for k in range(3):
            if t > tl(7, 0.1 + 0.08 * k): corazon(d, 230 + k * 220, 560, 18)
    if u > 0.6:
        kk = eob((u - 0.6) * D / 0.3)
        d.rectangle([0, 1420, W, 1560], fill=(14, 10, 20))
        d.text((540, 1490), "GAME OVER", font=font(int(120 * kk) + 1), fill=(236, 40, 60), anchor="mm", stroke_width=8, stroke_fill=(255, 255, 255))
    return img, 0, True

@shot
def s09(t, D, T):    # Nico: ¿para siempre? ¿cómo salgo?
    cam = Cam(540, 1080, 1.75)
    dr = D_(cam, bg=(70, 110, 200))
    nico(dr, 540 + math.sin(t * 25) * 4, 1660, 0.62, t, traje=GM, arms=(40, 40), elbows=(60, 60), expr="nervous", mouth=boca(8, t), look=(0.5, -0.2), sweat=True)
    f = tinta(dr); img = acabado(f, T)
    if t > tl(8, 0.3): burst(img, "¿¡PARA SIEMPRE!?", 540, 520, 100, t - tl(8, 0.3), col=(255, 255, 255), ang=-5)
    return img, 0, True

@shot
def s10(t, D, T):    # la salida: el castillo al final del nivel 3 (mapa)
    u = t / D
    cam = Cam(lerp(540, 760, ease(u)), 1150, lerp(1.0, 0.9, ease(u)))
    dr = D_(cam); mundo(dr, t, hor=1500, bloques=False, castle=False)
    castillo(dr, 1250, 1500, 1.0)
    bit(dr, 420, 1050, 0.8, t, mouth=boca(9, t), expr="happy", look=(1, 0))
    for k, x in enumerate((300, 700, 1100)):
        dr.ell(x, 1620, 50, 30, (255, 214, 40) if k == 0 else (255, 255, 255))
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    for k, x in enumerate((300, 700, 1100)):
        X, Y = cam.p(x, 1700)
        if 0 < X < W: d.text((X, Y), f"NIVEL {k + 1}", font=font(46), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=INK)
    X, Y = cam.p(1250, 900)
    if u > 0.5 and X < W - 60: burst(img, "¡SALIDA!", min(W - 230, X), Y, 90, t - 0.5 * D, col=(170, 240, 60), ang=-6)
    return img, 0, True

@shot
def s11(t, D, T):    # nivel 1: salta de bloque en bloque y le pega al bloque brillante → moneda
    u = t / D
    cam = Cam(lerp(420, 640, ease(u)), 1150, 1.0)
    dr = D_(cam); mundo(dr, t, hor=1600, bloques=False)
    for k, x in enumerate((100, 380, 660, 940)): bloque(dr, x, 1350 - k * 0 - (k % 2) * 120, 1.2, t=t)
    bloque(dr, 820, 760, 1.2, brillo=True, t=t)
    hit = u > 0.78
    if u < 0.55:
        j = (u / 0.55) * 3; seg_ = int(j); fr = j - seg_
        xs = [100, 380, 660, 820]; ys = [1278, 1158, 1278, 1278]
        x = lerp(xs[seg_], xs[seg_ + 1], fr); y = lerp(ys[seg_], ys[seg_ + 1], fr) - 260 * math.sin(math.pi * fr)
        x = x; yb = y
    else:
        k = clamp((u - 0.55) / 0.23); x = 820; yb = 1278 - 400 * math.sin(math.pi * 0.5 * k) if not hit else 1278 - 400 * (1 - clamp((u - 0.78) / 0.15))
    nico(dr, x, yb, 0.42, t, traje=GM, arms=(170, 30) if u > 0.55 else (140, 140), elbows=(0, 0), expr="happy", look=(0, -1) if u > 0.55 else (1, 0))
    if hit: moneda(dr, 820, 760 - 200 * ease(clamp((u - 0.78) / 0.12)), t)
    f = tinta(dr); img = acabado(f, T)
    if u < 0.3:
        k = eob(t / 0.3); d = ImageDraw.Draw(img)
        d.rectangle([0, 520, W, 680], fill=(14, 20, 18)); d.text((540, 600), "NIVEL 1", font=font(int(110 * k) + 1), fill=(170, 240, 60), anchor="mm", stroke_width=6, stroke_fill=INK)
    if hit: burst(img, "¡CLING!", 540, 560, 120, t - 0.78 * D, col=(255, 214, 40), ang=-6)
    return img, (4 * math.exp(-(t - 0.78 * D) * 10) if hit else 0), True

@shot
def s12(t, D, T):    # ¡una moneda! facilísimo (presumido)
    cam = Cam(540, 1080, 1.75)
    dr = D_(cam, bg=SKY); nube(dr, 900, 600, 1.0)
    r = nico(dr, 540, 1660, 0.62, t, traje=GM, arms=(160, 20), elbows=(-10, 0), expr="smug" if t > tl(11, 0.4) else "happy", mouth=boca(11, t), look=(0.6, -0.4))
    hx, hy = r["hands"][1]
    moneda(dr, hx, hy - 90, t, 1.2)
    f = tinta(dr); img = acabado(f, T)
    if t > tl(11, 0.45): burst(img, "¡FACILÍSIMO!", 540, 520, 100, t - tl(11, 0.45), col=(255, 214, 40), ang=-5)
    return img, 0, True

@shot
def s13(t, D, T):    # el puente sobre la lava… y GLUP, slime gigante
    u = t / D
    cam = Cam(lerp(300, 620, ease(clamp(u / 0.5))), 1150, lerp(1.0, 0.95, u))
    dr = D_(cam, bg=SKY); mundo(dr, t, hor=1250, bloques=False)
    lava(dr, 1500, t); puente(dr, 200, 1500, 1450)
    dr.rrect(-2000, 1450, 230, 3000, 0, BRICK)
    rise = ease(clamp((u - 0.35) / 0.35))
    slime(dr, 980, 1450, 1.3 * rise + 0.01, t, expr="angry", look=(-0.6, 0), squash=1 + 0.3 * (1 - rise))
    nico(dr, 430, 1450, 0.42, t, traje=GM, arms=(30, 30), elbows=(10, 10), expr="shock" if u > 0.5 else "happy", look=(1, -0.2))
    f = tinta(dr); add_glow(f, 540, 1800, 500, (255, 120, 40), 0.3); img = acabado(f, T)
    if u > 0.55: tarjeta_nombre(img, t - 0.55 * D, "GLUP", "SLIME GUARDIÁN", col=(50, 150, 64))
    return img, (3 * math.sin(T * 30) if 0.35 < u < 0.7 else 0), True

@shot
def s14(t, D, T):    # Glup: ¡nadie cruza mi puente!
    cam = Cam(540, 1120, 1.0)
    dr = D_(cam, bg=(255, 150, 70)); lava(dr, 1700, t)
    slime(dr, 540, 1760, 1.7, t, mouth=boca(13, t), expr="angry", look=(0, 0.3), squash=1 + 0.15 * boca(13, t))
    f = tinta(dr); img = acabado(f, T)
    if t > tl(13, 0.1): burst(img, "¡GLUB!", 780, 520, 130, t - tl(13, 0.1), col=SL_L, ang=7)
    return img, 3 * boca(13, t), True

@shot
def s15(t, D, T):    # Nico heroico con su espada de madera
    cam = Cam(540, 1080, 1.6)
    dr = D_(cam, bg=(255, 190, 90))
    for k in range(14):
        a = k * math.pi / 7 + t * 0.4
        dr.poly([(540, 1000), (540 + math.cos(a) * 2000, 1000 + math.sin(a) * 2000), (540 + math.cos(a + 0.2) * 2000, 1000 + math.sin(a + 0.2) * 2000)], (255, 210, 120), nolin=True)
    r = nico(dr, 540, 1660, 0.62, t, traje=GM, arms=(20, 125), elbows=(10, 0), expr="smug", mouth=boca(14, t), look=(-0.2, -0.3))
    espada(dr, r["hands"][1], -55, 0.62)
    f = tinta(dr); img = acabado(f, T)
    if t > tl(14, 0.5): burst(img, "¡ESPADA!", 360, 560, 110, t - tl(14, 0.5), col=(255, 255, 255), ang=-6)
    return img, 0, True

def slimes_n(T):
    k = 15; t = T - STARTS[k]
    if t < tl(k, 0.18): return 1
    if t < tl(k, 0.62): return 2
    if t < tl(k, 0.85): return 4
    return 8

@shot
def s16(t, D, T):    # lo golpea → 2 → 4 → 8
    n = slimes_n(T)
    cam = Cam(620, 1200, 1.0)
    dr = D_(cam, bg=SKY); mundo(dr, t, hor=1250, bloques=False); lava(dr, 1500, t); puente(dr, -200, 1600, 1450)
    sc = {1: 1.1, 2: 0.7, 4: 0.48, 8: 0.32}[n]
    pos = {1: [(900, 0)], 2: [(720, 0), (1080, 0)], 4: [(620, 0), (820, 0), (1020, 0), (1220, 0)],
           8: [(560, 0), (700, 0), (840, 0), (980, 0), (1120, 0), (1260, 0), (840, -230), (1120, -230)]}[n]
    for k, (x, dy) in enumerate(pos):
        slime(dr, x, 1450 + dy, sc, t, expr="smug" if n > 1 else "angry", look=(-0.5, 0), ph=k * 1.3)
    swing = (t * 3) % 1
    r = nico(dr, 280, 1450, 0.5, t, traje=GM, arms=(20, 60 + 110 * (1 - swing)), elbows=(10, 0), expr="angry" if n < 4 else "shock", look=(1, 0))
    espada(dr, r["hands"][1], -100 + 140 * (1 - swing), 0.5)
    f = tinta(dr); img = acabado(f, T)
    lab = {1: "¡ZAS!", 2: "×2", 4: "×4", 8: "×8"}[n]
    burst(img, lab, 760, 600, 150, (t % 1.2), col=(255, 214, 40) if n < 8 else (255, 90, 90), ang=-6)
    return img, (4 if swing < 0.15 else 0), True

@shot
def s17(t, D, T):    # coro de slimes: ¡gracias por los hermanitos!
    cam = Cam(540, 1150, 1.0)
    dr = D_(cam, bg=(255, 160, 80)); lava(dr, 1750, t)
    for k, (x, y, s) in enumerate(((180, 1500, 0.4), (900, 1500, 0.4), (330, 1720, 0.45), (760, 1720, 0.45), (110, 1900, 0.4), (980, 1900, 0.4), (360, 2000, 0.4))):
        slime(dr, x, y, s, t, expr="smug", look=(0.3 if x < 540 else -0.3, 0.2), ph=k)
    slime(dr, 545, 1900, 0.95, t, mouth=boca(16, t), expr="smug", look=(0, 0.3), corona=True)
    f = tinta(dr); img = acabado(f, T)
    if t > tl(16, 0.5): burst(img, "¡HERMANITOS!", 540, 520, 100, t - tl(16, 0.5), col=SL_L, ang=-5)
    return img, 0, True

@shot
def s18(t, D, T):    # los 8 saltan encima → pierde una vida
    u = t / D
    cam = Cam(540, 1250, 1.05)
    dr = D_(cam, bg=SKY); mundo(dr, t, hor=1250, bloques=False); puente(dr, -200, 1600, 1500); lava(dr, 1550, t)
    hitk = clamp((u - 0.3) / 0.35)
    if hitk < 1:
        nico(dr, 540, 1500, 0.5, t, traje=GM, arms=(160, 160), elbows=(0, 0), expr="shock", look=(0, -1), squash=1 - 0.3 * hitk)
    for k in range(8):
        a = k / 8 * 2 * math.pi
        x0, y0 = 540 + math.cos(a) * 520, 900 + math.sin(a) * 200
        x = lerp(x0, 540 + (k - 3.5) * 40, ease(hitk)); y = lerp(y0, 1500 - k * 30, ease(hitk)) - 250 * math.sin(math.pi * hitk)
        slime(dr, x, y, 0.3, t, expr="smug", ph=k)
    f = tinta(dr)
    if 0.65 < u < 0.8: f = np.clip(f * np.array([1.4, 0.6, 0.6], np.float32) + np.array([60, 0, 0], np.float32), 0, 255)
    img = acabado(f, T)
    if u > 0.62: burst(img, "¡PLAF!", 540, 620, 140, t - 0.62 * D, col=(255, 222, 40), ang=-6)
    if u > 0.72:
        d = ImageDraw.Draw(img); kk = eob((u - 0.72) * D / 0.3)
        corazon(d, 380, 800, int(12 * kk) + 1, lleno=False)
        d.text((720, 860), "-1", font=font(int(140 * kk) + 1), fill=(236, 40, 60), anchor="mm", stroke_width=10, stroke_fill=INK)
    return img, (8 * math.exp(-(t - 0.65 * D) * 6) if u > 0.65 else 0), True

@shot
def s19(t, D, T):    # Bit: regla número uno
    cam = Cam(540, 1100, 1.35)
    dr = D_(cam, bg=(40, 50, 80)); bit(dr, 700, 1150, 1.0, t, mouth=boca(18, t), expr="happy", look=(-0.6, 0))
    dr.rrect(140, 950, 470, 1380, 20, (230, 60, 60), shade=True)   # manual
    dr.rrect(170, 980, 440, 1350, 10, (250, 246, 230))
    dr.text(305, 1060, "MANUAL", 52, (60, 30, 30))
    slime(dr, 305, 1260, 0.18, t, expr="smug")
    dr.text(380, 1180, "×2", 50, (200, 30, 40))
    f = tinta(dr); img = acabado(f, T)
    if t > tl(18, 0.2):
        d = ImageDraw.Draw(img); k = eob((t - tl(18, 0.2)) / 0.3)
        d.polygon([(0, 500), (W, 460), (W, 620), (0, 660)], fill=(170, 240, 60), outline=INK, width=8)
        d.text((540, 560), "REGLA Nº 1", font=font(int(90 * k) + 1), fill=INK, anchor="mm")
    return img, 0, True

@shot
def s20(t, D, T):    # Nico: ¿y me lo dices AHORA?
    cam = Cam(540, 1080, 1.85)
    dr = D_(cam, bg=(230, 70, 70))
    nico(dr, 540 + math.sin(t * 30) * 6, 1660, 0.62, t, traje=GM, arms=(160, 160), elbows=(-40, -40), expr="angry", mouth=boca(19, t), look=(0, 0))
    f = tinta(dr); img = acabado(f, T)
    burst(img, "¿¡AHORA!?", 540, 520, 140, t - 0.1, col=(255, 222, 40), ang=-7)
    return img, 3, True

@shot
def s21(t, D, T):    # DATO REAL: primera consola casera 1972, sin sonido
    cam = Cam(540, 1050, 1.0)
    dr = D_(cam, bg=(16, 22, 40))
    dr.rrect(240, 1100, 840, 1300, 20, (30, 28, 30), shade=True)        # consola retro genérica (caja negra con tapa clara)
    dr.rrect(240, 1100, 840, 1170, 20, (236, 230, 216))
    for x in (140, 940):                                                # controles de caja
        dr.rrect(x - 80, 1280, x + 80, 1440, 14, (236, 230, 216), shade=True)
        dr.ell(x - 30, 1330, 22, 22, (200, 60, 50)); dr.ell(x + 30, 1390, 22, 22, (30, 28, 30))
        dr.line([(x, 1280), (x + (300 if x < 540 else -300) * 0.3, 1200)], (30, 28, 30), 8)
    dr.rrect(330, 760, 750, 1020, 30, (250, 250, 250), shade=True)     # calendario
    dr.rrect(330, 760, 750, 850, 30, (230, 40, 50)); dr.rrect(330, 820, 750, 850, 0, (230, 40, 50), nolin=True)
    f = tinta(dr); add_glow(f, 540, 1200, 380, (120, 220, 255), 0.25); img = acabado(f, T); d = ImageDraw.Draw(img)
    d.polygon([(0, 290), (W, 240), (W, 400), (0, 450)], fill=(255, 214, 10), outline=INK, width=8)
    d.text((540, 345), "DATO REAL", font=font(76), fill=INK, anchor="mm")
    if t > tl(20, 0.15):
        d.rounded_rectangle([140, 520, 940, 640], radius=26, fill=(255, 255, 255), outline=INK, width=6)
        d.text((540, 580), "1.ª CONSOLA PARA LA CASA", font=font(48), fill=INK, anchor="mm")
    if t > tl(20, 0.55):
        k = eob((t - tl(20, 0.55)) / 0.3)
        d.text((540, 925), "1972", font=font(int(120 * k) + 1), fill=INK, anchor="mm")
    if t > tl(20, 0.8):
        burst(img, "SIN SONIDO 🔇".replace(" 🔇", ""), 540, 1560, 100, t - tl(20, 0.8), col=(255, 120, 120), ang=-5)
    return img, 0, False

@shot
def s22(t, D, T):    # dos vidas, ocho slimes, dos caminos
    u = t / D
    cam = Cam(540, 1250, lerp(0.8, 0.85, u))
    dr = D_(cam, bg=SKY); mundo(dr, t, hor=1150, bloques=False); lava(dr, 1500, t)
    plataformas(dr, -150, 1350, t)
    cueva(dr, 1150, 1500, 0.8, t)
    dr.rrect(-2000, 1500, 3200, 1560, 0, GRASS); dr.rrect(-2000, 1560, 3200, 3000, 0, BRICK)
    nico(dr, 560, 1500, 0.45, t, traje=GM, arms=(30, 30), elbows=(10, 10), expr="nervous", look=(-0.6 if (t % 2) < 1 else 0.6, -0.2), sweat=True)
    for k in range(8): slime(dr, 700 + k * 40, 1500 + (k % 2) * 40, 0.2, t, expr="smug", ph=k)
    f = tinta(dr); add_glow(f, 300, 1700, 400, (255, 120, 40), 0.3); img = acabado(f, T)
    return img, 0, True

@shot
def s23(t, D, T):    # dilema: 1 plataformas sobre la lava / 2 cueva NO ENTRAR (pantalla dividida)
    o2 = t > tl(22, 0.48)
    cam = Cam(540, 1150, 1.0)
    dr = D_(cam, bg=SKY)
    dr.rrect(-100, -100, 540, 2100, 0, (255, 150, 70)); lava(dr, 1500, t, -100, 540); plataformas(dr, 40, 1350, t)
    nico(dr, 120, 1280, 0.3, t, traje=GM, arms=(120, 40), elbows=(0, 0), expr="nervous", look=(1, -0.5))
    dr.rrect(540, -100, 1180, 2100, 0, (60, 60, 80) if o2 else (40, 40, 56)); cueva(dr, 820, 1520, 0.6, t)
    dr.rrect(530, -100, 550, 2100, 0, (255, 255, 255))
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    for x, n, lab, ok in ((270, "1", "PLATAFORMAS", True), (810, "2", "CUEVA SECRETA", o2)):
        if not ok: continue
        d.ellipse([x - 80, 560, x + 80, 720], fill=(255, 214, 10), outline=INK, width=10)
        d.text((x, 640), n, font=font(120), fill=INK, anchor="mm")
        d.text((x, 790), lab, font=font(48), fill=(255, 255, 255), anchor="mm", stroke_width=7, stroke_fill=INK)
    return img, 0, True

@shot
def s24(t, D, T):    # Nico a cámara: ¡ayúdenme!
    cam = Cam(540, 1080, 1.75)
    dr = D_(cam, bg=(110, 70, 200))
    nico(dr, 540, 1660, 0.62, t, traje=GM, arms=(100, 100), elbows=(-50, -50), expr="worried", mouth=boca(23, t), look=(0, 0), sweat=True)
    f = tinta(dr); img = acabado(f, T)
    if t > tl(23, 0.4): burst(img, "¡AYÚDENME!", 540, 520, 120, t - tl(23, 0.4), col=(255, 255, 255), ang=-6)
    return img, 0, True

@shot
def s25(t, D, T):    # COMENTA 1 o 2 + portal + capítulo 2 mañana
    cam = Cam(540, 1100, 1.15)
    dr = D_(cam, bg=(30, 40, 30))
    for k in range(-12, 13): dr.line([(540 + k * 90, -200), (540 + k * 90, 2400)], (40, 110, 60), 4, nolin=True)
    for k in range(-2, 26): dr.line([(-200, k * 90 + (t * 60) % 90), (1300, k * 90 + (t * 60) % 90)], (40, 110, 60), 4, nolin=True)
    o = ease((t - D + 1.5) / 0.6)
    portal(dr, 540, 1150, 340, t, o)
    if t < D - 0.5:
        nico(dr, 470, 1900, 0.72, t, traje=GM, arms=(100, 170), elbows=(-20, 0), expr="happy", mouth=0)
        bit(dr, 860, 1300, 0.45, t, expr="happy", look=(-0.5, 0))
    f = tinta(dr); add_glow(f, *cam.p(540, 1150), 450, (150, 120, 255), 0.5 * o); img = acabado(f, T)
    d = ImageDraw.Draw(img)
    for k, (x, n, lab) in enumerate(((330, "1", "PLATAFORMAS"), (750, "2", "CUEVA"))):
        p = 1 + 0.08 * math.sin(t * 8 + k * 3); r = 95 * p
        d.ellipse([x - r, 470 - r, x + r, 470 + r], fill=(255, 214, 10), outline=INK, width=10)
        d.text((x, 470), n, font=font(130 * p), fill=INK, anchor="mm")
        d.text((x, 610), lab, font=font(46), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=INK)
    d.text((540, 730), "COMENTA", font=font(84), fill=(255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=INK)
    if t > D - 2.8:
        d.rounded_rectangle([130, 810, 950, 950], radius=36, fill=(170, 240, 60), outline=INK, width=8)
        d.text((540, 860), "CAPÍTULO 2", font=font(62), fill=INK, anchor="mm")
        d.text((540, 918), "MAÑANA · 6 P. M.", font=font(44), fill=(200, 40, 50), anchor="mm")
    return img, 0, False
assert len(SHOTS) == len(VOZ), (len(SHOTS), len(VOZ))

# ------------------------------------------------------------ cuadro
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
    # gancho
    chip(S_[0], S_[1], 0.8, dark=True)
    # ruleta
    t0 = S_[RK] + tl(RK, 0.35); t1 = S_[RK] + tl(RK, 0.85)
    xr = seg(t1 - t0); add(t0, 0.06 * bp(150, 600)[:len(xr)] * (0.6 + 0.4 * np.sin(2 * np.pi * 18 * xr)))
    prev = int(ang_ruleta(t0) / 22.5)
    for k in range(int((t1 - t0) * FPS) + 2):
        T = t0 + k / FPS; a = ang_ruleta(T)
        if int(a / 22.5) != prev:
            prev = int(a / 22.5); xc = seg(0.03); add(T, 0.25 * np.exp(-xc * 200) * np.sin(2 * np.pi * 2500 * xc))
    dron(S_[RK], S_[RK + 1], 0.06)
    tr = S_[RK] + tl(RK, T_REVEL); golpe(tr, 0.45); coin(tr + 0.1, 0.12)
    # cuarto de noche + portal
    piano_noche(S_[2], S_[4] + DURS[4] * 0.45, 0.8)
    x = seg(DURS[3] + DURS[4] * 0.45); add(S_[2] + DURS[2] * 0.6, 0.05 * np.sin(2 * np.pi * 220 * x) * np.clip(x / 2, 0, 1))   # zumbido de la tele
    zuup(S_[4] + 0.05, DURS[4] * 0.42, 0.25, down=False)
    xp = seg(1.0); add(S_[4] + DURS[4] * 0.4, 0.2 * wh[:len(xp)] * np.exp(-xp * 3))
    plop(S_[4] + DURS[4] * (0.45 + 0.55 * 0.45), 0.3); golpe(S_[4] + DURS[4] * (0.45 + 0.55 * 0.45), 0.3)
    # mundo del juego
    chip(S_[4] + DURS[4] * 0.5, S_[13], 0.9)
    for k in range(6):   # glitch de Bit
        xs = seg(0.05); add(S_[6] + tl(6, 0.48) + k * 0.07, 0.04 * sq(hz(90 - k * 5), xs))
    x = seg(1.2); add(S_[7] + DURS[7] * 0.6, 0.06 * sq(hz(55), x) * np.exp(-x * 2))   # game over grave
    for k in range(3): salto(S_[10] + DURS[10] * (0.1 + 0.18 * k))
    salto(S_[10] + DURS[10] * 0.6); coin(S_[10] + DURS[10] * 0.78)
    coin(S_[11] + 0.05, 0.06)
    # slime y peligro
    chip(S_[12], S_[20], 0.75, dark=True)
    golpe(S_[12] + DURS[12] * 0.4, 0.35); plop(S_[13] + 0.1, 0.25)
    for frac in (0.18, 0.62, 0.85): plop(S_[15] + tl(15, frac), 0.25); golpe(S_[15] + tl(15, frac), 0.2)
    for k in range(5): plop(S_[16] + 0.2 + k * 0.25, 0.12)
    golpe(S_[17] + DURS[17] * 0.65, 0.5); herida(S_[17] + DURS[17] * 0.7)
    # dato + dilema
    piano_noche(S_[20], S_[21], 0.6)
    dron(S_[21], S_[24], 0.07); chip(S_[21], S_[24], 0.55, dark=True)
    chip(S_[24], TOTAL, 0.8)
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
