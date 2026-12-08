#!/usr/bin/env python3
"""¿Por qué las tapas de alcantarilla son REDONDAS? (formato "¿Por qué…?" de días pares, 2026-12-08 08:00)
Estilo vector + cómic (motor/vc.py v2). Nico con traje de INGENIERO (casco amarillo con franja turquesa).
Rival: Don Cuadrado (todo cuadrado: cabeza, sombrero, lentes y tapas). Jefa: la Señora Rata (jefa del drenaje).
Dato: una tapa cuadrada puede caer por su agujero si se pone de lado por la diagonal (≈1,41 veces el lado); una
redonda no, porque mide lo mismo en todas las direcciones. Además se puede llevar rodando y no hay que girarla
para que encaje. Las de hierro pesan ~45–135 kg (Wikipedia "Manhole cover"; Live Science "Why are manhole covers round?")."""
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
SPK = [f.split("_")[1] for f in VOZ_F]
SPKN = {"C": ("DON CUADRADO", (130, 70, 160)), "R": ("SEÑORA RATA", (120, 120, 140)), "N": ("NICO", (40, 186, 204))}
DURS = [len(v) / SR + LEAD + 0.15 for v in VOZ]
DURS[0] += 0.4; DURS[1] += 1.0; DURS[9] += 0.4; DURS[16] += 0.5; DURS[17] += 0.6
CHUNKS = [
    [("¿Por qué", []), ("las tapas", ["tapas"]), ("de alcantarilla", []), ("son REDONDAS…", ["REDONDAS…"]), ("y no cuadradas,", ["cuadradas,"]), ("como casi todo", []), ("en la calle?", [])],
    [("Nico cruza", []), ("el portal…", ["portal…"]), ("y aterriza", []), ("en una ciudad", ["ciudad"]), ("que necesita", []), ("cien tapas", ["cien"]), ("nuevas", []), ("para sus alcantarillas", [])],
    [("¡Soy la", []), ("Señora Rata,", ["Rata,"]), ("jefa del drenaje!", ["drenaje!"]), ("¡Quien haga", []), ("la mejor tapa,", ["tapa,"]), ("se gana", []), ("el contrato!", ["contrato!"])],
    [("¡Don Cuadrado,", ["Cuadrado,"]), ("para servirle!", []), ("Mis tapas", []), ("son cuadradas,", ["cuadradas,"]), ("como las baldosas,", []), ("las ventanas…", []), ("y mi cabeza", ["cabeza"])],
    [("Uno.", ["Uno."]), ("Nico hace", []), ("algo rarísimo:", ["rarísimo:"]), ("todas sus tapas", []), ("son redondas", ["redondas"])],
    [("¿Redondas?", ["¿Redondas?"]), ("¡Eso parece", []), ("una pizza", ["pizza"]), ("de hierro!", ["hierro!"]), ("¡Ja, ja!", [])],
    [("Las tapas", []), ("cuadradas", ["cuadradas"]), ("encajan perfecto", ["perfecto"]), ("con las baldosas…", []), ("y toda la ciudad", []), ("las elige", ["elige"])],
    [("Tranquilos.", ["Tranquilos."]), ("Esperen a que", []), ("alguien", []), ("levante una", ["levante"])],
    [("Dos.", ["Dos."]), ("Un trabajador", []), ("levanta", []), ("una tapa cuadrada", ["cuadrada"]), ("para limpiar…", []), ("y la gira", ["gira"]), ("un poquito", [])],
    [("¡Clonc!", ["¡Clonc!"]), ("La tapa", []), ("se pone de lado,", ["lado,"]), ("entra por", []), ("la diagonal…", ["diagonal…"]), ("¡y cae directo", ["cae"]), ("al agujero!", ["agujero!"])],
    [("¡Mi oficina!", ["oficina!"]), ("¡Casi me aplasta", ["aplasta"]), ("los bigotes!", ["bigotes!"])],
    [("Es geometría", ["geometría"]), ("pura:", []), ("la diagonal", ["diagonal"]), ("de un cuadrado", []), ("mide casi", []), ("una vez y media", ["media"]), ("su lado.", []), ("Si la inclinas,", []), ("cabe por el hueco", ["cabe"])],
    [("Tres.", ["Tres."]), ("La tapa", []), ("de Nico", ["Nico"]), ("mide lo mismo", ["mismo"]), ("por donde", []), ("la midas.", []), ("La gires", []), ("como la gires,", []), ("nunca cabe", ["nunca"]), ("por su agujero", [])],
    [("¡El círculo", ["círculo"]), ("no tiene", []), ("diagonal", ["diagonal"]), ("tramposa!", ["tramposa!"])],
    [("Y hay más:", []), ("una tapa", []), ("de hierro", ["hierro"]), ("puede pesar", []), ("más de cien kilos…", ["cien"]), ("pero la redonda", []), ("no se carga:", []), ("se lleva", []), ("rodando", ["rodando"])],
    [("¡Contrato", ["¡Contrato"]), ("para Nico!", ["Nico!"]), ("Y tú,", []), ("Cuadrado…", []), ("¡a pescar", ["pescar"]), ("tapas!", [])],
    [("¿Y Don", []), ("Cuadrado?", ["Cuadrado?"]), ("Ahora usa", []), ("sus tapas", []), ("como mesas…", ["mesas…"]), ("en su nuevo", []), ("Café Cuadrado", ["Café"])],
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



# ------------------------------------------------------------ paleta / escenario: ciudad con calle y alcantarillas
PAS = [(220, 80, 80), (80, 120, 210), (240, 180, 60), (120, 180, 100), (180, 100, 200)]
GOLD = (246, 200, 60)
ASF = (78, 82, 96); ASF_L = (104, 108, 122); ACERA = (196, 190, 178); ACERA_D = (160, 154, 144)
HIERRO = (92, 96, 108); HIERRO_D = (58, 60, 70); HIERRO_L = (140, 146, 160); HUECO = (22, 20, 30)
CUAD = (130, 70, 160); CUAD_D = (90, 44, 120)
RATA = (150, 150, 162); RATA_D = (110, 110, 124); ROSA = (240, 160, 170)
EDIF = [(214, 120, 96), (236, 196, 120), (120, 160, 196), (200, 150, 180), (150, 190, 150), (226, 214, 190), (170, 150, 200)]

def nube(dr, x, y, s, c):
    for j, (dx, dy, r) in enumerate([(-90, 10, 70), (0, -20, 95), (95, 5, 72), (40, 30, 80), (-40, 30, 70)]):
        dr.ell(x + dx * s, y + dy * s, r * s * 1.3, r * s * 0.8, c, nolin=True)

def fz(z, hor, base=1950): return hor + (base - hor) / z
def fx(X, z, cx=540): return cx + X / z

def ciudad(dr, t, hor=1000, cx=540, base=1950, tarde=0.0):
    """Cielo + edificios de ciudad + calle en perspectiva con aceras de baldosas."""
    cielo_degradado(dr, -1400, hor, mix((96, 166, 226), (90, 80, 150), tarde), mix((250, 220, 176), (250, 160, 120), tarde), bandas=10)
    for k in range(4):
        x = 1700 - ((k * 650 + t * 22) % 3000)
        nube(dr, x, 120 + (k % 3) * 160, 0.8 + 0.2 * (k % 2), (255, 250, 244))
    # edificios del fondo (más claros) y del frente
    for capa, (yy, hk, dark) in enumerate(((hor - 120, 1.4, 0.35), (hor, 1.0, 0.0))):
        x = -900; k = capa * 3
        while x < 2000:
            w = 220 + (k * 67) % 140; h = (420 + (k * 131) % 480) * hk
            c = mix(EDIF[k % len(EDIF)], (190, 200, 226), dark)
            dr.rrect(x, yy - h, x + w, yy + 10, 4, c, shade=capa == 1, nolin=capa == 0)
            if capa == 1:
                for r in range(int(h // 130)):
                    for cc in range(2):
                        wx = x + w * (0.18 + cc * 0.44); wy = yy - h + 50 + r * 130
                        if wy < yy - 150:
                            lit = (k + r + cc) % 5 == 0
                            dr.rrect(wx, wy, wx + w * 0.22, wy + 80, 4, (250, 226, 140) if lit else (120, 160, 200))
                dr.rrect(x + w * 0.38, yy - 120, x + w * 0.62, yy + 10, 4, (100, 66, 50))
                dr.rrect(x - 10, yy - h - 18, x + w + 10, yy - h + 6, 4, mix(c, INK, 0.3))
            x += w + 14; k += 1
    # suelo: acera de baldosas + calle de asfalto convergiendo al centro
    dr.poly([(-2000, hor), (3000, hor), (3000, 3000), (-2000, 3000)], ACERA, nolin=True)
    zs = [1.0, 1.3, 1.7, 2.3, 3.2, 4.6, 7.0, 11]
    for z in zs:
        y = fz(z, hor, base); dr.line([(-2000, y), (3000, y)], ACERA_D, max(2, 6 / z), nolin=True)
    for X in range(-3000, 3600, 300):
        dr.line([(fx(X, 0.8, cx), fz(0.8, hor, base)), (fx(X, 40, cx), fz(40, hor, base))], ACERA_D, 4, nolin=True)
    RW = 520
    dr.poly([(fx(-RW, 0.6, cx), fz(0.6, hor, base)), (fx(RW, 0.6, cx), fz(0.6, hor, base)), (fx(RW, 60, cx), fz(60, hor, base)), (fx(-RW, 60, cx), fz(60, hor, base))], ASF, nolin=True)
    for sx in (-1, 1):   # bordillo
        dr.line([(fx(sx * RW, 0.6, cx), fz(0.6, hor, base)), (fx(sx * RW, 60, cx), fz(60, hor, base))], (230, 226, 216), 14)
    for k in range(9):   # rayas del centro
        z0 = 0.9 * 1.45 ** k; z1 = z0 * 1.18
        dr.poly([(fx(-12, z0, cx), fz(z0, hor, base)), (fx(12, z0, cx), fz(z0, hor, base)), (fx(12, z1, cx), fz(z1, hor, base)), (fx(-12, z1, cx), fz(z1, hor, base))], (250, 220, 80), nolin=True)
    dr.line([(-2000, hor), (3000, hor)], mix(ACERA, INK, 0.5), 5)

def tapa_r(dr, x, y, rx, ry, ang=0.0, col=HIERRO):
    """Tapa redonda vista en perspectiva (elipse) con anillo y rejilla."""
    dr.ell(x, y + ry * 0.12, rx * 1.02, ry * 1.02, HIERRO_D)
    dr.ell(x, y, rx, ry, col, shade=True)
    dr.ell(x, y, rx * 0.8, ry * 0.8, mix(col, HIERRO_L, 0.3))
    for k in range(-3, 4):
        a = ang
        dx, dy = math.cos(a) * rx * 0.72, math.sin(a) * ry * 0.72
        ox, oy = -math.sin(a) * rx * k * 0.2, math.cos(a) * ry * k * 0.2
        f = math.sqrt(max(0, 1 - (k * 0.2 / 0.72) ** 2))
        dr.line([(x + ox - dx * f, y + oy - dy * f), (x + ox + dx * f, y + oy + dy * f)], HIERRO_D, max(2, rx * 0.04), nolin=True)

def tapa_c(dr, x, y, w, h, col=CUAD, skew=0.0):
    """Tapa cuadrada en perspectiva (trapecio) con rejilla."""
    pts = [(x - w * 0.42 + skew, y - h), (x + w * 0.42 + skew, y - h), (x + w * 0.5, y + h), (x - w * 0.5, y + h)]
    dr.poly([(p[0], p[1] + h * 0.15) for p in pts], HIERRO_D)
    dr.poly(pts, HIERRO, shade=True)
    for k in range(1, 5):
        u = k / 5
        dr.line([(lerp(pts[0][0], pts[3][0], u), lerp(pts[0][1], pts[3][1], u)), (lerp(pts[1][0], pts[2][0], u), lerp(pts[1][1], pts[2][1], u))], HIERRO_D, max(2, w * 0.025), nolin=True)
    dr.line([((pts[0][0] + pts[3][0]) / 2, (pts[0][1] + pts[3][1]) / 2), ((pts[1][0] + pts[2][0]) / 2, (pts[1][1] + pts[2][1]) / 2)], col, max(3, w * 0.04), nolin=True)

def hueco_r(dr, x, y, rx, ry):
    dr.ell(x, y, rx * 1.12, ry * 1.12, (120, 120, 130))
    dr.ell(x, y, rx, ry, HUECO)

def frente_hueco(dr, x, y, rx, ry, col=ASF, bottom=3000):
    """Tapa la parte de abajo de lo que sale del hueco (truco: el personaje parece salir de la alcantarilla)."""
    dr.rrect(x - rx * 1.15, y, x + rx * 1.15, bottom, 0, col, nolin=True)
    dr.chord(x, y, rx * 1.12, ry * 1.12, 0, 180, (120, 120, 130))
    dr.chord(x, y, rx, ry * 0.75, 0, 180, col)

@personaje
def cuadrado(dr, x, y, s, t, mouth=0.0, expr="smug", arm_r=30, arm_l=30, look=(0, 0), sweat=False, delantal=False):
    """Don Cuadrado: TODO cuadrado (cabeza, sombrero de copa cuadrado, lentes cuadrados, botones cuadrados). Alto ≈ 1100*s."""
    S = lambda v: v * s
    bob = S(6) * math.sin(t * 2.6)
    skin = (240, 196, 160)
    for sx in (-1, 1):
        dr.rrect(x + sx * S(50) - S(32), y - S(380), x + sx * S(50) + S(32), y - S(30), S(6), (50, 40, 70))
        dr.rrect(x + sx * S(62) - S(60), y - S(46), x + sx * S(62) + S(60), y, S(6), (30, 26, 36))
    dr.rrect(x - S(180), y - S(780) + bob, x + S(180), y - S(340), S(14), CUAD, shade=True)
    dr.poly([(x - S(50), y - S(780) + bob), (x + S(50), y - S(780) + bob), (x, y - S(640))], (250, 250, 246))
    dr.poly([(x - S(22), y - S(760) + bob), (x + S(22), y - S(760) + bob), (x + S(26), y - S(620)), (x, y - S(590)), (x - S(26), y - S(620))], GOLD)   # corbata
    if delantal:
        dr.rrect(x - S(140), y - S(600), x + S(140), y - S(330), S(10), (250, 250, 246))
    for k in range(3):
        dr.rrect(x + S(90) - S(14), y - S(690) + S(k * 100) - S(14), x + S(90) + S(14), y - S(690) + S(k * 100) + S(14), S(2), GOLD)
    for sx, ang in ((-1, arm_l), (1, arm_r)):
        shx, shy = x + sx * S(170), y - S(740) + bob
        a = math.radians(ang)
        ex, ey = shx + sx * math.sin(a) * S(170), shy + math.cos(a) * S(170)
        hx, hy = ex + sx * math.sin(a) * S(140), ey + math.cos(a) * S(140)
        dr.line([(shx, shy), (ex, ey), (hx, hy)], CUAD, S(64))
        dr.rrect(hx - S(36), hy - S(36), hx + S(36), hy + S(36), S(8), skin)
    hx, hy = x, y - S(950) + bob
    dr.rrect(hx - S(40), hy + S(120), hx + S(40), hy + S(190), S(6), skin)
    dr.rrect(hx - S(150), hy - S(150), hx + S(150), hy + S(150), S(22), skin, shade=True)
    for sx in (-1, 1): dr.rrect(hx + sx * S(150) - S(20), hy - S(30), hx + sx * S(150) + S(20), hy + S(40), S(4), skin)
    # sombrero de copa cuadrado
    dr.rrect(hx - S(190), hy - S(175), hx + S(190), hy - S(140), S(4), (34, 30, 44))
    dr.rrect(hx - S(120), hy - S(380), hx + S(120), hy - S(160), S(6), (34, 30, 44), shade=True)
    dr.rrect(hx - S(120), hy - S(220), hx + S(120), hy - S(180), S(2), CUAD)
    tilt = {"smug": -10, "angry": 24, "shock": -26, "happy": -14}.get(expr, 0)
    for sx in (-1, 1):
        ex, ey = hx + sx * S(62), hy - S(20)
        dr.rrect(ex - S(44), ey - S(38), ex + S(44), ey + S(38), S(4), (250, 250, 250))
        r = 18 if expr == "shock" else 13
        if expr == "smug":
            dr.rrect(ex - S(16) + look[0] * S(8), ey - S(4), ex + S(16) + look[0] * S(8), ey + S(14), S(2), INK)
        else:
            dr.rrect(ex - S(r) + look[0] * S(8), ey - S(r) + look[1] * S(8), ex + S(r) + look[0] * S(8), ey + S(r) + look[1] * S(8), S(2), INK)
        X, Y0 = dr.cam.p(ex, ey); rr = dr.cam.s(S(48))
        dr.d.rectangle([X - rr, Y0 - rr * 0.86, X + rr, Y0 + rr * 0.86], outline=(30, 30, 40), width=max(3, int(dr.cam.s(S(9)))))
        dr.line([(ex - S(40), ey - S(62) + sx * S(tilt) * 0.5), (ex + S(40), ey - S(62) - sx * S(tilt) * 0.5)], (40, 30, 30), S(14))
    dr.line([(hx - S(14), hy - S(20)), (hx + S(14), hy - S(20))], (30, 30, 40), S(8))
    dr.rrect(hx - S(20), hy + S(6), hx + S(20), hy + S(46), S(4), (226, 160, 130))   # nariz cuadrada
    dr.rrect(hx - S(80), hy + S(52), hx + S(80), hy + S(76), S(4), (50, 36, 30))   # bigote rectangular
    mo = clamp(mouth) if expr != "shock" else max(clamp(mouth), 0.6)
    if mo > 0.06 or expr in ("shock", "happy"):
        hh = S(18 + 46 * max(mo, 0.35))
        dr.rrect(hx - S(52), hy + S(86), hx + S(52), hy + S(86) + hh, S(6), (100, 24, 34))
        dr.rrect(hx - S(44), hy + S(86), hx + S(44), hy + S(100), S(2), (255, 255, 255), nolin=True)
    else:
        dr.line([(hx - S(44), hy + S(98)), (hx + S(44), hy + S(92))], (100, 24, 34), S(8))
    if sweat:
        for k in range(2):
            ph = (t * 1.5 + k * 0.5) % 1
            dr.ell(hx + S(170) + S(k * 30), hy - S(60) + ph * S(160), S(14), S(20), (150, 210, 250))
    return dict(head=(hx, hy))

@personaje
def rata(dr, x, y, s, t, mouth=0.0, expr="angry", arm_r=40, arm_l=40, look=(0, 0), mareo=False, contrato=False, cola=True):
    """Señora Rata: jefa del drenaje. Rata gris de pie, orejas grandes, nariz rosada, bigotes, dientes, casco naranja con
    linterna, chaleco reflectivo amarillo y lentes. (x, y) = pies. Alto ≈ 900*s."""
    S = lambda v: v * s
    bob = S(5) * math.sin(t * 3)
    # cola
    pts = [(x + S(120) + S(k * 40), y - S(80) - S(60) * math.sin(k * 0.8 + t * 3)) for k in range(8)]
    if cola: dr.line(pts, ROSA, S(22))
    for sx in (-1, 1):
        dr.ell(x + sx * S(70), y - S(20), S(70), S(26), ROSA)
    dr.ell(x, y - S(300) + bob, S(190), S(270), RATA, shade=True)
    dr.ell(x, y - S(260) + bob, S(120), S(170), (220, 214, 214))   # panza
    # chaleco reflectivo
    for sx in (-1, 1):
        dr.poly([(x + sx * S(40), y - S(540) + bob), (x + sx * S(170), y - S(420) + bob), (x + sx * S(160), y - S(160) + bob), (x + sx * S(60), y - S(150) + bob)], (250, 210, 40))
        dr.rrect(x + sx * S(110) - S(46), y - S(330) + bob, x + sx * S(110) + S(46), y - S(300) + bob, S(4), (230, 230, 240), nolin=True)
    for sx, ang in ((-1, arm_l), (1, arm_r)):
        shx, shy = x + sx * S(150), y - S(440) + bob
        a = math.radians(ang)
        hx_, hy_ = shx + sx * math.sin(a) * S(200), shy + math.cos(a) * S(200)
        dr.line([(shx, shy), (hx_, hy_)], RATA, S(46))
        dr.ell(hx_, hy_, S(30), S(30), ROSA)
        if contrato and sx == 1:
            dr.rrect(hx_ - S(20), hy_ - S(150), hx_ + S(120), hy_ + S(20), S(10), (250, 240, 210))
            for j in range(4): dr.line([(hx_, hy_ - S(120) + S(j * 30)), (hx_ + S(90), hy_ - S(120) + S(j * 30))], (150, 130, 110), S(5), nolin=True)
            dr.ell(hx_ + S(80), hy_ - S(10), S(22), S(22), (220, 60, 60))
    hx, hy = x, y - S(640) + bob
    for sx in (-1, 1):   # orejas
        dr.ell(hx + sx * S(140), hy - S(110), S(100), S(100), RATA, shade=True)
        dr.ell(hx + sx * S(140), hy - S(106), S(64), S(64), ROSA)
    dr.ell(hx, hy, S(150), S(140), RATA, shade=True)
    dr.ell(hx, hy + S(80), S(90), S(70), (200, 196, 204))   # hocico
    dr.ell(hx, hy + S(50), S(30), S(24), (240, 120, 140))   # nariz
    for sx in (-1, 1):
        for j in range(3):
            dr.line([(hx + sx * S(50), hy + S(70) + S(j * 14)), (hx + sx * S(190), hy + S(40) + S(j * 34))], (60, 60, 70), S(4), nolin=True)
    tilt = {"angry": 26, "happy": -12, "shock": -22}.get(expr, 0)
    for sx in (-1, 1):
        ex, ey = hx + sx * S(56), hy - S(20)
        if mareo:
            dr.ell(ex, ey, S(26), S(26), (255, 255, 255))
            ang0 = t * 10 * sx
            dr.line([(ex + math.cos(ang0 + k * 0.6) * S(4 + k * 3), ey + math.sin(ang0 + k * 0.6) * S(4 + k * 3)) for k in range(8)], INK, S(5))
        else:
            r = 30 if expr == "shock" else 22
            dr.ell(ex, ey, S(r), S(r + 4), (255, 255, 255)); dr.ell(ex + look[0] * S(6), ey + look[1] * S(6), S(11), S(13), INK)
        X, Y0 = dr.cam.p(ex, ey); rr = dr.cam.s(S(40))
        dr.d.ellipse([X - rr, Y0 - rr, X + rr, Y0 + rr], outline=(40, 40, 50), width=max(3, int(dr.cam.s(S(8)))))
        dr.line([(ex - S(30), ey - S(50) + sx * S(tilt) * 0.5), (ex + S(30), ey - S(50) - sx * S(tilt) * 0.5)], RATA_D, S(12))
    mo = clamp(mouth) if expr != "shock" else max(clamp(mouth), 0.6)
    if mo > 0.06 or expr == "happy":
        dr.chord(hx, hy + S(108), S(40), S(12 + 34 * max(mo, 0.3)), 0, 180, (100, 30, 40))
    dr.rrect(hx - S(18), hy + S(104), hx + S(18), hy + S(140), S(4), (255, 252, 240))   # dientes de rata
    dr.line([(hx, hy + S(104)), (hx, hy + S(138))], (200, 190, 170), S(3), nolin=True)
    # casco naranja con linterna
    dr.chord(hx, hy - S(60), S(150), S(110), 180, 360, (250, 130, 40))
    dr.rrect(hx - S(170), hy - S(66), hx + S(170), hy - S(42), S(8), (250, 130, 40))
    dr.ell(hx, hy - S(120), S(30), S(26), (255, 246, 180))
    return dict(head=(hx, hy))

def diag_cuadrado(img, t, tg):
    """Vista desde arriba: hueco cuadrado; la tapa de lado (barra) gira hasta la diagonal y cabe."""
    d = ImageDraw.Draw(img); cx, cy, L = 540, 930, 460
    d.rectangle([cx - L / 2 - 26, cy - L / 2 - 26, cx + L / 2 + 26, cy + L / 2 + 26], fill=(150, 150, 160), outline=INK, width=8)
    d.rectangle([cx - L / 2, cy - L / 2, cx + L / 2, cy + L / 2], fill=HUECO, outline=INK, width=6)
    k = ease(clamp((t - tg) / 1.0))
    if k > 0.02:   # diagonal punteada
        p0, p1 = (cx - L / 2, cy + L / 2), (cx + L / 2, cy - L / 2)
        for j in range(12):
            u0, u1 = j / 12, (j + 0.55) / 12
            if u0 > k: break
            d.line([(lerp(p0[0], p1[0], u0), lerp(p0[1], p1[1], u0)), (lerp(p0[0], p1[0], min(u1, k)), lerp(p0[1], p1[1], min(u1, k)))], fill=(255, 230, 60), width=12)
        d.text((cx + 140, cy + 90), "1,4", font=font(100 * k + 1), fill=(255, 230, 60), anchor="mm", stroke_width=10, stroke_fill=INK)
    d.line([(cx - L / 2, cy + L / 2 + 70), (cx + L / 2, cy + L / 2 + 70)], fill=(255, 255, 255), width=10)
    d.text((cx, cy + L / 2 + 130), "LADO = 1", font=font(70), fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=INK)
    # tapa de canto (barra roja de largo = lado + borde) girando a 45°
    a = math.radians(-45 * ease(clamp((t - tg - 0.8) / 0.9)))
    half = (L + 40) / 2
    q = [(cx + math.cos(a) * half - math.sin(a) * 18, cy + math.sin(a) * half + math.cos(a) * 18), (cx + math.cos(a) * half + math.sin(a) * 18, cy + math.sin(a) * half - math.cos(a) * 18),
         (cx - math.cos(a) * half + math.sin(a) * 18, cy - math.sin(a) * half - math.cos(a) * 18), (cx - math.cos(a) * half - math.sin(a) * 18, cy - math.sin(a) * half + math.cos(a) * 18)]
    d.polygon(q, fill=(230, 70, 60), outline=INK); d.line(q + [q[0]], fill=INK, width=6)
    return clamp((t - tg - 0.8) / 0.9) >= 1

def diag_circulo(img, t):
    """Vista desde arriba: hueco redondo; la tapa de canto gira y nunca cabe."""
    d = ImageDraw.Draw(img); cx, cy, R = 540, 930, 230
    d.ellipse([cx - R - 26, cy - R - 26, cx + R + 26, cy + R + 26], fill=(150, 150, 160), outline=INK, width=8)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=HUECO, outline=INK, width=6)
    a = t * 1.6; half = R + 22
    q = [(cx + math.cos(a) * half - math.sin(a) * 18, cy + math.sin(a) * half + math.cos(a) * 18), (cx + math.cos(a) * half + math.sin(a) * 18, cy + math.sin(a) * half - math.cos(a) * 18),
         (cx - math.cos(a) * half + math.sin(a) * 18, cy - math.sin(a) * half - math.cos(a) * 18), (cx - math.cos(a) * half - math.sin(a) * 18, cy - math.sin(a) * half + math.cos(a) * 18)]
    d.polygon(q, fill=(80, 200, 110), outline=INK); d.line(q + [q[0]], fill=INK, width=6)
    for sgn in (-1, 1):
        ex, ey = cx + sgn * math.cos(a) * half, cy + sgn * math.sin(a) * half
        d.ellipse([ex - 26, ey - 26, ex + 26, ey + 26], fill=(255, 230, 60), outline=INK, width=5)
    # flechas de ancho en varias direcciones
    for k in range(4):
        b = k * math.pi / 4 + 0.4
        d.line([(cx - math.cos(b) * (R - 30), cy - math.sin(b) * (R - 30)), (cx + math.cos(b) * (R - 30), cy + math.sin(b) * (R - 30))], fill=(120, 190, 255), width=5)

# ------------------------------------------------------------ planos
SHOTS = []
def shot(fn): SHOTS.append(fn); return fn
def tl(k, frac): return LEAD + len(VOZ[k]) / SR * frac
def D_(cam, bg=(0, 0, 0)): return D(cam, bg)

@shot
def s01(t, D, T):    # gancho: primer plano de una tapa redonda en la calle
    u = ease(t / D)
    cam = Cam(540, lerp(1150, 1250, u), lerp(1.0, 1.12, u))
    dr = D_(cam); ciudad(dr, t, hor=820, base=1800)
    tapa_r(dr, 540, 1420, 330, 120, ang=0.3)
    for k in range(5):   # gente pasando de fondo
        x = -200 + ((k * 330 + t * 120) % 1500)
        persona(dr, x, 1000 + (k % 2) * 40, 0.16, t, PAS[k % 5], ph=k, run=True)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    burst(img, "¿POR QUÉ?", 540, 330, 150, t - 0.1, ang=-6)
    if t > tl(0, 0.35):
        k = eob((t - tl(0, 0.35)) / 0.3)
        X, Y = cam.p(540, 1420)
        d.text((X, Y + 230), "¿REDONDA?", font=font(110 * k + 1), fill=(255, 230, 60), anchor="mm", stroke_width=12, stroke_fill=INK)
    if t > tl(0, 0.65):   # cuadrado fantasma con ✗
        k = eob((t - tl(0, 0.65)) / 0.3)
        d.rectangle([700, 520, 700 + 220 * k, 520 + 220 * k], outline=(255, 255, 255), width=10)
        check(img, 900, 520, False, 0.7 * k + 0.01)
    return img, 0

@shot
def s02(t, D, T):    # portal → Nico ingeniero aterriza en la ciudad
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
    cam = Cam(560, 1120, lerp(0.95, 1.02, ease(tt / (D - tp))))
    dr = D_(cam); ciudad(dr, t, hor=1080)
    for k, (X, z) in enumerate(((-260, 1.25), (300, 2.0), (-150, 3.4))):
        hueco_r(dr, fx(X, z), fz(z, 1080), 170 / z, 60 / z)
    for k in range(3):   # conos de obra
        cx_ = 120 + k * 420; dr.poly([(cx_ - 40, 1330), (cx_ + 40, 1330), (cx_, 1210)], (250, 130, 40)); dr.rrect(cx_ - 50, 1326, cx_ + 50, 1342, 4, (250, 130, 40))
        dr.rrect(cx_ - 26, 1266, cx_ + 26, 1284, 2, (250, 250, 250), nolin=True)
    land = clamp(tt / 0.35)
    sq = 1 - 0.3 * math.exp(-tt * 7) * math.cos(tt * 20) if land >= 1 else 1.15
    nico(dr, 600, lerp(900, 1620, land ** 2), 0.7, t, traje="ingeniero", arms=(140, 140) if land < 1 else (150, 20), elbows=(0, 10), expr="shock" if tt < 0.9 else "happy", squash=sq)
    f = tinta(dr)
    if tt < 0.2: f += 255 * (1 - tt / 0.2)
    img = acabado(f, T)
    if tt > 0.4: cartel(img, tt - 0.4, "CIUDAD HIPOTÉTICA", "SE BUSCAN: 100 TAPAS", y=280, c2=(200, 110, 40))
    return img, 0

@shot
def s03(t, D, T):    # la Señora Rata sale de la alcantarilla
    u = ease(t / D)
    cam = Cam(540, 1150, lerp(1.05, 1.15, u))
    dr = D_(cam); ciudad(dr, t, hor=950)
    hx, hy = 540, 1640
    hueco_r(dr, hx, hy, 300, 100)
    up = eob(clamp(t / 0.5))
    tapa_r(dr, hx + 380 * up, hy + 40 - 60 * up, 300 * (1 - 0.15 * up), 100, ang=t)   # la tapa se corre
    rata(dr, hx, hy + lerp(900, 330, up), 1.0, t, mouth=boca(2, t), expr="angry" if t < tl(2, 0.5) else "happy", arm_r=150 + 20 * math.sin(t * 8), arm_l=60, sombra=False, cola=False)
    frente_hueco(dr, hx, hy, 300, 100)
    f = tinta(dr); img = acabado(f, T)
    nombre(img, t - 0.2, "SEÑORA RATA", "jefa del drenaje", y=300, col=(110, 110, 130))
    if t > tl(2, 0.75): burst(img, "¡CONTRATO!", 540, 1430, 92, t - tl(2, 0.75), col=(255, 236, 140), ang=5)
    return img, 0

@shot
def s04(t, D, T):    # Don Cuadrado presume sus tapas cuadradas
    u = ease(t / D)
    cam = Cam(lerp(560, 520, u), 1150, lerp(1.0, 1.08, u))
    dr = D_(cam); ciudad(dr, t, hor=1000)
    for k in range(5):   # pila de tapas cuadradas
        tapa_c(dr, 880, 1780 - k * 50, 300, 40)
    cuadrado(dr, 430, 1960, 0.9, t, mouth=boca(3, t), expr="smug" if boca(3, t) < 0.25 else "happy", arm_r=120 + 15 * math.sin(t * 5), arm_l=40)
    f = tinta(dr); img = acabado(f, T)
    nombre(img, t - 0.1, "DON CUADRADO", "todo cuadrado", col=CUAD)
    if t > tl(3, 0.82):   # señala su cabeza: icono de cuadrado
        k = eob((t - tl(3, 0.82)) / 0.25); d = ImageDraw.Draw(img)
        d.rectangle([760 - 70 * k, 300 - 70 * k, 760 + 70 * k, 300 + 70 * k], fill=(248, 231, 28), outline=INK, width=8)
        check(img, 860, 230, True, 0.5 * k + 0.01)
    return img, 0

@shot
def s05(t, D, T):    # PASO 1: Nico hace tapas redondas (rueda una)
    u = ease(t / D)
    cam = Cam(lerp(500, 600, u), 1150, 1.12)
    dr = D_(cam); ciudad(dr, t, hor=1000)
    for k in range(4):
        tapa_r(dr, 240, 1820 - k * 42, 170, 55)
    xr = lerp(380, 820, u)
    dr.ell(xr, 1700, 150, 160, HIERRO, shade=True)   # tapa de pie rodando
    dr.ell(xr, 1700, 118, 128, mix(HIERRO, HIERRO_L, 0.3))
    for k in range(4):
        a = t * 5 + k * math.pi / 4
        dr.line([(xr - math.cos(a) * 110, 1700 - math.sin(a) * 120), (xr + math.cos(a) * 110, 1700 + math.sin(a) * 120)], HIERRO_D, 10, nolin=True)
    nico(dr, xr - 260, 1980, 0.82, t, traje="ingeniero", arms=(80, 60), elbows=(20, 20), expr="happy", look=(0.6, 0.2))
    f = tinta(dr); img = acabado(f, T)
    tarjeta_paso(img, t, 1, "TAPAS REDONDAS")
    return img, 0

@shot
def s06(t, D, T):    # Don Cuadrado se burla: ¡pizza de hierro!
    cam = Cam(540, 1100, 1.5)
    dr = D_(cam); ciudad(dr, t, hor=1000)
    cuadrado(dr, 540, 1900, 0.78, t, mouth=boca(5, t), expr="happy" if boca(5, t) > 0.1 else "smug", arm_r=160, arm_l=20)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    if t > tl(5, 0.3):   # pizza de hierro
        k = eob((t - tl(5, 0.3)) / 0.3); x, y, r = 830, 520, 120 * k + 1
        d.ellipse([x - r, y - r, x + r, y + r], fill=HIERRO, outline=INK, width=8)
        for j in range(4):
            a = j * math.pi / 4 + t
            d.line([(x - math.cos(a) * r, y - math.sin(a) * r), (x + math.cos(a) * r, y + math.sin(a) * r)], fill=HIERRO_D, width=6)
        for j in range(5): d.ellipse([x - r * 0.6 + j * r * 0.28 - 12, y + r * 0.3 * math.sin(j * 2) - 12, x - r * 0.6 + j * r * 0.28 + 12, y + r * 0.3 * math.sin(j * 2) + 12], fill=(200, 60, 50))
    burst(img, "¡JA, JA!", 280, 470, 110, t - tl(5, 0.75), col=(255, 236, 140), ang=-8)
    return img, (2 * math.sin(t * 30) if t > tl(5, 0.75) else 0)

@shot
def s07(t, D, T):    # la ciudad elige las tapas cuadradas: encajan con las baldosas
    u = ease(t / D)
    cam = Cam(540, 1150, lerp(0.92, 0.98, u))
    dr = D_(cam); ciudad(dr, t, hor=1000)
    for (X, z) in ((-300, 1.1), (320, 1.6), (-120, 2.6), (220, 4.2)):
        tapa_c(dr, fx(X, z), fz(z, 1000), 330 / z, 70 / z)
    for k in range(9):
        x = -200 + ((k * 170 + t * (90 + 30 * (k % 3))) % 1500)
        persona(dr, x, 1150 + (k % 4) * 60, 0.15 + 0.02 * (k % 3), t, PAS[k % 5], ph=k)
    cuadrado(dr, 870, 1940, 0.55, t, expr="happy", arm_r=160, arm_l=150)
    f = tinta(dr); img = acabado(f, T)
    confeti(img, t, 0.6)
    if t > tl(6, 0.3):
        k = eob((t - tl(6, 0.3)) / 0.3); d = ImageDraw.Draw(img)
        d.rounded_rectangle([110, 300, 970, 470], radius=30, fill=(250, 246, 236), outline=INK, width=8)
        d.text((540, 385), "¡ENCAJAN PERFECTO!", font=font(60 * k + 1), fill=CUAD, anchor="mm")
        check(img, 930, 300, True, 0.7 * k + 0.01)
    return img, 0

@shot
def s08(t, D, T):    # Nico tranquilo: esperen a que alguien levante una
    cam = Cam(540, 1080, 1.6)
    dr = D_(cam); ciudad(dr, t, hor=1150)
    mo = boca(7, t)
    nico(dr, 540, 1740, 0.74, t, traje="ingeniero", arms=(25, 125), elbows=(0, 60), expr="smug" if mo < 0.2 else "happy", mouth=mo, look=(-0.4, 0))
    f = tinta(dr); img = acabado(f, T)
    if t > tl(7, 0.5):   # reloj de arena: "esperen"
        k = eob((t - tl(7, 0.5)) / 0.3); d = ImageDraw.Draw(img); x, y = 860, 430
        d.polygon([(x - 60 * k, y - 80 * k), (x + 60 * k, y - 80 * k), (x, y), (x + 60 * k, y + 80 * k), (x - 60 * k, y + 80 * k), (x, y)], fill=(250, 230, 160), outline=INK)
        d.line([(x - 60 * k, y - 80 * k), (x + 60 * k, y - 80 * k)], fill=INK, width=10); d.line([(x - 60 * k, y + 80 * k), (x + 60 * k, y + 80 * k)], fill=INK, width=10)
    return img, 0

@shot
def s09(t, D, T):    # PASO 2: un trabajador levanta la tapa cuadrada y la gira
    u = ease(t / D)
    cam = Cam(540, 1250, lerp(1.15, 1.25, u))
    dr = D_(cam); ciudad(dr, t, hor=950)
    hx, hy = 560, 1640
    dr.poly([(hx - 240, hy - 80), (hx + 240, hy - 80), (hx + 280, hy + 80), (hx - 280, hy + 80)], (130, 130, 140))
    dr.poly([(hx - 200, hy - 60), (hx + 200, hy - 60), (hx + 230, hy + 60), (hx - 230, hy + 60)], HUECO)
    lift = ease(clamp((t - 0.3) / 1.2)); rot = ease(clamp((t - tl(8, 0.7)) / 0.6))
    # tapa de pie (rombo cuando gira 45°)
    cx_, cy_ = hx, hy - 260 * lift
    a = math.radians(45 * rot); r = 230
    pts = [(cx_ + math.cos(a + j * math.pi / 2 + math.pi / 4) * r * 1.0, cy_ - 230 + math.sin(a + j * math.pi / 2 + math.pi / 4) * r) for j in range(4)]
    dr.poly(pts, HIERRO, shade=True)
    dr.poly([(lerp(p[0], cx_, 0.2), lerp(p[1], cy_ - 230, 0.2)) for p in pts], mix(HIERRO, HIERRO_L, 0.3))
    persona(dr, hx - 360, 1950, 0.62, t, (250, 140, 40))
    dr.line([(hx - 330, 1730), (cx_ - 200, cy_ - 160)], (236, 196, 160), 34)
    f = tinta(dr); img = acabado(f, T)
    tarjeta_paso(img, t, 2, "LA DIAGONAL")
    if rot > 0.1:
        d = ImageDraw.Draw(img); d.arc([700, 300, 960, 560], 200, 200 + 140 * rot, fill=(255, 230, 60), width=16)
        d.text((830, 610), "GIRA", font=font(64), fill=(255, 230, 60), anchor="mm", stroke_width=8, stroke_fill=INK)
    return img, 0

@shot
def s10(t, D, T):    # ¡CLONC! la tapa cae por el agujero
    fall = clamp((t - 0.25) / 0.7) ** 2
    cam = Cam(540, 1250, 1.2)
    dr = D_(cam); ciudad(dr, t, hor=950)
    hx, hy = 560, 1640
    dr.poly([(hx - 240, hy - 80), (hx + 240, hy - 80), (hx + 280, hy + 80), (hx - 280, hy + 80)], (130, 130, 140))
    dr.poly([(hx - 200, hy - 60), (hx + 200, hy - 60), (hx + 230, hy + 60), (hx - 230, hy + 60)], HUECO)
    cx_, cy_ = hx, hy - 260 + 900 * fall; r = 230
    if fall < 1:
        pts = [(cx_ + math.cos(j * math.pi / 2 + math.pi / 2) * r, cy_ - 230 + math.sin(j * math.pi / 2 + math.pi / 2) * r) for j in range(4)]
        dr.poly(pts, HIERRO, shade=True)
    dr.rrect(hx - 330, hy + 60, hx + 330, 3000, 0, ASF, nolin=True)   # borde de enfrente tapa lo que cae
    dr.line([(hx - 230, hy + 60), (hx + 230, hy + 60)], (130, 130, 140), 22)
    persona(dr, hx - 380, 1950, 0.5, t, (250, 140, 40), dizzy=fall > 0.5)
    f = tinta(dr); img = acabado(f, T)
    burst(img, "¡CLONC!", 540, 470, 180, t - 0.85, col=(255, 160, 60), ang=-8)
    if t > tl(9, 0.45):
        d = ImageDraw.Draw(img); k = eob((t - tl(9, 0.45)) / 0.3)
        d.text((540, 700), "¡CAYÓ!", font=font(110 * k + 1), fill=(255, 255, 255), anchor="mm", stroke_width=11, stroke_fill=INK)
    return img, (12 * math.exp(-(t - 0.9) * 4) if t > 0.9 else 0)

@shot
def s11(t, D, T):    # la Señora Rata, furiosa y mareada, con la tapa a un lado
    cam = Cam(540, 1150, 1.3)
    dr = D_(cam); ciudad(dr, t, hor=950)
    hx, hy = 540, 1620
    hueco_r(dr, hx, hy, 300, 100)
    rata(dr, hx, hy + 330, 1.0, t, mouth=boca(10, t), expr="angry" if t > 0.6 else "shock", mareo=t < 0.6, arm_r=160 + 20 * math.sin(t * 12), arm_l=150, sombra=False, cola=False)
    frente_hueco(dr, hx, hy, 300, 100)
    f = tinta(dr); img = acabado(f, T)
    d = ImageDraw.Draw(img)
    for k in range(3):   # estrellitas de mareo
        a = t * 4 + k * 2.1; x, y = 540 + math.cos(a) * 200, 520 + math.sin(a) * 50
        d.polygon([(x + math.cos(j * math.pi / 5 - math.pi / 2) * (34 if j % 2 == 0 else 14), y + math.sin(j * math.pi / 5 - math.pi / 2) * (34 if j % 2 == 0 else 14)) for j in range(10)], fill=(255, 230, 60), outline=INK)
    burst(img, "¡MIS BIGOTES!", 540, 1420, 88, t - tl(10, 0.5), col=(255, 140, 120), ang=-5)
    return img, 3 * math.sin(t * 35) * (t < 0.8)

@shot
def s12(t, D, T):    # explicación: diagonal ≈ 1,4 × lado
    cam = Cam(540, 960, 1.0)
    dr = D_(cam); plano_azul(dr)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    d.rounded_rectangle([90, 250, 990, 400], radius=20, fill=(250, 246, 236), outline=INK, width=8)
    d.text((540, 325), "VISTA DESDE ARRIBA", font=font(60), fill=INK, anchor="mm")
    ok = diag_cuadrado(img, t, tl(11, 0.2))
    if ok and t > tl(11, 0.8):
        burst(img, "¡CABE!", 540, 1450, 130, t - tl(11, 0.8), col=(255, 120, 100), ang=-5)
    return img, 0

@shot
def s13(t, D, T):    # PASO 3: el círculo mide lo mismo en todas direcciones
    cam = Cam(540, 960, 1.0)
    dr = D_(cam); plano_azul(dr)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    diag_circulo(img, t)
    d.text((540, 1260), "MISMO ANCHO", font=font(74), fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=INK)
    d.text((540, 1340), "EN TODAS DIRECCIONES", font=font(56), fill=(120, 190, 255), anchor="mm", stroke_width=8, stroke_fill=INK)
    tarjeta_paso(img, t, 3, "EL CÍRCULO")
    if t > tl(12, 0.75):
        check(img, 880, 1460, True, 0.9)
        d.text((430, 1470), "¡NUNCA CABE!", font=font(72), fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=INK)
    return img, 0

@shot
def s14(t, D, T):    # Nico: ¡el círculo no tiene diagonal tramposa!
    cam = Cam(540, 1080, 1.55)
    dr = D_(cam); rayos_fondo(dr, 540, 900, t, (40, 150, 140), (60, 180, 166))
    nico(dr, 540, 1760, 0.74, t, traje="ingeniero", arms=(25, 170), elbows=(0, -10), expr="happy", mouth=boca(13, t), look=(0.3, -0.4))
    f = tinta(dr); img = acabado(f, T)
    burst(img, "¡SIN TRAMPA!", 540, 420, 100, t - 0.5, col=(255, 236, 120), ang=-5)
    return img, 0

@shot
def s15(t, D, T):    # dato: más de 100 kg… pero la redonda se lleva rodando
    u = ease(t / D)
    cam = Cam(540, 1150, 1.0)
    dr = D_(cam); ciudad(dr, t, hor=1000)
    xr = lerp(200, 900, u)
    cuadrado(dr, lerp(120, 330, u), 1880, 0.55, t, expr="shock", arm_r=170, arm_l=170, sweat=True)
    tapa_c(dr, lerp(120, 330, u), 1880 - 1100 * 0.55 - 40, 330, 50)   # la carga sobre la cabeza
    dr.ell(xr, 1660, 170, 180, HIERRO, shade=True)
    dr.ell(xr, 1660, 134, 144, mix(HIERRO, HIERRO_L, 0.3))
    for k in range(4):
        a = t * 6 + k * math.pi / 4
        dr.line([(xr - math.cos(a) * 124, 1660 - math.sin(a) * 134), (xr + math.cos(a) * 124, 1660 + math.sin(a) * 134)], HIERRO_D, 10, nolin=True)
    nico(dr, xr + 250, 1900, 0.62, t, traje="ingeniero", arms=(100, 40), elbows=(10, 0), expr="happy", look=(-0.6, 0))
    f = tinta(dr); img = acabado(f, T)
    cartel(img, t - 0.2, "TAPA DE HIERRO", "¡DE 45 A 135 KILOS!", y=290, c1=INK, c2=(200, 80, 60))
    if t > tl(14, 0.75): burst(img, "¡A RODAR!", 640, 1300, 96, t - tl(14, 0.75), col=(140, 240, 255), ang=-6)
    return img, 0

@shot
def s16(t, D, T):    # contrato para Nico; Cuadrado a pescar tapas
    cam = Cam(540, 1150, 1.05)
    dr = D_(cam); ciudad(dr, t, hor=1000)
    hueco_r(dr, 860, 1340, 140, 46)
    cuadrado(dr, 940, 1300, 0.3, t, expr="shock", arm_r=120, arm_l=40)
    dr.line([(920, 1080), (860, 980), (840, 1340)], (120, 90, 60), 6)   # caña de pescar
    rata(dr, 330, 1880, 0.8, t, mouth=boca(15, t), expr="happy", arm_r=100, arm_l=40, contrato=True)
    nico(dr, 700, 1880, 0.55, t, traje="ingeniero", arms=(160, 30), elbows=(0, 0), expr="happy_eyes")
    f = tinta(dr); img = acabado(f, T)
    confeti(img, t, 0.5)
    burst(img, "¡CONTRATO!", 540, 460, 110, t - 0.2, col=(255, 236, 140), ang=-6)
    return img, 0

@shot
def s17(t, D, T):    # remate: Café Cuadrado con tapas como mesas
    cam = Cam(540, 1150, lerp(1.0, 1.06, ease(t / D)))
    dr = D_(cam); ciudad(dr, t, hor=1000, tarde=0.4)
    for k, (x, y) in enumerate(((240, 1500), (760, 1560), (480, 1780))):
        dr.rrect(x - 12, y, x + 12, y + 200, 4, (60, 56, 70))
        tapa_c(dr, x, y, 300, 50)
        dr.rrect(x - 40, y - 110, x - 4, y - 50, 6, (250, 250, 246)); dr.ell(x + 40, y - 60, 30, 14, (140, 90, 60))   # taza + plato
        persona(dr, x + 150, y + 200, 0.26, t, PAS[k % 5], ph=k)
    cuadrado(dr, 900, 1960, 0.5, t, expr="happy", arm_r=100 + 8 * math.sin(t * 5), arm_l=30, delantal=True)
    f = tinta(dr); img = acabado(f, T)
    cartel(img, t - 0.3, "CAFÉ CUADRADO", "mesas 100 % alcantarilla", y=300, c1=CUAD, c2=(200, 80, 60))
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
    musica(0, S_[8])
    x = seg(1.2); add(S_[1] + 0.1, 0.12 * np.sin(2 * np.pi * (200 + 600 * x) * x) * np.sin(np.pi * x / 1.2))   # portal
    x = seg(0.5); add(S_[1] + 1.3, 0.5 * np.exp(-x * 9) * np.sin(2 * np.pi * (60 + 40 * np.exp(-x * 20)) * x))   # aterrizaje
    clonc(S_[2] + 0.05, 0.3)   # se corre la tapa
    x = seg(DURS[4] - 0.4); add(S_[4] + 0.2, 0.05 * bp(200, 900)[:len(x)] * (0.6 + 0.4 * np.sin(2 * np.pi * 5 * x)))   # tapa rodando
    for j in range(3): x = seg(0.2); add(S_[6] + 0.2 + j * 0.18, 0.12 * np.sin(2 * np.pi * (523, 659, 784)[j] * x) * np.exp(-x * 8))   # fanfarria
    x = seg(DURS[6] - 1); add(S_[6] + 0.8, 0.06 * bp(300, 3000)[:len(x)] * np.sin(np.pi * x / (DURS[6] - 1)))   # aplausos
    x = seg(DURS[8]); add(S_[8], 0.07 * np.sin(2 * np.pi * (70 + 70 * x / len(x) * sr) * x) * (x / x[-1]))   # tensión
    x = seg(0.4); add(S_[8] + tl(8, 0.7), 0.1 * bp(800, 3000)[:len(x)] * np.sin(np.pi * x / 0.4))   # raspado al girar
    clonc(S_[9] + 0.85, 0.7); clonc(S_[9] + 1.25, 0.35)
    x = seg(1.0); add(S_[9] + 0.3, 0.1 * np.sin(2 * np.pi * (900 - 600 * x) * x) * np.exp(-x))   # caída
    x = seg(0.8); add(S_[11] + tl(11, 0.8), 0.14 * np.exp(-x * 2) * np.sin(2 * np.pi * 330 * x))
    x = seg(1.4); add(S_[12] + tl(12, 0.75), 0.14 * np.exp(-x * 1.2) * (np.sin(2 * np.pi * 523 * x) + np.sin(2 * np.pi * 659 * x) + np.sin(2 * np.pi * 784 * x)) / 3)
    musica(S_[13], TOTAL, 0.8, 0.14)
    x = seg(DURS[14] - 0.4); add(S_[14] + 0.2, 0.05 * bp(200, 900)[:len(x)] * (0.6 + 0.4 * np.sin(2 * np.pi * 6 * x)))   # rodando
    x = seg(1.0); add(S_[15] + 0.2, 0.12 * np.exp(-x * 2) * (np.sin(2 * np.pi * 784 * x) + np.sin(2 * np.pi * 988 * x) + np.sin(2 * np.pi * 1175 * x)) / 3)
    for k in range(1, len(S_) - 1):
        x = seg(0.3); add(S_[k] - 0.08, 0.12 * wh[:len(x)] * np.sin(np.pi * x / 0.3))
    for k in (4, 8, 12):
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
