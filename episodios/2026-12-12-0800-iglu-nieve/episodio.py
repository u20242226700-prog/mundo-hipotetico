#!/usr/bin/env python3
"""¿Por qué los iglús son de NIEVE y no de hielo? (formato "¿Por qué…?" de días pares, 2026-12-12 08:00)
Estilo vector + cómic (motor/vc.py v2). Polo Norte. Nico con traje POLAR (nuevo: parka roja, bufanda y gorro turquesa).
Rival: Barón Cubito (cabeza de cubo de hielo, casa de hielo transparente de techo plano). Jueza: Doña Polar (osa polar).
Datos: la nieve es hasta ~95 % aire atrapado → aísla; la cúpula reparte el peso (un iglú bien hecho aguanta a una
persona parada encima); la entrada hundida atrapa el aire frío; adentro puede estar ~40 °C más caliente que afuera
(Mental Floss "How Igloos Stay Warm"; ScienceABC "How Does An Igloo Keep You Warm?")."""
import math, os, sys, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "motor"))
from vc import *

FPS = 30
OUT = sys.argv[1] if len(sys.argv) > 1 else "video.mp4"
VOZ_DIR = os.path.join(HERE, "voz")
VOZ_F = sorted(f for f in os.listdir(VOZ_DIR) if f.endswith("_f.wav"))
VOZ = [wavfile.read(f"{VOZ_DIR}/{f}")[1].astype(np.float32) / 32768 for f in VOZ_F]
SR = 44100; LEAD = 0.1
SPK = [f.split("_")[1] for f in VOZ_F]
SPKN = {"C": ("BARÓN CUBITO", (70, 130, 190)), "P": ("DOÑA POLAR", (200, 60, 80)), "N": ("NICO", (40, 186, 204))}
DURS = [len(v) / SR + LEAD + 0.15 for v in VOZ]
DURS[0] += 0.4; DURS[1] += 1.0; DURS[9] += 0.5; DURS[17] += 0.3; DURS[18] += 0.6
CHUNKS = [
    [("¿Por qué", []), ("los iglús", ["iglús"]), ("son de nieve…", ["nieve…"]), ("y no de hielo,", ["hielo,"]), ("que es mucho", []), ("más duro?", ["duro?"])],
    [("Nico cruza", []), ("el portal", ["portal"]), ("y aterriza", []), ("en el Polo Norte.", ["Norte."]), ("El concurso:", []), ("quien aguante", []), ("la gran ventisca,", ["ventisca,"]), ("gana", ["gana"])],
    [("¡Soy el", []), ("Barón Cubito!", ["Cubito!"]), ("Mi casa", []), ("será de hielo", ["hielo"]), ("transparente,", []), ("cuadrada…", []), ("¡y perfecta!", ["perfecta!"])],
    [("Uno.", ["Uno."]), ("Nico hace", []), ("algo rarísimo:", ["rarísimo:"]), ("en vez de hielo,", []), ("corta bloques", []), ("de nieve blandita…", ["nieve"]), ("y los pone", []), ("en círculo", ["círculo"])],
    [("¿Nieve?", ["¿Nieve?"]), ("¡Eso no es", []), ("una casa,", []), ("es un helado", ["helado"]), ("derretido!", []), ("¡Ja, ja!", [])],
    [("La casa", []), ("de cristal brilla,", ["brilla,"]), ("todos se toman", []), ("fotos con", []), ("el Barón…", []), ("y Nico", []), ("se queda solo", ["solo"]), ("con su montón", []), ("de nieve", [])],
    [("Tranquilos.", ["Tranquilos."]), ("Esperen a que", []), ("llegue", []), ("la ventisca", ["ventisca"])],
    [("Soy Doña Polar,", ["Polar,"]), ("la jueza.", []), ("Esta noche", []), ("hará cuarenta", ["cuarenta"]), ("grados bajo cero.", ["cero."]), ("¡Que nadie", []), ("se congele!", ["congele!"])],
    [("Dos.", ["Dos."]), ("Llega la ventisca,", ["ventisca,"]), ("y cae nieve,", []), ("y más nieve,", ["más"]), ("sobre los techos", ["techos"])],
    [("El techo plano", ["plano"]), ("del Barón", []), ("se dobla", ["dobla"]), ("con el peso…", ["peso…"]), ("y ¡crac!,", ["¡crac!,"]), ("se le cae encima", [])],
    [("¡Mi techo!", ["techo!"]), ("¡Mi casa!", ["casa!"]), ("¡Mi nariz!", ["nariz!"])],
    [("Tres.", ["Tres."]), ("La cúpula", ["cúpula"]), ("de Nico", []), ("reparte el peso", ["peso"]), ("por todos lados:", []), ("un iglú", []), ("bien hecho", []), ("aguanta hasta", []), ("a una persona", ["persona"]), ("parada encima", [])],
    [("¡Ni cruje!", ["cruje!"]), ("¡Firme como", []), ("una montaña!", ["montaña!"])],
    [("¿Y por qué", []), ("de nieve?", ["nieve?"]), ("Porque la nieve", []), ("es hasta un", []), ("noventa y cinco", ["noventa", "cinco"]), ("por ciento", []), ("aire atrapado:", ["aire"]), ("¡es como", []), ("una cobija!", ["cobija!"])],
    [("Y la entrada", ["entrada"]), ("va más abajo", ["abajo"]), ("que el piso:", []), ("el aire frío,", ["frío,"]), ("que pesa más,", []), ("se queda", []), ("en el túnel…", ["túnel…"]), ("y el calorcito", ["calorcito"]), ("se queda arriba", [])],
    [("¡Afuera,", []), ("cuarenta", ["cuarenta"]), ("bajo cero…", []), ("y aquí adentro,", []), ("hasta cuarenta", ["cuarenta"]), ("grados más", []), ("calientito!", ["calientito!"])],
    [("¿Toc, toc?", ["¿Toc,", "toc?"]), ("¿Hay espacio", []), ("para un cubito…", ["cubito…"]), ("congelado?", ["congelado?"])],
    [("¿Y el Barón?", ["Barón?"]), ("Ahora vende", []), ("cubitos de hielo…", ["cubitos"]), ("en el Polo Norte.", ["Norte."]), ("Cero clientes", ["Cero"])],
    [("Nos vemos en otro", []), ("mundo hipotético", ["hipotético"]), ("¿Qué otro secreto", ["secreto"]), ("de ingeniería quieres ver?", ["ingeniería"]), ("¡Comenta!", ["¡Comenta!"])],
]
STARTS = np.cumsum([0] + DURS).tolist(); TOTAL = STARTS[-1]
ENV = []
for v in VOZ:
    hop = SR // 60
    e = np.array([np.sqrt(np.mean(v[i:i + hop] ** 2)) for i in range(0, len(v), hop)])
    e = e / (np.percentile(e, 95) + 1e-6); ENV.append(np.convolve(e, np.ones(3) / 3, mode="same"))
def boca(k, t):
    i = int((t - LEAD) * 60)
    return float(np.clip(ENV[k][i] * 1.15 - 0.12, 0, 1)) if 0 <= i < len(ENV[k]) else 0.0

assert len(CHUNKS) == len(VOZ), (len(CHUNKS), len(VOZ))
CAPS = []
for k, (ch, v) in enumerate(zip(CHUNKS, VOZ)):
    dv = len(v) / SR; s0 = STARTS[k] + LEAD
    lens = np.array([len(c[0]) + 4 for c in ch], float); cum = np.concatenate([[0], np.cumsum(lens) / lens.sum()])
    for m, (txt, hl) in enumerate(ch):
        st = STARTS[k] if m == 0 else s0 + cum[m] * dv
        en = STARTS[k + 1] if m == len(ch) - 1 else s0 + cum[m + 1] * dv
        CAPS.append((st, en, txt, hl))

def caption(img, T, y=1660):
    for s, e, txt, hl in CAPS:
        if s <= T < e:
            words = txt.split(); size = 96
            while True:
                f = font(size); sp = f.getlength(" ")
                tot = sum(f.getlength(w) for w in words) + sp * (len(words) - 1)
                if tot <= W - 90 or size < 54: break
                size -= 6
            k = 0.65 + 0.35 * eob((T - s) / 0.14)
            f = font(size * k); sp = f.getlength(" ")
            tot = sum(f.getlength(w) for w in words) + sp * (len(words) - 1)
            d = ImageDraw.Draw(img); x = W / 2 - tot / 2
            for w in words:
                d.text((x, y), w, font=f, fill=(248, 231, 28) if w in hl else (255, 255, 255), anchor="lm", stroke_width=int(11 * k), stroke_fill=INK)
                x += f.getlength(w) + sp
            return

def mix(a, b, k): return tuple(int(lerp(a[i], b[i], k)) for i in range(3))
GLASS = (170, 214, 240)
def portal(dr, x, y, r, t, o=1.0):
    R = r * o
    if R < 4: return
    dr.ell(x, y, R, R * 1.18, (40, 16, 70), nolin=True)
    for k in range(7):
        rr = R * (1 - k * 0.12); a0 = (t * (160 + 30 * k) * (1 if k % 2 else -1)) % 360
        X, Y = dr.cam.p(x, y); rx, ry = dr.cam.s(rr), dr.cam.s(rr * 1.18)
        dr.d.arc([X - rx, Y - ry, X + rx, Y + ry], a0, a0 + 240, fill=(90, 230, 255) if k % 2 == 0 else (190, 110, 255), width=max(3, int(dr.cam.s(R * 0.05))))
        dr.dn.arc([X - rx, Y - ry, X + rx, Y + ry], a0, a0 + 240, fill=255, width=max(3, int(dr.cam.s(R * 0.05))) + 4)

def rayos_fondo(dr, cx, cy, t, c1, c2):
    dr.rrect(-900, -1200, 2000, 3200, 0, c1)
    for k in range(16):
        a = k * math.pi / 8 + t * 0.4
        dr.poly([(cx, cy), (cx + math.cos(a) * 2600, cy + math.sin(a) * 2600), (cx + math.cos(a + 0.2) * 2600, cy + math.sin(a + 0.2) * 2600)], c2)

def persona(dr, x, y, s, t, col, ph=0.0, dizzy=False, run=False, **kw):
    S = lambda v: v * s
    b = S(10) * abs(math.sin(t * (14 if run else 2) + ph))
    for sx in (-1, 1):
        a = math.sin(t * 14 + ph) * 0.6 * sx if run else 0
        dr.line([(x + sx * S(25), y - S(160)), (x + sx * S(25) + math.sin(a) * S(140), y - S(10))], (40, 40, 50), S(26))
    dr.rrect(x - S(70), y - S(400) - b, x + S(70), y - S(150) - b, S(40), col, shade=True)
    hx, hy = x, y - S(500) - b
    dr.ell(hx, hy, S(95), S(100), (236, 196, 160) if not dizzy else (200, 226, 170), shade=True)
    for sx in (-1, 1):
        ex = hx + sx * S(35)
        if dizzy:
            dr.ell(ex, hy - S(10), S(22), S(22), (255, 255, 255)); dr.ell(ex, hy - S(10), S(11), S(11), INK); dr.ell(ex, hy - S(10), S(4), S(4), (255, 255, 255))
        else:
            dr.ell(ex, hy - S(10), S(16), S(19), (255, 255, 255)); dr.ell(ex, hy - S(8), S(8), S(10), INK)
    dr.ell(hx, hy + S(50), S(24), S(10 + 12 * (dizzy or run)), (100, 24, 34))
    dr.chord(hx, hy - S(30), S(100), S(90), 180, 360, mix(col, (40, 30, 30), 0.6))

def check(img, x, y, ok, size=1.0):
    d = ImageDraw.Draw(img); r = 70 * size
    d.ellipse([x - r, y - r, x + r, y + r], fill=(80, 200, 110) if ok else (230, 60, 60), outline=INK, width=8)
    if ok: d.line([(x - r * 0.45, y), (x - r * 0.1, y + r * 0.38), (x + r * 0.5, y - r * 0.35)], fill=(255, 255, 255), width=int(18 * size))
    else:
        for s_ in (-1, 1): d.line([(x - r * 0.4, y - s_ * r * 0.4), (x + r * 0.4, y + s_ * r * 0.4)], fill=(255, 255, 255), width=int(18 * size))
# ------------------------------------------------------------ texto / gráficos encima
def burst(img, txt, x, y, size, t, col=(255, 222, 40), ang=-6):
    k = eob(t / 0.22) if t < 0.22 else 1.0
    if k <= 0.02 or t < 0: return
    f = font(size * k)
    lay = Image.new("RGBA", (int(f.getlength(txt) + 140), int(size * k * 1.7)), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((70, 16), txt, font=f, fill=col + (255,), stroke_width=int(15 * k), stroke_fill=INK)
    lay = lay.rotate(ang, resample=Image.BICUBIC, expand=True)
    img.paste(lay, (int(x - lay.width / 2), int(y - lay.height / 2)), lay)

def cartel(img, t, l1, l2, y=470, c1=(30, 40, 80), c2=(40, 140, 160)):
    k = eob(t / 0.3); d = ImageDraw.Draw(img)
    if k < 0.05: return
    d.rounded_rectangle([120, y, 960, y + 180], radius=30, fill=(250, 246, 236), outline=INK, width=8)
    d.text((540, y + 55), l1, font=font(66 * k + 1), fill=c1, anchor="mm")
    d.text((540, y + 128), l2, font=font(50 * k + 1), fill=c2, anchor="mm")

def tarjeta_paso(img, t, n, label, dur=1.5):
    """Tarjeta diagonal con número de paso que cruza la pantalla."""
    if t < 0 or t > dur: return
    u = t / dur
    x = lerp(-700, 1780, 0.5 - 0.5 * math.cos(math.pi * u)) if u < 0.2 or u > 0.8 else lerp(lerp(-700, 1780, 0.5 - 0.5 * math.cos(math.pi * 0.2)), lerp(-700, 1780, 0.5 - 0.5 * math.cos(math.pi * 0.8)), (u - 0.2) / 0.6)
    lay = Image.new("RGBA", (1100, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([10, 30, 1090, 270], radius=26, fill=(248, 231, 28, 255), outline=INK + (255,), width=10)
    d.ellipse([40, 45, 250, 255], fill=INK + (255,))
    d.text((145, 150), str(n), font=font(170), fill=(248, 231, 28, 255), anchor="mm")
    d.text((290, 150), label, font=font(92), fill=INK + (255,), anchor="lm")
    lay = lay.rotate(8, resample=Image.BICUBIC, expand=True)
    img.paste(lay, (int(x - lay.width / 2), int(480 - lay.height / 2)), lay)

def nombre(img, t, txt, sub, y=420, col=(186, 40, 44)):
    k = eob(t / 0.3)
    if k < 0.05: return
    d = ImageDraw.Draw(img); x0 = lerp(-600, 60, k)
    d.polygon([(x0, y), (x0 + 640, y), (x0 + 600, y + 110), (x0 - 40, y + 110)], fill=col, outline=INK)
    d.line([(x0, y), (x0 + 640, y), (x0 + 600, y + 110), (x0 - 40, y + 110), (x0, y)], fill=INK, width=8)
    fs = 76
    while font(fs).getlength(txt) > 560 and fs > 40: fs -= 4
    d.text((x0 + 300, y + 55), txt, font=font(fs), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=INK)
    d.rounded_rectangle([x0 + 20, y + 120, x0 + 560, y + 190], radius=14, fill=(250, 250, 250), outline=INK, width=6)
    d.text((x0 + 290, y + 155), sub, font=font(40), fill=INK, anchor="mm")

def medidor(img, t, val, x=830, y=560, label="BALANCEO"):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x - 200, y - 170, x + 200, y + 90], radius=24, fill=(250, 250, 246), outline=INK, width=8)
    for k in range(5):
        a0 = 180 + k * 36
        d.pieslice([x - 160, y - 140, x + 160, y + 180], a0, a0 + 36, fill=[(90, 200, 110), (170, 220, 80), (250, 210, 50), (250, 140, 40), (230, 50, 50)][k], outline=INK, width=4)
    d.pieslice([x - 90, y - 70, x + 90, y + 110], 180, 360, fill=(250, 250, 246), outline=INK, width=4)
    a = math.radians(180 + 180 * clamp(val))
    d.line([(x, y + 20), (x + math.cos(a) * 150, y + 20 + math.sin(a) * 150)], fill=INK, width=12)
    d.ellipse([x - 18, y + 2, x + 18, y + 38], fill=INK)
    d.text((x, y + 66), label, font=font(38), fill=INK, anchor="mm")

def lluvia(img, t, a=1.0, wind=1.0):
    d = ImageDraw.Draw(img)
    for k in range(int(70 * a)):
        ph = (t * 2.2 + k * 0.137) % 1
        x = (k * 131 + t * 300 * wind) % (W + 300) - 150; y = ph * (H + 200) - 100
        d.line([(x, y), (x + 40 * wind, y + 70)], fill=(190, 206, 230), width=4)

def viento(img, t, a=1.0):
    d = ImageDraw.Draw(img)
    for k in range(int(9 * a)):
        ph = (t * 1.4 + k * 0.29) % 1
        y = 300 + (k * 173) % 1200; x = lerp(-500, 1500, ph)
        pts = [(x + j * 30, y + 18 * math.sin(j * 0.6 + t * 8 + k)) for j in range(14)]
        d.line(pts, fill=(240, 246, 255), width=7)

def badge(img, T):
    d = ImageDraw.Draw(img); f = font(36); txt = "¿POR QUÉ…?"
    d.rounded_rectangle([36, 110, 36 + f.getlength(txt) + 44, 170], radius=16, fill=TURQ, outline=INK, width=5)
    d.text((58, 140), txt, font=f, fill=(255, 255, 255), anchor="lm")

def flechas(img, x, y, dirx, col, size=1.0, txt=None):
    d = ImageDraw.Draw(img); L = 150 * size
    x1 = x + dirx * L
    d.line([(x, y), (x1, y)], fill=INK, width=int(30 * size)); d.line([(x, y), (x1, y)], fill=col, width=int(18 * size))
    d.polygon([(x1 + dirx * 50 * size, y), (x1, y - 40 * size), (x1, y + 40 * size)], fill=col, outline=INK)
    if txt: d.text(((x + x1) / 2, y - 60 * size), txt, font=font(46 * size), fill=col, anchor="mm", stroke_width=7, stroke_fill=INK)

def flash(f, t, t0, d=0.15):
    if 0 <= t - t0 < d: f += 255 * (1 - (t - t0) / d)


def plano_azul(dr):
    dr.rrect(-600, -400, 1700, 2400, 0, (28, 58, 108), nolin=True)
    for k in range(-2, 16): dr.line([(k * 80, -200), (k * 80, 2200)], (44, 78, 132), 3, nolin=True)
    for k in range(-2, 30): dr.line([(-200, k * 80), (1300, k * 80)], (44, 78, 132), 3, nolin=True)

def flecha(d, x0, y0, x1, y1, col, w=22):
    a = math.atan2(y1 - y0, x1 - x0); L = w * 2.2
    bx, by = x1 - math.cos(a) * L, y1 - math.sin(a) * L
    d.line([(x0, y0), (bx, by)], fill=INK, width=w + 12); d.line([(x0, y0), (bx, by)], fill=col, width=w)
    p = [(x1, y1), (bx + math.sin(a) * L * 0.8, by - math.cos(a) * L * 0.8), (bx - math.sin(a) * L * 0.8, by + math.cos(a) * L * 0.8)]
    d.polygon(p, fill=col, outline=INK); d.line(p + [p[0]], fill=INK, width=6)
def confeti(img, t, a=1.0):
    d = ImageDraw.Draw(img)
    for k in range(int(60 * a)):
        ph = (t * 0.6 + k * 0.071) % 1
        x = (k * 97 + 40 * math.sin(t * 3 + k)) % W; y = ph * (H + 100) - 50
        c = PAS[k % 5] if k % 4 else TURQ
        d.rectangle([x, y, x + 18, y + 10], fill=c)




# ------------------------------------------------------------ paleta / escenario: Polo Norte
PAS = [(220, 80, 80), (80, 120, 210), (240, 180, 60), (120, 180, 100), (180, 100, 200)]
NIEVE = (240, 246, 252); NIEVE_S = (196, 214, 236); NIEVE_L = (226, 236, 248)
HIELO = (178, 226, 244); HIELO_D = (120, 186, 220); HIELO_L = (226, 248, 255)
FRIO = (90, 170, 240); CALOR = (250, 150, 60)

def cielo(dr, t, hor, noche=0.0):
    top = mix((120, 180, 230), (10, 16, 44), noche); bot = mix((226, 238, 250), (40, 60, 110), noche)
    cielo_degradado(dr, -1600, hor, top, bot, bandas=10)
    if noche > 0.4:   # estrellas + aurora boreal
        for k in range(40):
            x = (k * 173) % 1400 - 160; y = -300 + (k * 97) % (hor + 200)
            if y < hor - 200:
                r = 4 + 3 * (0.5 + 0.5 * math.sin(t * 3 + k))
                dr.ell(x, y, r, r, (250, 250, 230), nolin=True)
        for j, col in enumerate(((60, 200, 150), (90, 230, 170), (120, 140, 230))):
            pts_t = []; pts_b = []
            for i in range(31):
                x = -600 + i * 80
                y = 150 + j * 70 + 90 * math.sin(i * 0.35 + t * 0.8 + j) + 40 * math.sin(i * 0.9 - t * 1.3)
                pts_t.append((x, y)); pts_b.append((x, y + 60 + 30 * math.sin(i * 0.5 + t + j)))
            c = mix(mix(top, bot, 0.3), col, 0.55 * clamp((noche - 0.4) / 0.4))
            dr.poly(pts_t + pts_b[::-1], c, nolin=True)

def suelo(dr, hor, t=0.0, noche=0.0):
    cols = [mix(c, (60, 80, 130), noche * 0.6) for c in ((212, 226, 244), (226, 236, 250), NIEVE)]
    colinas_capas(dr, hor - 120, cols, t, seed=3, amp=110)
    dr.rrect(-2000, hor + 40, 3000, 3600, 0, mix(NIEVE, (70, 90, 140), noche * 0.6), nolin=True)
    for k in range(-4, 18):   # montículos y huellas
        x = k * 150 + (k * 37) % 60
        dr.ell(x, hor + 140 + (k % 3) * 90, 60, 12, mix(NIEVE_S, (60, 80, 130), noche * 0.6), nolin=True)

def _seam(dr, pts, col, w):
    if not hasattr(dr, "seams"): dr.seams = []
    dr.seams.append(([dr.cam.p(*p) for p in pts], col, max(2, int(dr.cam.s(w)))))
_tinta = tinta
def tinta(dr, *a, **k):
    f = _tinta(dr, *a, **k)
    if getattr(dr, "seams", None):
        im = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
        for p, c, w in dr.seams: d.line(p, fill=c, width=w)
        f = np.asarray(im).astype(f.dtype).copy()
    return f

def iglu(dr, x, base, r, t, prog=1.0, noche=0.0, tunel=True, luz=False):
    """Iglú de bloques de nieve: cúpula (catenaria aprox.) + túnel de entrada a la izquierda. prog = cuántas hileras."""
    c = mix(NIEVE_L, (90, 110, 160), noche * 0.5); cs = mix(NIEVE_S, (60, 76, 130), noche * 0.5)
    if tunel:
        tx = x - r * 0.95
        dr.chord(tx, base, r * 0.42, r * 0.42, 180, 360, c)
        dr.chord(tx - r * 0.2, base, r * 0.2, r * 0.22, 180, 360, (40, 44, 70) if not luz else (250, 190, 90))
    rows = 6; vis = int(math.ceil(rows * prog))
    if prog >= 1:
        dr.chord(x, base, r, r * 1.0, 180, 360, c)
    for i in range(vis):   # hileras de bloques (de abajo hacia arriba)
        y0 = base - r * math.sin(math.pi / 2 * i / rows); y1 = base - r * math.sin(math.pi / 2 * (i + 1) / rows)
        w0 = r * math.cos(math.pi / 2 * i / rows); w1 = r * math.cos(math.pi / 2 * (i + 1) / rows)
        if prog < 1: dr.poly([(x - w0, y0), (x + w0, y0), (x + w1, y1), (x - w1, y1)], c)
        _seam(dr, [(x - w1, y1), (x + w1, y1)], cs, max(3, r * 0.03))
        nb = max(2, int(8 * w0 / r))
        for b in range(nb + 1):
            u = (b + 0.5 * (i % 2)) / nb
            if u > 1: continue
            bx0 = x - w0 + 2 * w0 * u; bx1 = x - w1 + 2 * w1 * u
            _seam(dr, [(bx0, y0), (bx1, y1)], cs, max(3, r * 0.022))
    if prog >= 1:
        dr.ell(x + r * 0.35, base - r * 0.7, r * 0.18, r * 0.08, (255, 255, 255), nolin=True)   # brillo

def casa_hielo(dr, x, base, w, h, t, sag=0.0, rota=0.0, nieve_techo=0.0, noche=0.0):
    """Casa cúbica de hielo transparente con techo PLANO. sag = cuánto se dobla el techo; rota = se cayó (0..1)."""
    c = mix(HIELO, (80, 110, 170), noche * 0.4); cl = mix(HIELO_L, (140, 170, 220), noche * 0.4)
    x0, x1 = x - w / 2, x + w / 2; y0 = base - h
    dr.rrect(x0, y0, x1, base, 10, c, shade=True)
    for k in range(3):   # reflejos diagonales
        xx = x0 + w * (0.15 + 0.25 * k)
        dr.poly([(xx, base - 10), (xx + w * 0.08, base - 10), (xx + w * 0.3, y0 + 10), (xx + w * 0.22, y0 + 10)], cl, nolin=True)
    dr.rrect(x - w * 0.12, base - h * 0.45, x + w * 0.12, base, 6, mix(HIELO_D, (40, 60, 110), noche * 0.4))   # puerta
    if rota < 1:
        d = sag * h * 0.45
        th = 28; sn = nieve_techo * h * 0.35
        top = [(x0 - 30, y0), (x, y0 + d), (x1 + 30, y0)]
        dr.poly([top[0], top[1], top[2], (x1 + 30, y0 - th), (x, y0 + d - th), (x0 - 30, y0 - th)], mix(HIELO_D, (40, 60, 110), noche * 0.4))
        if sn > 2:
            dr.poly([(x0 - 30, y0 - th), (x, y0 + d - th), (x1 + 30, y0 - th), (x1 + 20, y0 - th - sn), (x, y0 + d - th - sn * 1.1), (x0 - 20, y0 - th - sn)], mix(NIEVE, (90, 110, 160), noche * 0.5))
        if sag > 0.3:   # grietas
            for k in range(3):
                gx = x + (k - 1) * w * 0.18
                dr.line([(gx, y0 + d * 0.8), (gx + 20, y0 + d * 0.8 + 60), (gx - 10, y0 + d * 0.8 + 120)], (250, 255, 255), 5, nolin=True)
    else:   # techo caído adentro: montón de nieve y trozos de hielo
        dr.ell(x, base - h * 0.25, w * 0.55, h * 0.3, mix(NIEVE, (90, 110, 160), noche * 0.5))
        for k in range(5):
            px = x0 + w * (0.1 + 0.2 * k); py = base - h * (0.35 + 0.12 * (k % 2))
            dr.poly([(px, py), (px + 70, py - 30), (px + 90, py + 20), (px + 20, py + 40)], mix(HIELO_D, (40, 60, 110), noche * 0.4))

@personaje
def cubito(dr, x, y, s, t, mouth=0.0, expr="smug", arm_r=30, arm_l=30, look=(0, 0), frio=False, nevado=False):
    """Barón Cubito: cabeza de cubo de hielo con brillo, chistera azul marino, abrigo largo azul con cuello de piel,
    bigote fino y monóculo. frio: nariz roja, tiembla, carámbanos. (x, y) = pies. Alto ≈ 1150*s."""
    S = lambda v: v * s
    sh = S(6) * math.sin(t * 60) if frio else 0
    x = x + sh
    coat = (52, 76, 140); coat_d = (36, 52, 104)
    for sx in (-1, 1):
        dr.rrect(x + sx * S(50) - S(28), y - S(300), x + sx * S(50) + S(28), y - S(30), S(10), (40, 40, 60))
        dr.ell(x + sx * S(60), y - S(24), S(56), S(28), (30, 30, 40))
    dr.poly([(x - S(150), y - S(240)), (x + S(150), y - S(240)), (x + S(120), y - S(720)), (x - S(120), y - S(720))], coat, shade=True)
    dr.line([(x, y - S(700)), (x, y - S(250))], coat_d, S(8), nolin=True)
    for k in range(3): dr.ell(x + S(22), y - S(620) + S(k * 110), S(12), S(12), (230, 200, 90))
    for sx, ang in ((-1, arm_l), (1, arm_r)):
        shx, shy = x + sx * S(120), y - S(680)
        a = math.radians(ang)
        ex, ey = shx + sx * math.sin(a) * S(150), shy + math.cos(a) * S(150)
        hx_, hy_ = ex + sx * math.sin(a) * S(130), ey + math.cos(a) * S(130)
        dr.line([(shx, shy), (ex, ey), (hx_, hy_)], coat, S(56))
        dr.ell(hx_, hy_, S(36), S(36), (250, 250, 246))
    for k in range(7):   # cuello de piel blanca
        a = math.pi + k * math.pi / 6
        dr.ell(x + math.cos(a) * S(110), y - S(720) - math.sin(a) * S(10), S(40), S(30), (246, 244, 238))
    hx, hy = x, y - S(900)
    dr.rrect(hx - S(160), hy - S(160), hx + S(160), hy + S(150), S(46), HIELO, shade=True)   # cubo de hielo
    dr.poly([(hx - S(130), hy - S(120)), (hx - S(80), hy - S(140)), (hx - S(130), hy + S(40))], HIELO_L, nolin=True)
    dr.rrect(hx + S(90), hy - S(140), hx + S(120), hy - S(60), S(10), (255, 255, 255), nolin=True)
    if nevado:
        dr.chord(hx, hy - S(150), S(170), S(70), 180, 360, NIEVE)
    else:   # chistera azul marino
        dr.rrect(hx - S(180), hy - S(190), hx + S(180), hy - S(156), S(10), (30, 34, 60))
        dr.rrect(hx - S(110), hy - S(420), hx + S(110), hy - S(170), S(12), (40, 46, 84), shade=True)
        dr.rrect(hx - S(110), hy - S(230), hx + S(110), hy - S(196), S(2), (190, 50, 60))
    tilt = {"smug": -10, "angry": 24, "shock": -26, "happy": -14, "sad": -30}.get(expr, 0)
    for sx in (-1, 1):
        ex, ey = hx + sx * S(62), hy - S(30)
        r = 24 if expr == "shock" else 18
        dr.ell(ex, ey, S(r + 10), S(r + 14), (255, 255, 255))
        if expr == "smug":
            dr.chord(ex + look[0] * S(6), ey + S(4), S(14), S(12), 0, 180, INK)
        else:
            dr.ell(ex + look[0] * S(8), ey + look[1] * S(8), S(r * 0.55), S(r * 0.6), INK)
        dr.line([(ex - S(34), ey - S(54) + sx * S(tilt) * 0.5), (ex + S(34), ey - S(54) - sx * S(tilt) * 0.5)], (40, 60, 100), S(12))
    X, Y0 = dr.cam.p(hx + S(62), hy - S(30)); rr = dr.cam.s(S(44))
    dr.d.ellipse([X - rr, Y0 - rr, X + rr, Y0 + rr], outline=(230, 200, 90), width=max(3, int(dr.cam.s(S(8)))))
    dr.ell(hx, hy + S(20), S(26), S(22), (230, 70, 80) if frio else (150, 200, 230))   # nariz
    for sx in (-1, 1): dr.line([(hx + sx * S(14), hy + S(56)), (hx + sx * S(90), hy + S(46))], (40, 40, 60), S(10))   # bigote fino
    mo = clamp(mouth) if expr != "shock" else max(clamp(mouth), 0.6)
    if mo > 0.06 or expr in ("shock", "happy"):
        dr.chord(hx, hy + S(80), S(50), S(16 + 40 * max(mo, 0.35)), 0, 180, (60, 30, 60))
        dr.rrect(hx - S(36), hy + S(80), hx + S(36), hy + S(92), S(4), (255, 255, 255), nolin=True)
    else:
        dr.line([(hx - S(36), hy + S(88)), (hx + S(36), hy + S(82))], (60, 30, 60), S(8))
    if frio:   # carámbanos bajo la cara
        for k in range(5):
            cx_ = hx - S(120) + S(k * 60)
            dr.poly([(cx_ - S(14), hy + S(148)), (cx_ + S(14), hy + S(148)), (cx_, hy + S(210 + 30 * (k % 2)))], HIELO_L)
    return dict(head=(hx, hy))

@personaje
def polar(dr, x, y, s, t, mouth=0.0, expr="neutral", arm_r=20, arm_l=20, look=(0, 0)):
    """Doña Polar: osa polar jueza. Banda roja "JUEZA", orejeras rosadas, lentes, tabla de puntaje. (x, y) = pies. Alto ≈ 1250*s."""
    S = lambda v: v * s
    fur = (246, 244, 236); fur_s = (214, 220, 232)
    bob = S(5) * math.sin(t * 2.4)
    for sx in (-1, 1):
        dr.ell(x + sx * S(90), y - S(110), S(80), S(130), fur, shade=True)
        dr.ell(x + sx * S(95), y - S(20), S(84), S(34), fur_s)
    dr.ell(x, y - S(520) + bob, S(250), S(330), fur, shade=True)
    dr.ell(x, y - S(470) + bob, S(160), S(220), (252, 252, 248), nolin=True)
    dr.poly([(x - S(200), y - S(760) + bob), (x - S(150), y - S(800) + bob), (x + S(220), y - S(300) + bob), (x + S(170), y - S(250) + bob)], (200, 50, 70))   # banda
    for sx, ang in ((-1, arm_l), (1, arm_r)):
        shx, shy = x + sx * S(220), y - S(700) + bob
        a = math.radians(ang)
        hx_, hy_ = shx + sx * math.sin(a) * S(300), shy + math.cos(a) * S(300)
        dr.line([(shx, shy), (hx_, hy_)], fur, S(110))
        dr.ell(hx_, hy_, S(64), S(60), fur)
        if sx == 1 and ang < 90:   # tabla de puntaje
            dr.rrect(hx_ - S(90), hy_ - S(150), hx_ + S(70), hy_ + S(40), S(10), (170, 120, 70))
            dr.rrect(hx_ - S(70), hy_ - S(130), hx_ + S(50), hy_ + S(20), S(6), (252, 252, 246), nolin=True)
            for k in range(3): dr.line([(hx_ - S(50), hy_ - S(100) + S(k * 40)), (hx_ + S(30), hy_ - S(100) + S(k * 40))], (120, 120, 140), S(6), nolin=True)
    hx, hy = x, y - S(1000) + bob
    for sx in (-1, 1): dr.ell(hx + sx * S(150), hy - S(140), S(56), S(56), fur)
    dr.ell(hx, hy, S(210), S(190), fur, shade=True)
    for sx in (-1, 1): dr.ell(hx + sx * S(205), hy - S(20), S(48), S(58), (250, 140, 180))   # orejeras
    dr.line([(hx - S(205), hy - S(40)), (hx - S(150), hy - S(180)), (hx, hy - S(215)), (hx + S(150), hy - S(180)), (hx + S(205), hy - S(40))], (250, 140, 180), S(18))
    dr.ell(hx, hy + S(80), S(110), S(80), (252, 250, 244))   # hocico
    dr.ell(hx, hy + S(40), S(40), S(28), (30, 30, 40))   # nariz
    for sx in (-1, 1):
        ex, ey = hx + sx * S(80), hy - S(50)
        dr.ell(ex, ey, S(30), S(32), (255, 255, 255))
        if expr == "happy":
            dr.chord(ex, ey + S(8), S(22), S(18), 180, 360, INK)
        else:
            r = 20 if expr == "shock" else 15
            dr.ell(ex + look[0] * S(8), ey + look[1] * S(8), S(r), S(r + 2), INK)
        X, Y0 = dr.cam.p(ex, ey); rr = dr.cam.s(S(46))   # lentes redondos
        dr.d.ellipse([X - rr, Y0 - rr, X + rr, Y0 + rr], outline=(150, 60, 90), width=max(3, int(dr.cam.s(S(8)))))
    mo = clamp(mouth) if expr != "shock" else max(clamp(mouth), 0.6)
    if mo > 0.06 or expr in ("shock", "happy"):
        dr.chord(hx, hy + S(100), S(50), S(14 + 40 * max(mo, 0.3)), 0, 180, (100, 30, 50))
    else:
        dr.line([(hx - S(30), hy + S(110)), (hx, hy + S(100)), (hx + S(30), hy + S(110))], (60, 40, 50), S(7))
    return dict(head=(hx, hy))

@personaje(suelo=False)
def foca(dr, x, y, s, t, face=1):
    """Foca gris echada en la nieve (extra de fondo). (x, y) = base."""
    S = lambda v: v * s
    dr.ell(x, y - S(70), S(180), S(70), (150, 160, 176), shade=True)
    dr.ell(x + face * S(150), y - S(130) + S(6) * math.sin(t * 3), S(70), S(64), (160, 170, 186), shade=True)
    dr.ell(x + face * S(176), y - S(140), S(10), S(12), INK); dr.ell(x + face * S(210), y - S(120), S(14), S(10), INK)
    dr.poly([(x - face * S(170), y - S(60)), (x - face * S(260), y - S(110)), (x - face * S(250), y - S(20))], (130, 140, 160))

def nevada(img, t, a=1.0, wind=0.3, big=False):
    d = ImageDraw.Draw(img)
    for k in range(int(90 * a)):
        ph = (t * (0.35 + 0.5 * wind) + k * 0.113) % 1
        x = (k * 131 + t * 420 * wind + 30 * math.sin(t * 2 + k)) % (W + 300) - 150; y = ph * (H + 200) - 100
        r = (4 + (k % 4) * 2) * (1.6 if big else 1)
        if wind > 0.8: d.line([(x, y), (x - 50 * wind, y - 12)], fill=(240, 246, 255), width=int(r))
        else: d.ellipse([x - r, y - r, x + r, y + r], fill=(250, 252, 255))

def termometro(img, x, y, val, label, col=(230, 60, 60), h=360):
    """val 0..1 nivel del mercurio."""
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x - 34, y - h, x + 34, y], radius=34, fill=(250, 250, 246), outline=INK, width=7)
    d.ellipse([x - 56, y - 30, x + 56, y + 82], fill=col, outline=INK, width=7)
    lv = y - 20 - (h - 50) * clamp(val)
    d.rounded_rectangle([x - 16, lv, x + 16, y + 10], radius=14, fill=col)
    for k in range(6): d.line([(x + 34, y - 40 - k * (h - 70) / 5), (x + 54, y - 40 - k * (h - 70) / 5)], fill=INK, width=5)
    d.text((x, y + 140), label, font=font(46), fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=INK)

def copo(d, x, y, r, col=(255, 255, 255)):
    for k in range(3):
        a = k * math.pi / 3
        d.line([(x - math.cos(a) * r, y - math.sin(a) * r), (x + math.cos(a) * r, y + math.sin(a) * r)], fill=INK, width=14)
    for k in range(3):
        a = k * math.pi / 3
        d.line([(x - math.cos(a) * r, y - math.sin(a) * r), (x + math.cos(a) * r, y + math.sin(a) * r)], fill=col, width=7)

# ------------------------------------------------------------ planos
SHOTS = []
def shot(fn): SHOTS.append(fn); return fn
def tl(k, frac): return LEAD + len(VOZ[k]) / SR * frac
def D_(cam, bg=(0, 0, 0)): return D(cam, bg)

@shot
def s01(t, D, T):    # gancho: iglú vs casa de hielo bajo la aurora
    u = ease(t / D)
    cam = Cam(lerp(540, 470, u), lerp(1060, 1120, u), lerp(0.95, 1.12, u))
    dr = D_(cam); cielo(dr, t, 1350, noche=0.85); suelo(dr, 1350, t, 0.85)
    casa_hielo(dr, 820, 1480, 380, 380, t, noche=0.85)
    iglu(dr, 330, 1500, 260, t, noche=0.85, luz=True)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    burst(img, "¿POR QUÉ?", 540, 330, 150, t - 0.1, ang=-6)
    if t > tl(0, 0.3):
        k = eob((t - tl(0, 0.3)) / 0.3); X, Y = cam.p(330, 1200)
        d.text((X, Y - 120), "NIEVE", font=font(90 * k + 1), fill=(255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=INK)
    if t > tl(0, 0.6):
        k = eob((t - tl(0, 0.6)) / 0.3); X, Y = cam.p(820, 1050)
        d.text((X, Y - 80), "¿HIELO?", font=font(90 * k + 1), fill=(150, 220, 255), anchor="mm", stroke_width=10, stroke_fill=INK)
    nevada(img, t, 0.6, 0.2)
    return img, 0

@shot
def s02(t, D, T):    # portal → Nico polar aterriza en la nieve
    tp = 1.3
    if t < tp:
        cam = Cam(540, 1000, 1.0)
        dr = D_(cam); rayos_fondo(dr, 540, 1000, t, (18, 10, 30), (34, 20, 56))
        portal(dr, 540, 1050, 300, t, ease(t / 0.4))
        walk = clamp((t - 0.3) / (tp - 0.4))
        if walk < 1: nico(dr, 540, 1560 - 30 * walk, 0.6 * (1 - 0.5 * walk), t, arms=(30, 30), expr="happy")
        f = tinta(dr); add_glow(f, 540, 1050, 380, (150, 120, 255), 0.5)
        if t > tp - 0.15: f += 255 * clamp((t - (tp - 0.15)) / 0.15)
        return acabado(f, T), 0
    tt = t - tp
    cam = Cam(560, 1100, lerp(0.95, 1.02, ease(tt / (D - tp))))
    dr = D_(cam); cielo(dr, t, 1300); suelo(dr, 1300, t)
    casa_hielo(dr, 880, 1420, 300, 300, t)
    foca(dr, 140, 1480, 0.5, t, face=1)
    land = clamp(tt / 0.35)
    sq = 1 - 0.3 * math.exp(-tt * 7) * math.cos(tt * 20) if land >= 1 else 1.15
    nico(dr, 540, lerp(900, 1720, land ** 2), 0.72, t, traje="polar", arms=(140, 140) if land < 1 else (150, 20), elbows=(0, 10), expr="shock" if tt < 0.9 else "happy", squash=sq, look=(0.4, -0.3))
    if land >= 1 and tt < 1.2:
        for k in range(6):
            a = math.pi * (1 + k / 5); r = 120 + 260 * clamp((tt - 0.35) / 0.6)
            dr.ell(540 + math.cos(a) * r, 1720 + math.sin(a) * r * 0.35, 40, 30, NIEVE, nolin=True)
    f = tinta(dr)
    if tt < 0.2: f += 255 * (1 - tt / 0.2)
    img = acabado(f, T)
    if tt > 0.4: cartel(img, tt - 0.4, "POLO NORTE · -40 °C", "AGUANTA LA VENTISCA", y=280, c2=(60, 120, 200))
    nevada(img, t, 0.4, 0.2)
    return img, 0

@shot
def s03(t, D, T):    # Barón Cubito frente a su casa de hielo
    u = ease(t / D)
    cam = Cam(lerp(560, 520, u), 1150, lerp(1.0, 1.08, u))
    dr = D_(cam); cielo(dr, t, 1250); suelo(dr, 1250, t)
    casa_hielo(dr, 800, 1400, 480, 460, t)
    mo = boca(2, t)
    cubito(dr, 380, 1960, 0.88, t, mouth=mo, expr="smug" if mo < 0.25 else "happy", arm_r=120 + 15 * math.sin(t * 5), arm_l=40)
    f = tinta(dr)
    X, Y = cam.p(800, 1200); add_glow(f, X, Y, 200, (200, 240, 255), 0.5)
    img = acabado(f, T)
    nombre(img, t - 0.1, "BARÓN CUBITO", "rey del hielo", col=(70, 130, 190))
    if t > tl(2, 0.8): burst(img, "¡PERFECTA!", 640, 1330, 90, t - tl(2, 0.8), col=(190, 236, 255), ang=5)
    return img, 0

@shot
def s04(t, D, T):    # PASO 1: Nico corta bloques de nieve y los pone en círculo
    u = ease(t / D)
    cam = Cam(540, lerp(1120, 1180, u), lerp(1.12, 1.04, u))
    dr = D_(cam); cielo(dr, t, 1200); suelo(dr, 1200, t)
    iglu(dr, 760, 1560, 330, t, prog=clamp(0.2 + 0.7 * t / D), tunel=False)
    saw = 30 * math.sin(t * 14)
    nico(dr, 290, 1880, 0.62, t, traje="polar", arms=(70 + saw * 0.5, 120), elbows=(40, 20), expr="happy", look=(0.6, 0.2))
    for k in range(3):   # bloques esperando
        dr.rrect(120 + k * 70, 1900 - k * 10, 200 + k * 70, 1850 - k * 10, 6, NIEVE)
    f = tinta(dr); img = acabado(f, T)
    tarjeta_paso(img, t, 1, "LA NIEVE")
    if t > tl(3, 0.6):
        k = eob((t - tl(3, 0.6)) / 0.3); d = ImageDraw.Draw(img)
        d.text((700, 1060), "¿NIEVE BLANDITA?", font=font(70 * k + 1), fill=(255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=INK)
    nevada(img, t, 0.3, 0.1)
    return img, 0

@shot
def s05(t, D, T):    # Barón se burla: ¡un helado derretido!
    cam = Cam(540, 1080, 1.5)
    dr = D_(cam); cielo(dr, t, 1300); suelo(dr, 1300, t)
    mo = boca(4, t)
    cubito(dr, 540, 1960, 0.72, t, mouth=mo, expr="happy" if mo > 0.1 else "smug", arm_r=160, arm_l=20)
    f = tinta(dr); img = acabado(f, T)
    if t > tl(4, 0.4):   # icono helado derretido
        k = eob((t - tl(4, 0.4)) / 0.3); d = ImageDraw.Draw(img); x, y = 820, 600
        d.polygon([(x - 70 * k, y), (x + 70 * k, y), (x, y + 170 * k)], fill=(226, 170, 100), outline=INK)
        d.ellipse([x - 80 * k, y - 90 * k, x + 80 * k, y + 30 * k], fill=(250, 200, 220), outline=INK, width=7)
        for j in range(3): d.ellipse([x - 60 * k + j * 50 * k, y + 10 * k, x - 30 * k + j * 50 * k, y + (60 + 30 * j) * k], fill=(250, 200, 220))
    burst(img, "¡JA, JA!", 260, 470, 110, t - tl(4, 0.75), col=(190, 236, 255), ang=-8)
    return img, (2 * math.sin(t * 30) if t > tl(4, 0.75) else 0)

@shot
def s06(t, D, T):    # la casa de cristal brilla, fotos con el Barón; Nico solo con su iglú
    u = ease(t / D)
    cam = Cam(540, 1100, lerp(0.9, 0.97, u))
    dr = D_(cam); cielo(dr, t, 1300); suelo(dr, 1300, t)
    iglu(dr, 170, 1480, 210, t)
    casa_hielo(dr, 800, 1460, 380, 380, t)
    for k in range(7):
        x = lerp(-60 + k * 80, 620 + (k % 4) * 80, ease(clamp(t / D * 1.4 - k * 0.05)))
        persona(dr, x, 1680 + (k % 3) * 50, 0.2, t, PAS[k % 5], ph=k, run=True, sombrero=False)
    cubito(dr, 860, 1880, 0.36, t, expr="happy", arm_r=160, arm_l=150)
    foca(dr, 980, 1960, 0.35, t, face=-1)
    nico(dr, 450, 1880, 0.42, t, traje="polar", arms=(10, 10), expr="worried", look=(0.6, 0))
    f = tinta(dr)
    X, Y = cam.p(800, 1270)
    add_glow(f, X, Y, 180 + 20 * math.sin(t * 8), (200, 240, 255), 0.6)
    img = acabado(f, T); d = ImageDraw.Draw(img)
    for k in range(5):   # flashes de fotos
        ph = (t * 2 + k * 0.37) % 1
        if ph < 0.15:
            fx, fy = cam.p(620 + k * 70, 1500 + (k % 2) * 40)
            d.ellipse([fx - 40, fy - 40, fx + 40, fy + 40], fill=(255, 255, 230))
    if t > tl(5, 0.75):
        burst(img, "solito…", 270, 1150, 70, t - tl(5, 0.75), col=(200, 220, 255), ang=4)
    nevada(img, t, 0.3, 0.1)
    return img, 0

@shot
def s07(t, D, T):    # Nico tranquilo: esperen la ventisca
    cam = Cam(540, 1080, 1.6)
    dr = D_(cam); cielo(dr, t, 1200, noche=0.25); suelo(dr, 1250, t, 0.25)
    mo = boca(6, t)
    nico(dr, 540, 1740, 0.74, t, traje="polar", arms=(25, 125), elbows=(0, 60), expr="smug" if mo < 0.2 else "happy", mouth=mo, look=(-0.4, -0.2))
    f = tinta(dr); img = acabado(f, T)
    if t > tl(6, 0.5):
        k = eob((t - tl(6, 0.5)) / 0.3); d = ImageDraw.Draw(img)
        copo(d, 840, 430, 80 * k + 1)
    nevada(img, t, 0.3, 0.3)
    return img, 0

@shot
def s08(t, D, T):    # Doña Polar, la jueza: -40 °C esta noche
    u = ease(t / D)
    cam = Cam(540, 1080, lerp(1.15, 1.25, u))
    dr = D_(cam); cielo(dr, t, 1250, noche=0.4); suelo(dr, 1300, t, 0.4)
    mo = boca(7, t)
    polar(dr, 480, 1960, 0.78, t, mouth=mo, expr="neutral" if mo < 0.3 else "shock", arm_r=40, arm_l=150 if t > tl(7, 0.5) else 20)
    f = tinta(dr); img = acabado(f, T)
    nombre(img, t - 0.1, "DOÑA POLAR", "jueza del concurso", col=(200, 60, 80))
    if t > tl(7, 0.45):
        k = clamp((t - tl(7, 0.45)) / 1.0)
        termometro(img, 900, 900, 0.7 - 0.6 * k, f"{int(lerp(0, -40, k))} °C", col=(90, 150, 240))
    nevada(img, t, 0.4, 0.4)
    return img, 0

@shot
def s09(t, D, T):    # PASO 2: la ventisca, nieve sobre los techos
    u = ease(t / D)
    cam = Cam(540, 1180, lerp(0.95, 1.03, u))
    dr = D_(cam); cielo(dr, t, 1300, noche=1.0); suelo(dr, 1300, t, 1.0)
    acc = clamp(t / D)
    iglu(dr, 240, 1500, 230, t, noche=1.0, luz=True)
    casa_hielo(dr, 790, 1480, 400, 380, t, sag=0.15 * acc, nieve_techo=acc, noche=1.0)
    f = tinta(dr); img = acabado(f, T)
    nevada(img, t, 1.4, 1.2)
    viento(img, t, 1.0)
    tarjeta_paso(img, t, 2, "LA VENTISCA")
    if t > tl(8, 0.7):
        d = ImageDraw.Draw(img); X, Y = cam.p(790, 1050)
        for j in range(3): flecha(d, X - 140 + j * 140, Y - 160, X - 140 + j * 140, Y - 30, (190, 220, 255), 16)
        d.text((X, Y - 220), "PESO", font=font(70), fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=INK)
    return img, 0

@shot
def s10(t, D, T):    # el techo plano se dobla… ¡CRAC!
    tc = tl(9, 0.62)
    cam = Cam(760, 1250, 1.25 if t < tc else 1.18)
    dr = D_(cam); cielo(dr, t, 1300, noche=1.0); suelo(dr, 1300, t, 1.0)
    sag = clamp(t / tc) * 0.9
    casa_hielo(dr, 790, 1600, 520, 480, t, sag=sag, nieve_techo=1.0, rota=1.0 if t > tc else 0.0, noche=1.0)
    if t > tc:
        cubito(dr, 860, 1700, 0.34, t, expr="shock", arm_r=170, arm_l=170, frio=True, nevado=True)
    f = tinta(dr)
    if tc < t < tc + 0.1: f += 120
    img = acabado(f, T)
    if t > tc:
        burst(img, "¡CRAC!", 540, 520, 190, t - tc, col=(190, 236, 255), ang=-8)
        d = ImageDraw.Draw(img)
        for k in range(8):   # trozos de hielo volando
            a = k * math.pi / 4 + 0.3; r = 600 * clamp((t - tc) / 0.8)
            px, py = cam.p(790 + math.cos(a) * r, 1300 + math.sin(a) * r * 0.6 + 400 * clamp((t - tc) / 0.8) ** 2)
            d.polygon([(px, py), (px + 40, py - 20), (px + 50, py + 20), (px + 10, py + 30)], fill=HIELO_L, outline=INK)
    nevada(img, t, 1.2, 1.1)
    sh = 16 * math.exp(-(t - tc) * 5) if t > tc else (3 * math.sin(t * 40) * clamp(t / tc))
    return img, sh

@shot
def s11(t, D, T):    # Barón con nieve encima: ¡mi techo, mi casa, mi nariz!
    cam = Cam(540, 1060, 1.55)
    dr = D_(cam); cielo(dr, t, 1300, noche=1.0); suelo(dr, 1300, t, 1.0)
    mo = boca(10, t)
    cubito(dr, 540, 1960, 0.72, t, mouth=mo, expr="sad" if mo < 0.2 else "shock", arm_r=165 + 10 * math.sin(t * 12), arm_l=165, frio=True, nevado=True)
    dr.ell(540, 1980, 420, 150, NIEVE)
    f = tinta(dr); img = acabado(f, T)
    for j, (txt, fr) in enumerate((("TECHO", 0.05), ("CASA", 0.38), ("NARIZ", 0.7))):
        if t > tl(10, fr):
            k = eob((t - tl(10, fr)) / 0.25); d = ImageDraw.Draw(img); y = 330 + j * 120
            d.text((540, y), txt, font=font(76 * k + 1), fill=(190, 230, 255), anchor="mm", stroke_width=10, stroke_fill=INK)
            d.line([(370, y), (710, y)], fill=(230, 60, 60), width=10)
    nevada(img, t, 0.8, 0.9)
    return img, 3 * math.sin(t * 35) * (t < 0.6)

@shot
def s12(t, D, T):    # PASO 3: la cúpula reparte el peso (diagrama) + persona parada encima
    cam = Cam(540, 960, 1.0)
    dr = D_(cam); plano_azul(dr)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    # techo plano (arriba) vs cúpula (abajo)
    d.rounded_rectangle([90, 230, 990, 360], radius=20, fill=(250, 246, 236), outline=INK, width=8)
    d.text((540, 295), "¿A DÓNDE VA EL PESO?", font=font(60), fill=INK, anchor="mm")
    y0 = 640; d.rectangle([180, y0 - 160, 420, y0], outline=(255, 255, 255), width=8)
    bend = 40 * (0.5 + 0.5 * math.sin(t * 4))
    d.line([(160, y0 - 160), (300, y0 - 160 + bend), (440, y0 - 160)], fill=(150, 220, 255), width=14)
    for j in range(3): flecha(d, 220 + j * 80, y0 - 320, 220 + j * 80, y0 - 190, (255, 120, 100), 14)
    check(img, 300, y0 + 90, False, 0.8)
    cx, cy, r = 760, 700, 200
    d.arc([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=(255, 255, 255), width=10)
    d.line([(cx - r - 40, cy), (cx + r + 40, cy)], fill=(160, 180, 220), width=6)
    k = (t * 0.8) % 1
    for sx in (-1, 1):   # el peso baja por la curva hacia el suelo
        for j in range(3):
            a = math.pi * (1.5 + sx * 0.5 * ((k + j / 3) % 1))
            px, py = cx + math.cos(a) * r, cy + math.sin(a) * r
            d.ellipse([px - 18, py - 18, px + 18, py + 18], fill=(255, 220, 90), outline=INK, width=4)
    check(img, cx, cy + 90, True, 0.8)
    tarjeta_paso(img, t, 3, "LA CÚPULA")
    if t > tl(11, 0.55):   # iglú grande con persona parada encima
        dr2 = D_(Cam(540, 1100, 1.0)); dr2.rrect(-600, -400, 1700, 2400, 0, (28, 58, 108), nolin=True)
        iglu(dr2, 540, 1700, 300, t)
        nico(dr2, 540, 1400, 0.42, t, traje="polar", arms=(150, 150), elbows=(0, 0), expr="happy")
        im2 = acabado(tinta(dr2), T)
        k2 = eob((t - tl(11, 0.55)) / 0.3); top = int(lerp(H, 700, k2)); box = (0, top)
        if top < H: img.paste(im2.crop((0, 700, W, 700 + H - top)), (0, top))
        d = ImageDraw.Draw(img); d.line([(0, box[1]), (W, box[1])], fill=INK, width=10)
    return img, 0

@shot
def s13(t, D, T):    # Doña Polar parada encima del iglú: ¡ni cruje!
    u = ease(t / D)
    cam = Cam(540, lerp(1050, 1000, u), lerp(1.0, 1.08, u))
    dr = D_(cam); cielo(dr, t, 1350, noche=0.3); suelo(dr, 1350, t, 0.3)
    casa_hielo(dr, 960, 1500, 300, 300, t, rota=1.0, noche=0.3)
    iglu(dr, 520, 1700, 360, t, noche=0.3)
    mo = boca(12, t); jump = abs(math.sin(t * 6)) * 40 if t < D * 0.6 else 0
    polar(dr, 520, 1340 - jump, 0.52, t, mouth=mo, expr="happy" if mo < 0.3 else "shock", arm_r=150, arm_l=150)
    f = tinta(dr); img = acabado(f, T)
    burst(img, "¡NI CRUJE!", 540, 330, 120, t - 0.2, col=(255, 236, 140), ang=-5)
    if t > tl(12, 0.6): check(img, 880, 900, True, 1.0)
    return img, (4 * math.sin(t * 40) if jump > 30 else 0)

@shot
def s14(t, D, T):    # dato: la nieve es hasta 95 % aire → como una cobija
    cam = Cam(540, 960, 1.0)
    dr = D_(cam); plano_azul(dr)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    cx, cy, R = 540, 860, 330   # lupa sobre la nieve
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(236, 244, 252), outline=INK, width=14)
    rng = np.random.default_rng(4)
    for k in range(26):
        a = rng.uniform(0, 2 * math.pi); r = rng.uniform(0, R - 60); px, py = cx + math.cos(a) * r, cy + math.sin(a) * r
        if k < 9: copo(d, px, py, 30, (150, 200, 240))
        else:
            rr = 14 + 8 * math.sin(t * 3 + k)
            d.ellipse([px - rr, py - rr, px + rr, py + rr], outline=(120, 170, 220), width=5)
    d.line([(cx + R * 0.7, cy + R * 0.7), (cx + R * 1.15, cy + R * 1.15)], fill=INK, width=50)
    d.line([(cx + R * 0.72, cy + R * 0.72), (cx + R * 1.12, cy + R * 1.12)], fill=(150, 100, 60), width=30)
    if t > tl(13, 0.4):
        k = clamp((t - tl(13, 0.4)) / 0.8); n = int(95 * k)
        d.rounded_rectangle([140, 250, 940, 420], radius=24, fill=(248, 231, 28), outline=INK, width=8)
        d.text((540, 335), f"{n} % AIRE", font=font(110), fill=INK, anchor="mm")
    if t > tl(13, 0.8):
        k = eob((t - tl(13, 0.8)) / 0.3)
        d.rounded_rectangle([200, 1300, 880, 1460], radius=24, fill=(250, 246, 236), outline=INK, width=8)
        d.text((540, 1380), "= COBIJA", font=font(90 * k + 1), fill=(200, 90, 60), anchor="mm")
    return img, 0

@shot
def s15(t, D, T):    # corte del iglú: túnel abajo atrapa el aire frío, el calor queda arriba
    cam = Cam(540, 960, 1.0)
    dr = D_(cam); plano_azul(dr)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    gy = 1200; cx, R = 640, 330
    d.rectangle([-10, gy, W + 10, gy + 400], fill=(220, 232, 246), outline=INK, width=6)
    d.pieslice([cx - R, gy - R, cx + R, gy + R], 180, 360, fill=(240, 246, 252), outline=INK, width=8)
    d.pieslice([cx - R + 50, gy - R + 50, cx + R - 50, gy + R - 50], 180, 360, fill=(70, 60, 90))
    d.rectangle([cx - R + 60, gy - 90, cx + R - 60, gy], fill=(150, 110, 80), outline=INK, width=5)   # plataforma
    d.rectangle([60, gy - 10, cx - R + 80, gy + 130], fill=(50, 50, 80), outline=INK, width=6)   # túnel hundido
    d.rectangle([cx - R + 40, gy - 10, cx - R + 90, gy + 130], fill=(50, 50, 80))
    d.text((200, gy + 220), "TÚNEL", font=font(60), fill=INK, anchor="mm")
    k = (t * 0.5) % 1
    for j in range(4):   # aire frío baja y se queda en el túnel
        ph = (k + j / 4) % 1
        px = lerp(120, cx - R + 60, (j % 2) * 0.5 + 0.2); py = gy + 20 + ph * 90
        d.ellipse([px - 22, py - 22, px + 22, py + 22], fill=FRIO, outline=INK, width=4)
    for j in range(5):   # calor sube y se queda arriba
        ph = (k + j / 5) % 1
        px = cx - 150 + j * 75 + 20 * math.sin(t * 3 + j); py = gy - 120 - ph * 130
        d.ellipse([px - 20, py - 20, px + 20, py + 20], fill=CALOR, outline=INK, width=4)
    if t > tl(14, 0.3):
        d.text((220, gy - 160), "AIRE FRÍO", font=font(58), fill=FRIO, anchor="mm", stroke_width=8, stroke_fill=INK)
        flecha(d, 220, gy - 110, 220, gy + 40, FRIO, 16)
    if t > tl(14, 0.75):
        d.text((cx, gy - R - 80), "CALORCITO", font=font(64), fill=CALOR, anchor="mm", stroke_width=8, stroke_fill=INK)
    d.rounded_rectangle([90, 250, 990, 400], radius=20, fill=(250, 246, 236), outline=INK, width=8)
    d.text((540, 325), "LA ENTRADA VA MÁS ABAJO", font=font(56), fill=INK, anchor="mm")
    return img, 0

@shot
def s16(t, D, T):    # Nico calientito dentro del iglú; termómetros afuera vs adentro
    cam = Cam(540, 1060, 1.35)
    dr = D_(cam)
    dr.rrect(-600, -400, 1700, 2400, 0, (70, 60, 90), nolin=True)
    for i in range(7):   # bloques de la pared interior
        y = 200 + i * 200
        dr.line([(-400, y), (1500, y)], (96, 86, 120), 6, nolin=True)
        for j in range(8): dr.line([(-300 + j * 240 + (i % 2) * 120, y), (-300 + j * 240 + (i % 2) * 120, y + 200)], (96, 86, 120), 6, nolin=True)
    dr.rrect(-400, 1700, 1500, 2400, 0, (150, 110, 80), nolin=True)
    dr.rrect(780, 1560, 840, 1700, 8, (230, 200, 160)); dr.ell(810, 1540, 18, 30, (255, 200, 80), nolin=True)   # vela
    mo = boca(15, t)
    nico(dr, 470, 1760, 0.72, t, traje="polar", arms=(150, 150) if t > tl(15, 0.6) else (30, 30), elbows=(20, 20), expr="happy", mouth=mo, look=(0.3, -0.2))
    f = tinta(dr); X, Y = cam.p(810, 1540); add_glow(f, X, Y, 300, (255, 180, 80), 0.6)
    img = acabado(f, T)
    termometro(img, 190, 900, 0.08, "AFUERA -40 °C", col=(90, 150, 240), h=300)
    if t > tl(15, 0.5):
        k = clamp((t - tl(15, 0.5)) / 0.6)
        termometro(img, 880, 900, 0.08 + 0.6 * k, "ADENTRO +40", col=(240, 90, 60), h=300)
    return img, 0

@shot
def s17(t, D, T):    # Barón congelado toca la puerta del iglú
    cam = Cam(500, 1100, 1.3)
    dr = D_(cam); cielo(dr, t, 1300, noche=1.0); suelo(dr, 1300, t, 1.0)
    iglu(dr, 820, 1700, 420, t, noche=1.0, luz=True)
    mo = boca(16, t)
    cubito(dr, 300, 1900, 0.62, t, mouth=mo, expr="sad" if mo < 0.25 else "shock", arm_r=100 + 30 * abs(math.sin(t * 9)) * (t < tl(16, 0.3)), arm_l=10, frio=True, nevado=True)
    f = tinta(dr); img = acabado(f, T)
    if t < tl(16, 0.35):
        burst(img, "TOC TOC", 760, 640, 90, t - 0.1, col=(255, 236, 140), ang=6)
    nevada(img, t, 1.0, 1.0)
    return img, 0

@shot
def s18(t, D, T):    # remate: el Barón vende cubitos de hielo en el Polo Norte. Cero clientes.
    u = ease(t / D)
    cam = Cam(540, lerp(1060, 1000, u), lerp(1.0, 1.06, u))
    dr = D_(cam); cielo(dr, t, 1300); suelo(dr, 1300, t)
    dr.rrect(560, 1420, 980, 1640, 10, (170, 120, 70), shade=True)   # puesto
    dr.rrect(540, 1380, 1000, 1430, 8, (200, 60, 70))
    for k in range(5): dr.rrect(600 + k * 70, 1330, 650 + k * 70, 1380, 8, HIELO)
    cubito(dr, 770, 1500, 0.42, t, expr="sad", arm_r=20, arm_l=20)
    foca(dr, 200, 1900, 0.55, t, face=1)
    persona(dr, lerp(-100, 300, ease(clamp(t / D))), 1820, 0.22, t, PAS[2], run=True, sombrero=False)
    f = tinta(dr); img = acabado(f, T)
    cartel(img, t - 0.3, "CUBITOS DE HIELO", "clientes: 0", y=230, c1=(50, 100, 170), c2=(200, 60, 60))
    if t > tl(17, 0.8): burst(img, "0", 880, 1000, 200, t - tl(17, 0.8), col=(255, 120, 100), ang=8)
    nevada(img, t, 0.4, 0.2)
    return img, 0

@shot
def s19(t, D, T):    # cierre + pregunta
    cam = Cam(540, 1000, 1.0)
    dr = D_(cam); rayos_fondo(dr, 540, 1000, -t, (18, 10, 30), (34, 20, 56))
    o = 1 - ease((t - D + 0.9) / 0.7)
    portal(dr, 540, 1080, 330, t, o)
    if t < D - 1.1:
        nico(dr, 540, 1560, 0.55, t, traje="polar", arms=(150, 30), elbows=(30, 0), expr="happy")
    f = tinta(dr); add_glow(f, 540, 1080, 450, (150, 120, 255), 0.5 * o)
    img = acabado(f, T); d = ImageDraw.Draw(img)
    if t > tl(18, 0.4):
        k = eob((t - tl(18, 0.4)) / 0.3)
        d.rounded_rectangle([70, 290, 1010, 560], radius=36, fill=(248, 231, 28), outline=INK, width=8)
        d.text((540, 375), "¿QUÉ OTRO SECRETO DE", font=font(56 * k + 1), fill=INK, anchor="mm")
        d.text((540, 470), "INGENIERÍA QUIERES VER?", font=font(56 * k + 1), fill=INK, anchor="mm")
        d.text((540, 640), "¡COMENTA!", font=font(80), fill=(255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=INK)
    return img, 0
def etiqueta(img, T, i):
    """Nombre de quien habla junto al subtítulo (lección @bastiankra.ia)."""
    sp = SPK[i]
    if sp not in SPKN or not (STARTS[i] + LEAD <= T < STARTS[i + 1]): return
    txt, col = SPKN[sp]; d = ImageDraw.Draw(img); f = font(40)
    w = f.getlength(txt) + 50
    d.rounded_rectangle([W / 2 - w / 2, 1548, W / 2 + w / 2, 1606], radius=18, fill=col, outline=INK, width=5)
    d.text((W / 2, 1577), txt, font=f, fill=(255, 255, 255), anchor="mm")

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
    if i > 0 and t < 0.06:
        img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), 0.5 * (1 - t / 0.06))
    badge(img, T)
    etiqueta(img, T, i)
    caption(img, T)
    return img

# ------------------------------------------------------------ sonido
def make_audio(path):
    from scipy.signal import butter, sosfilt
    sr = SR; n = int(TOTAL * sr) + sr; out = np.zeros(n)
    rng = np.random.default_rng(12)
    def add(s, sig, g=1.0):
        i0 = int(s * sr); i1 = min(n, i0 + len(sig))
        if 0 <= i0 < n: out[i0:i1] += g * sig[:i1 - i0]
    def seg(d): return np.arange(int(d * sr)) / sr
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    noise = rng.standard_normal(n)
    bp = lambda lo, hi: sosfilt(butter(2, [lo, hi], btype="band", fs=sr, output="sos"), noise)
    wh = bp(400, 3500); low = sosfilt(butter(2, 160, btype="low", fs=sr, output="sos"), noise); hi = bp(2000, 8000)
    S_ = STARTS
    def musica(t0, t1, vol=1.0, e8=0.16, mel=None):   # marcha de ciudad (bajo + xilófono + bombo)
        mel = mel or [72, 74, 76, 79, 77, 76, 74, 71, 72, 76, 79, 81, 79, 77, 76, 74]
        bass = [48, 45, 41, 43]
        k = 0; s = t0
        while s < t1:
            x = seg(e8 * 1.5); m = mel[k % len(mel)]
            add(s, vol * 0.05 * np.sin(2 * np.pi * hz(m) * x) * np.exp(-x * 14) + vol * 0.02 * np.sin(4 * np.pi * hz(m) * x) * np.exp(-x * 20))
            if k % 2 == 0:
                xb = seg(e8 * 2); bm = bass[(k // 8) % len(bass)]
                add(s, vol * 0.1 * np.exp(-xb * 4) * np.sin(2 * np.pi * hz(bm) * xb))
            if k % 4 == 0: add(s, vol * 0.22 * np.exp(-seg(0.2) * 25) * np.sin(2 * np.pi * 55 * seg(0.2)))
            if k % 4 == 2: add(s, vol * 0.07 * wh[:len(x)] * np.exp(-x * 30))
            k += 1; s += e8
    def clonc(t0, g=0.5):   # golpe metálico (parciales inarmónicos)
        x = seg(1.6)
        sig = sum(np.sin(2 * np.pi * f * x) * np.exp(-x * dmp) for f, dmp in ((180, 3), (433, 4), (771, 5), (1190, 6), (1680, 8)))
        add(t0, g * 0.25 * sig); add(t0, g * 0.6 * low[:len(x)] * np.exp(-x * 6))
    def trueno(t0, g=0.6, crack=True):
        x = seg(3.0)
        rum = sosfilt(butter(2, 120, btype="low", fs=sr, output="sos"), rng.standard_normal(len(x)))
        rum = rum / (np.max(np.abs(rum)) + 1e-9) * (np.exp(-x * 1.2) * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * x) ** 2))
        add(t0, g * rum)
        if crack:
            xc = seg(0.35); add(t0, g * 0.8 * hi[:len(xc)] / (np.max(np.abs(hi[:len(xc)])) + 1e-9) * np.exp(-xc * 14))
    def zap(t0, d=1.0, g=0.12):
        x = seg(d); saw = 2 * ((x * 120) % 1) - 1
        add(t0, g * saw * (0.6 + 0.4 * np.sin(2 * np.pi * 37 * x)) * np.sin(np.pi * x / d))
    def viento_s(t0, d, g=0.06):
        x = seg(d); add(t0, g * bp(300, 1800)[:len(x)] * (0.6 + 0.4 * np.sin(2 * np.pi * 0.4 * x)) * np.clip(x / 1.0, 0, 1) * np.clip((x[-1] - x) / 1.0, 0, 1))
    def crac(t0, g=0.6):
        for j in range(5):
            x = seg(0.08); add(t0 + j * 0.05, g * 0.5 * hi[:len(x)] / (np.max(np.abs(hi[:len(x)])) + 1e-9) * np.exp(-x * 40))
        x = seg(1.0); add(t0 + 0.2, g * 0.8 * low[:len(x)] / (np.max(np.abs(low[:len(x)])) + 1e-9) * np.exp(-x * 4))
    def campanitas(t0, g=0.08):
        for j, m in enumerate((84, 88, 91, 96)):
            x = seg(0.8); add(t0 + j * 0.08, g * np.sin(2 * np.pi * hz(m) * x) * np.exp(-x * 5))
    MEL = [76, 79, 81, 79, 76, 72, 74, 76, 79, 84, 83, 81, 79, 76, 74, 72]
    musica(0, S_[8], 0.9, 0.17, MEL)
    x = seg(1.2); add(S_[1] + 0.1, 0.12 * np.sin(2 * np.pi * (200 + 600 * x) * x) * np.sin(np.pi * x / 1.2))   # portal
    x = seg(0.5); add(S_[1] + 1.3, 0.4 * np.exp(-x * 9) * bp(200, 2000)[:len(x)])   # aterrizaje en la nieve (puf)
    campanitas(S_[0] + 0.2); campanitas(S_[2] + 0.3, 0.06)
    for j in range(6): x = seg(0.1); add(S_[3] + 0.5 + j * 0.22, 0.12 * np.exp(-x * 30) * bp(1500, 5000)[:len(x)])   # serrucho en la nieve
    for j in range(5): x = seg(0.06); add(S_[5] + 0.4 + j * 0.5, 0.2 * np.exp(-x * 60) * hi[:len(x)])   # clics de fotos
    viento_s(S_[7], S_[16] - S_[7], 0.05)
    viento_s(S_[8], S_[10] - S_[8], 0.09)
    zap(S_[9] + 0.2, tl(9, 0.62) - 0.2, 0.05)   # crujido del techo
    crac(S_[9] + tl(9, 0.62), 0.8)
    for j in range(3): x = seg(0.3); add(S_[10] + tl(10, 0.1 + j * 0.33), 0.1 * np.sin(2 * np.pi * (500 - 300 * x) * x) * np.exp(-x * 4))
    x = seg(1.4); add(S_[11] + tl(11, 0.55), 0.12 * np.exp(-x * 1.2) * (np.sin(2 * np.pi * 523 * x) + np.sin(2 * np.pi * 659 * x) + np.sin(2 * np.pi * 784 * x)) / 3)
    for j in range(4): x = seg(0.25); add(S_[12] + 0.1 + j * 0.26, 0.4 * np.exp(-x * 14) * np.sin(2 * np.pi * 60 * x))   # saltos de la osa
    campanitas(S_[13] + 0.3, 0.07); campanitas(S_[15] + 0.5, 0.07)
    for j in range(2): x = seg(0.12); add(S_[16] + 0.15 + j * 0.3, 0.35 * np.exp(-x * 30) * np.sin(2 * np.pi * 180 * x))   # toc toc
    x = seg(0.8); add(S_[17] + tl(17, 0.8), 0.1 * np.sin(2 * np.pi * (300 - 200 * x) * x) * np.exp(-x * 2))   # cero clientes (trombón triste)
    musica(S_[17], TOTAL, 0.8, 0.15, MEL)
    for k in range(1, len(S_) - 1):
        x = seg(0.3); add(S_[k] - 0.08, 0.12 * wh[:len(x)] * np.sin(np.pi * x / 0.3))
    for k in (3, 8, 11):
        x = seg(0.5); add(S_[k] + 0.15, 0.2 * wh[:len(x)] * np.sin(np.pi * x / 0.5)); x = seg(0.2); add(S_[k] + 0.4, 0.2 * np.exp(-x * 20) * np.sin(2 * np.pi * 900 * x))
    out = np.tanh(out * 1.3); out = out / (np.max(np.abs(out)) + 1e-9) * 0.3
    voice = np.zeros(n)
    for k, v in enumerate(VOZ):
        i0 = int((STARTS[k] + LEAD) * sr); i1 = min(n, i0 + len(v)); voice[i0:i1] += v[:i1 - i0] / (np.max(np.abs(v)) + 1e-9)
    voice *= 0.9
    env = np.convolve(np.abs(voice), np.ones(4410) / 4410, mode="same")
    mixx = out * (1 - 0.5 * np.clip(env / 0.05, 0, 1)) + voice
    mixx = mixx[:int(TOTAL * sr)]; tt = np.arange(len(mixx)) / sr
    mixx *= np.clip((TOTAL - tt) / 0.5, 0, 1); mixx = mixx / np.max(np.abs(mixx)) * 0.95
    wavfile.write(path, sr, (mixx * 32767).astype(np.int16))
if __name__ == "__main__":
    if os.environ.get("PREVIEW"):
        ts = [float(x) for x in os.environ["PREVIEW"].split(",")] if os.environ["PREVIEW"] != "all" else [STARTS[k] + DURS[k] * 0.6 for k in range(len(SHOTS))]
        ims = [frame(T).resize((270, 480)) for T in ts]
        sheet = Image.new("RGB", (270 * 6, 480 * ((len(ims) + 5) // 6)))
        for k, im in enumerate(ims): sheet.paste(im, ((k % 6) * 270, (k // 6) * 480))
        sheet.save("sheet.png"); print("TOTAL", round(TOTAL, 2), [round(s, 2) for s in STARTS]); sys.exit()
    if os.environ.get("BIG"):
        for k, T in enumerate(os.environ["BIG"].split(",")): frame(float(T)).save(f"big{k}.png")
        sys.exit()
    if os.environ.get("PART"):
        i, n = map(int, os.environ["PART"].split("/")); N = int(TOTAL * FPS)
        a, b = N * i // n, N * (i + 1) // n
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-tune", "animation", "-pix_fmt", "yuv420p", f"part{i}.mp4"], stdin=subprocess.PIPE)
        for k in range(a, b):
            p.stdin.write(frame(k / FPS).convert("RGB").tobytes())
            if k % 200 == 0: print(f"{k}/{b}", flush=True)
        p.stdin.close(); p.wait(); print("parte lista", i); sys.exit()
    if os.environ.get("JOIN"):
        make_audio("audio.wav"); n = int(os.environ["JOIN"])
        open("parts.txt", "w").write("".join(f"file 'part{i}.mp4'\n" for i in range(n)))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "parts.txt", "-i", "audio.wav", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT], check=True)
        print("listo", OUT, TOTAL); sys.exit()
    make_audio("audio.wav")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", "audio.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-tune", "animation", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    N = int(TOTAL * FPS)
    for k in range(N):
        p.stdin.write(frame(k / FPS).convert("RGB").tobytes())
        if k % 300 == 0: print(f"{k}/{N}", flush=True)
    p.stdin.close(); p.wait(); print("listo", OUT, TOTAL)
