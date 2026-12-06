#!/usr/bin/env python3
"""¿Por qué las aceras tienen LÍNEAS? (formato "¿Por qué…?" de días pares, 2026-12-06 08:00)
Estilo vector + cómic (motor/vc.py v2). Nico con traje de OBRERO (casco blanco con banda turquesa, cinturón turquesa).
Rival: Don Liso (plaza de cemento lisa como espejo). Jefa: Doña Tortuga (inspectora de obras).
Dato: el concreto se encoge al secarse (contracción por secado) y se agrieta; las juntas de control se cortan a 1/4 del
grosor y a no más de 30 veces el grosor (PCA, "Q&A: Preventing Cracks in Concrete Slabs", JLC)."""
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
SPKN = {"L": ("DON LISO", (200, 150, 30)), "T": ("DOÑA TORTUGA", (70, 150, 80)), "N": ("NICO", (40, 186, 204))}
DURS = [len(v) / SR + LEAD + 0.15 for v in VOZ]
DURS[0] += 0.4; DURS[1] += 1.0; DURS[10] += 0.5; DURS[16] += 0.6; DURS[17] += 0.6
CHUNKS = [
    [("¿Por qué", []), ("las aceras", ["aceras"]), ("tienen estas", []), ("LÍNEAS…", ["LÍNEAS…"]), ("si el cemento", []), ("podría quedar", []), ("perfectamente liso?", ["liso?"])],
    [("Nico cruza", []), ("el portal…", ["portal…"]), ("y aterriza", []), ("en un pueblo", ["pueblo"]), ("que va a estrenar", []), ("su plaza nueva", ["plaza"])],
    [("¡Mi plaza", []), ("será un espejo!", ["espejo!"]), ("Ni una raya,", ["raya,"]), ("ni una grieta.", ["grieta."]), ("¡Perfección", ["¡Perfección"]), ("total!", [])],
    [("Uno.", ["Uno."]), ("Nico hace", []), ("algo rarísimo:", ["rarísimo:"]), ("corta líneas", ["líneas"]), ("en su cemento", []), ("fresco…", ["fresco…"]), ("cada tres metros", ["tres"])],
    [("¡Muchacho!", []), ("¡Estás rayando", ["rayando"]), ("el cemento nuevo!", []), ("¡Eso es", []), ("vandalismo!", ["vandalismo!"])],
    [("Tranquila,", []), ("inspectora.", ["inspectora."]), ("Le estoy diciendo", []), ("al cemento", ["cemento"]), ("dónde romperse", ["romperse"])],
    [("El día", []), ("del estreno,", ["estreno,"]), ("la plaza", []), ("de Don Liso", ["Liso"]), ("brilla como", []), ("un espejo…", ["espejo…"]), ("y todo el pueblo", []), ("se va a patinar", ["patinar"])],
    [("¡Disfruta", []), ("tus rayitas,", ["rayitas,"]), ("Nico!", []), ("¡Ja, ja!", ["¡Ja,", "ja!"])],
    [("Dos.", ["Dos."]), ("El cemento", []), ("esconde", []), ("un secreto:", ["secreto:"]), ("está lleno", []), ("de agua…", ["agua…"]), ("y al secarse,", ["secarse,"]), ("se encoge", ["encoge"])],
    [("Una plancha", []), ("gigante", ["gigante"]), ("que se encoge", ["encoge"]), ("se jala", ["jala"]), ("a sí misma…", []), ("hasta que", []), ("algo tiene", []), ("que ceder", ["ceder"])],
    [("¡CRAC!", ["¡CRAC!"]), ("Grietas", ["Grietas"]), ("por todas partes,", []), ("en zigzag…", ["zigzag…"]), ("¡justo por", []), ("la mitad", ["mitad"]), ("de la plaza!", [])],
    [("¡Mi espejo!", ["espejo!"]), ("¡Parece un", []), ("rompecabezas!", ["rompecabezas!"])],
    [("Tres.", ["Tres."]), ("En la plaza", []), ("de Nico", ["Nico"]), ("el cemento", []), ("también se encogió…", ["encogió…"]), ("pero se rompió", ["rompió"]), ("justo debajo", ["debajo"]), ("de las líneas,", ["líneas,"]), ("donde nadie", []), ("lo ve", [])],
    [("¡Las líneas", ["líneas"]), ("son grietas…", ["grietas…"]), ("con permiso!", ["permiso!"])],
    [("Y es una", []), ("regla real:", ["real:"]), ("se cortan", []), ("a un cuarto", ["cuarto"]), ("del grosor…", ["grosor…"]), ("y nunca más", []), ("separadas que", []), ("30 veces", ["30"]), ("ese grosor", [])],
    [("Muchacho,", []), ("retiro lo", []), ("de vandalismo…", ["vandalismo…"]), ("¡Con razón", []), ("mi caparazón", ["caparazón"]), ("también", []), ("tiene rayas!", ["rayas!"])],
    [("¿Y Don Liso?", ["Liso?"]), ("Ahora vende", []), ("su plaza…", ["plaza…"]), ("como rompecabezas", ["rompecabezas"]), ("gigante", [])],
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


# ------------------------------------------------------------ paleta / escenario: pueblo con plaza de cemento
PAS = [(220, 80, 80), (80, 120, 210), (240, 180, 60), (120, 180, 100), (180, 100, 200)]
GOLD = (246, 200, 60)
CEM = (200, 196, 188); CEM_D = (150, 146, 140); CEM_W = (150, 150, 152); CEM_L = (236, 234, 228)
LISO_C = (250, 246, 236); LISO_D = (200, 150, 30)
TORT = (110, 176, 90); TORT_D = (76, 132, 64); CAPA = (150, 110, 60); CAPA_D = (110, 78, 42); BELLY = (236, 220, 150)
FACH = [(236, 150, 120), (250, 214, 130), (150, 196, 210), (230, 170, 190), (180, 210, 150), (240, 230, 200)]

def nube(dr, x, y, s, c):
    for j, (dx, dy, r) in enumerate([(-90, 10, 70), (0, -20, 95), (95, 5, 72), (40, 30, 80), (-40, 30, 70)]):
        dr.ell(x + dx * s, y + dy * s, r * s * 1.3, r * s * 0.8, c, nolin=True)

def pueblo(dr, t, hor=1100):
    """Cielo de mañana + fila de casas coloridas del pueblo con toldos y ventanas."""
    cielo_degradado(dr, -1400, hor, (100, 170, 226), (252, 222, 170), bandas=10)
    dr.ell(860, hor - 520, 100, 100, (255, 236, 150), nolin=True)
    for k in range(5):
        x = 1700 - ((k * 600 + t * 25) % 3000)
        nube(dr, x, 160 + (k % 3) * 150, 0.8 + 0.2 * (k % 2), (255, 250, 244))
    colinas_capas(dr, hor - 260, [(170, 190, 210), (140, 176, 150)], seed=5, amp=60)
    x = -900; k = 0
    while x < 2000:
        w = 300 + (k * 53) % 120; h = 380 + (k * 97) % 220
        c = FACH[k % len(FACH)]
        dr.rrect(x, hor - h, x + w, hor + 20, 6, c, shade=True)
        dr.poly([(x - 20, hor - h), (x + w + 20, hor - h), (x + w - 30, hor - h - 90), (x + 30, hor - h - 90)], (176, 84, 64))
        for r in range(2):
            for cc in range(2):
                wx = x + w * (0.22 + cc * 0.42); wy = hor - h + 70 + r * 130
                if wy < hor - 120:
                    dr.rrect(wx, wy, wx + w * 0.22, wy + 90, 6, (120, 170, 210))
                    dr.line([(wx + w * 0.11, wy), (wx + w * 0.11, wy + 90)], (250, 250, 250), 4, nolin=True)
        aw = PAS[k % 5]
        for j in range(5):   # toldo de rayas
            dr.poly([(x + 20 + j * (w - 40) / 5, hor - 170), (x + 20 + (j + 1) * (w - 40) / 5, hor - 170), (x + 20 + (j + 1) * (w - 40) / 5, hor - 120), (x + 20 + j * (w - 40) / 5, hor - 120)], aw if j % 2 == 0 else (250, 250, 246))
        dr.rrect(x + w * 0.4, hor - 110, x + w * 0.6, hor + 20, 4, (110, 70, 50))
        x += w + 20; k += 1

def fz(z, hor, base=1950): return hor + (base - hor) / z
def fx(X, z, cx=540): return cx + X / z

def plaza(dr, t, hor=1100, tipo="lisa", crack=0.0, brillo=1.0, wet=0.0, juntas=1.0, cx=540, base=1950, seed=4, corte=1.0):
    """Piso de la plaza en perspectiva. tipo 'lisa' (Don Liso, espejo) o 'lineas' (Nico, juntas cada 3 m).
    crack 0..1 = grietas en zigzag que crecen; juntas = cuánto de las juntas está cortado (0..1); corte = progreso del corte actual."""
    col = mix(CEM, CEM_W, wet) if tipo == "lineas" else mix(LISO_C, CEM, 0.35)
    dr.poly([(-2000, hor), (3000, hor), (3000, 3000), (-2000, 3000)], col, nolin=True)
    dr.line([(-2000, hor), (3000, hor)], mix(col, INK, 0.5), 6)
    zs = [1.0, 1.35, 1.85, 2.6, 3.7, 5.4, 8.0]
    if tipo == "lisa":
        for k in range(4):   # reflejos de espejo
            ph = (t * 0.25 + k * 0.25) % 1
            x0 = lerp(-600, 1700, ph)
            dr.poly([(x0, hor + 30), (x0 + 120, hor + 30), (x0 + 420, 2400), (x0 + 160, 2400)], mix(col, (255, 255, 255), 0.55 * brillo), nolin=True)
        for k in range(len(zs)):   # reflejo de las casas
            pass
    else:
        n_done = juntas * len(zs)
        for k, z in enumerate(zs):
            if k + 1 <= n_done or (k < n_done):
                y = fz(z, hor, base)
                L = 1.0 if k + 1 <= n_done else (n_done - k)
                dr.line([(-2000, y), (lerp(-2000, 3000, L), y)], mix(col, INK, 0.45), max(3, 12 / z))
                dr.line([(-2000, y + 3 / z + 2), (lerp(-2000, 3000, L), y + 3 / z + 2)], mix(col, (255, 255, 255), 0.3), max(2, 4 / z), nolin=True)
        if juntas >= 1:
            for X in range(-3000, 3600, 600):
                dr.line([(fx(X, 1.0, cx), fz(1.0, hor, base) + 600), (fx(X, 40, cx), fz(40, hor, base))], mix(col, INK, 0.45), 6)
    if crack > 0:
        rng = np.random.default_rng(seed)
        for c in range(7):
            X = rng.uniform(-900, 900); z = rng.uniform(0.95, 2.6)
            pts = [(fx(X, z, cx), fz(z, hor, base))]
            n = 14; d = rng.choice([-1, 1])
            for j in range(n):
                if j / n > crack: break
                X += rng.uniform(60, 180) * d; z *= rng.uniform(0.9, 1.12); z = min(max(z, 0.9), 4)
                pts.append((fx(X, z, cx) + rng.uniform(-30, 30) / z, fz(z, hor, base) + rng.uniform(-30, 30) / z))
            if len(pts) > 1:
                dr.line(pts, INK, 10)
                dr.line([(p[0] + 4, p[1] + 5) for p in pts], mix(col, (255, 255, 255), 0.5), 3, nolin=True)

@personaje
def liso(dr, x, y, s, t, mouth=0.0, expr="smug", arm_r=30, arm_l=30, look=(0, 0), lentes=False):
    """Don Liso: constructor presumido, traje blanco con solapas doradas, copete negro engominado con brillo, cadena de oro. Alto ≈ 1050*s."""
    S = lambda v: v * s
    bob = S(6) * math.sin(t * 2.4)
    skin = (232, 186, 150)
    for sx in (-1, 1):
        dr.rrect(x + sx * S(46) - S(30), y - S(390), x + sx * S(46) + S(30), y - S(30), S(12), (240, 236, 226))
        dr.ell(x + sx * S(60), y - S(22), S(58), S(24), (150, 90, 40))
    dr.poly([(x - S(160), y - S(770) + bob), (x + S(160), y - S(770) + bob), (x + S(175), y - S(330)), (x - S(175), y - S(330))], LISO_C, shade=True)
    dr.poly([(x - S(55), y - S(770) + bob), (x + S(55), y - S(770) + bob), (x, y - S(560))], (40, 40, 52))   # camisa negra
    for sx in (-1, 1): dr.poly([(x + sx * S(55), y - S(770) + bob), (x + sx * S(105), y - S(700) + bob), (x + sx * S(8), y - S(540))], GOLD)   # solapas doradas
    dr.line([(x - S(60), y - S(700) + bob), (x, y - S(610) + bob), (x + S(60), y - S(700) + bob)], GOLD, S(10))   # cadena
    dr.rrect(x - S(175), y - S(400), x + S(175), y - S(360), S(8), (40, 40, 52))   # cinturón
    dr.rrect(x - S(30), y - S(405), x + S(30), y - S(355), S(6), GOLD)
    for sx, ang in ((-1, arm_l), (1, arm_r)):
        shx, shy = x + sx * S(150), y - S(740) + bob
        a = math.radians(ang)
        ex, ey = shx + sx * math.sin(a) * S(160), shy + math.cos(a) * S(160)
        hx, hy = ex + sx * math.sin(a) * S(140), ey + math.cos(a) * S(140)
        dr.line([(shx, shy), (ex, ey), (hx, hy)], LISO_C, S(62))
        dr.ell(hx, hy, S(38), S(38), skin)
        dr.ell(hx + sx * S(10), hy - S(20), S(10), S(10), GOLD, nolin=True)   # anillo
    hx, hy = x, y - S(910) + bob
    dr.rrect(hx - S(46), hy + S(70), hx + S(46), hy + S(150), S(16), skin)
    dr.ell(hx, hy, S(128), S(140), skin, shade=True)
    dr.ell(hx, hy + S(108), S(92), S(50), skin)   # mentón grande
    for sx in (-1, 1): dr.ell(hx + sx * S(124), hy + S(6), S(22), S(32), skin)
    # copete engominado
    dr.poly([(hx - S(135), hy - S(30)), (hx - S(120), hy - S(130)), (hx - S(30), hy - S(205)), (hx + S(110), hy - S(200)), (hx + S(175), hy - S(150)), (hx + S(130), hy - S(90)), (hx + S(135), hy - S(30)), (hx + S(90), hy - S(95)), (hx - S(90), hy - S(95))], (30, 28, 40), shade=True)
    dr.poly([(hx - S(40), hy - S(185)), (hx + S(80), hy - S(185)), (hx + S(60), hy - S(165)), (hx - S(30), hy - S(165))], (150, 150, 190), nolin=True)   # brillo del gel
    tilt = {"smug": -10, "angry": 22, "shock": -28, "happy": -14}.get(expr, 0)
    for sx in (-1, 1):
        ex, ey = hx + sx * S(50), hy - S(14)
        if lentes:
            dr.rrect(ex - S(44), ey - S(26), ex + S(44), ey + S(26), S(16), (30, 30, 40))
            dr.line([(ex - S(30), ey - S(14)), (ex - S(10), ey - S(14))], (200, 200, 230), S(6), nolin=True)
        elif expr == "smug":
            dr.ell(ex, ey, S(24), S(14), (255, 255, 255)); dr.ell(ex + look[0] * S(6), ey + S(2), S(10), S(10), INK)
            dr.rrect(ex - S(26), ey - S(16), ex + S(26), ey - S(4), S(4), skin, nolin=True)
        else:
            r = 32 if expr == "shock" else 22
            dr.ell(ex, ey, S(r), S(r + 4), (255, 255, 255)); dr.ell(ex + look[0] * S(6), ey + look[1] * S(6), S(10), S(12), INK)
        dr.line([(ex - S(32), ey - S(46) + sx * S(tilt) * 0.5), (ex + S(32), ey - S(46) - sx * S(tilt) * 0.5)], (30, 28, 40), S(13))
    dr.ell(hx, hy + S(34), S(20), S(16), (214, 150, 120))
    dr.line([(hx - S(60), hy + S(66)), (hx - S(10), hy + S(58)), (hx + S(10), hy + S(58)), (hx + S(60), hy + S(66))], (30, 28, 40), S(10))   # bigotito
    mo = clamp(mouth) if expr != "shock" else max(clamp(mouth), 0.6)
    if mo > 0.06 or expr in ("shock", "happy"):
        dr.chord(hx, hy + S(96), S(48), S(18 + 40 * max(mo, 0.4)), 0, 180, (100, 24, 34))
        dr.rrect(hx - S(36), hy + S(94), hx + S(36), hy + S(108), S(4), (255, 255, 255), nolin=True)
        dr.ell(hx + S(30), hy + S(100), S(7), S(7), GOLD, nolin=True)   # diente de oro
    else:
        dr.line([(hx - S(40), hy + S(98)), (hx + S(30), hy + S(92)), (hx + S(44), hy + S(84))], (100, 24, 34), S(8))
    return dict(head=(hx, hy))

@personaje
def tortuga(dr, x, y, s, t, mouth=0.0, expr="angry", look=(0, 0), giro=0.0, arm_r=40, arm_l=30, tabla=True):
    """Doña Tortuga: inspectora de obras, tortuga de pie con caparazón (con rayas), lentes redondos, casco amarillo y tabla.
    giro 0 = de frente, 1 = de espaldas mostrando el caparazón. Alto ≈ 800*s."""
    S = lambda v: v * s
    bob = S(4) * math.sin(t * 1.8)
    for sx in (-1, 1):
        dr.rrect(x + sx * S(70) - S(40), y - S(170), x + sx * S(70) + S(40), y - S(10), S(30), TORT)
        dr.ell(x + sx * S(74), y - S(14), S(52), S(22), TORT_D)
    # caparazón (detrás, se asoma a los lados y arriba)
    cw = S(240) * (1 - 0.15 * giro)
    dr.ell(x, y - S(390) + bob, cw, S(260), CAPA, shade=True)
    def escudos(a):
        if a < 0.05: return
        for k in range(6):
            ang = k * math.pi / 3 + 0.3
            dr.line([(x + math.cos(ang) * cw * 0.35, y - S(390) + bob + math.sin(ang) * S(90)), (x + math.cos(ang) * cw * 0.95, y - S(390) + bob + math.sin(ang) * S(250))], CAPA_D, S(12))
        pts = [(x + math.cos(k * math.pi / 3 + 0.3) * cw * 0.35, y - S(390) + bob + math.sin(k * math.pi / 3 + 0.3) * S(90)) for k in range(6)]
        dr.poly(pts, mix(CAPA, (255, 230, 160), 0.2))
    if giro > 0.5:
        escudos(1)
        hx, hy = x, y - S(640) + bob
        dr.ell(hx, hy, S(110), S(100), TORT, shade=True)
        dr.chord(hx, hy - S(40), S(150), S(90), 180, 360, (250, 210, 40))
        dr.rrect(hx - S(160), hy - S(46), hx + S(160), hy - S(26), S(8), (250, 210, 40))
        return dict(head=(hx, hy))
    escudos(0.0)
    # panza (plastrón) con rayas
    dr.ell(x, y - S(380) + bob, S(175), S(230), BELLY, shade=True)
    for k in range(3): dr.line([(x - S(150), y - S(470) + S(k * 90) + bob), (x + S(150), y - S(470) + S(k * 90) + bob)], (200, 180, 110), S(8))
    dr.line([(x, y - S(600) + bob), (x, y - S(160) + bob)], (200, 180, 110), S(8))
    # brazos
    for sx, ang in ((-1, arm_l), (1, arm_r)):
        shx, shy = x + sx * S(150), y - S(520) + bob
        a = math.radians(ang)
        hx_, hy_ = shx + sx * math.sin(a) * S(220), shy + math.cos(a) * S(220)
        dr.line([(shx, shy), (hx_, hy_)], TORT, S(54))
        dr.ell(hx_, hy_, S(34), S(34), TORT)
        if tabla and sx == -1:
            dr.rrect(hx_ - S(80), hy_ - S(130), hx_ + S(40), hy_ + S(30), S(8), (190, 140, 90))
            dr.rrect(hx_ - S(66), hy_ - S(110), hx_ + S(26), hy_ + S(16), S(4), (250, 250, 246))
            for j in range(4): dr.line([(hx_ - S(54), hy_ - S(90) + S(j * 26)), (hx_ + S(14), hy_ - S(90) + S(j * 26))], (120, 120, 140), S(5), nolin=True)
    # cabeza
    hx, hy = x, y - S(680) + bob
    dr.rrect(hx - S(50), hy + S(40), hx + S(50), hy + S(130), S(24), TORT)
    dr.ell(hx, hy, S(118), S(106), TORT, shade=True)
    for k in range(3): dr.line([(hx - S(40) + S(k * 30), hy + S(96)), (hx - S(30) + S(k * 30), hy + S(116))], TORT_D, S(5), nolin=True)   # arrugas
    tilt = {"angry": 26, "happy": -12, "shock": -22}.get(expr, 0)
    for sx in (-1, 1):
        ex, ey = hx + sx * S(46), hy - S(4)
        r = 30 if expr == "shock" else 24
        dr.ell(ex, ey, S(r), S(r + 2), (255, 255, 255)); dr.ell(ex + look[0] * S(6), ey + look[1] * S(6), S(11), S(13), INK)
        X, Y0 = dr.cam.p(ex, ey); rr = dr.cam.s(S(44))
        dr.d.ellipse([X - rr, Y0 - rr, X + rr, Y0 + rr], outline=(40, 40, 50), width=max(3, int(dr.cam.s(S(9)))))
        dr.line([(ex - S(34), ey - S(52) + sx * S(tilt) * 0.5), (ex + S(34), ey - S(52) - sx * S(tilt) * 0.5)], TORT_D, S(12))
    dr.line([(hx - S(6), hy - S(4)), (hx + S(6), hy - S(4))], (40, 40, 50), S(8), nolin=True)
    mo = clamp(mouth) if expr != "shock" else max(clamp(mouth), 0.6)
    if mo > 0.06 or expr == "happy":
        dr.chord(hx, hy + S(52), S(44), S(12 + 36 * max(mo, 0.3)), 0, 180, (100, 30, 40))
    else:
        dr.line([(hx - S(36), hy + S(58) + (S(8) if expr == "angry" else 0)), (hx, hy + S(52)), (hx + S(36), hy + S(58) + (S(8) if expr == "angry" else 0))], (60, 40, 40), S(8))
    dr.chord(hx, hy - S(46), S(140), S(92), 180, 360, (250, 210, 40))   # casco
    dr.rrect(hx - S(160), hy - S(52), hx + S(160), hy - S(30), S(8), (250, 210, 40))
    dr.rrect(hx - S(14), hy - S(140), hx + S(14), hy - S(52), S(6), (230, 180, 30), nolin=True)
    return dict(head=(hx, hy))

def gota(d, x, y, r, col=(110, 180, 240)):
    d.polygon([(x, y - r * 1.8), (x - r * 0.9, y), (x + r * 0.9, y)], fill=col)
    d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=INK, width=4)
    d.line([(x, y - r * 1.8), (x - r * 0.9, y - r * 0.2)], fill=INK, width=4); d.line([(x, y - r * 1.8), (x + r * 0.9, y - r * 0.2)], fill=INK, width=4)

def losa(d, cx, cy, w, h, enc=0.0, ranura=False, grieta=0.0, col=CEM):
    """Corte de una losa de cemento (diagrama). enc = cuánto se encoge; ranura = junta cortada arriba en el centro."""
    w2 = w * (1 - 0.06 * enc)
    x0, x1, y0, y1 = cx - w2 / 2, cx + w2 / 2, cy - h / 2, cy + h / 2
    d.rectangle([x0, y0, x1, y1], fill=col, outline=INK, width=8)
    rng = np.random.default_rng(3)
    for k in range(40):   # piedritas
        px, py = rng.uniform(x0 + 20, x1 - 20), rng.uniform(y0 + 20, y1 - 20); r = rng.uniform(5, 12)
        d.ellipse([px - r, py - r, px + r, py + r], fill=mix(col, (120, 110, 100), 0.5))
    rd = h / 4
    if ranura:
        d.polygon([(cx - 14, y0), (cx + 14, y0), (cx + 6, y0 + rd), (cx - 6, y0 + rd)], fill=(40, 40, 50))
    if grieta > 0:
        if ranura:
            pts = [(cx, y0 + rd)]; yy = y0 + rd
            while yy < y0 + rd + (y1 - y0 - rd) * grieta:
                yy += 26; pts.append((cx + (10 if len(pts) % 2 else -10), yy))
        else:
            pts = [(cx - w2 * 0.18, y0)]; yy = y0
            while yy < y0 + (y1 - y0) * grieta:
                yy += 30; pts.append((cx - w2 * 0.18 + (26 if len(pts) % 2 else -18) + yy * 0.05, yy))
        d.line(pts, fill=INK, width=10)
    return x0, x1, y0, y1

# ------------------------------------------------------------ planos
SHOTS = []
def shot(fn): SHOTS.append(fn); return fn
def tl(k, frac): return LEAD + len(VOZ[k]) / SR * frac
def D_(cam, bg=(0, 0, 0)): return D(cam, bg)

@shot
def s01(t, D, T):    # gancho: acera con líneas vs cemento liso agrietado
    u = ease(t / D)
    cam = Cam(540, 1000, lerp(1.0, 1.08, u))
    dr = D_(cam); pueblo(dr, t, hor=760)
    plaza(dr, t, 760, "lineas", juntas=1.0, base=1700)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    burst(img, "¿POR QUÉ?", 540, 330, 150, t - 0.1, ang=-6)
    if t > tl(0, 0.3):
        k = eob((t - tl(0, 0.3)) / 0.3)
        for (y, w) in ((fz(1.35, 760, 1700), 18), (fz(1.85, 760, 1700), 14)):
            X, Y = cam.p(540, y)
            d.line([(60, Y), (1020, Y)], fill=(255, 60, 60), width=int(w * k) + 1)
        X, Y = cam.p(540, 1300)
        d.text((540, Y + 120), "¿LÍNEAS?", font=font(110 * k + 1), fill=(255, 230, 60), anchor="mm", stroke_width=12, stroke_fill=INK)
    return img, 0

@shot
def s02(t, D, T):    # portal → Nico obrero aterriza en el pueblo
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
    dr = D_(cam); pueblo(dr, t, hor=1150)
    plaza(dr, t, 1150, "lineas", juntas=0.0, wet=1.0)
    for k in range(3):   # conos de obra
        cx_ = 120 + k * 420; dr.poly([(cx_ - 40, 1300), (cx_ + 40, 1300), (cx_, 1180)], (250, 130, 40)); dr.rrect(cx_ - 50, 1296, cx_ + 50, 1312, 4, (250, 130, 40))
        dr.rrect(cx_ - 26, 1236, cx_ + 26, 1254, 2, (250, 250, 250), nolin=True)
    land = clamp(tt / 0.35)
    sq = 1 - 0.3 * math.exp(-tt * 7) * math.cos(tt * 20) if land >= 1 else 1.15
    nico(dr, 560, lerp(900, 1560, land ** 2), 0.68, t, traje="obrero", arms=(140, 140) if land < 1 else (150, 20), elbows=(0, 10), expr="shock" if tt < 0.9 else "happy", squash=sq)
    f = tinta(dr)
    if tt < 0.2: f += 255 * (1 - tt / 0.2)
    img = acabado(f, T)
    if tt > 0.4: cartel(img, tt - 0.4, "PUEBLO HIPOTÉTICO", "ESTRENO: MAÑANA", y=280, c2=(200, 110, 40))
    return img, 0

@shot
def s03(t, D, T):    # Don Liso presume su plaza lisa como espejo
    u = ease(t / D)
    cam = Cam(lerp(560, 520, u), 1150, lerp(1.0, 1.08, u))
    dr = D_(cam); pueblo(dr, t, hor=1050)
    plaza(dr, t, 1050, "lisa", brillo=1.0)
    liso(dr, 600, 1960, 0.95, t, mouth=boca(2, t), expr="smug", arm_r=150 + 10 * math.sin(t * 6), arm_l=40)
    f = tinta(dr); img = acabado(f, T)
    for k in range(3):   # destellos
        ph = (t * 1.3 + k * 0.33) % 1; d = ImageDraw.Draw(img)
        x, y = 160 + k * 360, 1350 + (k % 2) * 120; r = 40 * math.sin(math.pi * ph)
        d.polygon([(x, y - r), (x + r * 0.25, y), (x, y + r), (x - r * 0.25, y)], fill=(255, 255, 255)); d.polygon([(x - r, y), (x, y - r * 0.25), (x + r, y), (x, y + r * 0.25)], fill=(255, 255, 255))
    nombre(img, t - 0.1, "DON LISO", "constructor de espejos", col=LISO_D)
    if t > tl(2, 0.7): burst(img, "¡PERFECCIÓN!", 540, 1440, 96, t - tl(2, 0.7), col=(255, 236, 140), ang=6)
    return img, 0

@shot
def s04(t, D, T):    # PASO 1: Nico corta líneas en el cemento fresco
    u = ease(t / D)
    cam = Cam(lerp(500, 600, u), 1150, 1.15)
    dr = D_(cam); pueblo(dr, t, hor=1050)
    prog = clamp((t - 0.4) / (D - 0.8))
    plaza(dr, t, 1050, "lineas", wet=1.0 - 0.3 * prog, juntas=prog)
    nx = lerp(260, 820, prog)
    nico(dr, nx, 1980, 0.86, t, traje="obrero", arms=(40, 60), elbows=(30, 20), expr="happy", look=(0.6, 0.6))
    xt = nx + 200
    dr.line([(xt - 60, 1500), (xt + 40, 1960)], (120, 90, 60), 18)   # mango de la herramienta
    dr.rrect(xt - 10, 1940, xt + 110, 1985, 6, (120, 126, 140))
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    tarjeta_paso(img, t, 1, "EL “ERROR”")
    if t > tl(3, 0.75):
        k = eob((t - tl(3, 0.75)) / 0.3)
        y1, y2 = cam.p(0, fz(1.0, 1050))[1], cam.p(0, fz(1.35, 1050))[1]
        flecha(d, 980, y2 + 10, 980, y1 - 10, (255, 230, 60), 14); flecha(d, 980, y1 - 10, 980, y2 + 10, (255, 230, 60), 14)
        d.text((850, (y1 + y2) / 2), "3 m", font=font(80 * k + 1), fill=(255, 230, 60), anchor="mm", stroke_width=10, stroke_fill=INK)
    return img, 0

@shot
def s05(t, D, T):    # Doña Tortuga furiosa
    cam = Cam(540, 1150, lerp(1.25, 1.32, ease(t / D)))
    dr = D_(cam); pueblo(dr, t, hor=1100)
    plaza(dr, t, 1100, "lineas", wet=0.7, juntas=1.0)
    tortuga(dr, 540, 1830, 1.12, t, mouth=boca(4, t), expr="angry", arm_r=150 + 25 * math.sin(t * 9) if t < 2.5 else 60)
    f = tinta(dr); img = acabado(f, T)
    nombre(img, t - 0.15, "DOÑA TORTUGA", "inspectora de obras", y=300, col=(70, 150, 80))
    if t > tl(4, 0.6): burst(img, "¡VANDALISMO!", 540, 1440, 92, t - tl(4, 0.6), col=(255, 120, 100), ang=-5)
    return img, (3 * math.sin(t * 40) if tl(4, 0.6) < t < tl(4, 0.6) + 0.4 else 0)

@shot
def s06(t, D, T):    # Nico tranquilo: le dice al cemento dónde romperse
    cam = Cam(540, 1080, 1.6)
    dr = D_(cam); pueblo(dr, t, hor=1150)
    plaza(dr, t, 1150, "lineas", wet=0.6, juntas=1.0)
    mo = boca(5, t)
    nico(dr, 540, 1740, 0.74, t, traje="obrero", arms=(25, 125), elbows=(0, 60), expr="smug" if mo < 0.2 else "happy", mouth=mo, look=(-0.4, 0))
    f = tinta(dr); img = acabado(f, T)
    if t > tl(5, 0.55) + 0.05:   # globo: losa que se rompe justo en la línea
        k = max(0.12, eob((t - tl(5, 0.55)) / 0.3)); d = ImageDraw.Draw(img)
        x0, y0 = 600, 300
        d.rounded_rectangle([x0, y0, x0 + 400 * k + 1, y0 + 300 * k + 1], radius=24, fill=(252, 250, 244), outline=INK, width=8)
        if k > 0.9:
            losa(d, x0 + 200, y0 + 160, 300, 120, ranura=True, grieta=clamp((t - tl(5, 0.55) - 0.3) / 0.6))
            d.text((x0 + 200, y0 + 52), "¡AQUÍ!", font=font(44), fill=(220, 60, 60), anchor="mm")
    return img, 0

@shot
def s07(t, D, T):    # estreno: todos patinan en la plaza de Don Liso
    u = ease(t / D)
    cam = Cam(540, 1150, lerp(0.92, 0.98, u))
    dr = D_(cam); pueblo(dr, t, hor=1000)
    plaza(dr, t, 1000, "lisa", brillo=1.0)
    for k in range(10):
        x = -200 + ((k * 160 + t * (140 + 30 * (k % 3))) % 1500)
        yy = 1250 + (k % 4) * 150
        persona(dr, x, yy, 0.18 + 0.03 * (k % 4), t, PAS[k % 5], ph=k, run=True)
    liso(dr, 160, 1900, 0.5, t, expr="happy", arm_r=160, arm_l=150, lentes=True)
    f = tinta(dr); img = acabado(f, T)
    confeti(img, t, 0.6)
    if t > tl(6, 0.4):
        k = eob((t - tl(6, 0.4)) / 0.3); d = ImageDraw.Draw(img)
        d.rounded_rectangle([110, 300, 970, 470], radius=30, fill=(250, 246, 236), outline=INK, width=8)
        d.text((540, 385), "¡LISA COMO UN ESPEJO!", font=font(56 * k + 1), fill=LISO_D, anchor="mm")
        check(img, 930, 300, True, 0.7 * k + 0.01)
    return img, 0

@shot
def s08(t, D, T):    # Don Liso se burla
    cam = Cam(540, 1100, 1.5)
    dr = D_(cam); pueblo(dr, t, hor=1050)
    plaza(dr, t, 1050, "lisa")
    liso(dr, 540, 1900, 0.82, t, mouth=boca(7, t), expr="happy" if boca(7, t) > 0.1 else "smug", arm_r=160, arm_l=20, lentes=True)
    f = tinta(dr); img = acabado(f, T)
    burst(img, "¡JA, JA!", 280, 470, 110, t - 0.05, col=(255, 236, 140), ang=-8)
    return img, (2 * math.sin(t * 30) if t > tl(7, 0.6) else 0)

@shot
def s09(t, D, T):    # PASO 2: el cemento tiene agua y al secarse se encoge
    cam = Cam(540, 960, 1.0)
    dr = D_(cam); plano_azul(dr)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    d.ellipse([800, 230, 980, 410], fill=(255, 220, 90), outline=INK, width=8)
    enc = ease(clamp((t - tl(8, 0.72)) / 0.8))
    x0, x1, y0, y1 = losa(d, 540, 1000, 820, 260, enc=enc)
    d.text((540, 1210), "CEMENTO", font=font(70), fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=INK)
    if t > tl(8, 0.4):   # gotas que suben (se evapora)
        for k in range(6):
            ph = (t * 0.7 + k / 6) % 1
            gota(d, 220 + k * 130, lerp(860, 520, ph), 20 * (1 - 0.6 * ph))
        d.text((540, 470), "EL AGUA SE EVAPORA", font=font(56), fill=(180, 220, 255), anchor="mm", stroke_width=8, stroke_fill=INK)
    if enc > 0.05:
        flecha(d, 60, 1000, x0 - 20, 1000, (255, 120, 90), 20); flecha(d, 1020, 1000, x1 + 20, 1000, (255, 120, 90), 20)
        burst(img, "¡SE ENCOGE!", 540, 1400, 100, t - tl(8, 0.72), col=(255, 140, 100), ang=-5)
    tarjeta_paso(img, t, 2, "EL SECADO")
    return img, 0

@shot
def s10(t, D, T):    # la plancha gigante se jala a sí misma → tensión
    cam = Cam(540, 960, 1.0)
    dr = D_(cam); plano_azul(dr)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    ten = ease(clamp(t / (D * 0.85)))
    sh = 6 * ten * math.sin(t * 50)
    x0, x1, y0, y1 = losa(d, 540 + sh, 1150, 1000, 200, enc=ten * 0.6)
    d.text((540, 1330), "PLAZA ENTERA = UNA SOLA PLANCHA", font=font(44), fill=(255, 255, 255), anchor="mm", stroke_width=7, stroke_fill=INK)
    for j in range(3):   # flechas de jalón
        flecha(d, 540 - 120 - j * 110, 1150, 540 - 30 - j * 110, 1150, (255, 230, 60), 12)
        flecha(d, 540 + 120 + j * 110, 1150, 540 + 30 + j * 110, 1150, (255, 230, 60), 12)
    medidor(img, t, ten * 0.98, 540, 700, label="TENSIÓN")
    if ten > 0.85: burst(img, "¡ALGO VA A CEDER!", 540, 1500, 80, t - D * 0.85 * 0.9, col=(255, 120, 100), ang=-4)
    return img, 0

@shot
def s11(t, D, T):    # ¡CRAC! grietas en zigzag en la plaza de Don Liso
    cr = ease(clamp((t - 0.15) / 1.4))
    cam = Cam(540, 1150, 0.95)
    dr = D_(cam); pueblo(dr, t, hor=1000)
    plaza(dr, t, 1000, "lisa", crack=cr, brillo=1 - cr)
    for k in range(6):
        x = -100 + ((k * 230 + t * 60) % 1400); yy = 1300 + (k % 3) * 180
        persona(dr, x, yy, 0.2, t, PAS[k % 5], ph=k, dizzy=cr > 0.4, run=cr > 0.4)
    f = tinta(dr); img = acabado(f, T)
    burst(img, "¡CRAC!", 540, 480, 170, t - 0.1, col=(255, 160, 60), ang=-8)
    return img, (10 * math.sin(t * 40) * (1 - cr) if t > 0.1 else 0)

@shot
def s12(t, D, T):    # Don Liso: ¡mi espejo! parece un rompecabezas
    cam = Cam(540, 1100, 1.45)
    dr = D_(cam); pueblo(dr, t, hor=1050)
    plaza(dr, t, 1050, "lisa", crack=1.0, brillo=0.2)
    liso(dr, 540, 1900, 0.82, t, mouth=boca(11, t), expr="shock", arm_r=170, arm_l=170)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    for k in range(4):   # piezas de rompecabezas flotando
        x = 180 + k * 240; y = 520 + 40 * math.sin(t * 3 + k)
        d.rounded_rectangle([x - 50, y - 50, x + 50, y + 50], radius=10, fill=mix(LISO_C, CEM, 0.35), outline=INK, width=6)
        d.ellipse([x + 38, y - 18, x + 74, y + 18], fill=mix(LISO_C, CEM, 0.35), outline=INK, width=6)
    return img, 3 * math.sin(t * 35)

@shot
def s13(t, D, T):    # PASO 3: en la plaza de Nico la grieta queda escondida bajo la línea
    cam = Cam(540, 960, 1.0)
    dr = D_(cam); plano_azul(dr)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    gr = ease(clamp((t - tl(12, 0.45)) / 0.8))
    losa(d, 300, 1050, 440, 240, enc=gr * 0.4, ranura=True, grieta=gr)
    losa(d, 780, 1050, 440, 240, enc=gr * 0.4, ranura=True, grieta=gr)
    d.text((540, 1260), "LÍNEA = JUNTA", font=font(64), fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=INK)
    if gr > 0.2:
        for x in (300, 780):
            d.ellipse([x - 70, 840, x + 70, 980], outline=(255, 230, 60), width=10)
    tarjeta_paso(img, t, 3, "LAS LÍNEAS")
    if t > tl(12, 0.82):
        check(img, 880, 1440, True, 0.9)
        d.text((440, 1450), "¡NADIE LO VE!", font=font(72), fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=INK)
    return img, 0

@shot
def s14(t, D, T):    # Nico: ¡las líneas son grietas con permiso!
    cam = Cam(540, 1080, 1.55)
    dr = D_(cam); rayos_fondo(dr, 540, 900, t, (40, 150, 140), (60, 180, 166))
    nico(dr, 540, 1760, 0.74, t, traje="obrero", arms=(25, 170), elbows=(0, -10), expr="happy", mouth=boca(13, t), look=(0.3, -0.4))
    f = tinta(dr); img = acabado(f, T)
    burst(img, "¡CON PERMISO!", 540, 420, 100, t - 0.6, col=(255, 236, 120), ang=-5)
    return img, 0

@shot
def s15(t, D, T):    # dato: 1/4 del grosor y ≤ 30 veces el grosor
    cam = Cam(540, 960, 1.0)
    dr = D_(cam); plano_azul(dr)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    d.rounded_rectangle([90, 230, 990, 400], radius=20, fill=(250, 246, 236), outline=INK, width=8)
    d.text((540, 280), "REGLA REAL DE LOS", font=font(46), fill=(40, 120, 150), anchor="mm")
    d.text((540, 350), "EXPERTOS DEL CEMENTO", font=font(56), fill=INK, anchor="mm")
    x0, x1, y0, y1 = losa(d, 540, 820, 860, 200, ranura=True)
    k1 = eob((t - tl(14, 0.25)) / 0.3)
    if k1 > 0.05:
        d.line([(600, y0), (600, y0 + 50)], fill=(255, 230, 60), width=8); d.line([(1000, y0), (1000, y1)], fill=(255, 230, 60), width=8)
        d.text((540, 1010), "PROFUNDIDAD = ¼ DEL GROSOR", font=font(54 * k1 + 1), fill=(255, 230, 60), anchor="mm", stroke_width=8, stroke_fill=INK)
    k2 = eob((t - tl(14, 0.62)) / 0.3)
    if k2 > 0.05:
        d.rounded_rectangle([90, 1110, 990, 1380], radius=24, fill=(248, 231, 28), outline=INK, width=8)
        d.text((540, 1190), "SEPARACIÓN ≤ 30 × GROSOR", font=font(58 * k2 + 1), fill=INK, anchor="mm")
        d.text((540, 1300), "losa de 10 cm → línea cada 3 m", font=font(46 * k2 + 1), fill=(60, 60, 70), anchor="mm")
    return img, 0

@shot
def s16(t, D, T):    # Doña Tortuga se disculpa y muestra las rayas de su caparazón
    gir = ease(clamp((t - tl(15, 0.5)) / 0.3))
    cam = Cam(540, 1150, 1.05)
    dr = D_(cam); pueblo(dr, t, hor=1000)
    plaza(dr, t, 1000, "lineas", juntas=1.0)
    for k in range(5):
        x = -200 + ((k * 300 + t * 110) % 1500)
        persona(dr, x, 1150 + (k % 2) * 60, 0.14, t, PAS[k % 5], ph=k)
    tortuga(dr, 360, 1860, 0.8, t, mouth=boca(15, t), expr="happy" if t > tl(15, 0.45) else "shock", giro=gir, arm_r=40, arm_l=30, tabla=gir < 0.5)
    nico(dr, 820, 1860, 0.52, t, traje="obrero", arms=(160, 30), elbows=(0, 0), expr="happy_eyes")
    f = tinta(dr); img = acabado(f, T)
    if gir > 0.5: burst(img, "¡RAYAS!", 360, 700, 110, t - tl(15, 0.5) - 0.15, col=(200, 240, 140), ang=-6)
    confeti(img, t, 0.5)
    return img, 0

@shot
def s17(t, D, T):    # remate: Don Liso vende su plaza como rompecabezas gigante
    cam = Cam(540, 1150, 1.0)
    dr = D_(cam); pueblo(dr, t, hor=1000)
    plaza(dr, t, 1000, "lisa", crack=1.0, brillo=0.1)
    dr.rrect(620, 1150, 1040, 1700, 20, (240, 120, 80), shade=True)   # caja del rompecabezas
    dr.rrect(660, 1190, 1000, 1500, 12, mix(LISO_C, CEM, 0.35))
    for k in range(3): dr.line([(680 + k * 100, 1200), (720 + k * 110, 1490)], INK, 6)
    liso(dr, 330, 1900, 0.68, t, expr="happy", arm_r=120 + 10 * math.sin(t * 5), arm_l=30, mouth=0.4 * abs(math.sin(t * 8)))
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    X, Y = cam.p(830, 1600)
    d.text((X, Y), "10.000 PIEZAS", font=font(40), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=INK)
    cartel(img, t - 0.3, "ROMPECABEZAS LISO", "¡CON GRIETAS ORIGINALES!", y=300, c1=LISO_D, c2=(200, 80, 60))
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
    def musica(t0, t1, vol=1.0, e8=0.16, mel=None):   # marcha alegre de pueblo (bajo + xilófono + bombo)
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
    def crac(t0, g=0.4):
        x = seg(0.35); add(t0, g * hi[int(t0 * sr):int(t0 * sr) + len(x)] * np.exp(-x * 18)); add(t0, g * 0.8 * low[:len(x)] * np.exp(-x * 8))
    musica(0, S_[8])
    x = seg(1.2); add(S_[1] + 0.1, 0.12 * np.sin(2 * np.pi * (200 + 600 * x) * x) * np.sin(np.pi * x / 1.2))   # portal
    x = seg(0.5); add(S_[1] + 1.3, 0.5 * np.exp(-x * 9) * np.sin(2 * np.pi * (60 + 40 * np.exp(-x * 20)) * x))   # aterrizaje
    for j in range(5): x = seg(0.12); add(S_[2] + 0.6 + j * 0.5, 0.1 * np.sin(2 * np.pi * 2400 * x) * np.exp(-x * 40))   # destellos
    x = seg(DURS[3] - 0.8); add(S_[3] + 0.4, 0.05 * bp(300, 1200)[:len(x)] * (0.6 + 0.4 * np.sin(2 * np.pi * 6 * x)))   # raspado del corte
    x = seg(0.4); add(S_[4] + tl(4, 0.6), 0.25 * np.exp(-x * 10) * np.sin(2 * np.pi * 70 * x))   # golpe de tabla
    for j in range(3): x = seg(0.2); add(S_[6] + 0.2 + j * 0.18, 0.12 * np.sin(2 * np.pi * (523, 659, 784)[j] * x) * np.exp(-x * 8))   # fanfarria
    x = seg(DURS[6] - 1); add(S_[6] + 0.8, 0.06 * bp(300, 3000)[:len(x)] * np.sin(np.pi * x / (DURS[6] - 1)))   # gente patinando / aplausos
    x = seg(DURS[8] + DURS[9]); add(S_[8], 0.07 * np.sin(2 * np.pi * (70 + 70 * x / len(x) * sr) * x) * (x / x[-1]))   # tensión
    for j in range(6): x = seg(0.15); add(S_[8] + tl(8, 0.4) + j * 0.25, 0.08 * np.sin(2 * np.pi * (900 + 300 * j) * x) * np.exp(-x * 25))   # gotas
    tc = S_[10] + 0.15
    for j in range(6): crac(tc + j * 0.22 + 0.05 * (j % 2), 0.45 - 0.05 * j)
    x = seg(1.6); add(tc, 0.5 * low[:len(x)] * np.exp(-x * 2))
    crac(S_[11] + 0.1, 0.2)
    x = seg(0.8); add(S_[12] + tl(12, 0.45), 0.12 * hi[:len(x)] * np.exp(-x * 6))
    x = seg(1.4); add(S_[12] + tl(12, 0.82), 0.14 * np.exp(-x * 1.2) * (np.sin(2 * np.pi * 523 * x) + np.sin(2 * np.pi * 659 * x) + np.sin(2 * np.pi * 784 * x)) / 3)   # ¡nadie lo ve!
    musica(S_[13], TOTAL, 0.8, 0.14)
    x = seg(1.0); add(S_[15] + tl(15, 0.5), 0.12 * np.exp(-x * 2) * (np.sin(2 * np.pi * 784 * x) + np.sin(2 * np.pi * 988 * x) + np.sin(2 * np.pi * 1175 * x)) / 3)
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
