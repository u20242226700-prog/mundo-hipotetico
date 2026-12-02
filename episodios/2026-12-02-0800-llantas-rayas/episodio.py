#!/usr/bin/env python3
"""¿Por qué las llantas tienen RAYAS? (formato "¿Por qué…?" de días pares, 2026-12-02 08:00)
Estilo vector + cómic (motor/vc.py). Nico con traje nuevo de PILOTO DE CARRERAS (overol rojo con franja turquesa,
casco abierto rojo con franja turquesa). Rival: Tony Turbo (llantas lisas). Jueza: Doña Bandera.
Dato: llantas nuevas sacan hasta 30 L/s de agua a 80 km/h (Continental); llantas de lluvia de F1 hasta 65 L/s cada una (Pirelli)."""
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
DURS[0] += 0.4; DURS[1] += 1.0; DURS[11] += 0.3; DURS[15] += 0.4; DURS[17] += 0.5
CHUNKS = [
    [("¿Por qué", []), ("las llantas", ["llantas"]), ("tienen RAYAS…", ["RAYAS…"]), ("y no son lisitas?", ["lisitas?"])],
    [("Nico cruza", []), ("el portal", ["portal"]), ("y aterriza…", []), ("¡en la línea", []), ("de salida!", ["salida!"])],
    [("¡Mis llantas", []), ("son lisitas!", ["lisitas!"]), ("Más goma", ["goma"]), ("tocando el piso…", []), ("¡más agarre,", ["agarre,"]), ("bebé!", [])],
    [("Uno.", ["Uno."]), ("Las llantas", []), ("de Nico", ["Nico"]), ("tienen algo", []), ("rarísimo:", ["rarísimo:"]), ("rayas y canales…", ["rayas"]), ("¡como una galleta", ["galleta"]), ("mordida!", [])],
    [("¿Rayas?", ["¿Rayas?"]), ("¡Esas llantas", []), ("están rayadas,", ["rayadas,"]), ("muchacho!", []), ("¡Vas a perder!", ["perder!"])],
    [("Tranquila,", []), ("Doña Bandera.", ["Bandera."]), ("Las rayas", ["rayas"]), ("son para", []), ("cuando llueva", ["llueva"])],
    [("¡Arranca", []), ("la carrera!", ["carrera!"]), ("En piso seco,", ["seco,"]), ("Tony tiene razón:", []), ("sus lisas", ["lisas"]), ("agarran más…", ["más…"]), ("¡y se va", []), ("adelante!", ["adelante!"])],
    [("¡Chao,", []), ("rayitas!", ["rayitas!"])],
    [("Dos.", ["Dos."]), ("Empieza", []), ("a llover.", ["llover."]), ("Entre la llanta", []), ("y el piso", []), ("se forma", []), ("una capa de agua", ["agua"])],
    [("A 80 km/h,", ["80"]), ("cada llanta", []), ("tiene que sacar", []), ("hasta 30 litros", ["30"]), ("de agua", []), ("por segundo.", ["segundo."]), ("¡Dos baldes!", ["baldes!"])],
    [("La llanta lisa", ["lisa"]), ("no tiene", []), ("por dónde sacarla…", []), ("¡y se sube", []), ("encima del agua,", ["agua,"]), ("como una tabla", []), ("de surf!", ["surf!"])],
    [("¡Mi carro", []), ("está patinando!", ["patinando!"]), ("¡Mamááá!", ["¡Mamááá!"])],
    [("Tres.", ["Tres."]), ("Las rayas de Nico", ["rayas"]), ("son canales:", ["canales:"]), ("el agua", []), ("se mete por ahí", []), ("y sale disparada", ["disparada"]), ("hacia atrás…", []), ("¡y la llanta", []), ("sigue pegada", ["pegada"]), ("al piso!", [])],
    [("¡Las rayas", ["rayas"]), ("son tuberías", ["tuberías"]), ("para el agua!", [])],
    [("Por eso", []), ("la Fórmula 1", ["Fórmula"]), ("usa lisas", ["lisas"]), ("en seco…", []), ("y con lluvia", ["lluvia"]), ("cambia a llantas", []), ("de lluvia", []), ("que sacan", []), ("65 litros", ["65"]), ("por segundo.", []), ("¡Cada una!", ["una!"])],
    [("¡Muchacho,", []), ("ganaste!", ["ganaste!"]), ("Perdón", []), ("por decir que", []), ("estabas rayado", ["rayado"])],
    [("¿Y Tony?", ["Tony?"]), ("Ahora da", []), ("clases de surf…", ["surf…"]), ("en la pista", ["pista"])],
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
    d.text((x0 + 300, y + 55), txt, font=font(76), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=INK)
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



# ------------------------------------------------------------ escenarios: autódromo
ASF = (92, 94, 104); ASF_D = (70, 72, 82); ASF_W = (60, 70, 92)
GRASS = (110, 180, 80); GRASS_D = (80, 150, 64)
AGUA = (56, 136, 208); AGUA_D = (36, 96, 170); AGUA_L = (150, 210, 240)
PAS = [(220, 80, 80), (80, 120, 210), (240, 180, 60), (120, 180, 100), (180, 100, 200)]
TONYC = (120, 60, 170); GOLD = (246, 200, 60)

def cielo(dr, t, storm=0.0):
    day = [(96, 166, 232), (130, 190, 240), (176, 214, 244), (220, 230, 236)]
    st = [(52, 58, 80), (70, 76, 100), (92, 98, 120), (116, 120, 136)]
    for k in range(4):
        dr.rrect(-1400, -1600 + k * 650, 2500, (-1600 + (k + 1) * 650 + 4) if k < 3 else 4000, 0, mix(day[k], st[k], storm), nolin=True)
    if storm < 0.5: dr.ell(880, 260, 80, 80, (255, 234, 120))
    for k in range(6):
        x = 1600 - ((k * 520 + t * (40 + 160 * storm)) % 2800)
        c = mix((250, 250, 252), (86, 90, 108), storm)
        for j in range(3): dr.ell(x + j * 95, 200 + (k % 3) * 110 - (j % 2) * 30, 120 + 60 * storm, 56 + 30 * storm, c, nolin=True)

def tribuna(dr, y0, t, storm=0.0, x0=-1400, x1=2500):
    """Tribuna con público al fondo (base en y0)."""
    dr.rrect(x0, y0 - 330, x1, y0, 0, mix((200, 204, 214), (110, 114, 126), storm))
    for k in range(4): dr.rrect(x0, y0 - 300 + k * 75, x1, y0 - 290 + k * 75, 0, mix((160, 164, 176), (90, 94, 106), storm), nolin=True)
    dr.rrect(x0, y0 - 380, x1, y0 - 330, 0, mix((200, 46, 50), (120, 40, 44), storm))
    for k in range(int((x1 - x0) / 34)):
        x = x0 + 17 + k * 34; row = k % 4; yy = y0 - 270 + row * 75
        jump = 10 * abs(math.sin(t * 6 + k)) if (k % 5 == 0) else 0
        c = mix(PAS[k % 5], (60, 60, 70), storm * 0.6)
        dr.ell(x, yy - 18 - jump, 15, 15, mix((236, 196, 160), (150, 130, 120), storm * 0.5), nolin=True)
        dr.rrect(x - 14, yy - 6 - jump, x + 14, yy + 30, 6, c, nolin=True)
    # banderines
    for k in range(int((x1 - x0) / 90)):
        bx = x0 + k * 90; dr.poly([(bx, y0 - 380), (bx + 80, y0 - 380), (bx + 40, y0 - 330)], PAS[k % 5], nolin=True)

def pista(dr, t, storm=0.0, wet=0.0, yt=1150, yb=1700, start=False, scroll=0.0):
    """Vista lateral: pasto atrás, pista horizontal con pianos (bordillos), pasto delante."""
    dr.rrect(-1400, yt - 140, 2500, yt, 0, mix(GRASS, (70, 100, 70), storm))
    for k in range(30):   # pianos rojo/blanco (bordillo de atrás)
        x = -1400 + ((k * 120 - scroll) % 3900)
        dr.rrect(x, yt - 26, x + 60, yt, 0, (220, 50, 50), nolin=True); dr.rrect(x + 60, yt - 26, x + 120, yt, 0, (248, 248, 248), nolin=True)
    dr.rrect(-1400, yt, 2500, yb, 0, mix(ASF, ASF_W, wet))
    for k in range(14):   # textura del asfalto
        x = -1400 + ((k * 290 + 37 - scroll) % 3900)
        dr.line([(x, yt + 60 + (k % 4) * 110), (x + 70, yt + 60 + (k % 4) * 110)], mix(ASF_D, (80, 92, 118), wet), 5, nolin=True)
    for k in range(20):   # línea blanca discontinua
        x = -1400 + ((k * 260 - scroll) % 5200)
        dr.rrect(x, (yt + yb) / 2 - 8, x + 150, (yt + yb) / 2 + 8, 3, (236, 236, 236), nolin=True)
    if wet > 0:   # charcos que reflejan
        for k in range(9):
            x = -1400 + ((k * 430 + 120 - scroll) % 3900)
            yy = yt + 80 + (k % 3) * 150
            dr.ell(x, yy, 150 * wet, 22 * wet, mix(ASF_W, AGUA_L, 0.5), nolin=True)
            dr.line([(x - 70 * wet, yy - 4), (x + 30 * wet, yy - 4)], (220, 236, 250), 4, nolin=True)
    if start:   # línea de salida a cuadros
        for i in range(2):
            for j in range(12):
                dr.rrect(500 + i * 30, yt + j * (yb - yt) / 12, 530 + i * 30, yt + (j + 1) * (yb - yt) / 12, 0, (20, 20, 24) if (i + j) % 2 else (248, 248, 248), nolin=True)
    dr.rrect(-1400, yb, 2500, 4000, 0, mix(GRASS_D, (60, 90, 60), storm))
    for k in range(30):
        x = -1400 + ((k * 120 - scroll * 1.3) % 3900)
        dr.rrect(x, yb, x + 60, yb + 26, 0, (220, 50, 50), nolin=True); dr.rrect(x + 60, yb, x + 120, yb + 26, 0, (248, 248, 248), nolin=True)

def autodromo(dr, t, storm=0.0, wet=0.0, start=False, scroll=0.0, yt=1150, yb=1700):
    cielo(dr, t, storm); tribuna(dr, yt - 140, t, storm); pista(dr, t, storm, wet, yt, yb, start, scroll)

# ------------------------------------------------------------ carro y llantas
def rueda(dr, cx, cy, R, t, spin=0.0, rayas=False, hub=TURQ):
    dr.ell(cx, cy, R, R, (30, 30, 36))
    if rayas:
        for k in range(18):
            a = spin + k * math.pi / 9
            dr.line([(cx + math.cos(a) * R * 0.8, cy + math.sin(a) * R * 0.8), (cx + math.cos(a + 0.08) * R * 0.99, cy + math.sin(a + 0.08) * R * 0.99)], (96, 98, 110), max(3, R * 0.07), nolin=True)
    else:
        a = spin
        X, Y = dr.cam.p(cx, cy); r = dr.cam.s(R * 0.9)
        dr.d.arc([X - r, Y - r, X + r, Y + r], -150, -100, fill=(120, 122, 134), width=max(2, int(dr.cam.s(R * 0.06))))
    dr.ell(cx, cy, R * 0.62, R * 0.62, (56, 56, 64))
    dr.ell(cx, cy, R * 0.46, R * 0.46, (206, 208, 218))
    for k in range(5):
        a = spin + k * 2 * math.pi / 5
        dr.line([(cx, cy), (cx + math.cos(a) * R * 0.42, cy + math.sin(a) * R * 0.42)], (150, 152, 164), max(3, R * 0.08), nolin=True)
    dr.ell(cx, cy, R * 0.15, R * 0.15, hub)

def carro(dr, x, y, s, t, col, rayas=False, piloto="nico", face=1, spin=None, num="7", mouth=0.0, expr="happy", bounce=0.0, acc=None):
    """Carro de carreras de perfil. (x, y) = suelo bajo el centro. Largo ≈ 900*s."""
    S = lambda v: v * s * face
    Sy = lambda v: v * s
    b = Sy(bounce) * math.sin(t * 30)
    sp = (t * 14) if spin is None else spin
    R1, R2 = Sy(112), Sy(96)
    # piloto (dibujado antes: la carrocería tapa el cuerpo)
    hx, hy = x - S(40), y - Sy(370) + b
    if piloto == "nico":
        nico(dr, hx, hy + Sy(640) * 0.42, 0.42 * s, t, traje="corredor", arms=(150, 30), elbows=(0, 0), expr=expr, mouth=mouth)
    else:
        tony(dr, hx, y - Sy(110) + b, 0.3 * s, t, mouth=mouth, expr=expr, arm_r=150, arm_l=20)
    # alerón trasero
    dr.rrect(min(x - S(420), x - S(340)), y - Sy(380) + b, max(x - S(420), x - S(340)), y - Sy(250) + b, Sy(8), (40, 40, 48))
    dr.rrect(min(x - S(470), x - S(300)), y - Sy(400) + b, max(x - S(470), x - S(300)), y - Sy(350) + b, Sy(10), col)
    # carrocería
    body = [(x - S(440), y - Sy(110) + b), (x - S(430), y - Sy(250) + b), (x - S(200), y - Sy(270) + b), (x - S(130), y - Sy(200) + b),
            (x + S(60), y - Sy(200) + b), (x + S(200), y - Sy(250) + b), (x + S(480), y - Sy(150) + b), (x + S(500), y - Sy(100) + b), (x - S(440), y - Sy(90) + b)]
    dr.poly(body, col, shade=True)
    dr.poly([(x - S(100), y - Sy(210) + b), (x + S(80), y - Sy(210) + b), (x + S(40), y - Sy(270) + b), (x - S(60), y - Sy(270) + b)], (40, 46, 70))   # halo/cabina
    dr.rrect(min(x - S(300), x + S(300)), y - Sy(150) + b, max(x - S(300), x + S(300)), y - Sy(120) + b, Sy(6), acc or (250, 250, 250), nolin=True)
    dr.ell(x + S(250), y - Sy(175) + b, Sy(52), Sy(42), (250, 250, 250))
    dr.text(x + S(250), y - Sy(175) + b, num, Sy(62), INK)
    # alerón delantero
    dr.rrect(min(x + S(430), x + S(590)), y - Sy(70) + b, max(x + S(430), x + S(590)), y - Sy(30) + b, Sy(8), acc or (250, 250, 250))
    hubc = TURQ if piloto == "nico" else GOLD
    rueda(dr, x - S(300), y - R1, R1, t, sp * face, rayas, hubc)
    rueda(dr, x + S(330), y - R2, R2, t, sp * face, rayas, hubc)

def tony(dr, x, y, s, t, mouth=0.0, expr="smug", arm_r=30, arm_l=30, look=(0, 0), point=False):
    """Tony Turbo: piloto presumido, copete negro gigante, gafas de sol, overol morado con rayas doradas. Alto ≈ 980*s."""
    S = lambda v: v * s
    bob = S(6) * math.sin(t * 2.4 + 0.5)
    skin = (226, 170, 128)
    for sx in (-1, 1):
        dr.rrect(x + sx * S(50) - S(34), y - S(380), x + sx * S(50) + S(34), y - S(30), S(14), TONYC)
        dr.ell(x + sx * S(58), y - S(22), S(52), S(26), (30, 30, 36))
    dr.rrect(x - S(150), y - S(780) + bob, x + S(150), y - S(360), S(70), TONYC, shade=True)
    for sx in (-1, 1): dr.rrect(x + sx * S(70) - S(14), y - S(770) + bob, x + sx * S(70) + S(14), y - S(370), S(6), GOLD, nolin=True)
    dr.line([(x - S(70), y - S(760) + bob), (x, y - S(660) + bob), (x + S(70), y - S(760) + bob)], GOLD, S(10))   # cadena
    dr.ell(x, y - S(650) + bob, S(28), S(28), GOLD)
    dr.text(x, y - S(650) + bob, "$", S(36), INK)
    for sx, ang in ((-1, arm_l), (1, arm_r)):
        shx, shy = x + sx * S(140), y - S(740) + bob
        a = math.radians(ang)
        ex, ey = shx + sx * math.sin(a) * S(150), shy + math.cos(a) * S(150)
        hx, hy = ex + sx * math.sin(a + (0.6 if point else 0)) * S(140), ey + math.cos(a + (0.6 if point else 0)) * S(140)
        dr.line([(shx, shy), (ex, ey), (hx, hy)], TONYC, S(56))
        dr.ell(hx, hy, S(36), S(36), (250, 250, 250))   # guantes
    hx, hy = x, y - S(900) + bob
    dr.rrect(hx - S(50), hy + S(60), hx + S(50), hy + S(140), S(16), skin)
    dr.ell(hx, hy, S(130), S(125), skin, shade=True)
    dr.ell(hx, hy + S(95), S(85), S(55), skin)   # mentón grande
    dr.chord(hx, hy - S(30), S(136), S(122), 180, 360, (30, 26, 34))   # pelo + copete
    dr.ell(hx + S(40), hy - S(140), S(120), S(62), (30, 26, 34))
    dr.ell(hx + S(140), hy - S(130), S(56), S(40), (30, 26, 34))
    dr.line([(hx - S(40), hy - S(160)), (hx + S(100), hy - S(170))], (90, 90, 110), S(10), nolin=True)
    if expr == "shock":
        for sx in (-1, 1):
            dr.ell(hx + sx * S(48), hy - S(10), S(30), S(34), (255, 255, 255)); dr.ell(hx + sx * S(48), hy - S(10), S(12), S(14), INK)
        dr.rrect(hx - S(110), hy - S(120), hx + S(110), hy - S(84), S(14), (20, 20, 26))   # gafas en la frente
    else:
        dr.rrect(hx - S(112), hy - S(40), hx + S(112), hy + S(26), S(26), (20, 20, 26))
        dr.line([(hx - S(80), hy - S(24)), (hx - S(40), hy - S(24))], (140, 150, 200), S(8), nolin=True)
    dr.ell(hx, hy + S(36), S(18), S(14), (200, 130, 100))
    mo = clamp(mouth)
    if mo > 0.06 or expr == "shock":
        dr.rrect(hx - S(52), hy + S(70), hx + S(52), hy + S(80) + S(50) * max(mo, 0.6 if expr == "shock" else 0), S(16), (100, 24, 34))
        dr.rrect(hx - S(44), hy + S(70), hx + S(44), hy + S(82), S(4), (255, 255, 255), nolin=True)
    else:
        dr.chord(hx, hy + S(72), S(56), S(34), 0, 180, (100, 24, 34)); dr.rrect(hx - S(46), hy + S(72), hx + S(46), hy + S(84), S(4), (255, 255, 255), nolin=True)
    return dict(head=(hx, hy))

def bandera(dr, x, y, s, t, mouth=0.0, expr="angry", wave=1.0, look=(0, 0), arm_l=30, jump=0.0):
    """Doña Bandera: abuelita jueza de carreras, moño gris, gafas redondas, chaleco de jueza, bandera a cuadros. Alto ≈ 800*s."""
    S = lambda v: v * s
    y = y - S(jump); bob = S(4) * math.sin(t * 3)
    skin = (246, 206, 176)
    for sx in (-1, 1):
        dr.rrect(x + sx * S(40) - S(20), y - S(200), x + sx * S(40) + S(20), y - S(20), S(10), (236, 214, 196))
        dr.ell(x + sx * S(46), y - S(16), S(36), S(18), (110, 60, 60))
    dr.poly([(x - S(130), y - S(180)), (x + S(130), y - S(180)), (x + S(90), y - S(420)), (x - S(90), y - S(420))], (120, 90, 170))   # falda
    dr.rrect(x - S(120), y - S(560) + bob, x + S(120), y - S(330), S(60), (240, 150, 70), shade=True)   # chaleco naranja de jueza
    dr.rrect(x - S(120), y - S(470) + bob, x + S(120), y - S(440) + bob, S(4), (250, 250, 250), nolin=True)
    dr.ell(x + S(60), y - S(510) + bob, S(18), S(18), (250, 250, 250))
    # brazo izquierdo
    a = math.radians(arm_l); shx, shy = x - S(110), y - S(530) + bob
    hx_, hy_ = shx - math.sin(a) * S(200), shy + math.cos(a) * S(200)
    dr.line([(shx, shy), (hx_, hy_)], (240, 150, 70), S(42)); dr.ell(hx_, hy_, S(26), S(26), skin)
    # brazo derecho con la bandera
    w = math.sin(t * 9) * wave
    shx, shy = x + S(110), y - S(530) + bob
    hx, hy = shx + S(90) + S(30) * w, shy - S(170)
    dr.line([(shx, shy), (hx, hy)], (240, 150, 70), S(42))
    px, py = hx + S(10), hy - S(250)
    dr.line([(hx, hy + S(20)), (px, py)], (120, 100, 80), S(14))
    n = 5; cw, chh = S(56), S(48)
    for i in range(n):
        for j in range(4):
            o0 = S(26) * math.sin(t * 9 * wave + i * 0.9) * wave; o1 = S(26) * math.sin(t * 9 * wave + (i + 1) * 0.9) * wave
            pts = [(px + i * cw, py + j * chh + o0), (px + (i + 1) * cw, py + j * chh + o1), (px + (i + 1) * cw, py + (j + 1) * chh + o1), (px + i * cw, py + (j + 1) * chh + o0)]
            dr.poly(pts, (24, 24, 28) if (i + j) % 2 else (250, 250, 250), nolin=True)
    dr.ell(hx, hy, S(26), S(26), skin)
    # cabeza
    hx, hy = x, y - S(700) + bob
    dr.ell(hx, hy - S(150), S(70), S(56), (200, 200, 206))   # moño
    dr.ell(hx, hy, S(150), S(140), skin, shade=True)
    dr.chord(hx, hy - S(40), S(156), S(120), 180, 360, (210, 210, 216))   # pelo gris
    for sx in (-1, 1):
        ex, ey = hx + sx * S(55), hy + S(4)
        dr.ell(ex, ey, S(20), S(22), (255, 255, 255)); dr.ell(ex + look[0] * S(6), ey + look[1] * S(6), S(10), S(12), INK)
        X, Y0 = dr.cam.p(ex, ey); r = dr.cam.s(S(38))
        dr.d.ellipse([X - r, Y0 - r, X + r, Y0 + r], outline=INK, width=max(3, int(dr.cam.s(S(7)))))
        tilt = {"angry": 22, "happy": -10, "shock": -18}.get(expr, 0)
        dr.line([(ex - S(34), ey - S(52) - sx * S(tilt) * 0.5), (ex + S(34), ey - S(52) + sx * S(tilt) * 0.5)], (190, 190, 196), S(12))
        dr.ell(hx + sx * S(96), hy + S(58), S(22), S(13), (240, 150, 150), nolin=True)
    mo = clamp(mouth)
    if mo > 0.06: dr.ell(hx, hy + S(82), S(34), S(10 + 26 * mo), (120, 30, 40))
    elif expr == "happy": dr.chord(hx, hy + S(70), S(40), S(30), 0, 180, (120, 30, 40))
    else: dr.line([(hx - S(30), hy + S(84)), (hx + S(30), hy + S(84))], (120, 30, 40), S(8))
    return dict(head=(hx, hy))

def banda(dr, cx, cy, w, h, rayas, t, roll=0.0, water=0.0):
    """Llanta vista de frente (la banda de rodadura). roll = desplazamiento del dibujo."""
    dr.rrect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, w * 0.22, (34, 34, 40), shade=True)
    dr.rrect(cx - w / 2 + 14, cy - h / 2 + 30, cx - w / 2 + 40, cy + h / 2 - 30, 10, (56, 56, 64), nolin=True)
    if not rayas:
        dr.rrect(cx - w * 0.1, cy - h / 2 + 30, cx + w * 0.02, cy + h / 2 - 30, 10, (60, 60, 70), nolin=True)   # brillo
        return
    for gx in (-0.22, 0.0, 0.22):
        dr.rrect(cx + gx * w - 12, cy - h / 2 + 10, cx + gx * w + 12, cy + h / 2 - 10, 6, (12, 12, 16))
        if water > 0:
            for k in range(7):
                yy = cy - h / 2 + 20 + ((k * h / 7 + roll * 3) % (h - 40))
                dr.rrect(cx + gx * w - 7, yy, cx + gx * w + 7, yy + 40, 4, AGUA_L, nolin=True)
    n = 9
    for k in range(n):
        yy = cy - h / 2 + 30 + ((k * h / n + roll) % (h - 60))
        for sx in (-1, 1):
            x0 = cx + sx * w * 0.11; x1 = cx + sx * w * 0.47
            dr.line([(x0, yy), (x1, yy + 40)], (12, 12, 16), 10)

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

def vel_lineas(img, t, a=1.0, y0=700, y1=1700, dirx=-1):
    d = ImageDraw.Draw(img)
    for k in range(int(14 * a)):
        ph = (t * 3 + k * 0.173) % 1
        y = y0 + (k * 137) % (y1 - y0); x = W - ph * (W + 600) if dirx < 0 else ph * (W + 600) - 300
        d.line([(x, y), (x + 260, y)], fill=(255, 255, 255), width=6)

def spray(dr, x, y, t, a=1.0, dirx=-1):
    for k in range(int(10 * a)):
        ph = (t * 2.5 + k * 0.1) % 1
        dr.ell(x + dirx * ph * 360 + (k % 3) * 20, y - ph * 160 * (1 - ph) * 2 - k * 4, 40 * (1 - ph) + 10, 22 * (1 - ph) + 6, (220, 236, 250), nolin=True)

def balde(img, x, y, k, fill):
    d = ImageDraw.Draw(img); s = 1.0 * k
    if s < 0.05: return
    d.polygon([(x - 80 * s, y - 100 * s), (x + 80 * s, y - 100 * s), (x + 60 * s, y + 80 * s), (x - 60 * s, y + 80 * s)], fill=(200, 206, 220), outline=INK)
    d.line([(x - 80 * s, y - 100 * s), (x + 80 * s, y - 100 * s), (x + 60 * s, y + 80 * s), (x - 60 * s, y + 80 * s), (x - 80 * s, y - 100 * s)], fill=INK, width=7)
    hf = 170 * fill * s
    if hf > 2: d.polygon([(x - 60 * s - 20 * s * fill, y + 80 * s - hf), (x + 60 * s + 20 * s * fill, y + 80 * s - hf), (x + 60 * s, y + 80 * s - 6), (x - 60 * s, y + 80 * s - 6)], fill=AGUA)
    d.arc([x - 80 * s, y - 190 * s, x + 80 * s, y - 20 * s], 180, 360, fill=INK, width=7)

def trofeo(img, x, y, k):
    d = ImageDraw.Draw(img); s = k
    if s < 0.05: return
    d.rectangle([x - 70 * s, y + 80 * s, x + 70 * s, y + 120 * s], fill=(120, 80, 50), outline=INK, width=5)
    d.rectangle([x - 20 * s, y + 20 * s, x + 20 * s, y + 80 * s], fill=GOLD, outline=INK, width=5)
    d.chord([x - 90 * s, y - 120 * s, x + 90 * s, y + 60 * s], 0, 180, fill=GOLD, outline=INK, width=6)
    d.rectangle([x - 90 * s, y - 80 * s, x + 90 * s, y - 30 * s], fill=GOLD)
    d.line([(x - 90 * s, y - 80 * s), (x + 90 * s, y - 80 * s)], fill=INK, width=6)
    for sx in (-1, 1): d.arc([x + sx * 90 * s - 40 * s, y - 70 * s, x + sx * 90 * s + 40 * s, y + 10 * s], 0, 360, fill=INK, width=8)
    d.text((x, y - 40 * s), "1", font=font(70 * s + 1), fill=TURQ, anchor="mm", stroke_width=4, stroke_fill=INK)

def confeti(img, t, a=1.0):
    d = ImageDraw.Draw(img)
    for k in range(int(60 * a)):
        ph = (t * 0.6 + k * 0.071) % 1
        x = (k * 97 + 40 * math.sin(t * 3 + k)) % W; y = ph * (H + 100) - 50
        c = PAS[k % 5] if k % 4 else TURQ
        d.rectangle([x, y, x + 18, y + 10], fill=c)

# ------------------------------------------------------------ planos
SHOTS = []
def shot(fn): SHOTS.append(fn); return fn
def tl(k, frac): return LEAD + len(VOZ[k]) / SR * frac
def D_(cam, bg=(0, 0, 0)): return D(cam, bg)
NICOC = (236, 236, 242)   # carro de Nico: blanco con turquesa
TONYCAR = (130, 60, 180)

@shot
def s01(t, D, T):    # gancho: dos llantas gigantes, lisa vs rayada
    u = ease(t / D)
    cam = Cam(540, 1000, lerp(1.0, 1.12, u))
    dr = D_(cam); autodromo(dr, t, yt=1250, yb=1800)
    banda(dr, 300, 1050, 330, 720, False, t)
    banda(dr, 780, 1050, 330, 720, True, t, roll=t * 60)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    burst(img, "¿POR QUÉ?", 540, 330, 150, t - 0.1, ang=-6)
    if t > tl(0, 0.4):
        k = eob((t - tl(0, 0.4)) / 0.3)
        X, Y = cam.p(780, 1050); r = 260 * k * cam.z
        d.ellipse([X - r * 0.8, Y - r * 1.6, X + r * 0.8, Y + r * 1.6], outline=(255, 60, 60), width=14)
        d.text((X, Y + 470 * cam.z), "¿RAYAS?", font=font(80 * k + 1), fill=(255, 230, 60), anchor="mm", stroke_width=10, stroke_fill=INK)
        X2, Y2 = cam.p(300, 1050)
        d.text((X2, Y2 + 470 * cam.z), "LISA", font=font(70 * k + 1), fill=(255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=INK)
    return img, 0

@shot
def s02(t, D, T):    # portal → Nico piloto aterriza junto a su carro en la línea de salida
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
    cam = Cam(560, 1180, lerp(0.95, 1.02, ease(tt / (D - tp))))
    dr = D_(cam); autodromo(dr, t, start=True)
    carro_vacio(dr, 330, 1580, 0.6, NICOC, True, TURQ, "1")
    land = clamp(tt / 0.35)
    sq = 1 - 0.3 * math.exp(-tt * 7) * math.cos(tt * 20) if land >= 1 else 1.15
    nico(dr, 780, lerp(1000, 1900, land ** 2), 0.62, t, traje="corredor", arms=(140, 140) if land < 1 else (30, 165), elbows=(0, 15), expr="shock" if tt < 0.9 else "happy", squash=sq, look=(-0.3, -0.6))
    f = tinta(dr)
    if tt < 0.2: f += 255 * (1 - tt / 0.2)
    img = acabado(f, T)
    if tt > 0.4: cartel(img, tt - 0.4, "GRAN PREMIO", "HIPOTÉTICO · 1 VUELTA", y=280, c2=(200, 46, 50))
    return img, 0

def carro_vacio(dr, x, y, s, col, rayas, acc, num, t=0.0):
    """Carro estacionado sin piloto (para presentar las llantas)."""
    S = lambda v: v * s
    dr.rrect(x - S(420), y - S(380), x - S(340), y - S(250), S(8), (40, 40, 48))
    dr.rrect(x - S(470), y - S(400), x - S(300), y - S(350), S(10), col)
    body = [(x - S(440), y - S(110)), (x - S(430), y - S(250)), (x - S(200), y - S(270)), (x - S(130), y - S(200)), (x + S(60), y - S(200)), (x + S(200), y - S(250)), (x + S(480), y - S(150)), (x + S(500), y - S(100)), (x - S(440), y - S(90))]
    dr.poly(body, col, shade=True)
    dr.poly([(x - S(100), y - S(210)), (x + S(80), y - S(210)), (x + S(40), y - S(270)), (x - S(60), y - S(270))], (40, 46, 70))
    dr.rrect(x - S(300), y - S(150), x + S(300), y - S(120), S(6), acc, nolin=True)
    dr.ell(x + S(250), y - S(175), S(52), S(42), (250, 250, 250)); dr.text(x + S(250), y - S(175), num, S(62), INK)
    dr.rrect(x + S(430), y - S(70), x + S(590), y - S(30), S(8), acc)
    rueda(dr, x - S(300), y - S(112), S(112), t, 0, rayas, TURQ if col == NICOC else GOLD)
    rueda(dr, x + S(330), y - S(96), S(96), t, 0, rayas, TURQ if col == NICOC else GOLD)

@shot
def s03(t, D, T):    # Tony presume sus llantas lisas
    u = ease(t / D)
    cam = Cam(lerp(560, 520, u), 1150, lerp(1.08, 1.16, u))
    dr = D_(cam); autodromo(dr, t, start=True)
    carro_vacio(dr, 300, 1640, 0.62, TONYCAR, False, GOLD, "$")
    mo = boca(2, t)
    tony(dr, 740, 2000, 0.95, t, mouth=mo, expr="smug", arm_r=150 + 10 * math.sin(t * 6), arm_l=60, point=True)
    f = tinta(dr); img = acabado(f, T)
    nombre(img, t - 0.1, "TONY TURBO", "llantas lisitas, ego gigante", col=TONYC)
    if t > tl(2, 0.35): burst(img, "¡LISITAS!", 330, 1150, 100, t - tl(2, 0.35), col=(230, 230, 236), ang=8)
    return img, 0

@shot
def s04(t, D, T):    # PASO 1: la llanta de Nico llena de rayas
    cam = Cam(540, lerp(1000, 1040, ease(t / D)), 1.0)
    dr = D_(cam); autodromo(dr, t, yt=1300, yb=1850)
    banda(dr, 560, 1080, 420, 900, True, t, roll=t * 40)
    nico(dr, 220, 1900, 0.5, t, traje="corredor", arms=(20, 120), elbows=(0, -30), expr="happy", look=(1, -0.3))
    f = tinta(dr); img = acabado(f, T)
    tarjeta_paso(img, t, 1, "EL “ERROR”")
    if t > tl(3, 0.72):
        burst(img, "¡GALLETA MORDIDA!", 560, 1430, 84, t - tl(3, 0.72), col=(255, 200, 120), ang=-5)
    return img, 0

@shot
def s05(t, D, T):    # Doña Bandera furiosa
    cam = Cam(540, 1150, lerp(1.3, 1.38, ease(t / D)))
    dr = D_(cam); autodromo(dr, t, start=True)
    bandera(dr, 540, 1820, 1.15, t, mouth=boca(4, t), expr="angry", wave=1.0, arm_l=60 + 20 * math.sin(t * 8), jump=25 * abs(math.sin(t * 6)) if t < 1.2 else 0)
    f = tinta(dr); img = acabado(f, T)
    burst(img, "¿¡RAYAS!?", 540, 380, 130, t - 0.05, col=(255, 90, 70), ang=-6)
    nombre(img, t - 0.15, "DOÑA BANDERA", "jueza de la carrera", y=1380, col=(240, 150, 70))
    return img, 2 * math.sin(t * 40) if t < 1.0 else 0

@shot
def s06(t, D, T):    # Nico tranquilo: las rayas son para cuando llueva
    cam = Cam(540, 1080, 1.6)
    dr = D_(cam); autodromo(dr, t, start=True)
    mo = boca(5, t)
    nico(dr, 540, 1740, 0.74, t, traje="corredor", arms=(25, 125), elbows=(0, 60), expr="smug" if mo < 0.2 else "happy", mouth=mo, look=(-0.4, 0))
    f = tinta(dr); img = acabado(f, T)
    if t > tl(5, 0.55):
        k = eob((t - tl(5, 0.55)) / 0.3); d = ImageDraw.Draw(img)
        x0, y0 = 610, 300
        d.rounded_rectangle([x0, y0, x0 + 380 * k + 1, y0 + 330 * k + 1], radius=20, fill=(252, 250, 244), outline=INK, width=8)
        d.rectangle([x0 + 8, y0 + 8, x0 + 380 * k - 8, y0 + 80 * k], fill=AGUA_D)
        d.text((x0 + 190 * k, y0 + 44 * k), "LLUVIA", font=font(46 * k + 1), fill=(255, 255, 255), anchor="mm")
        for j in range(3): d.ellipse([x0 + (90 + j * 70) * k - 60 * k, y0 + 160 * k, x0 + (90 + j * 70) * k + 60 * k, y0 + 240 * k], fill=(110, 116, 140), outline=INK, width=5)
        for j in range(4): d.line([(x0 + (100 + j * 60) * k, y0 + 255 * k), (x0 + (85 + j * 60) * k, y0 + 300 * k)], fill=AGUA, width=8)
    return img, 0

@shot
def s07(t, D, T):    # arranca la carrera en seco: Tony se va adelante
    u = ease(t / D)
    cam = Cam(540, 1250, 0.95)
    dr = D_(cam); autodromo(dr, t, scroll=t * 1400)
    xt = lerp(430, 700, u); xn = lerp(280, 160, u)
    carro(dr, xn, 1830, 0.6, t, NICOC, rayas=True, piloto="nico", num="1", acc=TURQ, expr="nervous", bounce=4)
    carro(dr, xt, 1540, 0.6, t, TONYCAR, rayas=False, piloto="tony", num="$", acc=GOLD, expr="smug", bounce=4)
    f = tinta(dr); img = acabado(f, T)
    vel_lineas(img, t, 1.0, 1100, 1900)
    if t < 0.6:   # semáforo verde
        d = ImageDraw.Draw(img); d.rounded_rectangle([380, 260, 700, 380], radius=24, fill=(30, 30, 36), outline=INK, width=6)
        for j in range(3): d.ellipse([400 + j * 100, 280, 480 + j * 100, 360], fill=(60, 220, 90))
    if t > tl(6, 0.4):
        k = eob((t - tl(6, 0.4)) / 0.3); d = ImageDraw.Draw(img)
        d.rounded_rectangle([110, 380, 970, 560], radius=30, fill=(250, 246, 236), outline=INK, width=8)
        d.text((540, 470), "SECO: LISA = MÁS AGARRE", font=font(56 * k + 1), fill=TONYC, anchor="mm")
        check(img, 900, 380, True, 0.7 * k + 0.01)
    return img, 0

@shot
def s08(t, D, T):    # Tony: ¡chao, rayitas!
    cam = Cam(560, 1260, 1.55)
    dr = D_(cam); autodromo(dr, t, scroll=t * 1600)
    carro(dr, 600, 1600, 0.75, t, TONYCAR, rayas=False, piloto="tony", num="$", acc=GOLD, expr="smug", mouth=boca(7, t), bounce=3)
    f = tinta(dr); img = acabado(f, T)
    vel_lineas(img, t, 1.2, 900, 1700)
    burst(img, "¡CHAO!", 300, 520, 120, t - 0.05, col=(255, 222, 40), ang=-8)
    return img, 2 * math.sin(t * 30)

@shot
def s09(t, D, T):    # PASO 2: empieza a llover
    st = ease(clamp(t / 1.0)); wt = ease(clamp((t - 0.6) / 1.6))
    cam = Cam(540, 1150, 1.0)
    dr = D_(cam); autodromo(dr, t, storm=st, wet=wt, scroll=t * 900)
    carro(dr, 520, 1640, 0.55, t, TONYCAR, rayas=False, piloto="tony", num="$", acc=GOLD, expr="smug", bounce=3)
    spray(dr, 520 - 0.55 * 330, 1630, t, wt, -1)
    f = tinta(dr)
    if 1.3 < t < 1.42: f += 160
    img = acabado(f, T)
    lluvia(img, t, st, 1.2)
    tarjeta_paso(img, t, 2, "LLUVIA")
    if t > tl(8, 0.6):
        k = eob((t - tl(8, 0.6)) / 0.3); d = ImageDraw.Draw(img)
        d.text((540, 1420), "CAPA DE AGUA", font=font(66 * k + 1), fill=AGUA_L, anchor="mm", stroke_width=9, stroke_fill=INK)
    return img, 0

@shot
def s10(t, D, T):    # dato: 30 litros por segundo a 80 km/h = dos baldes
    cam = Cam(540, 960, 1.0)
    dr = D_(cam); plano_azul(dr)
    rueda(dr, 540, 900, 260, t, t * 10, True, TURQ)
    dr.rrect(-200, 1160, 1300, 1200, 0, ASF)
    dr.rrect(-200, 1150, 1300, 1166, 0, AGUA_L, nolin=True)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    for j in range(5):   # chorros que salen
        ph = (t * 2 + j * 0.2) % 1
        d.ellipse([540 - 300 - ph * 260 - 16, 1120 - ph * 140 * (1.4 - ph) - 12, 540 - 300 - ph * 260 + 16, 1120 - ph * 140 * (1.4 - ph) + 12], fill=AGUA_L, outline=INK, width=3)
    d.rounded_rectangle([300, 250, 780, 400], radius=26, fill=(250, 246, 236), outline=INK, width=8)
    d.text((540, 325), "80 km/h", font=font(90), fill=INK, anchor="mm")
    if t > tl(9, 0.35):
        k = eob((t - tl(9, 0.35)) / 0.3)
        d.text((540, 1330), "30 LITROS / SEGUNDO", font=font(76 * k + 1), fill=(255, 230, 60), anchor="mm", stroke_width=10, stroke_fill=INK)
    if t > tl(9, 0.8):
        k = eob((t - tl(9, 0.8)) / 0.3); fl = clamp((t - tl(9, 0.8)) / 0.8)
        balde(img, 380, 1520, k, fl); balde(img, 700, 1520, k, fl)
        burst(img, "×2", 540, 1500, 90, t - tl(9, 0.8), col=(255, 255, 255), ang=0)
    return img, 0

@shot
def s11(t, D, T):    # corte: la llanta lisa se sube encima del agua (aquaplaning)
    cam = Cam(540, 960, 1.0)
    dr = D_(cam); plano_azul(dr)
    lift = 40 * ease(clamp((t - tl(10, 0.45)) / 0.8))
    dr.rrect(-200, 1200, 1300, 1260, 0, ASF)
    dr.poly([(-200, 1200), (1300, 1200), (1300, 1170), (-200, 1170)], AGUA)
    dr.poly([(620, 1170), (900, 1170), (900, 1200)], AGUA)
    dr.poly([(380, 1200 - lift - 4), (720, 1200 - lift - 4), (760, 1200), (340, 1200)], AGUA_L)
    rueda(dr, 540, 1200 - 250 - lift - 4, 250, t, t * 12, False, GOLD)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    d.text((540, 330), "LLANTA LISA", font=font(80), fill=(255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=INK)
    flecha(d, 940, 1110, 800, 1170, AGUA_L, 18)
    d.text((960, 1060), "AGUA", font=font(48), fill=AGUA_L, anchor="mm", stroke_width=7, stroke_fill=INK)
    if lift > 5:
        check(img, 880, 560, False, 0.9)
        burst(img, "¡SURF!", 540, 1420, 130, t - tl(10, 0.75), col=(150, 220, 255), ang=-6)
    return img, 0

@shot
def s12(t, D, T):    # Tony patina como trompo
    cam = Cam(540, 1200, 1.15)
    dr = D_(cam); autodromo(dr, t, storm=0.7, wet=1.0, scroll=t * 300)
    face = 1 if int(t * 7) % 2 == 0 else -1
    carro(dr, 540, 1620, 0.62, t, TONYCAR, rayas=False, piloto="tony", num="$", acc=GOLD, expr="shock", mouth=boca(11, t), face=face, bounce=10)
    spray(dr, 540, 1600, t, 1.0, -1); spray(dr, 540, 1600, t + 0.5, 1.0, 1)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    for j in range(3):   # remolino
        a0 = (t * 600 + j * 120) % 360
        d.arc([140, 1100, 940, 1700], a0, a0 + 70, fill=(255, 255, 255), width=10)
    lluvia(img, t, 0.8, 1.2)
    burst(img, "¡ZUUUM!", 540, 450, 110, t - 0.1, col=(255, 160, 60), ang=-8)
    return img, 5 * math.sin(t * 34)

@shot
def s13(t, D, T):    # PASO 3: las rayas son canales: el agua sale disparada
    cam = Cam(540, 1000, 1.0)
    dr = D_(cam); autodromo(dr, t, storm=0.5, wet=1.0, yt=1300, yb=1850)
    banda(dr, 540, 1060, 420, 900, True, t, roll=t * 120, water=1.0)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    lluvia(img, t, 0.5, 1.0)
    tarjeta_paso(img, t, 3, "LAS RAYAS")
    if t > tl(12, 0.4):
        k = eob((t - tl(12, 0.4)) / 0.3)
        for sx in (-1, 1):
            for j in range(3):
                y = 800 + j * 220
                flecha(d, 540 + sx * 230, y, 540 + sx * (230 + 190 * k), y + 60, AGUA_L, 20)
    if t > tl(12, 0.75):
        check(img, 870, 1450, True, 0.9)
        d.text((480, 1460), "¡PEGADA AL PISO!", font=font(62), fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=INK)
    return img, 0

@shot
def s14(t, D, T):    # Nico: ¡las rayas son tuberías para el agua!
    cam = Cam(540, 1080, 1.55)
    dr = D_(cam); rayos_fondo(dr, 540, 900, t, (40, 150, 140), (60, 180, 166))
    nico(dr, 540, 1760, 0.74, t, traje="corredor", arms=(25, 170), elbows=(0, -10), expr="happy", mouth=boca(13, t), look=(0.3, -0.4))
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    if t > 0.3:   # icono de tubo con agua
        k = eob((t - 0.3) / 0.3)
        d.rounded_rectangle([640, 380, 640 + 360 * k + 1, 480], radius=20, fill=(170, 176, 190), outline=INK, width=7)
        for j in range(4):
            ph = (t * 2 + j * 0.25) % 1
            xx = 660 + ph * 320 * k
            d.ellipse([xx - 18, 412, xx + 18, 448], fill=AGUA_L)
    burst(img, "¡TUBERÍAS!", 300, 430, 96, t - 0.4, ang=-5)
    return img, 0

@shot
def s15(t, D, T):    # dato F1: lisas en seco, de lluvia con 65 L/s cada una
    cam = Cam(540, 960, 1.0)
    dr = D_(cam); plano_azul(dr)
    k1 = ease(clamp(t / 0.6)); k2 = ease(clamp((t - tl(14, 0.4)) / 0.6))
    banda(dr, 300, 950, 260 * k1 + 2, 560 * k1 + 2, False, t)
    if k2 > 0.02: banda(dr, 780, 950, 260 * k2 + 2, 560 * k2 + 2, True, t, roll=t * 120, water=1.0)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    d.text((540, 300), "FÓRMULA 1", font=font(96), fill=(255, 230, 60), anchor="mm", stroke_width=10, stroke_fill=INK)
    d.text((300, 1300), "SECO", font=font(64), fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=INK)
    if k2 > 0.5:
        d.text((780, 1300), "LLUVIA", font=font(64), fill=AGUA_L, anchor="mm", stroke_width=8, stroke_fill=INK)
    if t > tl(14, 0.78):
        k = eob((t - tl(14, 0.78)) / 0.3)
        d.rounded_rectangle([430, 1380, 1050, 1520], radius=24, fill=(248, 231, 28), outline=INK, width=8)
        d.text((740, 1450), "65 L/s ¡CADA UNA!", font=font(56 * k + 1), fill=INK, anchor="mm")
    return img, 0

@shot
def s16(t, D, T):    # meta: Nico gana, Doña Bandera agita la bandera a cuadros
    cam = Cam(540, 1150, 1.0)
    dr = D_(cam); autodromo(dr, t, storm=0.25, wet=0.8, start=True)
    xn = lerp(-200, 700, ease(clamp(t / 1.2)))
    carro(dr, xn, 1720, 0.68, t, NICOC, rayas=True, piloto="nico", num="1", acc=TURQ, expr="happy_eyes", bounce=3)
    bandera(dr, 230, 1600, 0.85, t, mouth=boca(15, t), expr="happy", wave=1.4, arm_l=40, jump=30 * abs(math.sin(t * 5)), look=(1, 0))
    f = tinta(dr); img = acabado(f, T)
    confeti(img, t, 1.0)
    if t > 1.0: trofeo(img, 820, 520, eob((t - 1.0) / 0.3))
    burst(img, "¡GANÓ NICO!", 470, 380, 100, t - 0.9, ang=-5)
    return img, 0

@shot
def s17(t, D, T):    # remate: Tony da clases de surf en la pista mojada
    cam = Cam(540, 1150, 1.05)
    dr = D_(cam); autodromo(dr, t, storm=0.4, wet=1.0)
    dr.ell(540, 1640, 520, 70, mix(ASF_W, AGUA, 0.6), nolin=True)   # charco gigante
    for k in range(3): dr.ell(540, 1640, 520 - k * 140, 70 - k * 18, AGUA_L if k % 2 else AGUA, nolin=True)
    ang = math.sin(t * 2.5) * 0.15
    tx = 540 + 120 * math.sin(t * 1.5)
    dr.poly([(tx - 260, 1610 + 60 * ang), (tx + 260, 1610 - 60 * ang), (tx + 240, 1640 - 60 * ang), (tx - 240, 1640 + 60 * ang)], (250, 180, 60))   # tabla
    tony(dr, tx, 1610, 0.72, t, expr="smug", arm_r=100, arm_l=100)
    for k in range(3): persona(dr, 120 + k * 380, 2080 + (k % 2) * 30, 0.4, t, PAS[k + 1], ph=k)
    f = tinta(dr); img = acabado(f, T)
    lluvia(img, t, 0.4, 1.0)
    cartel(img, t - 0.3, "CLASES DE SURF", "CON TONY TURBO · EN LA PISTA", y=300, c1=TONYC, c2=AGUA_D)
    return img, 0

@shot
def s18(t, D, T):    # cierre + pregunta
    cam = Cam(540, 1000, 1.0)
    dr = D_(cam); rayos_fondo(dr, 540, 1000, -t, (18, 10, 30), (34, 20, 56))
    o = 1 - ease((t - D + 0.9) / 0.7)
    portal(dr, 540, 1080, 330, t, o)
    if t < D - 1.1:
        nico(dr, 540, 1560, 0.55, t, traje="corredor", arms=(150, 30), elbows=(30, 0), expr="happy", mouth=boca(17, t))
    f = tinta(dr); add_glow(f, 540, 1080, 450, (150, 120, 255), 0.5 * o)
    img = acabado(f, T); d = ImageDraw.Draw(img)
    if t > tl(17, 0.4):
        k = eob((t - tl(17, 0.4)) / 0.3)
        d.rounded_rectangle([70, 290, 1010, 560], radius=36, fill=(248, 231, 28), outline=INK, width=8)
        d.text((540, 375), "¿QUÉ OTRO SECRETO DE", font=font(56 * k + 1), fill=INK, anchor="mm")
        d.text((540, 470), "INGENIERÍA QUIERES VER?", font=font(56 * k + 1), fill=INK, anchor="mm")
        d.text((540, 640), "¡COMENTA!", font=font(80), fill=(255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=INK)
    return img, 0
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
    wh = bp(400, 3500); low = sosfilt(butter(2, 160, btype="low", fs=sr, output="sos"), noise); rain = bp(2000, 8000)
    S_ = STARTS
    def musica(t0, t1, vol=1.0, e8=0.15, mel=None):   # rock de carreras alegre (bajo + punteo + caja)
        mel = mel or [64, 67, 69, 71, 69, 67, 64, 62, 64, 67, 71, 74, 72, 71, 69, 67]
        bass = [40, 40, 43, 45]
        k = 0; s = t0
        while s < t1:
            x = seg(e8 * 1.5); m = mel[k % len(mel)]
            sq = np.sign(np.sin(2 * np.pi * hz(m) * x)) * 0.3 + np.sin(2 * np.pi * hz(m) * x) * 0.7
            add(s, vol * 0.04 * sq * np.exp(-x * 8))
            if k % 2 == 0:
                xb = seg(e8 * 2); bm = bass[(k // 8) % len(bass)]
                add(s, vol * 0.1 * np.exp(-xb * 4) * np.sin(2 * np.pi * hz(bm) * xb))
            if k % 4 == 0: add(s, vol * 0.25 * np.exp(-seg(0.2) * 25) * np.sin(2 * np.pi * 55 * seg(0.2)))
            if k % 4 == 2: add(s, vol * 0.07 * wh[:len(x)] * np.exp(-x * 30))
            k += 1; s += e8
    def motor(t0, d, g=0.08, f0=70, f1=160):
        x = seg(d); fr = f0 + (f1 - f0) * np.minimum(1, x / max(0.1, d * 0.6))
        ph = 2 * np.pi * np.cumsum(fr) / sr
        add(t0, g * (2 * ((ph / (2 * np.pi)) % 1) - 1) * np.minimum(1, x / 0.1) * np.minimum(1, (d - x) / 0.2))
    def trueno(t0, g=0.5):
        x = seg(2.2); add(t0, g * low[:len(x)] * np.exp(-x * 1.6) * (1 + 0.6 * np.sin(2 * np.pi * 3 * x)))
    musica(0, S_[8])
    x = seg(1.2); add(S_[1] + 0.1, 0.12 * np.sin(2 * np.pi * (200 + 600 * x) * x) * np.sin(np.pi * x / 1.2))   # portal
    x = seg(0.5); add(S_[1] + 1.3, 0.5 * np.exp(-x * 9) * np.sin(2 * np.pi * (60 + 40 * np.exp(-x * 20)) * x))   # aterrizaje
    motor(S_[2] + 0.2, 0.8, 0.06, 60, 140)   # Tony acelera en vacío
    x = seg(0.5); add(S_[4] + 0.1, 0.1 * np.sin(2 * np.pi * (700 + 300 * np.sin(2 * np.pi * 12 * x)) * x) * np.exp(-x * 4))   # abuela enojada
    for j in range(3): x = seg(0.25); add(S_[6] + 0.05 + j * 0.15, 0.12 * np.sin(2 * np.pi * (660 if j < 2 else 990) * x) * np.exp(-x * 8))   # semáforo
    motor(S_[6] + 0.4, DURS[6] + DURS[7] - 0.4, 0.09, 80, 220)
    x = seg(1.2); add(S_[7] + 0.1, 0.1 * wh[:len(x)] * np.exp(-x * 3))   # pasa zumbando
    # lluvia S8..S15
    x = seg(S_[15] - S_[8]); add(S_[8], 0.06 * rain[:len(x)] * np.minimum(1, x / 1.0) * np.minimum(1, (S_[15] - S_[8] - x) / 1.0))
    trueno(S_[8] + 1.3, 0.45); trueno(S_[11] + 0.1, 0.35)
    motor(S_[8], DURS[8], 0.05, 150, 150)
    x = seg(DURS[10]); add(S_[10], 0.07 * np.sin(2 * np.pi * (90 + 60 * x / DURS[10]) * x) * (x / DURS[10]))   # tensión
    x = seg(DURS[11]); add(S_[11], 0.12 * np.sin(2 * np.pi * (1200 + 300 * np.sin(2 * np.pi * 6 * x)) * x) * np.minimum(1, x / 0.1) * np.exp(-x * 0.6))   # derrape
    x = seg(1.4); add(S_[12] + tl(12, 0.75), 0.14 * np.exp(-x * 1.2) * (np.sin(2 * np.pi * 523 * x) + np.sin(2 * np.pi * 659 * x) + np.sin(2 * np.pi * 784 * x)) / 3)   # ¡pegada!
    musica(S_[13], TOTAL, 0.8, 0.14, [67, 71, 74, 71, 72, 76, 74, 71, 69, 72, 76, 72, 74, 71, 67, 71])
    x = seg(2.0); add(S_[15] + 0.2, 0.12 * bp(300, 3000)[:len(x)] * np.sin(np.pi * x / 2.0))   # público
    x = seg(1.0); add(S_[15] + 1.0, 0.12 * np.exp(-x * 2) * (np.sin(2 * np.pi * 784 * x) + np.sin(2 * np.pi * 988 * x) + np.sin(2 * np.pi * 1175 * x)) / 3)   # trofeo
    x = seg(0.6); add(S_[16] + 0.3, 0.25 * bp(200, 1500)[:len(x)] * np.exp(-x * 6))   # splash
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
    make_audio("audio.wav")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", "audio.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-tune", "animation", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    N = int(TOTAL * FPS)
    for k in range(N):
        p.stdin.write(frame(k / FPS).convert("RGB").tobytes())
        if k % 300 == 0: print(f"{k}/{N}", flush=True)
    p.stdin.close(); p.wait(); print("listo", OUT, TOTAL)
