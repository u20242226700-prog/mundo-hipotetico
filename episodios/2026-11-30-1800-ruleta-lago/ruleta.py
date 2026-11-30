#!/usr/bin/env python3
"""LA RULETA DE NICO · T4: ERA DE HIELO · Capítulo 2/3.
Sin votos posibles (el cap. 1 aún no salía) → Nico eligió la 2: cruzar el lago congelado. El hielo cruje bajo
Doña Lana (dato: mamut lanudo hasta ~6 t, como un elefante africano; hielo ≥ 10 cm para una persona). El tigre los
sigue; la ruleta cae en ??? = ¡CRAC!: el hielo se rompe, Nico y Lana en un témpano, el tigre solo en otro y odia el
agua. Dilema: 1 rescatar al tigre con la trompa / 2 dejarlo y remar a la orilla."""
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


CHUNKS = [
    [("Antes, en", []), ("La Ruleta de Nico:", ["Ruleta"]), ("la ruleta lo mandó", []), ("a la Era de Hielo,", ["Hielo,"]), ("un tigre dientes", ["tigre"]), ("de sable los acecha…", ["sable"]), ("y se apagó", []), ("el fuego", ["fuego"])],
    [("Nadie pudo", []), ("votar todavía…", ["votar"]), ("así que Nico", []), ("eligió la dos:", ["dos:"]), ("¡cruzar el lago", ["lago"]), ("congelado!", ["congelado!"])],
    [("¡Doña Lana,", ["Lana,"]), ("corra!", ["corra!"]), ("¡Al otro lado", []), ("del lago hay", []), ("otra cueva!", ["cueva!"])],
    [("¿Correr", ["¿Correr"]), ("sobre hielo?", ["hielo?"]), ("¿A mi edad?", ["edad?"]), ("¡Ay, mis", []), ("rodillas!", ["rodillas!"])],
    [("Pero a", []), ("cada paso…", ["paso…"]), ("el hielo hace", ["hielo"]), ("crac…", ["crac…"]), ("crac…", ["crac…"]), ("crac.", ["crac."])],
    [("Doña Lana…", ["Lana…"]), ("con todo", []), ("respeto…", ["respeto…"]), ("¿usted", []), ("cuánto pesa?", ["pesa?"])],
    [("¡A una dama", ["dama"]), ("no se le", []), ("pregunta eso,", []), ("jovencito!", ["jovencito!"])],
    [("Dato real:", ["real:"]), ("un mamut lanudo", ["mamut"]), ("podía pesar", []), ("hasta seis", ["seis"]), ("toneladas.", ["toneladas."]), ("Como un elefante", ["elefante"]), ("africano", [])],
    [("Y para aguantar", []), ("a una sola", []), ("persona,", ["persona,"]), ("el hielo debe", []), ("tener al menos", []), ("diez centímetros", ["diez"]), ("de grosor", ["grosor"])],
    [("¿Y este tiene…", []), ("tres centímetros?", ["tres"]), ("¡Esto no", []), ("es hielo,", ["hielo,"]), ("es una galleta!", ["galleta!"])],
    [("Y detrás", []), ("de ellos…", []), ("el tigre", ["tigre"]), ("también se sube", []), ("al lago", ["lago"])],
    [("¿Creían que", []), ("un poco de agua", ["agua"]), ("congelada me", []), ("iba a detener?", ["detener?"]), ("Qué ternura", ["ternura"])],
    [("Y entonces,", []), ("la ruleta", ["ruleta"]), ("vuelve a girar…", ["girar…"]), ("gira, gira…", ["gira…"]), ("¡y cae en…", []), ("CRAC!", ["CRAC!"])],
    [("El hielo", ["hielo"]), ("se rompe en", []), ("mil pedazos.", ["pedazos."]), ("Nico y Doña Lana", []), ("quedan flotando", ["flotando"]), ("en un témpano", ["témpano"])],
    [("¡Tenemos barco!", ["barco!"]), ("Bueno…", ["Bueno…"]), ("un barco", []), ("que se derrite", ["derrite"])],
    [("Y el tigre", ["tigre"]), ("queda solito", ["solito"]), ("en otro pedazo,", []), ("en medio del", []), ("agua helada", ["helada"])],
    [("¡Ayuda!", ["¡Ayuda!"]), ("¡Ayuda!", ["¡Ayuda!"]), ("¡Los gatos", ["gatos"]), ("odiamos el agua!", ["agua!"])],
    [("Su pedazo", []), ("se hace cada vez", []), ("más chiquito…", ["chiquito…"]), ("y el tigre feroz", ["feroz"]), ("tiembla como", []), ("un gatito", ["gatito"])],
    [("Ni se te", []), ("ocurra, Nico.", ["ocurra,"]), ("Ese gato", ["gato"]), ("nos quería", []), ("de cena", ["cena"])],
    [("Pero…", ["Pero…"]), ("se está", []), ("hundiendo", ["hundiendo"])],
    [("¿Qué hace Nico?", ["Nico?"]), ("Uno:", ["Uno:"]), ("rescatar al tigre", ["rescatar"]), ("con la trompa", ["trompa"]), ("de Doña Lana.", []), ("Dos:", ["Dos:"]), ("dejarlo y remar", ["remar"]), ("hasta la orilla", ["orilla"])],
    [("¿Uno o dos?", ["Uno", "dos?"]), ("Comenta,", ["Comenta,"]), ("y en la", []), ("última parte", ["última"]), ("verás si", []), ("elegiste bien.", ["bien."]), ("Nos vemos en otro", []), ("mundo hipotético", ["hipotético"])],
]
RK = 12
DURS[0] += 0.3; DURS[1] += 0.3; DURS[12] += 0.4; DURS[20] += 0.5; DURS[21] += 0.6
STARTS = np.cumsum([0] + DURS).tolist(); TOTAL = STARTS[-1]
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
                d.text((x, y), w, font=f, fill=(255, 214, 10) if w in hl else (255, 255, 255), anchor="lm", stroke_width=int(11 * k), stroke_fill=INK)
                x += f.getlength(w) + sp
            return

# ------------------------------------------------------------ escenarios
def escenario_ruleta(dr, t, luces=1.0):
    dr.rrect(-400, -400, 1480, 2400, 0, (34, 18, 52))
    for k in range(9):   # paneles de la pared
        x = -60 + k * 150
        dr.rrect(x, 200, x + 120, 1250, 20, (44, 24, 66))
    dr.ell(540, 1520, 820, 210, (58, 30, 86))
    dr.ell(540, 1510, 700, 160, (78, 42, 112))
    dr.rrect(-400, 1600, 1480, 2400, 0, (24, 12, 36))
    for sx in (-1, 1):   # telones
        for k in range(5):
            x0 = (540 + sx * 560) + sx * k * 70
            dr.poly([(x0, -100), (x0 + sx * 90, -100), (x0 + sx * 60 + 20 * math.sin(t + k), 1800), (x0 - sx * 10, 1800)], (160, 26, 40) if k % 2 else (130, 18, 32))
    dr.rrect(-400, -100, 1480, 60, 0, (130, 18, 32))
    if luces > 0.5 and dr.cam.z < 1.1:
        dr.text(540, 250, "LA RULETA", 120, (255, 230, 90), stroke=6)
        dr.text(540, 370, "DE NICO", 120, (90, 236, 255), stroke=6)

SEG = [("VOLCÁN", (230, 80, 50)), ("PIRATAS", (40, 186, 204)), ("???", (30, 26, 40)), ("TIBURONES", (60, 110, 200)),
       ("DINOS", (90, 170, 70)), ("ESPACIO", (110, 70, 190)), ("ZOMBIS", (120, 160, 90)), ("HIELO", (170, 220, 240))]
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
        dr.text(tx, ty, name, 28 if len(name) > 6 else 36, (255, 255, 255), stroke=4)
    for k in range(16):
        a = math.radians(k * 22.5 + ang * 0.0)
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

def tarjeta_nombre(img, t, nombre, sub):
    k = eob(t / 0.3)
    lay = Image.new("RGBA", (W, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    off = (1 - k) * -W
    d.polygon([(off, 80), (off + W, 20), (off + W, 300), (off, 360)], fill=(230, 40, 50, 255), outline=INK, width=10)
    d.text((off + 70, 120), nombre, font=font(92), fill=(255, 255, 255), stroke_width=8, stroke_fill=INK)
    d.text((off + 76, 236), sub, font=font(46), fill=(255, 222, 60), stroke_width=6, stroke_fill=INK)
    img.paste(lay, (0, 260), lay)


def D_(cam, bg=(0, 0, 0)): return D(cam, bg)
def oscuro(f, k=0.3, tint=(0.75, 0.85, 1.25)): return np.clip(f * k * np.array(tint, np.float32), 0, 255)
def rojo(f, a):   # luz de alarma
    return np.clip(f * np.array([1.0 + 0.25 * a, 1 - 0.45 * a, 1 - 0.45 * a], np.float32), 0, 255)
# ------------------------------------------------------------ mundo congelado
SKY = [(96, 132, 196), (126, 162, 214), (164, 196, 230), (200, 222, 242), (226, 238, 248)]
SKY_N = [(14, 18, 44), (22, 28, 62), (32, 40, 82), (44, 54, 100), (58, 70, 116)]
def cielo(dr, y0=-900, y1=1000, night=False):
    pal = SKY_N if night else SKY
    n = len(pal); h = (y1 - y0) / n
    for k, c in enumerate(pal): dr.rrect(-600, y0 + k * h, 1700, y0 + (k + 1) * h + 2, 0, c, nolin=True)
    if night:
        for k in range(30):
            dr.ell((k * 173) % 1500 - 200, y0 + 100 + (k * 97) % int(max(200, (y1 - y0) * 0.7)), 4, 4, (240, 240, 255), nolin=True)

def aurora(dr, t, y=300):
    for k in range(3):
        pts = [(-300 + i * 120, y + k * 60 + 60 * math.sin(i * 0.6 + t * 0.7 + k)) for i in range(16)]
        dr.line(pts, (90, 230, 170) if k != 1 else (150, 120, 240), 26 - k * 6, nolin=True)

def glaciares(dr, y, night=False):
    L = (236, 244, 252) if not night else (120, 136, 170); Sh = (172, 198, 232) if not night else (80, 94, 136)
    for (x, w, h) in ((-120, 620, 560), (420, 700, 700), (980, 640, 520)):
        dr.poly([(x - w / 2, y), (x - w * 0.08, y - h), (x + w * 0.06, y - h * 0.94), (x + w / 2, y)], L, nolin=True)
        dr.poly([(x + w * 0.06, y - h * 0.94), (x + w / 2, y), (x + w * 0.08, y)], Sh, nolin=True)
        dr.poly([(x - w * 0.08, y - h), (x + w * 0.06, y - h * 0.94), (x - w * 0.02, y - h * 0.7)], (255, 255, 255) if not night else (150, 166, 200), nolin=True)

def pino(dr, x, y, s, night=False):
    S = lambda v: v * s
    dr.rrect(x - S(22), y - S(120), x + S(22), y, S(6), (96, 64, 44))
    g = (40, 96, 80) if not night else (24, 50, 54)
    for k in range(3):
        yy = y - S(90) - k * S(150); w = S(190 - k * 45)
        dr.poly([(x - w, yy), (x, yy - S(230)), (x + w, yy)], g)
        dr.poly([(x - w * 0.55, yy - S(110)), (x, yy - S(230)), (x + w * 0.55, yy - S(110)), (x, yy - S(140))], (250, 252, 255) if not night else (150, 166, 200))

def nieve_bg(dr, t, hor=1050, night=False, trees=True, glac=True):
    cielo(dr, -900, hor, night)
    if night: aurora(dr, t, 250)
    if glac: glaciares(dr, hor, night)
    dr.rrect(-600, hor - 30, 1700, hor + 40, 0, (196, 214, 238) if not night else (70, 82, 118), nolin=True)
    dr.rrect(-600, hor, 1700, 2700, 0, (242, 246, 252) if not night else (96, 108, 146))
    for k in range(9):
        dr.ell(-200 + (k * 237) % 1500, hor + 120 + (k * 173) % 1300, 180, 36, (214, 226, 244) if not night else (80, 92, 130), nolin=True)
    if trees:
        pino(dr, 60, hor + 220, 0.95, night); pino(dr, 1030, hor + 260, 1.05, night)
        pino(dr, 300, hor + 40, 0.45, night); pino(dr, 820, hor + 50, 0.5, night)

def copos(img, t, n=40, k=1.0, wind=0.0, big=1.0):
    d = ImageDraw.Draw(img)
    for i in range(n):
        sp = 120 + (i * 37) % 160
        x = ((i * 263) + t * (40 + wind * 900) + 30 * math.sin(t * 1.3 + i)) % (W + 200) - 100
        y = ((i * 151) + t * sp * k) % (H + 100) - 50
        r = (3 + (i % 4) * 2) * big
        if wind > 0.3: d.line([(x, y), (x - wind * 40 * r / 4, y - 6)], fill=(255, 255, 255), width=int(r))
        else: d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))

def fogata(dr, x, y, s, t, k=1.0):
    """k = tamaño de la llama (0..1)."""
    S = lambda v: v * s
    for a in (-18, 18):
        dr.poly([(x - S(130), y - S(10) + S(a)), (x + S(130), y - S(10) - S(a)), (x + S(130), y + S(22) - S(a)), (x - S(130), y + S(22) + S(a))], (110, 70, 44))
    for kk in range(7): dr.ell(x - S(150) + kk * S(50), y + S(26), S(26), S(18), (130, 130, 140))
    if k <= 0.02: return
    for j, (col, sc) in enumerate((((240, 70, 40), 1.0), ((250, 150, 40), 0.72), ((255, 230, 110), 0.42))):
        h = S(300) * k * sc * (1 + 0.12 * math.sin(t * 13 + j)); w = S(120) * sc * (0.5 + 0.5 * k)
        fl = S(18) * math.sin(t * 9 + j * 2)
        dr.poly([(x - w, y), (x - w * 0.6 + fl, y - h * 0.55), (x - w * 0.2, y - h * 0.4), (x + fl * 1.5, y - h), (x + w * 0.3, y - h * 0.45), (x + w * 0.65 - fl, y - h * 0.6), (x + w, y)], col, nolin=j > 0)

def cueva_boca(dr, x, y, w, h, col=(110, 116, 140), dark=(18, 16, 26)):
    dr.poly([(x - w, y), (x - w * 0.9, y - h * 0.8), (x - w * 0.4, y - h * 1.1), (x + w * 0.4, y - h * 1.08), (x + w * 0.95, y - h * 0.75), (x + w, y)], col)
    dr.poly([(x - w * 0.6, y), (x - w * 0.55, y - h * 0.6), (x - w * 0.15, y - h * 0.8), (x + w * 0.3, y - h * 0.78), (x + w * 0.6, y - h * 0.55), (x + w * 0.62, y)], dark)
    for k in range(6):   # carámbanos
        xx = x - w * 0.5 + k * w * 0.2
        dr.poly([(xx - 16, y - h * 0.78 + (k % 2) * 20), (xx + 16, y - h * 0.78 + (k % 2) * 20), (xx, y - h * 0.62 + (k % 3) * 22)], (210, 236, 250))

def lago(dr, t, y0, y1):
    dr.rrect(-600, y0, 1700, y1, 0, (176, 216, 240))
    for k in range(5): dr.ell(-100 + k * 300, y0 + 60 + (k % 2) * 80, 140, 18, (226, 244, 252), nolin=True)
    for k in range(4):   # grietas
        x = 100 + k * 260; y = y0 + 80 + (k * 70) % max(60, int(y1 - y0 - 120))
        dr.line([(x, y), (x + 50, y + 30), (x + 30, y + 70), (x + 90, y + 100)], (90, 140, 190), 6, nolin=True)

# ------------------------------------------------------------ DOÑA LANA (abuela mamut)
MF = (160, 92, 62); MF_D = (126, 68, 46); MF_L = (190, 120, 82)
def trompa_pts(x0, y0, s, face, curl=0.0, t=0.0, up=0.0):
    pts = [(x0, y0)]; a = math.radians(15 + 10 * math.sin(t * 1.6))
    for i in range(10):
        u = i / 9
        a += math.radians((-14 if up > 0.5 else 9) + curl * 18 * u)
        pts.append((pts[-1][0] + face * math.sin(a) * s * 44, pts[-1][1] + math.cos(a) * s * 44 * (1 - 2 * up * u)))
    return pts

def mamut(dr, x, y, s, t, mouth=0.0, face=1, expr="grumpy", look=(0, 0), frozen=False, up=0.0, sleep=False):
    """(x, y) = suelo. Alto ≈ 1100*s."""
    S = lambda v: v * s
    F = lambda dx: x + face * S(dx)
    by = y - S(470) + S(8) * math.sin(t * 2)
    for k, dx in enumerate((-250, -110, 120, 250)):   # patas
        dr.rrect(F(dx) - S(62), by + S(60), F(dx) + S(62), y, S(40), MF_D if k % 2 else MF)
        for j in range(3): dr.ell(F(dx) - S(34) + j * S(34), y - S(8), S(20), S(14), (236, 226, 206))
    dr.ell(F(-350), by - S(40), S(30), S(60), MF_D)   # colita
    dr.ell(x, by, S(400), S(300), MF, shade=True)
    for k in range(14):   # pelo largo colgando
        xx = -360 + k * 54
        dr.poly([(F(xx), by + S(150)), (F(xx + 30), by + S(290) + S(14) * math.sin(t * 2 + k)), (F(xx + 60), by + S(150))], MF_D)
    dr.ell(F(-60), by - S(250), S(230), S(110), MF_L)   # joroba
    hx, hy = F(300), by - S(150)
    dr.ell(hx - face * S(60), hy + S(10), S(120), S(150), MF_D)   # oreja
    dr.ell(hx, hy, S(220), S(230), MF, shade=True)
    dr.ell(hx + face * S(10), hy - S(210), S(110), S(70), MF_D)   # copete
    dr.ell(hx + face * S(10), hy - S(268), S(58), S(52), MF_D)   # moño de abuela
    dr.rrect(hx + face * S(10) - S(48), hy - S(238), hx + face * S(10) + S(48), hy - S(214), S(8), (220, 60, 80))
    # colmillos curvos
    for sd, off in ((1, 0), (-1, -40)):
        pts = [(hx + face * S(110 + off), hy + S(110))]
        a = 0.2
        for i in range(8):
            a += 0.32
            pts.append((pts[-1][0] + face * math.cos(a) * S(62), pts[-1][1] + math.sin(-a + 1.4) * S(54)))
        dr.line(pts, (250, 244, 226), S(30 - i * 0) if sd > 0 else S(24))
    # trompa
    tp = trompa_pts(hx + face * S(150), hy + S(40), s, face, curl=1.0 if up < 0.5 else 0, t=t, up=up)
    for i in range(len(tp) - 1):
        dr.line([tp[i], tp[i + 1]], MF_L, S(84 - i * 5.5))
    for i in range(1, len(tp) - 1, 2):
        dr.line([(tp[i][0] - S(26 - i * 2), tp[i][1]), (tp[i][0] + S(26 - i * 2), tp[i][1])], MF_D, S(6))
    if frozen:   # hielo en la punta de la trompa
        ex, ey = tp[-1]
        dr.ell(ex, ey, S(52), S(46), (200, 236, 252))
        dr.poly([(ex - S(14), ey + S(30)), (ex + S(14), ey + S(30)), (ex, ey + S(90))], (210, 240, 255))
    # ojos (párpados de abuela) + gafas redondas
    for k, dx in enumerate((60, 150)):
        ex, ey = hx + face * S(dx) - face * S(40), hy - S(60)
        if sleep or (t % 3.1) < 0.12:
            dr.line([(ex - S(28), ey), (ex + S(28), ey)], (40, 24, 20), S(9))
        else:
            big = 1.25 if expr == "shock" else 1.0
            dr.ell(ex, ey, S(32) * big, S(36) * big, (255, 255, 255))
            px, py = ex + (look[0] + face * 0.2) * S(10), ey + look[1] * S(10)
            dr.ell(px, py, S(15), S(18), (30, 20, 20)); dr.ell(px - S(5), py - S(6), S(5), S(5), (255, 255, 255))
            if expr in ("grumpy", "angry"):
                dr.poly([(ex - S(36), ey - S(40) + (S(12) if (dx == 60) == (face > 0) else 0)), (ex + S(36), ey - S(40) + (0 if (dx == 60) == (face > 0) else S(12))), (ex + S(36), ey - S(22)), (ex - S(36), ey - S(22))], MF)
        X, Y = dr.cam.p(ex, ey); r = dr.cam.s(S(48))
        dr.d.ellipse([X - r, Y - r, X + r, Y + r], outline=(60, 40, 30), width=max(3, int(dr.cam.s(S(8)))))
        dr.dn.ellipse([X - r, Y - r, X + r, Y + r], outline=255, width=max(3, int(dr.cam.s(S(8)))) + 4)
    dr.ell(hx + face * S(40), hy + S(40), S(24), S(14), (230, 130, 120))   # cachete
    mo = clamp(mouth)
    mx, my = hx + face * S(70), hy + S(130)
    if mo > 0.06 or expr == "shock":
        mo = max(mo, 0.5 if expr == "shock" else 0)
        dr.ell(mx, my, S(40), S(10 + 26 * mo), (110, 30, 40))
    else:
        dr.line([(mx - S(36), my + S(6)), (mx, my - S(2)), (mx + S(36), my + S(6))], (110, 30, 40), S(8))
    return tp[-1]

# ------------------------------------------------------------ TIGRE DIENTES DE SABLE
TG = (226, 146, 58); TG_D = (190, 108, 40); TG_B = (250, 226, 180); TG_S = (70, 40, 30)
def tigre_cabeza(dr, hx, hy, s, t, mouth=0.0, face=-1, look=(0, 0), expr="smug"):
    S = lambda v: v * s
    mo = clamp(mouth)
    for sx in (-1, 1):   # orejas
        dr.poly([(hx + sx * S(150), hy - S(130)), (hx + sx * S(190), hy - S(250)), (hx + sx * S(70), hy - S(190))], TG)
        dr.poly([(hx + sx * S(150), hy - S(150)), (hx + sx * S(175), hy - S(220)), (hx + sx * S(100), hy - S(185))], (240, 170, 160))
    dr.ell(hx, hy, S(220), S(200), TG, shade=True)
    for sx in (-1, 1):   # cachetes peludos
        dr.poly([(hx + sx * S(150), hy - S(10)), (hx + sx * S(260), hy + S(60)), (hx + sx * S(170), hy + S(80)), (hx + sx * S(230), hy + S(130)), (hx + sx * S(120), hy + S(130))], TG_B)
    for k in range(3): dr.poly([(hx - S(40) + k * S(40), hy - S(200)), (hx - S(20) + k * S(40), hy - S(120)), (hx + k * S(40), hy - S(200))], TG_S)
    for sx in (-1, 1):
        dr.poly([(hx + sx * S(210), hy - S(40)), (hx + sx * S(130), hy - S(20)), (hx + sx * S(205), hy - S(5))], TG_S)
    # hocico + boca
    my = hy + S(80)
    dr.ell(hx, my + S(40) + S(60) * mo, S(80), S(40 + 30 * mo), (120, 30, 40))
    dr.ell(hx, my + S(80) + S(70) * mo, S(90), S(36), TG_B)   # mandíbula
    for sx in (-1, 1):
        dr.ell(hx + sx * S(55), my, S(70), S(55), TG_B)
        dr.poly([(hx + sx * S(30), my + S(20)), (hx + sx * S(52), my + S(200)), (hx + sx * S(74), my + S(30))], (252, 250, 238))   # colmillos de sable
    dr.poly([(hx - S(32), my - S(46)), (hx + S(32), my - S(46)), (hx, my - S(12))], (220, 110, 120))
    for sx in (-1, 1):   # bigotes
        for k in range(2): dr.line([(hx + sx * S(90), my - S(10) + k * S(26)), (hx + sx * S(230), my - S(30) + k * S(40))], (250, 250, 240), S(4), nolin=True)
    for sx in (-1, 1):   # ojos amarillos con pupila de rendija
        ex, ey = hx + sx * S(80), hy - S(50)
        dr.ell(ex, ey, S(44), S(38), (255, 222, 60))
        dr.ell(ex + look[0] * S(12), ey + look[1] * S(8), S(9), S(30), (24, 18, 26))
        lid = S(18) if expr == "smug" else S(4)
        dr.poly([(ex - S(48), ey - S(40)), (ex + S(48), ey - S(40) + sx * S(10) * (1 if expr == "angry" else -0.5)), (ex + S(48), ey - S(38) + lid), (ex - S(48), ey - S(38) + lid)], TG)
    return (hx, hy)

def tigre(dr, x, y, s, t, mouth=0.0, face=-1, look=(0, 0), expr="smug", step=0.0):
    """(x, y) = patas. Alto ≈ 900*s. Cola corta (como el Smilodon real)."""
    S = lambda v: v * s
    F = lambda dx: x + face * S(dx)
    by = y - S(380) - (S(14) * abs(math.sin(step * math.pi)) if step else 0)
    dr.poly([(F(-300), by - S(40)), (F(-400), by - S(110) + S(10) * math.sin(t * 3)), (F(-370), by - S(130)), (F(-280), by - S(80))], TG_D)
    for k, dx in enumerate((-230, -120, 130, 240)):
        sw = S(20) * math.sin(step * 6 + k * 1.7) if step else 0
        dr.rrect(F(dx) - S(48) + sw, by + S(40), F(dx) + S(48) + sw, y, S(32), TG_D if k % 2 else TG)
        dr.ell(F(dx) + sw, y - S(10), S(58), S(26), TG_B)
    dr.ell(x, by, S(340), S(190), TG, shade=True)
    dr.ell(F(40), by + S(90), S(240), S(80), TG_B)
    for k in range(5): dr.poly([(F(-220 + k * 90), by - S(185)), (F(-200 + k * 90), by - S(60)), (F(-170 + k * 90), by - S(180))], TG_S)
    return tigre_cabeza(dr, F(300), by - S(170), s * 0.95, t, mouth, face, look, expr)

def ojos_oscuridad(dr, x, y, s, t, o=1.0):
    S = lambda v: v * s
    blink = (t % 2.4) < 0.12
    for sx in (-1, 1):
        if blink: dr.line([(x + sx * S(80) - S(40), y), (x + sx * S(80) + S(40), y)], (255, 222, 60), S(8), nolin=True)
        else:
            dr.ell(x + sx * S(80), y, S(44) * o, S(36) * o, (255, 222, 60), nolin=True)
            dr.ell(x + sx * S(80), y, S(9) * o, S(30) * o, (24, 18, 26), nolin=True)

def palito(dr, x, y, L, ang, col=(150, 100, 60)):
    a = math.radians(ang)
    dr.line([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], col, 18)


# ------------------------------------------------------------ nuevo: lago, grietas, agua, témpanos
def lago_noche(dr, t, y0, y1=2700):
    dr.rrect(-600, y0, 1700, y1, 0, (120, 160, 200))
    for k in range(7): dr.ell(-150 + (k * 271) % 1500, y0 + 80 + (k * 157) % max(100, int(y1 - y0 - 200)), 190, 22, (160, 196, 228), nolin=True)
    for k in range(5): dr.ell(-100 + (k * 333) % 1400, y0 + 40 + (k * 211) % max(80, int(y1 - y0 - 150)), 60, 8, (220, 240, 255), nolin=True)

def grieta(dr, x, y, L, k, seed=0, w=7, col=(40, 70, 110)):
    """Grieta que crece (k 0..1) desde (x, y)."""
    if k <= 0.01: return
    rng = np.random.default_rng(seed)
    for br in range(3):
        a = rng.uniform(0, 2 * math.pi); px, py = x, y; pts = [(px, py)]
        n = 6
        for i in range(int(n * k) + 1):
            a += rng.uniform(-0.7, 0.7)
            px += math.cos(a) * L / n; py += math.sin(a) * L / n * 0.45
            pts.append((px, py))
        if len(pts) > 1: dr.line(pts, col, w, nolin=True)

def agua(dr, t, y0, y1=2700, night=True):
    dr.rrect(-600, y0, 1700, y1, 0, (20, 40, 80) if night else (40, 90, 150))
    for k in range(14):
        yy = y0 + 30 + k * 70
        xx = (k * 157 + t * (30 + k * 3)) % 1500 - 200
        dr.line([(xx, yy), (xx + 60, yy - 10), (xx + 120, yy)], (60, 100, 160), 6, nolin=True)

def tempano(dr, x, y, w, h=60, t=0.0, bob=1.0, col=(232, 244, 252)):
    """(x, y) = superficie del témpano. Devuelve el desplazamiento vertical (flota)."""
    dy = 10 * bob * math.sin(t * 2.1 + x * 0.01)
    dr.poly([(x - w, y + dy), (x - w * 0.8, y - h * 0.4 + dy), (x + w * 0.7, y - h * 0.5 + dy), (x + w, y + dy), (x + w * 0.9, y + h + dy), (x - w * 0.85, y + h * 0.9 + dy)], (150, 196, 228))
    dr.poly([(x - w, y + dy), (x - w * 0.8, y - h * 0.4 + dy), (x + w * 0.7, y - h * 0.5 + dy), (x + w, y + dy)], col)
    dr.ell(x, y + h + dy + 6, w * 1.05, 14, (70, 110, 170), nolin=True)
    return dy

def lagrimas(dr, x, y, s, t):
    for sx in (-1, 1):
        k = (t * 2.5 + (sx + 1) * 0.3) % 1
        dr.ell(x + sx * s * 80, y + s * 20 + k * s * 120, s * 14, s * 20, (150, 220, 255))

def sepia(f):
    g = f.mean(axis=2, keepdims=True)
    return np.clip(np.concatenate([g * 1.08 + 18, g * 0.92 + 6, g * 0.7], axis=2), 0, 255)

def badge(img, T):
    d = ImageDraw.Draw(img)
    f = font(36)
    d.rounded_rectangle([36, 110, 36 + f.getlength("LA RULETA DE NICO") + 44, 170], radius=16, fill=(230, 40, 50), outline=INK, width=5)
    d.text((58, 140), "LA RULETA DE NICO", font=f, fill=(255, 255, 255), anchor="lm")
    txt = "CAPÍTULO 2/3"
    x1 = W - 36; x0 = x1 - f.getlength(txt) - 44
    d.rounded_rectangle([x0, 110, x1, 170], radius=16, fill=(255, 214, 10), outline=INK, width=5)
    d.text((x0 + 22, 140), txt, font=f, fill=INK, anchor="lm")
    f2 = font(30); t2 = "ERA DE HIELO"
    d.rounded_rectangle([36, 182, 36 + f2.getlength(t2) + 40, 230], radius=14, fill=(170, 220, 245), outline=INK, width=4)
    d.text((56, 206), t2, font=f2, fill=INK, anchor="lm")

SEG_X = 2   # "???"
def ang_ruleta(T):
    t0, t1 = STARTS[RK] + LEAD + len(VOZ[RK]) / SR * 0.3, STARTS[RK] + LEAD + len(VOZ[RK]) / SR * 0.86
    final = 270 - 360 * 4
    if T < t0: return 0.0
    u = clamp((T - t0) / (t1 - t0))
    return final * (1 - (1 - u) ** 3)

# ------------------------------------------------------------ planos
SHOTS = []
def shot(fn): SHOTS.append(fn); return fn
def tl(k, frac): return LEAD + len(VOZ[k]) / SR * frac
PI = "pieles"
def fondo(dr, t, hor=1000, lake=True):
    nieve_bg(dr, t, hor=hor, night=True, trees=False)
    if lake: lago_noche(dr, t, hor + 40)

@shot
def s01(t, D, T):    # ANTES… (recuerdo en sepia: ruleta HIELO → tigre → fuego apagado)
    D3 = D / 3; p = min(2, int(t / D3)); tt = t - p * D3
    cam = Cam(540, 1080, lerp(1.0, 1.1, ease(tt / D3)))
    dr = D_(cam)
    if p == 0:
        escenario_ruleta(dr, t); ruleta(dr, 540, 1080, 300, 45, t, glow_seg=7)
    elif p == 1:
        nieve_bg(dr, t, hor=1000, night=True, trees=False)
        tigre(dr, 720, 1720, 0.62, t, mouth=0.4, face=-1, look=(-0.8, 0.2), expr="angry")
        nico(dr, 250, 1800, 0.45, t, traje=PI, arms=(150, 150), elbows=(10, 10), expr="shock", look=(1, -0.3), sweat=True)
    else:
        nieve_bg(dr, t, hor=1000, night=True, trees=False)
        cueva_boca(dr, 540, 1350, 520, 480, col=(70, 76, 104))
        fogata(dr, 540, 1820, 1.0, t, 0.08)
        nico(dr, 280, 1860, 0.5, t, traje=PI, arms=(40, 40), elbows=(110, 110), expr="worried", look=(0.6, 0.4))
        mamut(dr, 870, 1900, 0.46, t, face=-1, expr="shock", look=(-0.6, 0.4), frozen=True)
        ojos_oscuridad(dr, 1000, 1200, 0.4, t)
    f = sepia(tinta(dr)); img = acabado(f, T)
    if p >= 1: copos(img, t, 40, wind=0.6 if p == 2 else 0)
    d = ImageDraw.Draw(img)
    d.polygon([(0, 270), (W, 230), (W, 400), (0, 440)], fill=(60, 40, 30), outline=INK, width=8)
    d.text((540, 335), "ANTES…", font=font(84), fill=(255, 230, 180), anchor="mm", stroke_width=8, stroke_fill=INK)
    return img, 0

@shot
def s02(t, D, T):    # nadie votó → Nico elige la 2: el lago
    k = t > tl(1, 0.5)
    cam = Cam(540, 960, 1.0)
    dr = D_(cam, bg=(176, 216, 240))
    dr.poly([(-100, -100), (540, -100), (540, 2600), (-100, 2600)], (30, 26, 44))
    dr.poly([(470, -100), (610, -100), (610, 2600), (470, 2600)], (20, 16, 26))
    cueva_boca(dr, 270, 1200, 200, 260, col=(90, 96, 124)); ojos_oscuridad(dr, 270, 1090, 0.18, t + 1)
    dr.ell(810, 1120, 220, 90, (200, 236, 252)); dr.line([(720, 1100), (780, 1140), (760, 1170), (850, 1130)], (90, 140, 190), 6)
    nico(dr, 540, 1560, 0.5, t, traje=PI, arms=(70, 150) if k else (70, 70), elbows=(60, 0) if k else (60, 60), expr="smug" if k else "worried", look=(0.8, -0.3) if k else (0, -0.3))
    f = tinta(dr)
    if k: f[:, :500] *= 0.45
    img = acabado(f, T); d = ImageDraw.Draw(img)
    for x, n, a, b in ((270, "1", "LA CUEVA", "OSCURA"), (810, "2", "EL LAGO", "CONGELADO")):
        d.ellipse([x - 90, 440, x + 90, 620], fill=(255, 255, 255), outline=INK, width=10)
        d.text((x, 532), n, font=font(130), fill=INK, anchor="mm")
        d.text((x, 700), a, font=font(50), fill=(255, 255, 255), anchor="mm", stroke_width=7, stroke_fill=INK)
        d.text((x, 760), b, font=font(44), fill=(255, 255, 255), anchor="mm", stroke_width=7, stroke_fill=INK)
    if k: burst(img, "¡ELEGIDA!", 810, 900, 90, t - tl(1, 0.5), col=(110, 230, 110), ang=-10)
    else: burst(img, "0 VOTOS", 540, 330, 90, t - 0.1, col=(255, 222, 40), ang=-4)
    return img, 0

@shot
def s03(t, D, T):    # Nico corre por el lago: ¡al otro lado hay otra cueva!
    u = t / D
    cam = Cam(lerp(460, 600, ease(u)), 1250, 1.2)
    dr = D_(cam); fondo(dr, t, hor=1000)
    cueva_boca(dr, 1060, 1100, 220, 220, col=(80, 86, 116))
    run = math.sin(t * 16)
    nico(dr, 420 + 160 * u, 1880, 0.6, t, traje=PI, arms=(160, 40 + 30 * run), elbows=(0, 40), expr="happy", mouth=boca(2, t), look=(1, -0.3), squash=1 + 0.04 * run)
    mamut(dr, -60 + 120 * u, 2050, 0.5, t, face=1, expr="grumpy", look=(0.6, 0), frozen=True)
    f = tinta(dr); img = acabado(f, T)
    copos(img, t, 30, wind=0.3)
    if t > tl(2, 0.55): burst(img, "¡CUEVA!", 800, 560, 110, t - tl(2, 0.55), col=(255, 222, 40), ang=6)
    return img, 0

@shot
def s04(t, D, T):    # Doña Lana: ¿correr sobre hielo? ¡ay, mis rodillas!
    cam = Cam(600, 1250, 1.45)
    dr = D_(cam); fondo(dr, t, hor=950)
    wob = math.sin(t * 18) * 0.15
    mamut(dr, 640 + 20 * math.sin(t * 9), 1880, 0.72, t + wob, mouth=boca(3, t), face=-1, expr="angry", look=(-0.7, 0.3), frozen=True)
    f = tinta(dr); img = acabado(f, T)
    copos(img, t, 25)
    if t > tl(3, 0.6):
        burst(img, "¡CRUJ!", 300, 1350, 90, t - tl(3, 0.6), col=(255, 255, 255), ang=-12)
        burst(img, "¡CRUJ!", 860, 1420, 80, t - tl(3, 0.7), col=(255, 255, 255), ang=10)
    burst(img, "¡¿A MI EDAD?!", 540, 520, 96, t - 0.2, col=(255, 160, 120), ang=-6)
    return img, 2

@shot
def s05(t, D, T):    # a cada paso: crac, crac, crac (grietas bajo las patas)
    u = t / D
    cam = Cam(540, 1500, lerp(1.0, 1.2, ease(u)))
    dr = D_(cam); fondo(dr, t, hor=950)
    for j, (x, y) in enumerate(((300, 1950), (520, 2000), (760, 1960))):
        grieta(dr, x, y, 380, clamp((t - tl(4, 0.45 + j * 0.17)) / 0.3), seed=j + 3, w=8)
    mamut(dr, 640, 1900, 0.5, t, face=-1, expr="shock", look=(-0.3, 0.8), frozen=True)
    nico(dr, 250, 1920, 0.42, t, traje=PI, arms=(60, 60), elbows=(60, 60), expr="nervous", look=(0.4, 0.8), sweat=True)
    f = tinta(dr); img = acabado(f, T)
    copos(img, t, 25)
    for j in range(3):
        tj = t - tl(4, 0.45 + j * 0.17)
        if tj > 0: burst(img, "CRAC", 260 + j * 280, 820 - j * 50, 90, tj, col=(200, 236, 255), ang=-10 + j * 10)
    return img, (3 if t > tl(4, 0.45) else 0)

@shot
def s06(t, D, T):    # Nico: con todo respeto… ¿cuánto pesa?
    cam = Cam(540, 1080, 1.75)
    dr = D_(cam); fondo(dr, t, hor=1000)
    nico(dr, 540, 1660, 0.62, t, traje=PI, arms=(25, 20), elbows=(110, 115), expr="nervous", mouth=boca(5, t), look=(0.8, -0.4), sweat=True)
    f = tinta(dr); img = acabado(f, T)
    copos(img, t, 20)
    if t > tl(5, 0.65): burst(img, "¿…KILOS?", 780, 540, 96, t - tl(5, 0.65), col=(255, 222, 40), ang=8)
    return img, 0

@shot
def s07(t, D, T):    # Doña Lana ofendidísima
    cam = Cam(620, 1240, 1.5)
    dr = D_(cam); fondo(dr, t, hor=950)
    mamut(dr, 660, 1880, 0.74, t, mouth=boca(6, t), face=-1, expr="angry", look=(-0.8, 0.2), frozen=True, up=1.0 if t > tl(6, 0.3) else 0.0)
    f = tinta(dr); add_glow(f, 540, 900, 400, (255, 80, 60), 0.25); img = acabado(f, T)
    copos(img, t, 20)
    burst(img, "¡HMPF!", 300, 520, 130, t - 0.1, col=(255, 120, 100), ang=-8)
    return img, 2 * boca(6, t)

@shot
def s08(t, D, T):    # DATO REAL: mamut lanudo ≈ 6 toneladas, como un elefante africano
    cam = Cam(540, 1000, 1.0)
    dr = D_(cam, bg=(20, 30, 70))
    for k in range(18):
        a = k * math.pi / 9 + t * 0.3
        dr.poly([(540, 1150), (540 + math.cos(a) * 2000, 1150 + math.sin(a) * 2000), (540 + math.cos(a + 0.17) * 2000, 1150 + math.sin(a + 0.17) * 2000)], (30, 44, 90))
    k = ease((t - tl(7, 0.3)) / 0.5)
    dr.rrect(160, 1450, 920, 1540, 20, (120, 126, 140)); dr.rrect(480, 1540, 600, 1640, 10, (90, 96, 110))
    mamut(dr, 540, 1450 + 12 * k, 0.5, t, face=-1, expr="angry", look=(-0.5, 0.5), frozen=True)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    d.polygon([(0, 290), (W, 240), (W, 400), (0, 450)], fill=(255, 214, 10), outline=INK, width=8)
    d.text((540, 345), "DATO REAL", font=font(76), fill=INK, anchor="mm")
    if t > tl(7, 0.3):
        d.rounded_rectangle([250, 500, 830, 610], radius=26, fill=(30, 30, 40), outline=INK, width=6)
        d.text((540, 555), f"{int(6000 * k):,} kg".replace(",", "."), font=font(72), fill=(110, 255, 140), anchor="mm")
    if t > tl(7, 0.68): burst(img, "= 1 ELEFANTE", 540, 1810, 96, t - tl(7, 0.68), col=(200, 230, 255), ang=-5)
    return img, (4 * math.exp(-(t - tl(7, 0.3)) * 6) if t > tl(7, 0.3) else 0)

@shot
def s09(t, D, T):    # DATO: para una persona, hielo de al menos 10 cm (corte transversal)
    cam = Cam(540, 1000, 1.0)
    dr = D_(cam, bg=(30, 50, 90))
    dr.rrect(-100, 1150, 1180, 1420, 0, (220, 240, 252))
    dr.rrect(-100, 1150, 1180, 1175, 0, (250, 252, 255))
    agua(dr, t, 1420, 2400)
    for k in range(5): dr.ell(100 + k * 230, 1600 + (k % 2) * 200, 40, 16, (90, 150, 120))   # algas/peces
    nico(dr, 540, 1150, 0.4, t, traje=PI, arms=(30, 30), elbows=(20, 20), expr="happy", look=(0, 0.5))
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    d.polygon([(0, 290), (W, 240), (W, 400), (0, 450)], fill=(255, 214, 10), outline=INK, width=8)
    d.text((540, 345), "DATO REAL", font=font(76), fill=INK, anchor="mm")
    if t > tl(8, 0.55):
        X = 900
        d.line([(X, 1150), (X, 1420)], fill=INK, width=18); d.line([(X, 1150), (X, 1420)], fill=(255, 222, 40), width=10)
        for k in range(6): d.line([(X - 18, 1150 + k * 54), (X + 18, 1150 + k * 54)], fill=INK, width=6)
        burst(img, "MÍNIMO 10 cm", 540, 610, 90, t - tl(8, 0.55), col=(255, 222, 40), ang=-4)
    return img, 0

@shot
def s10(t, D, T):    # Nico mide: 3 cm… ¡es una galleta!
    rev = t > tl(9, 0.35)
    cam = Cam(540, 1300, 1.45)
    dr = D_(cam); fondo(dr, t, hor=1000)
    r = nico(dr, 500, 1760, 0.66, t, traje=PI, arms=(40, 150 if rev else 50), elbows=(40, 0 if rev else 40), expr="shock" if rev else "worried", mouth=boca(9, t), look=(0.6, 0.6) if not rev else (0, -0.2), sweat=rev)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    # regla
    d.rounded_rectangle([700, 980, 780, 1320], radius=10, fill=(255, 222, 40), outline=INK, width=6)
    for k in range(8): d.line([(700, 1000 + k * 40), (735, 1000 + k * 40)], fill=INK, width=5)
    d.rectangle([640, 1280, 1080, 1320], fill=(220, 240, 252), outline=INK, width=5)
    if t > tl(9, 0.15): d.text((900, 1220), "3 cm", font=font(80), fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=INK)
    copos(img, t, 20)
    if t > tl(9, 0.6): burst(img, "¡GALLETA!", 540, 520, 130, t - tl(9, 0.6), col=(230, 180, 110), ang=-6)
    return img, 0

@shot
def s11(t, D, T):    # el tigre también se sube al lago (al fondo), ellos miran atrás
    u = t / D
    cam = Cam(540, 1150, lerp(1.0, 1.12, ease(u)))
    dr = D_(cam); fondo(dr, t, hor=1000)
    tigre(dr, lerp(1100, 760, ease(u)), 1340, 0.34, t, mouth=0.2, face=-1, look=(-0.8, 0.3), expr="smug", step=t * 1.4)
    mamut(dr, 380, 1840, 0.5, t, face=1, expr="shock", look=(1, -0.2), frozen=True)
    nico(dr, 700, 1800, 0.5, t, traje=PI, arms=(150, 150), elbows=(10, 10), expr="shock", look=(1, -0.6), sweat=True)
    f = tinta(dr); img = acabado(f, T)
    copos(img, t, 25)
    if u > 0.4: burst(img, "¡OH, NO!", 540, 560, 110, t - 0.4 * D, col=(255, 120, 80), ang=-6)
    return img, 0

@shot
def s12(t, D, T):    # tigre: ¿creían que el agua congelada me iba a detener? qué ternura
    cam = Cam(540, 1050, 1.0)
    dr = D_(cam); nieve_bg(dr, t, hor=1300, night=True, trees=False); lago_noche(dr, t, 1340)
    tigre_cabeza(dr, 540, 1120, 1.35, t, mouth=boca(11, t) * 0.9, face=-1, look=(-0.3, 0.2), expr="smug")
    f = tinta(dr); img = acabado(f, T)
    copos(img, t, 15)
    if t > tl(11, 0.75): burst(img, "QUÉ TERNURA", 540, 520, 100, t - tl(11, 0.75), col=(255, 160, 200), ang=-6)
    return img, 1 + 2 * boca(11, t)

@shot
def s13(t, D, T):    # la ruleta vuelve a girar → ??? → ¡CRAC!
    stop = T > STARTS[RK] + tl(RK, 0.86)
    cam = Cam(540, 1000, lerp(1.0, 1.12, ease(t / D)))
    dr = D_(cam); escenario_ruleta(dr, t); ruleta(dr, 540, 1080, 300, ang_ruleta(T), t, glow_seg=SEG_X if stop else None)
    f = tinta(dr)
    for x in (300, 780): add_cono(f, x, -50, 1700, 60, 520, (255, 236, 180), 0.3)
    if stop: add_glow(f, 540, 760, 260, (200, 230, 255), 0.6)
    img = acabado(f, T)
    if not stop: burst(img, "¿?", 540, 1500, 130, t, col=(255, 222, 40), ang=-4)
    else: burst(img, "¡CRAC!", 540, 1500, 170, t - tl(RK, 0.86), col=(200, 236, 255), ang=-7)
    return img, (2 * math.sin(T * 40) if not stop else 9 * math.exp(-(t - tl(RK, 0.86)) * 5))

@shot
def s14(t, D, T):    # el hielo se rompe: Nico y Lana quedan en un témpano
    u = t / D; sp = ease(u / 0.5)
    cam = Cam(540, 1300, lerp(1.0, 1.08, ease(u)))
    dr = D_(cam); nieve_bg(dr, t, hor=1000, night=True, trees=False)
    agua(dr, t, 1040)
    for j, (x, y, w) in enumerate(((120, 1250, 160), (960, 1300, 150), (200, 2150, 120), (950, 2200, 140))):
        tempano(dr, x + (j % 2 * 2 - 1) * 120 * sp, y, w, 40, t)
    dy = tempano(dr, 540, 1640, 400, 90, t)
    mamut(dr, 650, 1640 + dy, 0.5, t, face=-1, expr="shock", look=(-0.5, 0.2), frozen=True)
    nico(dr, 300, 1640 + dy, 0.48, t, traje=PI, arms=(150, 150), elbows=(10, 10), expr="shock", look=(0.5, -0.4), sweat=True)
    f = tinta(dr); img = acabado(f, T)
    copos(img, t, 25)
    burst(img, "¡CRAAAC!", 540, 560, 130, t - 0.05, col=(200, 236, 255), ang=-6)
    return img, 8 * math.exp(-t * 3)

@shot
def s15(t, D, T):    # Nico: ¡tenemos barco! … que se derrite
    sad = t > tl(14, 0.4)
    cam = Cam(540, 1150, 1.55)
    dr = D_(cam); nieve_bg(dr, t, hor=950, night=True, trees=False); agua(dr, t, 990)
    dy = tempano(dr, 540, 1700, 520, 90, t)
    nico(dr, 540, 1700 + dy, 0.62, t, traje=PI, arms=(160, 165) if not sad else (20, 25), elbows=(10, 10) if not sad else (0, 0), expr="happy" if not sad else "worried", mouth=boca(14, t), look=(0, -0.3) if not sad else (0, 0.7))
    if sad:
        for k in range(3):
            kk = (t * 1.5 + k * 0.33) % 1
            dr.ell(300 + k * 220, 1720 + dy + kk * 60, 10, 16, (150, 220, 255))
    f = tinta(dr); img = acabado(f, T)
    copos(img, t, 20)
    if not sad: burst(img, "¡BARCO!", 540, 500, 130, t - 0.05, col=(110, 230, 110), ang=-6)
    else: burst(img, "GLUP…", 820, 560, 100, t - tl(14, 0.4), col=(150, 220, 255), ang=8)
    return img, 0

@shot
def s16(t, D, T):    # el tigre solito en otro pedazo
    u = t / D
    cam = Cam(540, 1250, lerp(1.25, 1.0, ease(u)))
    dr = D_(cam); nieve_bg(dr, t, hor=1000, night=True, trees=False); agua(dr, t, 1040)
    dy = tempano(dr, 600, 1700, 230, 60, t, bob=1.5)
    tigre(dr, 600, 1700 + dy, 0.4, t, mouth=0.1, face=-1, look=(-0.8, 0.5), expr="scared")
    dy2 = tempano(dr, 150, 2250, 260, 60, t)
    f = tinta(dr); img = acabado(f, T)
    copos(img, t, 20)
    return img, 0

@shot
def s17(t, D, T):    # tigre: ¡ayuda! ¡los gatos odiamos el agua! (primer plano, asustado)
    cam = Cam(540, 1050, 1.0)
    dr = D_(cam); nieve_bg(dr, t, hor=1300, night=True, trees=False); agua(dr, t, 1340)
    tr = math.sin(t * 40) * 8
    tigre_cabeza(dr, 540 + tr, 1120, 1.3, t, mouth=boca(16, t), face=-1, look=(0, -0.6), expr="scared")
    lagrimas(dr, 540 + tr, 1070, 1.3, t)
    f = tinta(dr); img = acabado(f, T)
    copos(img, t, 15)
    burst(img, "¡AYUDA!", 540, 500, 140, t - 0.05, col=(255, 222, 40), ang=-6)
    if t > tl(16, 0.55): burst(img, "¡MIAU!", 860, 760, 90, t - tl(16, 0.55), col=(255, 180, 200), ang=10)
    return img, 2

@shot
def s18(t, D, T):    # el pedazo se achica, el tigre tiembla como un gatito
    u = t / D
    cam = Cam(600, 1500, 1.35)
    dr = D_(cam); nieve_bg(dr, t, hor=1000, night=True, trees=False); agua(dr, t, 1040)
    w = lerp(240, 150, ease(u))
    dy = tempano(dr, 600, 1750, w, 50, t, bob=1.6)
    tr = math.sin(t * 45) * 10
    tigre(dr, 600 + tr, 1750 + dy, 0.42, t, mouth=0.1, face=-1, look=(-0.3, 0.6), expr="scared")
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    copos(img, t, 30, wind=0.3)
    d.rounded_rectangle([860, 520, 940, 1000], radius=20, fill=(40, 30, 40), outline=INK, width=6)   # medidor del hielo
    hh = 460 * (w - 100) / 140
    d.rounded_rectangle([868, 994 - hh, 932, 994], radius=16, fill=(170, 220, 245) if w > 190 else (230, 40, 50))
    d.text((900, 470), "HIELO", font=font(40), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=INK)
    if t > tl(17, 0.65): burst(img, "TIEMBLA", 330, 560, 90, t - tl(17, 0.65), col=(255, 255, 255), ang=-8)
    return img, 2

@shot
def s19(t, D, T):    # Doña Lana: ni se te ocurra, Nico
    cam = Cam(620, 1300, 1.45)
    dr = D_(cam); nieve_bg(dr, t, hor=950, night=True, trees=False); agua(dr, t, 990)
    dy = tempano(dr, 640, 1860, 600, 90, t)
    mamut(dr, 680, 1860 + dy, 0.72, t, mouth=boca(18, t), face=-1, expr="grumpy", look=(-0.8, 0.2), frozen=True)
    f = tinta(dr); img = acabado(f, T)
    copos(img, t, 20)
    if t > tl(18, 0.5): burst(img, "¡DE CENA!", 330, 520, 100, t - tl(18, 0.5), col=(255, 120, 80), ang=-6)
    return img, 0

@shot
def s20(t, D, T):    # Nico: pero… se está hundiendo (primer plano triste)
    cam = Cam(540, 1080, 1.75)
    dr = D_(cam); nieve_bg(dr, t, hor=1000, night=True, trees=False); agua(dr, t, 1040)
    nico(dr, 540, 1660, 0.62, t, traje=PI, arms=(10, 10), elbows=(30, 30), expr="worried", mouth=boca(19, t), look=(0.9, 0.3))
    f = tinta(dr); img = acabado(f, T)
    copos(img, t, 15)
    return img, 0

@shot
def s21(t, D, T):    # dilema: 1 rescatar con la trompa / 2 remar a la orilla
    cam = Cam(540, 960, 1.0)
    dr = D_(cam, bg=(20, 40, 80))
    dr.poly([(-100, -100), (540, -100), (540, 2600), (-100, 2600)], (30, 26, 44))
    dr.poly([(470, -100), (610, -100), (610, 2600), (470, 2600)], (20, 16, 26))
    o1 = t > tl(20, 0.15); o2 = t > tl(20, 0.6)
    if o1:
        k = eob((t - tl(20, 0.15)) / 0.3)
        tempano(dr, 270, 1180, 130 * k + 1, 30 * k + 1, t)
        tigre_cabeza(dr, 270, 1060, 0.35 * k + 0.01, t, face=-1, look=(0, -0.5), expr="scared")
        dr.line([(60, 900), (120, 980), (160, 1040)], MF_L, 30 * k + 1)
    if o2:
        k = eob((t - tl(20, 0.6)) / 0.3)
        dr.rrect(780, 1160, 1080, 1260, 0, (240, 246, 252))
        tempano(dr, 760, 1180, 110 * k + 1, 30 * k + 1, t)
        dr.line([(700, 1050), (780, 1220)], (150, 100, 60), 14 * k + 1)
    nico(dr, 540, 1560, 0.5, t, traje=PI, arms=(70, 70), elbows=(60, 60), expr="worried", look=(-0.8 if t < tl(20, 0.55) else 0.8, -0.3))
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    d.text((540, 300), "¿QUÉ HACE NICO?", font=font(92), fill=(255, 222, 40), anchor="mm", stroke_width=12, stroke_fill=INK)
    for ok, x, n, a, b in ((o1, 270, "1", "RESCATAR", "AL TIGRE"), (o2, 810, "2", "REMAR A", "LA ORILLA")):
        if not ok: continue
        d.ellipse([x - 90, 440, x + 90, 620], fill=(255, 255, 255), outline=INK, width=10)
        d.text((x, 532), n, font=font(130), fill=INK, anchor="mm")
        d.text((x, 700), a, font=font(50), fill=(255, 255, 255), anchor="mm", stroke_width=7, stroke_fill=INK)
        d.text((x, 760), b, font=font(50), fill=(255, 255, 255), anchor="mm", stroke_width=7, stroke_fill=INK)
    if o1: d.text((270, 1420), "¿será trampa?", font=font(40), fill=(255, 200, 200), anchor="mm", stroke_width=5, stroke_fill=INK)
    if o2: d.text((810, 1420), "el tigre se hunde…", font=font(40), fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=INK)
    copos(img, t, 30, wind=0.3)
    return img, 0

@shot
def s22(t, D, T):    # comenta 1 o 2 + portal + capítulo 3 (final)
    cam = Cam(540, 1100, 1.15)
    dr = D_(cam, bg=(40, 110, 200))
    for k in range(18):
        a = k * math.pi / 9 - t * 0.6
        dr.poly([(540, 1100), (540 + math.cos(a) * 2000, 1100 + math.sin(a) * 2000), (540 + math.cos(a + 0.17) * 2000, 1100 + math.sin(a + 0.17) * 2000)], (70, 140, 220))
    o = ease((t - D + 1.5) / 0.6)
    portal(dr, 540, 1150, 340, t, o)
    if t < D - 0.5: nico(dr, 540, 1900, 0.72, t, traje=PI, arms=(100, 170), elbows=(-20, 0), expr="happy", mouth=boca(21, t))
    f = tinta(dr); add_glow(f, *cam.p(540, 1150), 450, (150, 120, 255), 0.5 * o); img = acabado(f, T)
    d = ImageDraw.Draw(img)
    for k, (x, n) in enumerate(((330, "1"), (750, "2"))):
        p = 1 + 0.08 * math.sin(t * 8 + k * 3); r = 95 * p
        d.ellipse([x - r, 420 - r, x + r, 420 + r], fill=(255, 214, 10), outline=INK, width=10)
        d.text((x, 420), n, font=font(130 * p), fill=INK, anchor="mm")
    d.text((540, 610), "COMENTA", font=font(84), fill=(255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=INK)
    if t > D - 2.6:
        d.rounded_rectangle([150, 690, 930, 850], radius=36, fill=(255, 214, 10), outline=INK, width=8)
        d.text((540, 745), "CAPÍTULO 3", font=font(66), fill=INK, anchor="mm")
        d.text((540, 810), "EL GRAN FINAL", font=font(44), fill=(200, 40, 50), anchor="mm")
    copos(img, t, 30)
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
    rng = np.random.default_rng(30)
    def add(s, sig, g=1.0):
        i0 = int(s * sr); i1 = min(n, i0 + len(sig))
        if 0 <= i0 < n: out[i0:i1] += g * sig[:i1 - i0]
    def seg(d): return np.arange(int(max(0.01, d) * sr)) / sr
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    noise = rng.standard_normal(n)
    bp = lambda lo, hi: sosfilt(butter(2, [lo, hi], btype="band", fs=sr, output="sos"), noise)
    wh = bp(400, 3500); low = sosfilt(butter(2, 160, btype="low", fs=sr, output="sos"), noise)
    wind_n = bp(250, 1400); hi_n = bp(1500, 7000)
    S_ = STARTS
    def musica(s, tend, g=1.0, dark=False):
        e = 0.18
        prog = [[62, 66, 69, 74], [59, 62, 66, 71], [55, 59, 62, 67], [57, 61, 64, 69]] if not dark else [[50, 53, 57, 62], [48, 51, 55, 60]]
        k = 0
        while s < tend:
            ch = prog[(k // 16) % len(prog)]; m = ch[[0, 2, 1, 3][k % 4]] + 12
            x = seg(e * 2)
            add(s, g * 0.04 * (np.sin(2 * np.pi * hz(m) * x) + 0.3 * np.sin(2 * np.pi * hz(m) * 2.76 * x)) * np.exp(-x * 7))
            if k % 8 == 0:
                xb = seg(e * 8); add(s, g * 0.08 * np.sin(2 * np.pi * hz(ch[0] - 24) * xb) * np.exp(-xb * 0.6))
            if k % 4 == 0:
                xt = seg(0.25); add(s, g * 0.13 * np.exp(-xt * 16) * np.sin(2 * np.pi * (80 + 50 * np.exp(-xt * 25)) * xt))
            if k % 2 == 1: add(s, g * 0.018 * rng.standard_normal(len(x)) * np.exp(-x * 60))
            k += 1; s += e
    def viento(s, tend, g=0.06):
        x = seg(tend - s); i0 = int(s * sr)
        add(s, g * wind_n[i0:i0 + len(x)] * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * x)) * np.clip(x / 0.8, 0, 1))
    def dron(s, tend, g=0.08):
        xd = seg(tend - s); add(s, g * (np.sin(2 * np.pi * 41 * xd) + 0.5 * np.sin(2 * np.pi * 61.7 * xd)) * np.clip(xd / 1.5, 0, 1))
    def golpe(s, g=0.5):
        x = seg(0.6); add(s, g * (np.sin(2 * np.pi * (40 + 30 * np.exp(-x * 12)) * x) * np.exp(-x * 6) + 0.4 * low[:len(x)] * np.exp(-x * 8)))
    def crac(s, g=0.35):   # hielo que cruje
        x = seg(0.35); i0 = int(s * sr) % (n - len(x))
        add(s, g * hi_n[i0:i0 + len(x)] * np.exp(-x * 14) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 37 * x))))
        add(s, g * 0.6 * np.sin(2 * np.pi * (900 * np.exp(-x * 8) + 200) * x) * np.exp(-x * 20))
    def rugido(s, d=1.2, g=0.4):
        x = seg(d); f0 = 90 + 50 * np.sin(np.pi * x / d)
        tone = np.sign(np.sin(2 * np.pi * np.cumsum(f0) / sr)) * 0.35 + np.sin(2 * np.pi * np.cumsum(f0 * 2) / sr) * 0.3
        add(s, g * (tone + bp(100, 1100)[:len(x)] * 0.8) * np.sin(np.pi * np.clip(x / d, 0, 1)) ** 0.6)
    def agua_snd(s, tend, g=0.05):
        x = seg(tend - s); i0 = int(s * sr)
        add(s, g * low[i0:i0 + len(x)] * 3 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.5 * x)))
    # recuerdo + elección
    musica(S_[0], S_[2], 0.5, dark=True); viento(S_[0], S_[2], 0.06)
    x = seg(1.0); add(S_[1] + tl(1, 0.5), 0.25 * np.exp(-x * 3) * (np.sin(2 * np.pi * 523 * x) + np.sin(2 * np.pi * 659 * x)) / 2)
    # el lago
    musica(S_[2], S_[10], 0.7); viento(S_[2], S_[12], 0.04)
    for j in range(3): crac(S_[3] + tl(3, 0.6 + j * 0.1), 0.2)
    for j in range(3): crac(S_[4] + tl(4, 0.45 + j * 0.17), 0.4)
    golpe(S_[8] + tl(7, 0.3) - DURS[7] + DURS[7], 0.0)
    golpe(S_[7] + tl(7, 0.3), 0.4)
    # tigre
    dron(S_[10], S_[13], 0.09); musica(S_[10], S_[12], 0.35, dark=True)
    rugido(S_[10] + 0.2, 1.2, 0.3)
    # ruleta
    t0 = S_[RK] + tl(RK, 0.3); t1 = S_[RK] + tl(RK, 0.86)
    xr = seg(t1 - t0); add(t0, 0.06 * bp(150, 600)[:len(xr)] * (0.6 + 0.4 * np.sin(2 * np.pi * 18 * xr)))
    prev = int(ang_ruleta(t0) / 22.5)
    for k in range(int((t1 - t0) * FPS) + 2):
        T = t0 + k / FPS; a = ang_ruleta(T)
        if int(a / 22.5) != prev:
            prev = int(a / 22.5); xc = seg(0.03); add(T, 0.25 * np.exp(-xc * 200) * np.sin(2 * np.pi * 2500 * xc))
    crac(t1, 0.6); golpe(t1, 0.5)
    # ruptura y deriva
    crac(S_[13] + 0.05, 0.7); golpe(S_[13] + 0.1, 0.6); crac(S_[13] + 0.4, 0.4)
    agua_snd(S_[13], S_[21], 0.05)
    musica(S_[13], S_[16], 0.55)
    musica(S_[16], S_[20], 0.45, dark=True); dron(S_[16], S_[21], 0.06)
    x = seg(DURS[16]); add(S_[16], 0.03 * bp(60, 200)[:len(x)] * (0.5 + 0.5 * np.sin(2 * np.pi * 25 * x)))
    for k in range(int(DURS[20] / 0.5)):
        xh = seg(0.2); add(S_[20] + k * 0.5, 0.18 * np.exp(-xh * 14) * np.sin(2 * np.pi * 60 * xh))
    musica(S_[21], TOTAL, 0.7)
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
        sheet.save("sheet.png"); print("TOTAL", round(TOTAL, 2), [round(s, 2) for s in STARTS]); sys.exit()
    if os.environ.get("BIG"):
        for k, T in enumerate(os.environ["BIG"].split(",")): frame(float(T)).save(f"big{k}.png")
        sys.exit()
    if os.environ.get("AUDIO"):
        make_audio("audio.wav"); sys.exit()
    if os.environ.get("RANGE"):
        a, b = [int(v) for v in os.environ["RANGE"].split(",")]
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-tune", "animation", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
        for k in range(a, b):
            p.stdin.write(frame(k / FPS).convert("RGB").tobytes())
            if k % 300 == 0: print(f"{k}/{b}", flush=True)
        p.stdin.close(); p.wait(); print("tramo listo", OUT); sys.exit()
    print("NFRAMES", int(TOTAL * FPS))
