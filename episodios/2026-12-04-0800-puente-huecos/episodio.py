#!/usr/bin/env python3
"""¿Por qué los puentes tienen REJAS llenas de huecos? (formato "¿Por qué…?" de días pares, 2026-12-04 08:00)
Estilo vector + cómic (motor/vc.py v2). Nico con traje de INGENIERO (chaleco naranja con franjas turquesa, casco amarillo).
Rival: Barón Von Plancha (puente de paredes sólidas). Jefe: Alcalde Gaviota.
Dato: Tacoma Narrows (1940) se retorció y cayó con viento de ~64 km/h; su tablero era de vigas de alma llena (pared sólida).
El puente nuevo (1950) usa una armadura abierta y mucho más alta, y sigue en pie (WSDOT, "Tacoma Narrows Bridge history")."""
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
VOZ_F = sorted(f for f in os.listdir(VOZ_DIR) if f.endswith("_f.wav"))
VOZ = [wavfile.read(f"{VOZ_DIR}/{f}")[1].astype(np.float32) / 32768 for f in VOZ_F]
SR = 44100; LEAD = 0.1
DURS = [len(v) / SR + LEAD + 0.2 for v in VOZ]
SPK = [f.split("_")[1] for f in VOZ_F]
SPKN = {"B": ("BARÓN", (150, 70, 170)), "G": ("ALCALDE GAVIOTA", (220, 70, 60)), "N": ("NICO", (40, 186, 204))}
DURS = [len(v) / SR + LEAD + 0.15 for v in VOZ]
DURS[0] += 0.4; DURS[1] += 1.0; DURS[11] += 0.6; DURS[16] += 0.3; DURS[17] += 0.6
CHUNKS = [
    [("¿Por qué", []), ("los puentes", ["puentes"]), ("gigantes", []), ("tienen rejas", ["rejas"]), ("llenas de HUECOS…", ["HUECOS…"]), ("si una pared", []), ("parece más fuerte?", ["fuerte?"])],
    [("Nico cruza", []), ("el portal…", ["portal…"]), ("y aterriza", []), ("en un estrecho", ["estrecho"]), ("donde el viento", ["viento"]), ("nunca para", [])],
    [("¡Mi puente", []), ("tiene paredes", []), ("de acero sólidas!", ["sólidas!"]), ("Ni un solo", []), ("hueco.", ["hueco."]), ("¡Elegantísimo!", ["¡Elegantísimo!"])],
    [("Uno.", ["Uno."]), ("El puente", []), ("de Nico", ["Nico"]), ("tiene algo", []), ("rarísimo:", ["rarísimo:"]), ("una reja", ["reja"]), ("de triángulos…", ["triángulos…"]), ("¡llena de huecos!", ["huecos!"])],
    [("¡Ese puente", []), ("tiene más huecos", ["huecos"]), ("que un queso,", ["queso,"]), ("muchacho!", [])],
    [("Tranquilo,", []), ("señor alcalde.", ["alcalde."]), ("Los huecos", ["huecos"]), ("son para cuando", []), ("sople el viento", ["viento"])],
    [("Se inauguran", []), ("los dos puentes.", ["puentes."]), ("El del Barón", ["Barón"]), ("es más delgado", []), ("y más bonito…", ["bonito…"]), ("y todos", []), ("se van con él", [])],
    [("¡Adiós,", []), ("quesito!", ["quesito!"])],
    [("Dos.", ["Dos."]), ("Llega el viento:", ["viento:"]), ("64 km/h.", ["64"]), ("No es", []), ("un huracán…", ["huracán…"]), ("es un día", []), ("con brisa fuerte", ["brisa"])],
    [("Pero la pared", []), ("sólida", ["sólida"]), ("no deja pasar", []), ("el aire.", ["aire."]), ("El viento la empuja,", ["empuja,"]), ("se forman", []), ("remolinos…", ["remolinos…"]), ("y el puente", []), ("empieza a ondular", ["ondular"]), ("como una ola", ["ola"])],
    [("¡Mi puente", []), ("está bailando!", ["bailando!"]), ("¡Que alguien", []), ("lo pare!", ["pare!"])],
    [("Y esto pasó", []), ("de verdad:", ["verdad:"]), ("en 1940,", ["1940,"]), ("el puente", []), ("de Tacoma Narrows,", ["Tacoma"]), ("en Estados Unidos,", []), ("se retorció", ["retorció"]), ("con ese viento…", []), ("y se cayó", ["cayó"]), ("al agua", [])],
    [("Tres.", ["Tres."]), ("En el puente", []), ("de Nico,", ["Nico,"]), ("el aire pasa", ["pasa"]), ("por los huecos", ["huecos"]), ("de la reja…", []), ("y no tiene", []), ("de dónde agarrarse.", ["agarrarse."]), ("¡Ni se mueve!", ["mueve!"])],
    [("¡Los huecos", ["huecos"]), ("dejan escapar", ["escapar"]), ("el viento!", [])],
    [("Por eso", []), ("el nuevo puente", []), ("de Tacoma", ["Tacoma"]), ("se hizo con", []), ("una reja abierta", ["reja"]), ("y mucho más alta…", ["alta…"]), ("y sigue en pie", ["pie"]), ("desde 1950", ["1950"])],
    [("Muchacho,", []), ("perdón", ["perdón"]), ("por lo del queso.", ["queso."]), ("¡A mí me encanta", []), ("el queso!", ["queso!"])],
    [("¿Y el Barón?", ["Barón?"]), ("Ahora fabrica", []), ("cometas…", ["cometas…"]), ("esas sí tienen", []), ("que atrapar", ["atrapar"]), ("el viento", [])],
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


# ------------------------------------------------------------ paleta / escenario: estrecho con viento
PAS = [(220, 80, 80), (80, 120, 210), (240, 180, 60), (120, 180, 100), (180, 100, 200)]
GOLD = (246, 200, 60); BARC = (120, 60, 150); BARC_D = (84, 40, 110)
AGUA = (46, 122, 170); AGUA_D = (30, 90, 140); AGUA_L = (150, 210, 240)
ROCA = (150, 112, 84); ROCA_D = (112, 82, 62); PASTO = (110, 170, 80)
ACERO = (96, 108, 128); REJA = (40, 150, 170); REJA_D = (26, 104, 124)
PLANCHA = (138, 120, 160); PLANCHA_D = (100, 86, 124)

def nube(dr, x, y, s, c):
    for j, (dx, dy, r) in enumerate([(-90, 10, 70), (0, -20, 95), (95, 5, 72), (40, 30, 80), (-40, 30, 70)]):
        dr.ell(x + dx * s, y + dy * s, r * s * 1.3, r * s * 0.8, c, nolin=True)

def paisaje(dr, t, storm=0.0, hor=1180, gris=0.0):
    top = mix((86, 150, 214), (70, 84, 110), storm); bot = mix((252, 214, 160), (150, 150, 160), storm)
    cielo_degradado(dr, -1400, hor, top, bot, bandas=10)
    if storm < 0.6: dr.ell(800, hor - 330, 110, 110, mix((255, 236, 150), (220, 220, 220), storm), nolin=True)
    for k in range(6):
        x = 1700 - ((k * 560 + t * (30 + 220 * storm)) % 3000)
        nube(dr, x, 180 + (k % 3) * 170, 0.9 + 0.2 * (k % 2), mix((255, 248, 240), (120, 126, 140), storm))
    colinas_capas(dr, hor - 40, [mix((150, 170, 196), (120, 126, 140), storm), mix((116, 150, 140), (96, 110, 112), storm)], seed=3, amp=70)
    dr.rrect(-1400, hor, 2500, 4000, 0, mix(AGUA, (60, 92, 116), storm), nolin=True)
    for k in range(26):   # olas
        yy = hor + 30 + (k % 8) * (60 + k % 3 * 30)
        x = -1400 + ((k * 337 + t * (60 + 300 * storm)) % 3900)
        dr.line([(x, yy), (x + 60, yy - 10 - 10 * storm), (x + 120, yy)], mix(AGUA_L, (180, 200, 216), storm), 5, nolin=True)

def acantilado(dr, x, y, lado, ancho=520, alto=900):
    """Acantilado: lado=-1 a la izquierda (borde en x), lado=1 a la derecha."""
    xo = x + lado * ancho; o = -lado
    pts = [(xo, y), (x, y), (x + o * 40, y + alto * 0.4), (x + o * 10, y + alto * 0.7), (x + o * 60, y + alto), (xo, y + alto)]
    dr.poly(pts, ROCA, shade=True)
    dr.poly([(x, y), (x + o * 40, y + alto * 0.4), (x + o * 10, y + alto * 0.7), (x - o * 70, y + alto * 0.5)], ROCA_D, nolin=True)
    dr.rrect(min(xo, x), y - 26, max(xo, x), y + 10, 8, PASTO)

def puente(dr, x0, x1, yd, t, tipo="plancha", ola=0.0, roto=0.0, viento=0.0):
    """Puente colgante de perfil entre x0 y x1 con tablero a la altura yd.
    tipo 'plancha' = tablero de pared sólida (Barón); 'reja' = armadura abierta de triángulos (Nico)."""
    L = x1 - x0; xa, xb = x0 + 0.16 * L, x1 - 0.16 * L
    ht = 0.34 * L                                     # altura de torres sobre el tablero
    h = (0.045 if tipo == "plancha" else 0.085) * L   # canto del tablero
    def env(x): return math.sin(math.pi * clamp((x - xa) / (xb - xa))) if xa < x < xb else 0.0
    def dy(x): return ola * 0.06 * L * math.sin(2 * math.pi * (x - xa) / ((xb - xa) / 1.5) - t * 6) * env(x)
    def tw(x): return ola * math.sin(2 * math.pi * (x - xa) / ((xb - xa) / 1.0) - t * 5) * env(x)   # torsión
    gap = (xa + 0.28 * (xb - xa), xb - 0.28 * (xb - xa))
    def vivo(x): return not (roto > 0 and gap[0] < x < gap[1])
    # torres (detrás del tablero)
    for xt in (xa, xb):
        w = 0.022 * L
        dr.rrect(xt - w, yd - ht, xt + w, yd + 0.5 * L, w * 0.3, ACERO if tipo == "reja" else PLANCHA_D, shade=True)
        for k in range(3): dr.rrect(xt - w * 1.4, yd - ht + k * ht * 0.33, xt + w * 1.4, yd - ht + k * ht * 0.33 + w * 0.8, 3, ACERO)
        dr.rrect(xt - w * 1.2, yd + 0.38 * L, xt + w * 1.2, yd + 0.6 * L, 6, (200, 196, 186))   # base en el agua
    # cable principal: parábola entre torres + tramos laterales
    n = 40; cab = []
    for i in range(n + 1):
        x = xa + (xb - xa) * i / n; u = (x - xa) / (xb - xa)
        cab.append((x, yd - ht + (ht - 0.03 * L) * 4 * u * (1 - u) + dy(x) * 0.6 * 4 * u * (1 - u)))
    col_c = (60, 64, 80)
    if roto < 0.5: dr.line(cab, col_c, max(4, 0.007 * L))
    else:
        dr.line(cab[:12], col_c, max(4, 0.007 * L)); dr.line(cab[-12:], col_c, max(4, 0.007 * L))
    dr.line([(x0, yd - 0.02 * L), (xa, yd - ht)], col_c, max(4, 0.007 * L)); dr.line([(xb, yd - ht), (x1, yd - 0.02 * L)], col_c, max(4, 0.007 * L))
    # péndolas
    for (cx, cy) in cab[1:-1:2]:
        if vivo(cx) or roto < 0.3: dr.line([(cx, cy), (cx, yd + dy(cx))], (80, 84, 100), max(2, 0.0025 * L), nolin=True)
    # tablero por segmentos
    m = 48
    xs = [x0 + L * i / m for i in range(m + 1)]
    for i in range(m):
        xA, xB = xs[i], xs[i + 1]; xm = (xA + xB) / 2
        yA, yB = yd + dy(xA), yd + dy(xB)
        if not vivo(xm):
            fall = roto * roto * 1.4 * L; ang = (i - m / 2) * 0.04 * roto
            yA += fall + ang * 80; yB += fall - ang * 80
            if yA > yd + 0.42 * L: continue
        if tipo == "plancha":
            hh = h * (0.45 + 0.55 * abs(math.cos(tw(xm) * 1.2)))
            dr.poly([(xA, yA - hh * 0.5), (xB, yB - hh * 0.5), (xB, yB + hh * 0.5), (xA, yA + hh * 0.5)], PLANCHA)
            if abs(tw(xm)) > 0.25:   # se ve la calzada al torcerse
                dr.poly([(xA, yA - hh * 0.5), (xB, yB - hh * 0.5), (xB, yB - hh * 0.5 - h * 0.5 * tw(xm)), (xA, yA - hh * 0.5 - h * 0.5 * tw(xm))], (80, 80, 92), nolin=True)
            dr.line([(xA, yA - hh * 0.5 + 4), (xB, yB - hh * 0.5 + 4)], GOLD, max(2, 0.004 * L), nolin=True)
            if i % 2 == 0: dr.ell(xm, (yA + yB) / 2, 0.004 * L, 0.004 * L, PLANCHA_D, nolin=True)
        else:
            top = [(xA, yA - h * 0.5), (xB, yB - h * 0.5)]; bot = [(xA, yA + h * 0.5), (xB, yB + h * 0.5)]
            lw = max(3, 0.006 * L)
            dr.line(top, REJA, lw * 1.4); dr.line(bot, REJA, lw * 1.4)
            dr.line([top[0], bot[0]], REJA_D, lw)
            if i % 2 == 0: dr.line([bot[0], top[1]], REJA, lw)
            else: dr.line([top[0], bot[1]], REJA, lw)
            dr.line([(xA, yA - h * 0.5 - lw), (xB, yB - h * 0.5 - lw)], (70, 70, 84), lw * 0.8, nolin=True)   # calzada
    # extremos sobre los acantilados
    return dict(xa=xa, xb=xb, ht=ht, h=h)

@personaje
def baron(dr, x, y, s, t, mouth=0.0, expr="smug", arm_r=30, arm_l=30, point=False, look=(0, 0)):
    """Barón Von Plancha: ingeniero presumido, sombrero de copa, monóculo dorado, bigote blanco enorme, levita morada. Alto ≈ 1050*s."""
    S = lambda v: v * s
    bob = S(6) * math.sin(t * 2.2)
    skin = (244, 214, 196)
    for sx in (-1, 1):
        dr.rrect(x + sx * S(42) - S(26), y - S(380), x + sx * S(42) + S(26), y - S(30), S(12), (40, 36, 48))
        dr.ell(x + sx * S(56), y - S(22), S(56), S(24), (24, 22, 28))
    dr.poly([(x - S(150), y - S(760) + bob), (x + S(150), y - S(760) + bob), (x + S(190), y - S(300)), (x - S(190), y - S(300))], BARC, shade=True)   # levita
    dr.poly([(x - S(50), y - S(760) + bob), (x + S(50), y - S(760) + bob), (x + S(20), y - S(470)), (x - S(20), y - S(470))], (250, 250, 250))
    dr.poly([(x - S(30), y - S(750) + bob), (x + S(30), y - S(750) + bob), (x, y - S(700) + bob)], (40, 30, 50))   # corbatín
    for k in range(3): dr.ell(x + S(80), y - S(660) + S(k * 90) + bob * (1 - k / 3), S(16), S(16), GOLD)
    for sx, ang in ((-1, arm_l), (1, arm_r)):
        shx, shy = x + sx * S(140), y - S(730) + bob
        a = math.radians(ang)
        ex, ey = shx + sx * math.sin(a) * S(150), shy + math.cos(a) * S(150)
        hx, hy = ex + sx * math.sin(a + (0.6 if point else 0)) * S(140), ey + math.cos(a + (0.6 if point else 0)) * S(140)
        dr.line([(shx, shy), (ex, ey), (hx, hy)], BARC, S(58))
        dr.ell(hx, hy, S(36), S(36), (250, 250, 250))
    hx, hy = x, y - S(900) + bob
    dr.rrect(hx - S(46), hy + S(70), hx + S(46), hy + S(150), S(16), skin)
    dr.ell(hx, hy, S(125), S(138), skin, shade=True)
    dr.ell(hx + S(122), hy + S(6), S(22), S(32), skin)
    # sombrero de copa
    dr.rrect(hx - S(170), hy - S(118), hx + S(170), hy - S(88), S(12), (30, 28, 36))
    dr.rrect(hx - S(110), hy - S(330), hx + S(110), hy - S(100), S(14), (30, 28, 36), shade=True)
    dr.rrect(hx - S(110), hy - S(160), hx + S(110), hy - S(122), S(4), BARC, nolin=True)
    # ojos + monóculo
    tilt = {"smug": -8, "angry": 22, "shock": -26}.get(expr, 0)
    for sx in (-1, 1):
        ex, ey = hx + sx * S(48), hy - S(14)
        if expr == "smug":
            dr.ell(ex, ey, S(24), S(14), (255, 255, 255)); dr.ell(ex + look[0] * S(6), ey + S(2), S(10), S(10), INK)
            dr.rrect(ex - S(26), ey - S(16), ex + S(26), ey - S(4), S(4), skin, nolin=True)
        else:
            r = 30 if expr == "shock" else 22
            dr.ell(ex, ey, S(r), S(r + 4), (255, 255, 255)); dr.ell(ex + look[0] * S(6), ey + look[1] * S(6), S(10), S(12), INK)
        dr.line([(ex - S(30), ey - S(44) + sx * S(tilt) * 0.5), (ex + S(30), ey - S(44) - sx * S(tilt) * 0.5)], (236, 236, 240), S(12))
    X, Y0 = dr.cam.p(hx + S(48), hy - S(14)); r = dr.cam.s(S(38))
    dr.d.ellipse([X - r, Y0 - r, X + r, Y0 + r], outline=GOLD, width=max(3, int(dr.cam.s(S(8)))))
    dr.line([(hx + S(84), hy), (hx + S(110), hy + S(160))], GOLD, S(4), nolin=True)
    dr.ell(hx, hy + S(34), S(22), S(18), (230, 170, 150))   # nariz
    mo = clamp(mouth)
    if mo > 0.06 or expr == "shock":
        dr.ell(hx, hy + S(100), S(34), S(14 + 34 * max(mo, 0.6 if expr == "shock" else 0)), (100, 24, 34))
    else:
        dr.line([(hx - S(28), hy + S(98)), (hx + S(28), hy + S(98))], (100, 24, 34), S(8))
    for sx in (-1, 1):   # bigote enorme
        dr.ell(hx + sx * S(62), hy + S(66), S(70), S(26), (246, 246, 248))
        dr.ell(hx + sx * S(128), hy + S(48), S(26), S(22), (246, 246, 248))
    return dict(head=(hx, hy))

@personaje
def gaviota(dr, x, y, s, t, mouth=0.0, expr="angry", flap=0.0, look=(0, 0), jump=0.0):
    """Alcalde Gaviota: gaviota gordita con banda roja de alcalde y medalla, cejas grises. Alto ≈ 760*s."""
    S = lambda v: v * s
    y = y - S(jump); bob = S(5) * math.sin(t * 3)
    for sx in (-1, 1):
        dr.line([(x + sx * S(40), y - S(170)), (x + sx * S(40), y - S(14))], (240, 150, 50), S(16))
        dr.poly([(x + sx * S(40) - S(44), y), (x + sx * S(40) + S(44), y), (x + sx * S(40), y - S(30))], (240, 150, 50))
    # alas
    fl = math.sin(t * 16) * flap
    for sx in (-1, 1):
        bx, by = x + sx * S(150), y - S(420) + bob
        tip = (bx + sx * S(170), by - S(60) - S(220) * fl)
        dr.poly([(bx, by - S(110)), tip, (bx + sx * S(40), by + S(90)), (bx - sx * S(20), by + S(40))], (176, 186, 200), shade=True)
        dr.poly([tip, (tip[0] - sx * S(70), tip[1] + S(30)), (tip[0] - sx * S(30), tip[1] + S(70))], (40, 40, 50), nolin=True)
    dr.ell(x, y - S(380) + bob, S(175), S(215), (250, 250, 252), shade=True)
    dr.poly([(x - S(140), y - S(520) + bob), (x - S(90), y - S(560) + bob), (x + S(150), y - S(230) + bob), (x + S(100), y - S(190) + bob)], (210, 50, 50))   # banda
    dr.ell(x + S(60), y - S(320) + bob, S(34), S(34), GOLD); dr.text(x + S(60), y - S(320) + bob, "A", S(36), INK)
    hx, hy = x, y - S(640) + bob
    dr.ell(hx, hy, S(130), S(120), (250, 250, 252), shade=True)
    for k in range(3): dr.ell(hx - S(20) + S(k * 22), hy - S(126) - S(k % 2 * 12), S(16), S(30), (250, 250, 252))
    tilt = {"angry": 24, "happy": -12, "shock": -20}.get(expr, 0)
    for sx in (-1, 1):
        ex, ey = hx + sx * S(52), hy - S(16)
        dr.ell(ex, ey, S(24), S(26), (255, 255, 255)); dr.ell(ex + look[0] * S(6), ey + look[1] * S(6), S(11), S(13), INK)
        dr.line([(ex - S(34), ey - S(44) + sx * S(tilt) * 0.5), (ex + S(34), ey - S(44) - sx * S(tilt) * 0.5)], (110, 114, 126), S(14))
    mo = clamp(mouth) if expr != "shock" else max(clamp(mouth), 0.6)
    dr.poly([(hx - S(56), hy + S(30)), (hx + S(56), hy + S(30)), (hx, hy + S(100))], (250, 200, 50))   # pico superior
    dr.poly([(hx - S(46), hy + S(44) + S(60) * mo), (hx + S(46), hy + S(44) + S(60) * mo), (hx, hy + S(96) + S(70) * mo)], (240, 170, 40))
    dr.ell(hx, hy + S(92) + S(40) * mo, S(12), S(10), (230, 90, 50), nolin=True)
    return dict(head=(hx, hy))

def queso(img, x, y, k, ang=0):
    if k < 0.05: return
    d = ImageDraw.Draw(img); s = k
    p = [(x - 120 * s, y + 60 * s), (x + 120 * s, y + 60 * s), (x + 120 * s, y - 20 * s), (x - 120 * s, y - 70 * s)]
    d.polygon(p, fill=(250, 210, 70), outline=INK); d.line(p + [p[0]], fill=INK, width=7)
    d.polygon([(x - 120 * s, y - 70 * s), (x + 120 * s, y - 20 * s), (x + 60 * s, y - 50 * s)], fill=(255, 232, 120), outline=INK)
    for (dx, dy, r) in [(-60, 20, 20), (20, 10, 14), (70, 35, 12), (-10, 40, 10)]:
        d.ellipse([x + dx * s - r * s, y + dy * s - r * s, x + dx * s + r * s, y + dy * s + r * s], fill=(214, 166, 40), outline=INK, width=3)

def remolinos(img, x, y, t, a=1.0, n=4):
    d = ImageDraw.Draw(img)
    for k in range(n):
        ph = (t * 0.9 + k / n) % 1
        cx = x + ph * 340; cy = y + (90 if k % 2 else -90) * (0.5 + ph)
        r = 60 + 90 * ph
        a0 = (t * 500 * (1 if k % 2 else -1)) % 360
        col = (255, 255, 255)
        d.arc([cx - r, cy - r, cx + r, cy + r], a0, a0 + 260, fill=INK, width=int(16 * a) + 1)
        d.arc([cx - r, cy - r, cx + r, cy + r], a0, a0 + 260, fill=col, width=int(9 * a) + 1)

def anemometro(img, t, kmh, x=830, y=560):
    medidor(img, t, kmh / 100, x, y, label=f"VIENTO {int(kmh)} km/h")

def cometa(dr, x, y, s, t, col=(150, 70, 170)):
    sw = math.sin(t * 3) * 10 * s
    p = [(x + sw, y - 140 * s), (x + 100 * s, y), (x - sw * 0.5, y + 170 * s), (x - 100 * s, y)]
    dr.poly(p, col, shade=True)
    dr.poly([p[0], p[1], (x, y)], GOLD, nolin=True); dr.poly([p[2], p[3], (x, y)], GOLD, nolin=True)
    dr.line([(x, y + 170 * s)] + [(x + 30 * s * math.sin(t * 5 + j), y + 170 * s + j * 40 * s) for j in range(1, 6)], (240, 90, 90), 5 * s)

def sepia(f):
    g = f.mean(axis=2, keepdims=True)
    return np.concatenate([g * 1.08 + 14, g * 0.96 + 4, g * 0.76], axis=2)

# ------------------------------------------------------------ planos
SHOTS = []
def shot(fn): SHOTS.append(fn); return fn
def tl(k, frac): return LEAD + len(VOZ[k]) / SR * frac
def D_(cam, bg=(0, 0, 0)): return D(cam, bg)

def escena_ancha(dr, t, storm=0.0, ola=0.0, roto=0.0, solo=None):
    """Plano general: estrecho con los dos puentes (el de Nico atrás, más chico; el del Barón adelante)."""
    paisaje(dr, t, storm, hor=1000)
    if solo != "plancha":
        acantilado(dr, -80, 980, -1, 400, 300); acantilado(dr, 1160, 980, 1, 400, 300)
        puente(dr, -80, 1160, 980, t, "reja")
    if solo != "reja":
        acantilado(dr, -260, 1330, -1, 600, 900); acantilado(dr, 1340, 1330, 1, 600, 900)
        puente(dr, -260, 1340, 1330, t, "plancha", ola=ola, roto=roto)

@shot
def s01(t, D, T):    # gancho: corte del tablero: pared sólida vs reja
    u = ease(t / D)
    cam = Cam(540, 980, lerp(1.0, 1.1, u))
    dr = D_(cam); paisaje(dr, t, hor=1300)
    # pared sólida (izquierda) y reja (derecha) vistas de cerca
    dr.rrect(60, 760, 500, 1180, 16, PLANCHA, shade=True)
    for k in range(5): dr.ell(110 + k * 85, 800, 10, 10, PLANCHA_D, nolin=True)
    dr.line([(60, 780), (500, 780)], GOLD, 8)
    x0, x1 = 580, 1020
    dr.line([(x0, 760), (x1, 760)], REJA, 22); dr.line([(x0, 1180), (x1, 1180)], REJA, 22)
    for k in range(4):
        a = x0 + k * 110; b = a + 110
        dr.line([(a, 760), (a, 1180)], REJA_D, 14); dr.line([(a, 1180), (b, 760)] if k % 2 == 0 else [(a, 760), (b, 1180)], REJA, 16)
    dr.line([(x1, 760), (x1, 1180)], REJA_D, 14)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    viento(img, t, 0.8)
    burst(img, "¿POR QUÉ?", 540, 330, 150, t - 0.1, ang=-6)
    if t > tl(0, 0.35):
        k = eob((t - tl(0, 0.35)) / 0.3)
        X, Y = cam.p(800, 970); r = 300 * k * cam.z
        d.ellipse([X - r * 0.85, Y - r * 0.9, X + r * 0.85, Y + r * 0.9], outline=(255, 60, 60), width=14)
        d.text((X, Y + 330 * cam.z), "¿HUECOS?", font=font(78 * k + 1), fill=(255, 230, 60), anchor="mm", stroke_width=10, stroke_fill=INK)
        X2, Y2 = cam.p(280, 970)
        d.text((X2, Y2 + 330 * cam.z), "PARED", font=font(70 * k + 1), fill=(255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=INK)
    return img, 0

@shot
def s02(t, D, T):    # portal → Nico ingeniero aterriza en el acantilado con viento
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
    cam = Cam(560, 1120, lerp(0.92, 1.0, ease(tt / (D - tp))))
    dr = D_(cam); paisaje(dr, t, hor=1250)
    acantilado(dr, 1000, 1520, -1, 1400, 900)
    land = clamp(tt / 0.35)
    sq = 1 - 0.3 * math.exp(-tt * 7) * math.cos(tt * 20) if land >= 1 else 1.15
    nico(dr, 560, lerp(900, 1500, land ** 2), 0.66, t, traje="ingeniero", arms=(140, 140) if land < 1 else (150, 20), elbows=(0, 10), expr="shock" if tt < 0.9 else "nervous", squash=sq, lean=0.0)
    f = tinta(dr)
    if tt < 0.2: f += 255 * (1 - tt / 0.2)
    img = acabado(f, T)
    viento(img, t, 1.2)
    if tt > 0.4: cartel(img, tt - 0.4, "ESTRECHO HIPOTÉTICO", "VIENTO · TODO EL DÍA", y=280, c2=AGUA_D)
    return img, 0

@shot
def s03(t, D, T):    # el Barón presume su puente de paredes sólidas
    u = ease(t / D)
    cam = Cam(lerp(560, 520, u), 1150, lerp(1.0, 1.08, u))
    dr = D_(cam); paisaje(dr, t, hor=1000)
    acantilado(dr, -600, 1050, -1, 600, 900); acantilado(dr, 1700, 1050, 1, 600, 900)
    puente(dr, -600, 1700, 1050, t, "plancha")
    acantilado(dr, 1200, 1500, -1, 1800, 900)
    baron(dr, 640, 1980, 0.92, t, mouth=boca(2, t), expr="smug", arm_r=150 + 10 * math.sin(t * 6), arm_l=40, point=True)
    f = tinta(dr); img = acabado(f, T)
    nombre(img, t - 0.1, "BARÓN VON PLANCHA", "paredes sólidas, ego sólido", col=BARC)
    if t > tl(2, 0.75): burst(img, "¡ELEGANTÍSIMO!", 540, 1430, 90, t - tl(2, 0.75), col=(230, 200, 255), ang=6)
    return img, 0

@shot
def s04(t, D, T):    # PASO 1: el puente de Nico con reja de triángulos
    u = ease(t / D)
    cam = Cam(lerp(500, 620, u), 1100, 1.25)
    dr = D_(cam); paisaje(dr, t, hor=1000)
    acantilado(dr, -600, 1050, -1, 600, 900); acantilado(dr, 1700, 1050, 1, 600, 900)
    puente(dr, -600, 1700, 1050, t, "reja")
    acantilado(dr, 1300, 1600, -1, 1800, 900)
    nico(dr, 300, 1860, 0.52, t, traje="ingeniero", arms=(20, 150), elbows=(0, -20), expr="happy", look=(1, -0.5))
    f = tinta(dr); img = acabado(f, T)
    tarjeta_paso(img, t, 1, "EL “ERROR”")
    if t > tl(3, 0.75): burst(img, "¡HUECOS!", 700, 1350, 110, t - tl(3, 0.75), col=(120, 230, 240), ang=-5)
    return img, 0

@shot
def s05(t, D, T):    # el Alcalde Gaviota furioso
    cam = Cam(540, 1150, lerp(1.25, 1.32, ease(t / D)))
    dr = D_(cam); paisaje(dr, t, hor=1050)
    acantilado(dr, 1500, 1640, -1, 2200, 900)
    gaviota(dr, 540, 1800, 1.12, t, mouth=boca(4, t), expr="angry", flap=1.0 if t < 1.4 else 0.3, jump=25 * abs(math.sin(t * 7)) if t < 1.2 else 0)
    f = tinta(dr); img = acabado(f, T)
    nombre(img, t - 0.15, "ALCALDE GAVIOTA", "jefe del puerto", y=300, col=(210, 50, 50))
    if t > tl(4, 0.45): queso(img, 850, 620, eob((t - tl(4, 0.45)) / 0.3))
    return img, 2 * math.sin(t * 40) if t < 1.0 else 0

@shot
def s06(t, D, T):    # Nico tranquilo: los huecos son para el viento
    cam = Cam(540, 1080, 1.6)
    dr = D_(cam); paisaje(dr, t, hor=1150)
    acantilado(dr, 1500, 1500, -1, 2200, 900)
    mo = boca(5, t)
    nico(dr, 540, 1740, 0.74, t, traje="ingeniero", arms=(25, 125), elbows=(0, 60), expr="smug" if mo < 0.2 else "happy", mouth=mo, look=(-0.4, 0))
    f = tinta(dr); img = acabado(f, T)
    if t > tl(5, 0.6) + 0.06:
        k = max(0.12, eob((t - tl(5, 0.6)) / 0.3)); d = ImageDraw.Draw(img)
        x0, y0 = 610, 300
        d.rounded_rectangle([x0, y0, x0 + 380 * k + 1, y0 + 330 * k + 1], radius=20, fill=(252, 250, 244), outline=INK, width=8)
        d.rectangle([x0 + 8, y0 + 8, x0 + 380 * k - 8, y0 + 80 * k], fill=AGUA_D)
        d.text((x0 + 190 * k, y0 + 44 * k), "VIENTO", font=font(46 * k + 1), fill=(255, 255, 255), anchor="mm")
        for j in range(3):
            yy = y0 + (140 + j * 60) * k
            d.line([(x0 + 40 * k, yy), (x0 + 300 * k, yy)], fill=(120, 170, 220), width=10)
            d.polygon([(x0 + 340 * k, yy), (x0 + 300 * k, yy - 20 * k), (x0 + 300 * k, yy + 20 * k)], fill=(120, 170, 220))
    return img, 0

@shot
def s07(t, D, T):    # inauguración: todos se van al puente del Barón
    u = ease(t / D)
    cam = Cam(540, 1150, lerp(0.9, 0.97, u))
    dr = D_(cam); escena_ancha(dr, t)
    for k in range(9):   # gente cruzando el puente del Barón
        x = -150 + ((k * 170 + t * 90) % 1400)
        persona(dr, x, 1300, 0.16, t, PAS[k % 5], ph=k, run=False)
    persona(dr, 400, 950, 0.07, t, PAS[2], ph=2)
    f = tinta(dr); img = acabado(f, T)
    confeti(img, t, 0.5)
    if t > tl(6, 0.45):
        k = eob((t - tl(6, 0.45)) / 0.3); d = ImageDraw.Draw(img)
        d.rounded_rectangle([110, 300, 970, 470], radius=30, fill=(250, 246, 236), outline=INK, width=8)
        d.text((540, 385), "MÁS DELGADO, MÁS BONITO", font=font(52 * k + 1), fill=BARC, anchor="mm")
        check(img, 920, 300, True, 0.7 * k + 0.01)
    return img, 0

@shot
def s08(t, D, T):    # Barón: ¡adiós, quesito!
    cam = Cam(540, 1100, 1.5)
    dr = D_(cam); paisaje(dr, t, hor=1050)
    baron(dr, 540, 1900, 0.82, t, mouth=boca(7, t), expr="smug", arm_r=160, arm_l=20)
    f = tinta(dr); img = acabado(f, T)
    burst(img, "¡CHAO!", 280, 470, 110, t - 0.05, col=(230, 200, 255), ang=-8)
    queso(img, 820, 500, eob(t / 0.3) * 0.8)
    return img, 0

@shot
def s09(t, D, T):    # PASO 2: llega el viento (64 km/h)
    st = 0.35 * ease(clamp(t / 1.0))
    cam = Cam(540, 1150, 0.95)
    dr = D_(cam); escena_ancha(dr, t, storm=st)
    f = tinta(dr); img = acabado(f, T)
    viento(img, t, 1.6)
    tarjeta_paso(img, t, 2, "EL VIENTO")
    if t > tl(8, 0.25): anemometro(img, t, 64 * ease(clamp((t - tl(8, 0.25)) / 0.8)), 820, 820)
    if t > tl(8, 0.6):
        k = eob((t - tl(8, 0.6)) / 0.3); d = ImageDraw.Draw(img)
        d.text((380, 1420), "NO ES UN HURACÁN", font=font(60 * k + 1), fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=INK)
    return img, 0

@shot
def s10(t, D, T):    # diagrama: la pared no deja pasar el aire → remolinos → ondula
    cam = Cam(540, 960, 1.0)
    dr = D_(cam); plano_azul(dr)
    osc = ease(clamp((t - tl(9, 0.62)) / 0.6))
    tilt = 0.22 * osc * math.sin(t * 7)
    cx, cy = 560, 900; w, h = 300, 110
    pts = [(-w, -h), (w, -h), (w, h), (-w, h)]
    pts = [(cx + x * math.cos(tilt) - y * math.sin(tilt), cy + x * math.sin(tilt) + y * math.cos(tilt) + 60 * osc * math.sin(t * 5)) for x, y in pts]
    dr.poly(pts, PLANCHA, shade=True)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    d.text((540, 320), "PARED SÓLIDA", font=font(84), fill=(255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=INK)
    for j in range(4):   # viento choca
        y = 760 + j * 90; xx = 60 + ((t * 300 + j * 60) % 160)
        flecha(d, xx, y, 230, y, (190, 220, 255), 16)
    if t > tl(9, 0.38):
        k = clamp((t - tl(9, 0.38)) / 0.4)
        remolinos(img, 720, 900, t, k * 1.4, 5)
        d.text((880, 1180), "REMOLINOS", font=font(56), fill=(255, 230, 60), anchor="mm", stroke_width=8, stroke_fill=INK)
    if osc > 0.1:
        burst(img, "¡OLA!", 540, 1420, 120, t - tl(9, 0.62), col=(150, 220, 255), ang=-6)
        check(img, 880, 560, False, 0.9)
    return img, 0

@shot
def s11(t, D, T):    # el puente del Barón baila como una ola, el Barón agarrado
    cam = Cam(540, 1250, 1.05)
    dr = D_(cam); paisaje(dr, t, storm=0.4, hor=1000)
    acantilado(dr, -600, 1200, -1, 600, 900); acantilado(dr, 1700, 1200, 1, 600, 900)
    puente(dr, -600, 1700, 1200, t, "plancha", ola=1.0)
    L = 2300; xa, xb = -600 + 0.16 * L, 1700 - 0.16 * L
    xbn = 560; env = math.sin(math.pi * clamp((xbn - xa) / (xb - xa)))
    yb = 1200 + 1.0 * 0.06 * L * math.sin(2 * math.pi * (xbn - xa) / ((xb - xa) / 1.5) - t * 6) * env - 0.022 * L
    baron(dr, xbn, yb, 0.42, t, mouth=boca(10, t), expr="shock", arm_r=160, arm_l=160)
    f = tinta(dr); img = acabado(f, T)
    viento(img, t, 1.4)
    burst(img, "¡CRIIIC!", 300, 480, 110, t - 0.1, col=(255, 160, 60), ang=-8)
    return img, 6 * math.sin(t * 30)

@shot
def s12(t, D, T):    # historia real: Tacoma Narrows 1940 (sepia) se retuerce y cae
    roto = ease(clamp((t - tl(11, 0.78)) / 0.9))
    cam = Cam(540, 1150, 0.95)
    dr = D_(cam); paisaje(dr, t, storm=0.5, hor=1000)
    acantilado(dr, -260, 1250, -1, 600, 900); acantilado(dr, 1340, 1250, 1, 600, 900)
    puente(dr, -260, 1340, 1250, t, "plancha", ola=1.0 if roto < 0.05 else 0.6, roto=roto)
    f = tinta(dr); f = sepia(f)
    if roto > 0.6:
        add_glow(f, 540, 1650, 260, (255, 255, 255), 0.5 * (1 - roto))
    img = acabado(f, T, grain=7.0); d = ImageDraw.Draw(img)
    d.rounded_rectangle([90, 250, 990, 440], radius=20, fill=(240, 228, 200), outline=INK, width=8)
    d.text((540, 315), "HISTORIA REAL", font=font(50), fill=(170, 40, 40), anchor="mm")
    d.text((540, 390), "TACOMA NARROWS · 1940", font=font(62), fill=INK, anchor="mm")
    if roto > 0.3: burst(img, "¡SPLASH!", 540, 1500, 120, t - tl(11, 0.78) - 0.5, col=(220, 236, 250), ang=-5)
    return img, (8 * math.sin(t * 40) if 0.05 < roto < 0.9 else 0)

@shot
def s13(t, D, T):    # PASO 3: el aire pasa por los huecos de la reja
    cam = Cam(540, 1000, 1.0)
    dr = D_(cam); plano_azul(dr)
    x0, x1, y0, y1 = 300, 820, 720, 1130
    dr.line([(x0, y0), (x1, y0)], REJA, 26); dr.line([(x0, y1), (x1, y1)], REJA, 26)
    for k in range(4):
        a = x0 + k * 130; b = a + 130
        dr.line([(a, y0), (a, y1)], REJA_D, 16); dr.line([(a, y1), (b, y0)] if k % 2 == 0 else [(a, y0), (b, y1)], REJA, 18)
    dr.line([(x1, y0), (x1, y1)], REJA_D, 16)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    tarjeta_paso(img, t, 3, "LOS HUECOS")
    for j in range(4):
        y = 780 + j * 100; ph = (t * 0.8 + j * 0.23) % 1
        xx = lerp(-100, 1100, ph)
        flecha(d, xx, y, xx + 170, y, (190, 220, 255), 16)
    if t > tl(12, 0.82):
        check(img, 880, 1380, True, 0.9)
        d.text((460, 1390), "¡NI SE MUEVE!", font=font(70), fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=INK)
    return img, 0

@shot
def s14(t, D, T):    # Nico: ¡los huecos dejan escapar el viento!
    cam = Cam(540, 1080, 1.55)
    dr = D_(cam); rayos_fondo(dr, 540, 900, t, (40, 150, 140), (60, 180, 166))
    nico(dr, 540, 1760, 0.74, t, traje="ingeniero", arms=(25, 170), elbows=(0, -10), expr="happy", mouth=boca(13, t), look=(0.3, -0.4))
    f = tinta(dr); img = acabado(f, T)
    viento(img, t, 0.8)
    burst(img, "¡FIUUU!", 300, 430, 110, t - 0.3, col=(190, 230, 255), ang=-5)
    return img, 0

@shot
def s15(t, D, T):    # dato: el nuevo Tacoma (1950) con reja abierta y alta, sigue en pie
    cam = Cam(540, 1150, 0.95)
    dr = D_(cam); paisaje(dr, t, hor=1000)
    acantilado(dr, -260, 1250, -1, 600, 900); acantilado(dr, 1340, 1250, 1, 600, 900)
    puente(dr, -260, 1340, 1250, t, "reja")
    for k in range(5):   # carros cruzando
        x = -200 + ((k * 330 + t * 200) % 1600)
        dr.rrect(x - 30, 1172, x + 30, 1200, 8, PAS[k % 5])
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    viento(img, t, 1.0)
    d.rounded_rectangle([90, 250, 990, 440], radius=20, fill=(250, 246, 236), outline=INK, width=8)
    d.text((540, 315), "EL NUEVO TACOMA", font=font(54), fill=REJA_D, anchor="mm")
    d.text((540, 390), "1950 · REJA ABIERTA Y ALTA", font=font(54), fill=INK, anchor="mm")
    if t > tl(14, 0.75):
        k = eob((t - tl(14, 0.75)) / 0.3)
        d.rounded_rectangle([200, 1420, 880, 1540], radius=24, fill=(248, 231, 28), outline=INK, width=8)
        d.text((540, 1480), "¡SIGUE EN PIE!", font=font(64 * k + 1), fill=INK, anchor="mm")
        check(img, 880, 1420, True, 0.7)
    return img, 0

@shot
def s16(t, D, T):    # el Alcalde Gaviota pide perdón, la gente cruza el puente de Nico
    cam = Cam(540, 1150, 1.0)
    dr = D_(cam); paisaje(dr, t, hor=1000)
    acantilado(dr, -600, 1100, -1, 600, 900); acantilado(dr, 1700, 1100, 1, 600, 900)
    puente(dr, -600, 1700, 1100, t, "reja")
    for k in range(6):
        x = -200 + ((k * 230 + t * 120) % 1500)
        persona(dr, x, 1000, 0.13, t, PAS[k % 5], ph=k)
    acantilado(dr, 1200, 1500, -1, 1800, 900)
    gaviota(dr, 330, 1820, 0.72, t, mouth=boca(15, t), expr="happy", flap=0.6, jump=20 * abs(math.sin(t * 5)))
    nico(dr, 800, 1820, 0.5, t, traje="ingeniero", arms=(160, 30), elbows=(0, 0), expr="happy_eyes")
    f = tinta(dr); img = acabado(f, T)
    confeti(img, t, 0.8)
    if t > tl(15, 0.5): queso(img, 330, 760, eob((t - tl(15, 0.5)) / 0.3))
    return img, 0

@shot
def s17(t, D, T):    # remate: el Barón ahora fabrica cometas (y una lo levanta)
    cam = Cam(540, 1150, 1.0)
    dr = D_(cam); paisaje(dr, t, hor=1350)
    dr.rrect(-1400, 1600, 2500, 4000, 0, (236, 214, 160))   # playa
    lift = 260 * ease(clamp((t - 1.6) / 1.4))
    for k, (cx, cy, c) in enumerate([(220, 520, PAS[0]), (520, 380, BARC), (840, 560 - lift * 0.6, PAS[1])]):
        cometa(dr, cx + 20 * math.sin(t * 2 + k), cy, 1.0, t + k, c)
        dr.line([(cx, cy + 170), (560, 1500 - lift)], (60, 60, 70), 3, nolin=True)
    baron(dr, 560, 1880 - lift, 0.62, t, expr="shock" if lift > 40 else "smug", arm_r=170, arm_l=150)
    f = tinta(dr); img = acabado(f, T)
    viento(img, t, 1.0)
    cartel(img, t - 0.3, "COMETAS VON PLANCHA", "¡ATRAPAN TODO EL VIENTO!", y=1240, c1=BARC, c2=AGUA_D)
    return img, 0

@shot
def s18(t, D, T):    # cierre + pregunta
    cam = Cam(540, 1000, 1.0)
    dr = D_(cam); rayos_fondo(dr, 540, 1000, -t, (18, 10, 30), (34, 20, 56))
    o = 1 - ease((t - D + 0.9) / 0.7)
    portal(dr, 540, 1080, 330, t, o)
    if t < D - 1.1:
        nico(dr, 540, 1560, 0.55, t, traje="ingeniero", arms=(150, 30), elbows=(30, 0), expr="happy")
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
    wh = bp(400, 3500); low = sosfilt(butter(2, 160, btype="low", fs=sr, output="sos"), noise); vto = bp(250, 1400)
    S_ = STARTS
    def musica(t0, t1, vol=1.0, e8=0.16, mel=None):   # marcha alegre de obra (bajo + xilófono + caja)
        mel = mel or [72, 76, 79, 76, 77, 74, 71, 74, 72, 76, 79, 84, 81, 79, 77, 74]
        bass = [48, 48, 43, 45]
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
    def viento_s(t0, d, g=0.1):
        x = seg(d); add(t0, g * vto[int(t0 * sr):int(t0 * sr) + len(x)] * (0.6 + 0.4 * np.sin(2 * np.pi * 0.4 * x)) * np.minimum(1, x / 0.8) * np.minimum(1, (d - x) / 0.8))
    def crujido(t0, d=1.2, g=0.1):
        x = seg(d); add(t0, g * np.sin(2 * np.pi * (90 + 40 * np.sin(2 * np.pi * 7 * x)) * x) * np.exp(-x * 1.5) * (1 + np.sign(np.sin(2 * np.pi * 23 * x))) / 2)
    musica(0, S_[8])
    x = seg(1.2); add(S_[1] + 0.1, 0.12 * np.sin(2 * np.pi * (200 + 600 * x) * x) * np.sin(np.pi * x / 1.2))   # portal
    x = seg(0.5); add(S_[1] + 1.3, 0.5 * np.exp(-x * 9) * np.sin(2 * np.pi * (60 + 40 * np.exp(-x * 20)) * x))   # aterrizaje
    viento_s(S_[1] + 1.3, DURS[1] - 1.3, 0.06)
    x = seg(0.5); add(S_[4] + 0.1, 0.1 * np.sin(2 * np.pi * (900 + 400 * np.sin(2 * np.pi * 14 * x)) * x) * np.exp(-x * 4))   # graznido
    for j in range(3): x = seg(0.2); add(S_[6] + 0.2 + j * 0.18, 0.12 * np.sin(2 * np.pi * (523, 659, 784)[j] * x) * np.exp(-x * 8))   # fanfarria
    x = seg(1.5); add(S_[6] + 0.8, 0.08 * bp(300, 3000)[:len(x)] * np.sin(np.pi * x / 1.5))   # aplausos
    viento_s(S_[8], S_[13] - S_[8], 0.14)
    x = seg(DURS[9]); add(S_[9], 0.07 * np.sin(2 * np.pi * (80 + 60 * x / DURS[9]) * x) * (x / DURS[9]))   # tensión
    crujido(S_[9] + tl(9, 0.62), 1.5, 0.1); crujido(S_[10], 1.6, 0.14)
    crujido(S_[11] + 0.3, 2.0, 0.08)
    x = seg(2.0); tc = S_[11] + tl(11, 0.78); add(tc, 0.5 * low[:len(x)] * np.exp(-x * 1.5)); add(tc + 0.6, 0.3 * bp(200, 1500)[:len(x)] * np.exp(-x * 2.5))   # caída + splash
    x = seg(1.4); add(S_[12] + tl(12, 0.82), 0.14 * np.exp(-x * 1.2) * (np.sin(2 * np.pi * 523 * x) + np.sin(2 * np.pi * 659 * x) + np.sin(2 * np.pi * 784 * x)) / 3)   # ¡ni se mueve!
    musica(S_[13], TOTAL, 0.8, 0.14)
    x = seg(1.0); add(S_[15] + 0.2, 0.12 * np.exp(-x * 2) * (np.sin(2 * np.pi * 784 * x) + np.sin(2 * np.pi * 988 * x) + np.sin(2 * np.pi * 1175 * x)) / 3)
    viento_s(S_[16], DURS[16], 0.08)
    x = seg(0.8); add(S_[16] + 1.6, 0.1 * np.sin(2 * np.pi * (300 + 900 * x) * x) * np.exp(-x * 2))   # ¡lo levanta!
    for k in range(1, len(S_) - 1):
        x = seg(0.3); add(S_[k] - 0.08, 0.12 * wh[:len(x)] * np.sin(np.pi * x / 0.3))
    for k in (3, 8, 12):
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
