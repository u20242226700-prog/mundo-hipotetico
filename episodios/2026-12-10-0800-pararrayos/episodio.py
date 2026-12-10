#!/usr/bin/env python3
"""¿Por qué los edificios tienen una VARILLA en la punta? (formato "¿Por qué…?" de días pares, 2026-12-10 08:00)
Estilo vector + cómic (motor/vc.py v2). Nueva York, 1930. Nico con traje de OBRERO (casco blanco con banda turquesa).
Rival: Don Dorado (millonario, torre con corona de oro). Villano cómico: Nubarrón (nube de tormenta gruñona).
Dato: el rayo suele caer en lo más alto, puntiagudo y aislado (NWS); el pararrayos le da al rayo un camino fácil por un
cable hasta el suelo, sin pasar por el edificio. El Empire State recibe en promedio unos 23 rayos al año (NWS / NOAA;
su antena hace de pararrayos, Live Science)."""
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
SPKN = {"D": ("DON DORADO", (196, 146, 30)), "B": ("NUBARRÓN", (84, 92, 140)), "N": ("NICO", (40, 186, 204))}
DURS = [len(v) / SR + LEAD + 0.15 for v in VOZ]
DURS[0] += 0.4; DURS[1] += 1.0; DURS[10] += 0.6; DURS[12] += 0.4; DURS[16] += 0.5; DURS[17] += 0.6
CHUNKS = [
    [("¿Por qué", []), ("los edificios", ["edificios"]), ("altos tienen", []), ("una varilla", ["varilla"]), ("de metal", []), ("en la punta…", ["punta…"]), ("si se ve", []), ("tan fea?", ["fea?"])],
    [("Nico cruza", []), ("el portal", ["portal"]), ("y aterriza", []), ("en Nueva York,", ["York,"]), ("en 1930:", ["1930:"]), ("la ciudad quiere", []), ("la torre", []), ("más alta", ["alta"]), ("del mundo", [])],
    [("¡Soy", []), ("Don Dorado!", ["Dorado!"]), ("Mi torre", []), ("tendrá una corona", ["corona"]), ("de oro", ["oro"]), ("en la punta.", []), ("¡Nada de", []), ("palitos feos!", ["feos!"])],
    [("Uno.", ["Uno."]), ("Nico hace", []), ("algo rarísimo:", ["rarísimo:"]), ("en la punta", []), ("de su torre", []), ("pone una varilla", ["varilla"]), ("de metal…", []), ("con un cable grueso", ["cable"]), ("que baja", []), ("hasta el suelo", ["suelo"])],
    [("¿Un palito?", ["¿Un", "palito?"]), ("¡Tu torre", []), ("parece un cepillo", ["cepillo"]), ("de dientes!", []), ("¡Ja, ja!", [])],
    [("La corona", []), ("brilla,", ["brilla,"]), ("los turistas", []), ("se van con", []), ("Don Dorado…", ["Dorado…"]), ("y Nico", []), ("se queda solo", ["solo"]), ("con su palito", [])],
    [("Tranquilos.", ["Tranquilos."]), ("Esperen a que", []), ("llegue", []), ("la tormenta", ["tormenta"])],
    [("Dos.", ["Dos."]), ("Esa noche", []), ("llega Nubarrón,", ["Nubarrón,"]), ("la nube", []), ("más gruñona", ["gruñona"]), ("del cielo", [])],
    [("¡Jo, jo, jo!", []), ("Yo siempre", []), ("busco", []), ("lo más alto", ["alto"]), ("y puntiagudo", ["puntiagudo"]), ("de la ciudad", [])],
    [("Y es verdad:", []), ("el rayo", ["rayo"]), ("suele caer", []), ("en lo más alto,", ["alto,"]), ("puntiagudo", ["puntiagudo"]), ("y solitario", ["solitario"])],
    [("¡Bum!", ["¡Bum!"]), ("El rayo cae", []), ("en la corona", ["corona"]), ("de oro…", []), ("la electricidad", ["electricidad"]), ("baja por dentro", []), ("de la torre…", []), ("¡y le chamusca", ["chamusca"]), ("el bigote", []), ("a Don Dorado!", [])],
    [("¡Mi corona!", ["corona!"]), ("¡Mi bigote!", ["bigote!"]), ("¡Mi peinado!", ["peinado!"])],
    [("Tres.", ["Tres."]), ("El siguiente rayo", []), ("cae en la varilla", ["varilla"]), ("de Nico…", []), ("y no pasa", []), ("nada", ["nada"])],
    [("¡La varilla", ["varilla"]), ("no espanta", []), ("al rayo:", []), ("le da un camino", []), ("fácil", ["fácil"]), ("por el cable", ["cable"]), ("hasta el suelo,", ["suelo,"]), ("sin tocar", []), ("la torre!", [])],
    [("Por eso", []), ("el Empire State", ["Empire", "State"]), ("de Nueva York", []), ("recibe unos", []), ("veintitrés rayos", ["veintitrés"]), ("al año…", []), ("y ni se despeina", ["despeina"])],
    [("¡Bah!", ["¡Bah!"]), ("¡Ese palito", ["palito"]), ("me quita", []), ("toda la diversión!", ["diversión!"])],
    [("¿Y Don", []), ("Dorado?", ["Dorado?"]), ("Ahora su corona", []), ("tiene cien varillas…", ["cien"]), ("y parece", []), ("un puercoespín", ["puercoespín"]), ("de oro", [])],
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

def persona(dr, x, y, s, t, col, ph=0.0, dizzy=False, run=False):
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



# ------------------------------------------------------------ paleta / escenario: Nueva York 1930, dos torres
PAS = [(220, 80, 80), (80, 120, 210), (240, 180, 60), (120, 180, 100), (180, 100, 200)]
GOLD = (246, 200, 60); GOLD_D = (196, 140, 30)
COBRE = (214, 120, 60)
EDIF = [(214, 140, 110), (226, 200, 150), (150, 170, 196), (196, 160, 170), (170, 186, 160), (220, 206, 186)]
TORRE_N = (176, 186, 200); TORRE_D = (236, 214, 160)
CALLE = (96, 96, 108); ACERA = (186, 180, 170)

def nube(dr, x, y, s, c):
    for (dx, dy, r) in [(-90, 10, 70), (0, -20, 95), (95, 5, 72), (40, 30, 80), (-40, 30, 70)]:
        dr.ell(x + dx * s, y + dy * s, r * s * 1.3, r * s * 0.8, c, nolin=True)

def cielo(dr, t, hor, noche=0.0):
    top = mix((96, 166, 226), (16, 18, 44), noche); bot = mix((250, 222, 180), (58, 54, 96), noche)
    cielo_degradado(dr, -1600, hor, top, bot, bandas=10)
    for k in range(5):
        x = 1800 - ((k * 620 + t * (22 + 30 * noche)) % 3200)
        nube(dr, x, 80 + (k % 3) * 170, 0.9 + 0.3 * (k % 2), mix((255, 250, 244), (54, 58, 90), noche))

def skyline(dr, hor, noche=0.0, seed=0):
    """Edificios lejanos de los años 30 (más claros) + cercanos."""
    for capa, (yy, hk, fade) in enumerate(((hor - 60, 1.3, 0.45), (hor, 0.9, 0.0))):
        x = -1000; k = capa * 3 + seed
        while x < 2100:
            w = 170 + (k * 67) % 130; h = (300 + (k * 131) % 420) * hk
            c = mix(mix(EDIF[k % len(EDIF)], (186, 196, 222), fade), (40, 44, 74), noche * 0.8)
            dr.rrect(x, yy - h, x + w, yy + 10, 3, c, nolin=capa == 0)
            dr.rrect(x + w * 0.2, yy - h - 60, x + w * 0.8, yy - h + 4, 3, c, nolin=capa == 0)
            if capa == 1:
                for r in range(int(h // 90)):
                    for cc in range(3):
                        wx = x + w * (0.12 + cc * 0.3); wy = yy - h + 30 + r * 90
                        lit = (k + r * 3 + cc) % 4 == 0
                        dr.rrect(wx, wy, wx + w * 0.16, wy + 46, 2, (250, 220, 120) if (lit and noche > 0.3) else mix((130, 160, 196), (50, 56, 90), noche), nolin=True)
            x += w + 18; k += 1

def suelo(dr, hor, noche=0.0):
    dr.rrect(-2000, hor, 3000, 3200, 0, mix(ACERA, (60, 60, 80), noche * 0.7), nolin=True)
    dr.rrect(-2000, hor + 120, 3000, 3200, 0, mix(CALLE, (40, 40, 56), noche * 0.7), nolin=True)
    for k in range(-3, 20):
        dr.rrect(k * 160, hor + 260, k * 160 + 90, hor + 280, 2, (230, 220, 160), nolin=True)

def torre(dr, x, base, w, h, col, tipo="nico", t=0.0, noche=0.0, rods=0, obra=0.0, cable=True):
    """Rascacielos art déco con 3 escalones. tipo: nico (varilla + cable), dorado (corona de oro), empire (antena).
    Devuelve (x, y) de la punta."""
    c = mix(col, (60, 64, 96), noche * 0.6)
    tiers = [(1.0, 0.55), (0.72, 0.28), (0.46, 0.17)]
    y = base
    for k, (fw, fh) in enumerate(tiers):
        ww = w * fw; hh = h * fh
        dr.rrect(x - ww / 2, y - hh, x + ww / 2, y + 4, 4, c, shade=True)
        dr.rrect(x - ww / 2 - 10, y - hh - 16, x + ww / 2 + 10, y - hh + 6, 3, mix(c, INK, 0.25))
        if not (obra > 0 and k == 2):
            nr = max(1, int(hh // 70)); nc = max(2, int(ww // 60))
            for r in range(nr):
                for cc in range(nc):
                    wx = x - ww / 2 + ww * (cc + 0.25) / nc; wy = y - hh + 30 + r * (hh - 40) / nr
                    lit = noche > 0.3 and (r * 7 + cc * 3 + k) % 3 == 0
                    dr.rrect(wx, wy, wx + ww * 0.5 / nc, wy + (hh - 40) / nr * 0.55, 2, (252, 224, 120) if lit else mix((150, 186, 220), (40, 46, 80), noche), nolin=True)
        else:   # vigas de acero en obra
            for j in range(4):
                yy = y - hh * j / 3
                dr.rrect(x - ww / 2, yy - 10, x + ww / 2, yy + 10, 2, (210, 90, 50))
            for j in range(4):
                xx = x - ww / 2 + ww * j / 3
                dr.rrect(xx - 9, y - hh, xx + 9, y, 2, (210, 90, 50))
        y -= hh
    top = y - 16
    if tipo == "nico":
        L = h * 0.13
        dr.rrect(x - 7, top - L, x + 7, top + 4, 3, (150, 150, 166))
        dr.poly([(x - 14, top - L + 6), (x + 14, top - L + 6), (x, top - L - 34)], (190, 190, 206))
        if cable:   # cable de cobre por el costado hasta el suelo + barra enterrada
            ex = x + w / 2 + 16
            dr.line([(x + 6, top - L * 0.4), (x + w * 0.23 + 10, top), (x + w * 0.23 + 10, base - h * 0.72 + 30), (x + w * 0.36 + 12, base - h * 0.72 + 30), (x + w * 0.36 + 12, base - h * 0.55 + 20), (ex, base - h * 0.55 + 20), (ex, base + 30)], COBRE, 9)
            dr.rrect(ex - 30, base + 20, ex + 30, base + 40, 4, (120, 120, 130))
        return (x, top - L - 34)
    if tipo == "dorado":
        cw = w * 0.5; ch = h * 0.09
        pts = [(x - cw / 2, top)]
        for j in range(5):
            pts += [(x - cw / 2 + cw * (j + 0.5) / 5, top - ch), (x - cw / 2 + cw * (j + 1) / 5, top - ch * 0.4)]
        pts[-1] = (x + cw / 2, top)
        dr.poly(pts, GOLD, shade=True)
        for j in range(5):
            dr.ell(x - cw / 2 + cw * (j + 0.5) / 5, top - ch - 10, 14, 14, (230, 60, 80) if j % 2 else TURQ)
        dr.rrect(x - cw / 2, top - ch * 0.35, x + cw / 2, top, 4, GOLD_D)
        for j in range(rods):   # cien varillas (remate): abanico de púas
            a = math.radians(-170 + 160 * (j + 0.5) / rods)
            r0 = cw * 0.35; r1 = cw * (0.62 + 0.12 * ((j * 7) % 3))
            dr.line([(x + math.cos(a) * r0, top - ch * 0.5 + math.sin(a) * r0), (x + math.cos(a) * r1, top - ch * 0.5 + math.sin(a) * r1)], (170, 170, 186), 6)
        return (x, top - ch - 20)
    if tipo == "empire":
        dr.rrect(x - w * 0.12, top - h * 0.08, x + w * 0.12, top + 4, 3, c, shade=True)
        dr.rrect(x - 8, top - h * 0.2, x + 8, top - h * 0.08, 3, (150, 150, 166))
        return (x, top - h * 0.2)

def rayo(img, p0, p1, seed, w=14, ramas=2, a=1.0):
    """Rayo en zigzag con resplandor, dibujado sobre la imagen final."""
    if a <= 0.02: return img
    rng = np.random.default_rng(seed)
    def camino(q0, q1, n, amp):
        pts = [q0]; dx, dy = q1[0] - q0[0], q1[1] - q0[1]; L = math.hypot(dx, dy) + 1e-6
        nx, ny = -dy / L, dx / L
        for k in range(1, n):
            u = k / n; o = rng.uniform(-amp, amp)
            pts.append((q0[0] + dx * u + nx * o, q0[1] + dy * u + ny * o))
        return pts + [q1]
    main = camino(p0, p1, 11, 70)
    br = []
    for j in range(ramas):
        i = rng.integers(2, 7); q = main[i]
        br.append(camino(q, (q[0] + rng.uniform(-260, 260), q[1] + rng.uniform(150, 320)), 5, 40))
    glow = Image.new("L", img.size, 0); g = ImageDraw.Draw(glow)
    g.line(main, fill=255, width=int(w * 4)); [g.line(b, fill=160, width=int(w * 2)) for b in br]
    glow = glow.filter(ImageFilter.GaussianBlur(28))
    arr = np.asarray(img).astype(np.float32) + (np.asarray(glow).astype(np.float32)[..., None] / 255) * np.array([150, 170, 255], np.float32) * a
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(img)
    for b in br: d.line(b, fill=(220, 230, 255), width=max(3, int(w * 0.5)), joint="curve")
    d.line(main, fill=(200, 210, 255), width=int(w * 1.6), joint="curve")
    d.line(main, fill=(255, 255, 250), width=int(w * 0.8), joint="curve")
    return img

def chispas(img, x, y, t, n=10, r=120):
    d = ImageDraw.Draw(img)
    for k in range(n):
        a = k * 2 * math.pi / n + t * 3; rr = r * (0.6 + 0.4 * math.sin(t * 20 + k))
        d.line([(x + math.cos(a) * rr * 0.4, y + math.sin(a) * rr * 0.4), (x + math.cos(a) * rr, y + math.sin(a) * rr)], fill=(255, 240, 120), width=7)

def humo(dr, x, y, t, s=1.0, n=4):
    for k in range(n):
        ph = (t * 0.8 + k / n) % 1
        dr.ell(x + 40 * math.sin(ph * 6 + k) * s, y - ph * 260 * s, (40 + 60 * ph) * s, (36 + 50 * ph) * s, mix((90, 90, 96), (170, 170, 176), ph), nolin=True)

def persona(dr, x, y, s, t, col, ph=0.0, run=False, sombrero=True):
    S = lambda v: v * s
    b = S(10) * abs(math.sin(t * (14 if run else 2) + ph))
    for sx in (-1, 1):
        a = math.sin(t * 14 + ph) * 0.6 * sx if run else 0
        dr.line([(x + sx * S(25), y - S(160)), (x + sx * S(25) + math.sin(a) * S(140), y - S(10))], (40, 40, 50), S(26))
    dr.rrect(x - S(70), y - S(400) - b, x + S(70), y - S(150) - b, S(40), col, shade=True)
    hx, hy = x, y - S(500) - b
    dr.ell(hx, hy, S(95), S(100), (236, 196, 160), shade=True)
    for sx in (-1, 1):
        ex = hx + sx * S(35)
        dr.ell(ex, hy - S(10), S(16), S(19), (255, 255, 255)); dr.ell(ex, hy - S(8), S(8), S(10), INK)
    dr.ell(hx, hy + S(50), S(24), S(10 + 12 * run), (100, 24, 34))
    if sombrero:   # sombrero fedora de los años 30
        dr.rrect(hx - S(130), hy - S(70), hx + S(130), hy - S(50), S(8), (60, 50, 50))
        dr.rrect(hx - S(80), hy - S(150), hx + S(80), hy - S(60), S(20), (70, 58, 58))
        dr.rrect(hx - S(80), hy - S(90), hx + S(80), hy - S(70), S(2), mix(col, INK, 0.3))

@personaje
def dorado(dr, x, y, s, t, mouth=0.0, expr="smug", arm_r=30, arm_l=30, look=(0, 0), chamuscado=False, sweat=False):
    """Don Dorado: millonario de 1930. Barriga redonda, traje dorado, chistera dorada, monóculo y bigote de manubrio.
    Chamuscado: cara tiznada, pelo parado, bigote frito, sin sombrero. (x, y) = pies. Alto ≈ 1150*s."""
    S = lambda v: v * s
    bob = S(6) * math.sin(t * 2.6)
    skin = (240, 196, 160) if not chamuscado else (150, 120, 104)
    suit = GOLD if not chamuscado else (150, 120, 70)
    for sx in (-1, 1):
        dr.rrect(x + sx * S(60) - S(34), y - S(360), x + sx * S(60) + S(34), y - S(30), S(10), (60, 46, 30))
        dr.ell(x + sx * S(74), y - S(24), S(66), S(30), (30, 24, 26))
    dr.ell(x, y - S(560) + bob, S(230), S(260), suit, shade=True)
    dr.poly([(x - S(60), y - S(800) + bob), (x + S(60), y - S(800) + bob), (x, y - S(560) + bob)], (250, 250, 246))
    dr.poly([(x - S(40), y - S(790) + bob), (x, y - S(740) + bob), (x + S(40), y - S(790) + bob), (x, y - S(764) + bob)], (180, 30, 50))   # moño
    for k in range(3): dr.ell(x, y - S(640) + S(k * 90) + bob, S(14), S(14), GOLD_D)
    dr.line([(x - S(120), y - S(600) + bob), (x - S(60), y - S(560) + bob), (x - S(10), y - S(600) + bob)], (250, 230, 120), S(6), nolin=True)   # cadena de reloj
    for sx, ang in ((-1, arm_l), (1, arm_r)):
        shx, shy = x + sx * S(200), y - S(720) + bob
        a = math.radians(ang)
        ex, ey = shx + sx * math.sin(a) * S(170), shy + math.cos(a) * S(170)
        hx_, hy_ = ex + sx * math.sin(a) * S(140), ey + math.cos(a) * S(140)
        dr.line([(shx, shy), (ex, ey), (hx_, hy_)], suit, S(66))
        dr.ell(hx_, hy_, S(40), S(40), (250, 250, 246))
    hx, hy = x, y - S(980) + bob
    dr.ell(hx, hy, S(165), S(160), skin, shade=True)
    for sx in (-1, 1): dr.ell(hx + sx * S(160), hy + S(10), S(28), S(40), skin)
    if chamuscado:   # pelo parado en púas + humo
        for j in range(9):
            a = math.radians(-160 + 140 * j / 8)
            dr.poly([(hx + math.cos(a) * S(120), hy + math.sin(a) * S(120)), (hx + math.cos(a) * S(250) + S(12) * math.sin(t * 30 + j), hy + math.sin(a) * S(250)), (hx + math.cos(a + 0.2) * S(120), hy + math.sin(a + 0.2) * S(120))], (40, 34, 34))
    else:   # chistera dorada
        dr.rrect(hx - S(200), hy - S(150), hx + S(200), hy - S(115), S(10), (40, 34, 30))
        dr.rrect(hx - S(125), hy - S(400), hx + S(125), hy - S(130), S(12), GOLD, shade=True)
        dr.rrect(hx - S(125), hy - S(200), hx + S(125), hy - S(160), S(2), (40, 34, 30))
    tilt = {"smug": -10, "angry": 24, "shock": -26, "happy": -14, "sad": -30}.get(expr, 0)
    for sx in (-1, 1):
        ex, ey = hx + sx * S(60), hy - S(20)
        r = 24 if expr == "shock" or chamuscado else 18
        dr.ell(ex, ey, S(r + 10), S(r + 14), (255, 255, 255))
        if expr == "smug" and not chamuscado:
            dr.chord(ex + look[0] * S(6), ey + S(4), S(14), S(12), 0, 180, INK)
        else:
            dr.ell(ex + look[0] * S(8), ey + look[1] * S(8), S(r * 0.55), S(r * 0.6), INK)
        dr.line([(ex - S(36), ey - S(56) + sx * S(tilt) * 0.5), (ex + S(36), ey - S(56) - sx * S(tilt) * 0.5)], (60, 40, 30), S(14))
    X, Y0 = dr.cam.p(hx + S(60), hy - S(20)); rr = dr.cam.s(S(46))   # monóculo
    if not chamuscado:
        dr.d.ellipse([X - rr, Y0 - rr, X + rr, Y0 + rr], outline=GOLD_D, width=max(3, int(dr.cam.s(S(9)))))
        dr.line([(hx + S(100), hy + S(10)), (hx + S(140), hy + S(180))], GOLD_D, S(5), nolin=True)
    dr.ell(hx, hy + S(30), S(30), S(26), mix(skin, (230, 120, 110), 0.4))   # nariz
    if chamuscado:   # bigote frito: chiquito y rizado
        for j in range(5): dr.ell(hx - S(50) + S(j * 25), hy + S(70), S(16), S(12), (40, 34, 34))
    else:   # bigote de manubrio
        for sx in (-1, 1):
            dr.ell(hx + sx * S(55), hy + S(70), S(62), S(22), (90, 60, 30))
            dr.ell(hx + sx * S(118), hy + S(50), S(20), S(20), (90, 60, 30))
    mo = clamp(mouth) if expr != "shock" else max(clamp(mouth), 0.6)
    if mo > 0.06 or expr in ("shock", "happy"):
        dr.chord(hx, hy + S(96), S(56), S(18 + 46 * max(mo, 0.35)), 0, 180, (100, 24, 34))
        dr.rrect(hx - S(40), hy + S(96), hx + S(40), hy + S(108), S(4), (255, 255, 255), nolin=True)
    else:
        dr.line([(hx - S(40), hy + S(104)), (hx + S(40), hy + S(98))], (100, 24, 34), S(8))
    if sweat:
        for k in range(2):
            ph = (t * 1.5 + k * 0.5) % 1
            dr.ell(hx + S(180) + S(k * 30), hy - S(60) + ph * S(160), S(14), S(20), (150, 210, 250))
    return dict(head=(hx, hy))

@personaje(suelo=False)
def nubarron(dr, x, y, s, t, mouth=0.0, expr="angry", look=(0, 0)):
    """Nubarrón: nube de tormenta gruñona con cara. (x, y) = centro. Ancho ≈ 900*s."""
    S = lambda v: v * s
    bob = S(14) * math.sin(t * 1.8)
    y = y + bob
    for (dx, dy, r) in [(-300, 60, 170), (-150, -40, 220), (60, -90, 250), (260, -10, 210), (360, 90, 150), (0, 110, 260), (-260, 140, 150), (220, 140, 170)]:
        dr.ell(x + S(dx), y + S(dy), S(r), S(r * 0.82), (88, 94, 128), shade=True)
    for (dx, dy, r) in [(-150, -90, 130), (60, -150, 150), (250, -60, 110)]:
        dr.ell(x + S(dx), y + S(dy), S(r), S(r * 0.6), (122, 128, 162), nolin=True)
    tilt = {"angry": 30, "laugh": 18, "pout": -24, "sad": -28}.get(expr, 0)
    for sx in (-1, 1):
        ex, ey = x + sx * S(110), y - S(10)
        if expr == "laugh":
            dr.chord(ex, ey + S(10), S(44), S(34), 180, 360, INK)
        else:
            dr.ell(ex, ey, S(52), S(58), (255, 255, 240))
            dr.ell(ex + look[0] * S(14), ey + S(10) + look[1] * S(14), S(24), S(28), INK)
            dr.ell(ex + look[0] * S(14) - S(8), ey + look[1] * S(14), S(8), S(8), (255, 255, 255), nolin=True)
        dr.line([(ex - S(64), ey - S(80) + sx * S(tilt)), (ex + S(64), ey - S(80) - sx * S(tilt))], (40, 40, 60), S(26))
    mo = clamp(mouth)
    if expr == "pout":
        dr.chord(x, y + S(150), S(70), S(30 + 30 * mo), 180, 360, (60, 20, 40))
    else:
        dr.chord(x, y + S(110), S(100), S(30 + 70 * max(mo, 0.25 if expr == "laugh" else 0.1)), 0, 180, (60, 20, 40))
        dr.rrect(x - S(80), y + S(110), x + S(80), y + S(128), S(4), (240, 240, 230), nolin=True)
    return dict(head=(x, y))

def icono_cepillo(img, x, y, k):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x - 150 * k, y - 22 * k, x + 120 * k, y + 22 * k], radius=20 * k + 1, fill=(120, 200, 240), outline=INK, width=7)
    d.rounded_rectangle([x + 60 * k, y - 70 * k, x + 150 * k, y - 18 * k], radius=10 * k + 1, fill=(250, 250, 250), outline=INK, width=6)

def gota(d, x, y, r, col=(150, 210, 250)):
    d.polygon([(x, y - r * 1.8), (x - r, y), (x + r, y)], fill=col); d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=INK, width=4)

# ------------------------------------------------------------ planos
SHOTS = []
def shot(fn): SHOTS.append(fn); return fn
def tl(k, frac): return LEAD + len(VOZ[k]) / SR * frac
def D_(cam, bg=(0, 0, 0)): return D(cam, bg)

@shot
def s01(t, D, T):    # gancho: rascacielos de noche, zoom a la varilla de la punta, ¡rayo!
    u = ease(t / D)
    cam = Cam(540, lerp(1000, 820, u), lerp(0.9, 1.15, u))
    dr = D_(cam); cielo(dr, t, 1500, noche=1.0); skyline(dr, 1500, noche=1.0)
    tip = torre(dr, 540, 1560, 420, 1250, TORRE_N, "nico", t, noche=1.0, cable=False)
    suelo(dr, 1560, 1.0)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    X, Y = cam.p(*tip)
    tb = tl(0, 0.55)
    if tb < t < tb + 0.35:
        img = rayo(img, (X - 120, -40), (X, Y), 3, w=16, a=1 - (t - tb) / 0.35); d = ImageDraw.Draw(img)
    burst(img, "¿POR QUÉ?", 540, 300, 150, t - 0.1, ang=-6)
    if t > tl(0, 0.3):
        k = eob((t - tl(0, 0.3)) / 0.3)
        flecha(d, 760, 640, X + 30, Y + 30, (255, 230, 60), 18)
        d.text((700, 700), "¿UNA VARILLA?", font=font(80 * k + 1), fill=(255, 230, 60), anchor="mm", stroke_width=10, stroke_fill=INK)
    return img, (8 * math.exp(-(t - tb) * 6) if t > tb else 0)

@shot
def s02(t, D, T):    # portal → Nico obrero aterriza en Nueva York 1930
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
    dr = D_(cam); cielo(dr, t, 1300); skyline(dr, 1300)
    torre(dr, 200, 1330, 300, 900, TORRE_N, "nico", t, obra=1.0, cable=False)
    torre(dr, 900, 1330, 300, 1050, TORRE_D, "dorado", t)
    suelo(dr, 1330)
    for k in range(4):
        x = -200 + ((k * 360 + t * 110) % 1500)
        persona(dr, x, 1520 + (k % 2) * 30, 0.2, t, PAS[k % 5], ph=k, run=True)
    land = clamp(tt / 0.35)
    sq = 1 - 0.3 * math.exp(-tt * 7) * math.cos(tt * 20) if land >= 1 else 1.15
    nico(dr, 560, lerp(900, 1700, land ** 2), 0.72, t, traje="obrero", arms=(140, 140) if land < 1 else (150, 20), elbows=(0, 10), expr="shock" if tt < 0.9 else "happy", squash=sq, look=(0.4, -0.3))
    f = tinta(dr)
    if tt < 0.2: f += 255 * (1 - tt / 0.2)
    img = acabado(f, T)
    if tt > 0.4: cartel(img, tt - 0.4, "NUEVA YORK · 1930", "CONCURSO: LA TORRE MÁS ALTA", y=280, c2=(200, 110, 40))
    return img, 0

@shot
def s03(t, D, T):    # Don Dorado se presenta frente a su torre con corona
    u = ease(t / D)
    cam = Cam(lerp(560, 520, u), 1150, lerp(1.0, 1.08, u))
    dr = D_(cam); cielo(dr, t, 1250); skyline(dr, 1250)
    torre(dr, 820, 1280, 360, 1100, TORRE_D, "dorado", t)
    suelo(dr, 1280)
    dorado(dr, 420, 1960, 0.88, t, mouth=boca(2, t), expr="smug" if boca(2, t) < 0.25 else "happy", arm_r=120 + 15 * math.sin(t * 5), arm_l=40)
    f = tinta(dr)
    X, Y = cam.p(820, 1280 - 1100 - 60); add_glow(f, X, Y, 160, (255, 220, 120), 0.5)
    img = acabado(f, T)
    nombre(img, t - 0.1, "DON DORADO", "millonario brillante", col=GOLD_D)
    if t > tl(2, 0.8): burst(img, "¡NADA DE PALITOS!", 560, 1330, 76, t - tl(2, 0.8), col=(255, 236, 140), ang=5)
    return img, 0

@shot
def s04(t, D, T):    # PASO 1: Nico pone la varilla en la punta de su torre + cable al suelo
    u = ease(t / D)
    cam = Cam(540, lerp(980, 1080, u), lerp(1.15, 1.05, u))
    dr = D_(cam); cielo(dr, t, 1700); skyline(dr, 1800)
    tip = torre(dr, 540, 2700, 700, 2200, TORRE_N, "nico", t, obra=1.0)
    nico(dr, 300, 2700 - 2200 * 0.83 - 16 + 6, 0.62, t, traje="obrero", arms=(150, 60), elbows=(10, 30), expr="happy", look=(0.6, -0.4))
    f = tinta(dr); img = acabado(f, T)
    X, Y = cam.p(*tip); chispas(img, X, Y + 40, t, 6, 60)
    tarjeta_paso(img, t, 1, "LA VARILLA")
    if t > tl(3, 0.7):
        k = eob((t - tl(3, 0.7)) / 0.3); d = ImageDraw.Draw(img)
        d.text((820, 1300), "CABLE", font=font(80 * k + 1), fill=(255, 190, 120), anchor="mm", stroke_width=10, stroke_fill=INK)
        flecha(d, 820, 1360, 820, 1500, (255, 190, 120), 18)
    return img, 0

@shot
def s05(t, D, T):    # Don Dorado se burla: ¡un cepillo de dientes!
    cam = Cam(540, 1080, 1.5)
    dr = D_(cam); cielo(dr, t, 1300); skyline(dr, 1300)
    dorado(dr, 540, 1960, 0.72, t, mouth=boca(4, t), expr="happy" if boca(4, t) > 0.1 else "smug", arm_r=160, arm_l=20)
    f = tinta(dr); img = acabado(f, T)
    if t > tl(4, 0.3): icono_cepillo(img, 790, 640, 1.5 * eob((t - tl(4, 0.3)) / 0.3))
    burst(img, "¡JA, JA!", 260, 470, 110, t - tl(4, 0.75), col=(255, 236, 140), ang=-8)
    return img, (2 * math.sin(t * 30) if t > tl(4, 0.75) else 0)

@shot
def s06(t, D, T):    # la corona brilla, los turistas se van con Dorado; Nico solo con su palito
    u = ease(t / D)
    cam = Cam(540, 1100, lerp(0.9, 0.97, u))
    dr = D_(cam); cielo(dr, t, 1350); skyline(dr, 1350)
    torre(dr, 230, 1380, 300, 1000, TORRE_N, "nico", t)
    torre(dr, 830, 1380, 340, 1060, TORRE_D, "dorado", t)
    suelo(dr, 1380)
    for k in range(9):
        x = lerp(-100 + k * 90, 700 + (k % 4) * 70, ease(clamp(t / D * 1.4 - k * 0.05)))
        persona(dr, x, 1640 + (k % 3) * 50, 0.2, t, PAS[k % 5], ph=k, run=True)
    dorado(dr, 900, 1880, 0.38, t, expr="happy", arm_r=160, arm_l=150)
    nico(dr, 240, 1900, 0.45, t, traje="obrero", arms=(10, 10), expr="worried", look=(0.6, 0))
    f = tinta(dr)
    X, Y = cam.p(830, 1380 - 1060 - 40)
    add_glow(f, X, Y, 140 + 20 * math.sin(t * 8), (255, 220, 120), 0.6)
    img = acabado(f, T); d = ImageDraw.Draw(img)
    for k in range(6):   # destellos
        a = t * 2 + k; sx, sy = X + math.cos(a * 1.3) * 150, Y + math.sin(a) * 90
        r = 18 + 10 * math.sin(t * 9 + k)
        d.polygon([(sx, sy - r * 2), (sx + r * 0.5, sy), (sx, sy + r * 2), (sx - r * 0.5, sy)], fill=(255, 250, 200)); d.polygon([(sx - r * 2, sy), (sx, sy - r * 0.5), (sx + r * 2, sy), (sx, sy + r * 0.5)], fill=(255, 250, 200))
    if t > tl(5, 0.75):
        burst(img, "solito…", 270, 1200, 70, t - tl(5, 0.75), col=(200, 220, 255), ang=4)
    return img, 0

@shot
def s07(t, D, T):    # Nico tranquilo: esperen la tormenta
    cam = Cam(540, 1080, 1.6)
    dr = D_(cam); cielo(dr, t, 1200, noche=0.25); skyline(dr, 1250, noche=0.25)
    mo = boca(6, t)
    nico(dr, 540, 1740, 0.74, t, traje="obrero", arms=(25, 125), elbows=(0, 60), expr="smug" if mo < 0.2 else "happy", mouth=mo, look=(-0.4, -0.2))
    f = tinta(dr); img = acabado(f, T)
    if t > tl(6, 0.5):   # icono de nube con rayo
        k = eob((t - tl(6, 0.5)) / 0.3); d = ImageDraw.Draw(img); x, y = 840, 420
        for (dx, dy, r) in [(-50, 10, 55), (0, -20, 70), (55, 10, 50)]:
            d.ellipse([x + dx * k - r * k, y + dy * k - r * k * 0.8, x + dx * k + r * k, y + dy * k + r * k * 0.8], fill=(110, 116, 150), outline=INK, width=6)
        d.polygon([(x, y + 40 * k), (x - 30 * k, y + 120 * k), (x, y + 110 * k), (x - 20 * k, y + 190 * k), (x + 40 * k, y + 90 * k), (x + 8 * k, y + 100 * k)], fill=(255, 230, 60), outline=INK)
    return img, 0

@shot
def s08(t, D, T):    # PASO 2: de noche llega Nubarrón sobre la ciudad
    u = ease(t / D)
    cam = Cam(540, 1050, lerp(0.95, 1.05, u))
    dr = D_(cam); cielo(dr, t, 1400, noche=1.0); skyline(dr, 1400, noche=1.0)
    torre(dr, 230, 1430, 300, 1000, TORRE_N, "nico", t, noche=1.0)
    torre(dr, 830, 1430, 340, 1060, TORRE_D, "dorado", t, noche=1.0)
    suelo(dr, 1430, 1.0)
    nubarron(dr, lerp(1500, 560, eob(clamp(t / 1.2))), 360, 0.9, t, mouth=0.1, expr="angry", look=(0, 0.6))
    f = tinta(dr); img = acabado(f, T)
    lluvia(img, t, 0.7)
    tarjeta_paso(img, t, 2, "LA TORMENTA")
    if t > 1.4: nombre(img, t - 1.4, "NUBARRÓN", "la nube más gruñona", y=880, col=(84, 92, 140))
    return img, 0

@shot
def s09(t, D, T):    # Nubarrón se ríe y busca lo más alto
    cam = Cam(540, 1000, 1.0)
    dr = D_(cam); cielo(dr, t, 1700, noche=1.0); skyline(dr, 1800, noche=1.0)
    lk = math.sin(t * 2.2)
    nubarron(dr, 540, 980, 1.05, t, mouth=boca(8, t), expr="laugh" if t < tl(8, 0.3) else "angry", look=(lk, 0.5))
    f = tinta(dr); img = acabado(f, T)
    lluvia(img, t, 0.8)
    if t > tl(8, 0.5):   # lupa buscando
        d = ImageDraw.Draw(img); x, y = 540 + lk * 300, 1500
        d.ellipse([x - 90, y - 90, x + 90, y + 90], outline=INK, width=22); d.ellipse([x - 90, y - 90, x + 90, y + 90], outline=(250, 230, 120), width=10)
        d.line([(x + 64, y + 64), (x + 170, y + 170)], fill=INK, width=34); d.line([(x + 64, y + 64), (x + 170, y + 170)], fill=(150, 100, 60), width=20)
    return img, 0

@shot
def s10(t, D, T):    # explicación: lo más alto, puntiagudo y solitario
    cam = Cam(540, 960, 1.0)
    dr = D_(cam); plano_azul(dr)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    d.rounded_rectangle([90, 250, 990, 400], radius=20, fill=(250, 246, 236), outline=INK, width=8)
    d.text((540, 325), "EL RAYO PREFIERE…", font=font(64), fill=INK, anchor="mm")
    items = [("ALTO", tl(9, 0.38)), ("PUNTIAGUDO", tl(9, 0.62)), ("SOLITARIO", tl(9, 0.85))]
    for j, (txt, t0) in enumerate(items):
        y = 600 + j * 260
        if t > t0:
            k = eob((t - t0) / 0.3)
            d.rounded_rectangle([140, y - 90, 940, y + 90], radius=24, fill=(248, 231, 28), outline=INK, width=8)
            d.text((560, y), txt, font=font(90 * k + 1), fill=INK, anchor="mm")
            check(img, 230, y, True, 0.8 * k + 0.01)
    if t > 0.3:
        img = rayo(img, (900, 420), (980, 1500), 11 + int(t * 6) % 3, w=8, ramas=1, a=0.5 + 0.5 * abs(math.sin(t * 6)))
    return img, 0

@shot
def s11(t, D, T):    # ¡BUM! el rayo cae en la corona; la electricidad baja por dentro; bigote chamuscado
    tb = 0.25
    cam = Cam(600, 1050, 0.98 if t < tb else 1.05)
    dr = D_(cam); cielo(dr, t, 1400, noche=1.0); skyline(dr, 1400, noche=1.0)
    torre(dr, 230, 1430, 300, 1000, TORRE_N, "nico", t, noche=1.0)
    tip = torre(dr, 760, 1430, 380, 1060, TORRE_D, "dorado", t, noche=1.0)
    suelo(dr, 1430, 1.0)
    nubarron(dr, 760, 140, 0.6, t, mouth=0.6, expr="laugh")
    burnt = t > tl(10, 0.75)
    dorado(dr, 820, 1840, 0.42, t, expr="shock" if burnt else "smug", arm_r=160 if burnt else 30, arm_l=160 if burnt else 30, chamuscado=burnt)
    if burnt: humo(dr, 820, 1840 - 0.42 * 1200, t, 0.6)
    f = tinta(dr)
    if tb < t < tb + 0.12: f += 140
    img = acabado(f, T)
    X, Y = cam.p(*tip)
    if t > tb:   # rayo + corriente bajando por dentro (ventanas que se encienden en zigzag)
        a = 1.0 if t < tb + 0.6 else 0.5 + 0.5 * abs(math.sin(t * 9))
        img = rayo(img, (X - 160, -60), (X, Y), 21, w=18, ramas=3, a=a)
        k = clamp((t - tl(10, 0.4)) / 1.2)
        if k > 0:
            ys = Y + 40; ye = cam.p(0, 1430)[1]
            pts = [(X + 90 * math.sin(j * 1.7 + t * 20), lerp(ys, ye, j / 10)) for j in range(int(10 * k) + 1)]
            if len(pts) > 1:
                d = ImageDraw.Draw(img); d.line(pts, fill=(255, 240, 120), width=16); d.line(pts, fill=(255, 255, 255), width=6)
    burst(img, "¡BUM!", 330, 520, 190, t - tb, col=(255, 230, 60), ang=-8)
    if burnt: burst(img, "¡ZZZT!", 760, 1350, 110, t - tl(10, 0.75), col=(255, 160, 60), ang=6)
    sh = 14 * math.exp(-(t - tb) * 5) if t > tb else 0
    return img, sh

@shot
def s12(t, D, T):    # Don Dorado chamuscado: ¡mi corona, mi bigote, mi peinado!
    cam = Cam(540, 1060, 1.55)
    dr = D_(cam); cielo(dr, t, 1300, noche=1.0); skyline(dr, 1300, noche=1.0)
    dorado(dr, 540, 1960, 0.72, t, mouth=boca(11, t), expr="sad" if boca(11, t) < 0.2 else "shock", arm_r=165 + 10 * math.sin(t * 12), arm_l=165, chamuscado=True)
    humo(dr, 540, 1960 - 0.72 * 1250, t, 1.0, 5)
    f = tinta(dr); img = acabado(f, T)
    lluvia(img, t, 0.5)
    for j, (txt, fr) in enumerate((("CORONA", 0.05), ("BIGOTE", 0.38), ("PEINADO", 0.7))):
        if t > tl(11, fr):
            k = eob((t - tl(11, fr)) / 0.25); d = ImageDraw.Draw(img); y = 330 + j * 120
            d.text((540, y), txt, font=font(76 * k + 1), fill=(255, 140, 120), anchor="mm", stroke_width=10, stroke_fill=INK)
            d.line([(340, y), (740, y)], fill=(230, 60, 60), width=10)
    return img, 3 * math.sin(t * 35) * (t < 0.6)

@shot
def s13(t, D, T):    # PASO 3: el rayo cae en la varilla de Nico; baja por el cable; no pasa nada
    tb = 0.35
    cam = Cam(460, 1020, 0.95)
    dr = D_(cam); cielo(dr, t, 1400, noche=1.0); skyline(dr, 1400, noche=1.0)
    tip = torre(dr, 420, 1450, 420, 1150, TORRE_N, "nico", t, noche=1.0)
    suelo(dr, 1450, 1.0)
    nico(dr, 880, 1900, 0.42, t, traje="obrero", arms=(160, 20), elbows=(0, 0), expr="happy" if t > tl(12, 0.75) else "nervous", look=(-0.6, -0.6))
    f = tinta(dr)
    if tb < t < tb + 0.12: f += 120
    img = acabado(f, T)
    X, Y = cam.p(*tip)
    if t > tb:
        img = rayo(img, (X + 140, -60), (X, Y), 31, w=16, ramas=2, a=1.0 if t < tb + 0.5 else 0.4)
        # la corriente recorre el cable de cobre hasta el suelo (punto brillante)
        w, h, base = 420, 1150, 1450; xx = 420; L = h * 0.13; top = base - h - 16
        ex = xx + w / 2 + 16
        path = [(xx + 6, top - L * 0.4), (xx + w * 0.23 + 10, top), (xx + w * 0.23 + 10, base - h * 0.72 + 30), (xx + w * 0.36 + 12, base - h * 0.72 + 30), (xx + w * 0.36 + 12, base - h * 0.55 + 20), (ex, base - h * 0.55 + 20), (ex, base + 30)]
        P = [cam.p(*p) for p in path]
        k = clamp((t - tb) / 1.2)
        seg = [math.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]) for i in range(len(P) - 1)]
        dist = k * sum(seg); pts = [P[0]]
        for i, sgl in enumerate(seg):
            if dist >= sgl: pts.append(P[i + 1]); dist -= sgl
            else:
                u = dist / sgl; pts.append((lerp(P[i][0], P[i + 1][0], u), lerp(P[i][1], P[i + 1][1], u))); break
        d = ImageDraw.Draw(img)
        d.line(pts, fill=(255, 230, 90), width=18); d.line(pts, fill=(255, 255, 255), width=7)
        hx, hy = pts[-1]; d.ellipse([hx - 30, hy - 30, hx + 30, hy + 30], fill=(255, 250, 200))
        if k >= 1: chispas(img, P[-1][0], P[-1][1], t, 10, 110)
    tarjeta_paso(img, t, 3, "EL CABLE")
    if t > tl(12, 0.75):
        check(img, 880, 1180, True, 1.0)
        d = ImageDraw.Draw(img); d.text((700, 1320), "¡NADA!", font=font(96), fill=(255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=INK)
    return img, (10 * math.exp(-(t - tb) * 6) if t > tb else 0)

@shot
def s14(t, D, T):    # Nico explica: camino fácil por el cable hasta el suelo (diagrama)
    cam = Cam(540, 960, 1.0)
    dr = D_(cam); plano_azul(dr)
    nico(dr, 260, 1880, 0.55, t, traje="obrero", arms=(25, 165), elbows=(0, -10), expr="happy", mouth=boca(13, t), look=(0.5, -0.5))
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    # torre esquemática
    bx, by, bw, bh = 660, 1500, 260, 900
    d.rectangle([bx - bw / 2, by - bh, bx + bw / 2, by], outline=(255, 255, 255), width=8)
    for r in range(6):
        for c in range(3): d.rectangle([bx - bw / 2 + 30 + c * 76, by - bh + 40 + r * 140, bx - bw / 2 + 80 + c * 76, by - bh + 110 + r * 140], outline=(140, 180, 230), width=4)
    d.line([(bx, by - bh), (bx, by - bh - 160)], fill=(255, 255, 255), width=12)
    d.line([(bx, by - bh - 140), (bx + bw / 2 + 50, by - bh - 40), (bx + bw / 2 + 50, by + 60)], fill=COBRE, width=14)
    d.line([(-10, by + 60), (1100, by + 60)], fill=(160, 120, 80), width=10)
    d.text((bx, by + 150), "SUELO", font=font(60), fill=(220, 180, 130), anchor="mm", stroke_width=8, stroke_fill=INK)
    k = (t * 0.7) % 1   # bolitas de corriente bajando por el cable
    path = [(bx, by - bh - 140), (bx + bw / 2 + 50, by - bh - 40), (bx + bw / 2 + 50, by + 60)]
    L1 = math.hypot(path[1][0] - path[0][0], path[1][1] - path[0][1]); L2 = path[2][1] - path[1][1]
    for j in range(4):
        q = ((k + j / 4) % 1) * (L1 + L2)
        if q < L1: px, py = lerp(path[0][0], path[1][0], q / L1), lerp(path[0][1], path[1][1], q / L1)
        else: px, py = path[1][0], path[1][1] + (q - L1)
        d.ellipse([px - 22, py - 22, px + 22, py + 22], fill=(255, 240, 100), outline=INK, width=4)
    if t > tl(13, 0.3):
        d.rounded_rectangle([90, 230, 990, 380], radius=20, fill=(248, 231, 28), outline=INK, width=8)
        d.text((540, 305), "CAMINO FÁCIL AL SUELO", font=font(58), fill=INK, anchor="mm")
    if t > tl(13, 0.8):
        d.text((bx - 10, by - bh / 2), "TORRE", font=font(56), fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=INK)
        check(img, bx - 10, by - bh / 2 + 120, True, 0.8)
    if t < 0.4: img = rayo(img, (bx - 80, 120), (bx, by - bh - 160), 41, w=10, ramas=1, a=1 - t / 0.4)
    return img, 0

@shot
def s15(t, D, T):    # dato: Empire State ≈ 23 rayos al año (y ni se despeina)
    u = ease(t / D)
    cam = Cam(540, lerp(1000, 940, u), lerp(1.0, 1.06, u))
    dr = D_(cam); cielo(dr, t, 1500, noche=1.0); skyline(dr, 1500, noche=1.0, seed=2)
    tip = torre(dr, 540, 1560, 440, 1250, (196, 196, 206), "empire", t, noche=1.0)
    suelo(dr, 1560, 1.0)
    f = tinta(dr); img = acabado(f, T)
    X, Y = cam.p(*tip)
    ph = (t * 1.3) % 1
    if ph < 0.18: img = rayo(img, (X + (-200 if int(t * 1.3) % 2 else 220), -60), (X, Y), 50 + int(t * 1.3), w=13, ramas=2, a=1 - ph / 0.18)
    cartel(img, t - 0.2, "EMPIRE STATE", "≈ 23 RAYOS AL AÑO", y=250, c1=INK, c2=(200, 80, 60))
    n = min(23, int(23 * clamp((t - 0.6) / (D * 0.6))))
    if t > 0.6:
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([700, 1240, 1010, 1420], radius=24, fill=(250, 250, 246), outline=INK, width=8)
        d.text((855, 1300), f"{n}", font=font(110), fill=(220, 60, 60), anchor="mm")
        d.text((855, 1385), "rayos/año", font=font(40), fill=INK, anchor="mm")
    if t > tl(14, 0.8): check(img, 200, 1330, True, 1.0)
    return img, 0

@shot
def s16(t, D, T):    # Nubarrón hace berrinche
    cam = Cam(540, 1000, 1.25)
    dr = D_(cam); cielo(dr, t, 1700, noche=0.8); skyline(dr, 1800, noche=0.8)
    nubarron(dr, 540 + 10 * math.sin(t * 20), 1000, 0.95, t, mouth=boca(15, t), expr="pout", look=(-0.3, 0.3))
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    for k in range(4):   # llorisqueo de gotitas
        ph = (t * 1.6 + k * 0.25) % 1
        gota(d, 330 + k * 140, 1400 + ph * 400, 18)
    burst(img, "¡BAH!", 540, 470, 140, t - 0.1, col=(200, 210, 255), ang=-6)
    return img, 0

@shot
def s17(t, D, T):    # remate: corona con cien varillas = puercoespín de oro
    u = ease(t / D)
    cam = Cam(540, lerp(800, 840, u), lerp(1.04, 1.0, u))
    dr = D_(cam); cielo(dr, t, 1350); skyline(dr, 1350)
    torre(dr, 620, 1400, 600, 750, TORRE_D, "dorado", t, rods=34)
    suelo(dr, 1400)
    dorado(dr, 260, 1700, 0.45, t, expr="happy", arm_r=150 + 8 * math.sin(t * 5), arm_l=30, chamuscado=False)
    f = tinta(dr); img = acabado(f, T)
    cartel(img, t - 0.3, "CORONA PUERCOESPÍN", "100 varillas · 0 rayos", y=200, c1=GOLD_D, c2=(200, 80, 60))
    return img, 0

@shot
def s18(t, D, T):    # cierre + pregunta
    cam = Cam(540, 1000, 1.0)
    dr = D_(cam); rayos_fondo(dr, 540, 1000, -t, (18, 10, 30), (34, 20, 56))
    o = 1 - ease((t - D + 0.9) / 0.7)
    portal(dr, 540, 1080, 330, t, o)
    if t < D - 1.1:
        nico(dr, 540, 1560, 0.55, t, traje="obrero", arms=(150, 30), elbows=(30, 0), expr="happy")
    f = tinta(dr); add_glow(f, 540, 1080, 450, (150, 120, 255), 0.5 * o)
    img = acabado(f, T); d = ImageDraw.Draw(img)
    if t > tl(17, 0.4):
        k = eob((t - tl(17, 0.4)) / 0.3)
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
    musica(0, S_[7])
    x = seg(1.2); add(S_[1] + 0.1, 0.12 * np.sin(2 * np.pi * (200 + 600 * x) * x) * np.sin(np.pi * x / 1.2))   # portal
    x = seg(0.5); add(S_[1] + 1.3, 0.5 * np.exp(-x * 9) * np.sin(2 * np.pi * (60 + 40 * np.exp(-x * 20)) * x))   # aterrizaje
    trueno(S_[0] + tl(0, 0.55), 0.5)
    for j in range(3): x = seg(0.12); add(S_[3] + 0.8 + j * 0.25, 0.25 * np.exp(-x * 30) * np.sin(2 * np.pi * 1400 * x))   # martillazos
    for j in range(3): x = seg(0.2); add(S_[5] + 0.2 + j * 0.18, 0.12 * np.sin(2 * np.pi * (523, 659, 784)[j] * x) * np.exp(-x * 8))   # fanfarria
    x = seg(DURS[5] - 1); add(S_[5] + 0.8, 0.06 * bp(300, 3000)[:len(x)] * np.sin(np.pi * x / (DURS[5] - 1)))   # gente
    # tormenta: lluvia de fondo + dron grave
    x = seg(S_[16] - S_[7]); add(S_[7], 0.035 * bp(1500, 7000)[:len(x)] * np.clip(x / 1.0, 0, 1) * np.clip((x[-1] - x) / 1.0, 0, 1))
    add(S_[7], 0.06 * np.sin(2 * np.pi * 55 * x) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.3 * x)) * np.clip(x / 2, 0, 1) * np.clip((x[-1] - x) / 1.0, 0, 1))
    trueno(S_[7] + 0.3, 0.35, crack=False)
    trueno(S_[9] + 0.4, 0.4)
    trueno(S_[10] + 0.25, 0.9); zap(S_[10] + tl(10, 0.4), 1.4, 0.12); zap(S_[10] + tl(10, 0.75), 0.5, 0.18)
    trueno(S_[12] + 0.35, 0.8); zap(S_[12] + 0.4, 1.2, 0.08)
    x = seg(1.4); add(S_[12] + tl(12, 0.75), 0.12 * np.exp(-x * 1.2) * (np.sin(2 * np.pi * 523 * x) + np.sin(2 * np.pi * 659 * x) + np.sin(2 * np.pi * 784 * x)) / 3)
    trueno(S_[13] + 0.05, 0.3)
    for j in range(4): trueno(S_[14] + 0.1 + j / 1.3, 0.25, crack=True)
    x = seg(0.6); add(S_[15] + 0.1, 0.15 * np.sin(2 * np.pi * (300 - 150 * x) * x) * np.exp(-x * 3))   # bah
    musica(S_[16], TOTAL, 0.8, 0.14)
    x = seg(1.0); add(S_[16] + 0.3, 0.12 * np.exp(-x * 2) * (np.sin(2 * np.pi * 784 * x) + np.sin(2 * np.pi * 988 * x) + np.sin(2 * np.pi * 1175 * x)) / 3)
    for k in range(1, len(S_) - 1):
        x = seg(0.3); add(S_[k] - 0.08, 0.12 * wh[:len(x)] * np.sin(np.pi * x / 0.3))
    for k in (3, 7, 12):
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
