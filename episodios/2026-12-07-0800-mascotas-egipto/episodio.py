#!/usr/bin/env python3
"""¿Qué pasaría si abres una TIENDA DE MASCOTAS en el Antiguo Egipto? — 08:00 del 2026-12-07 (estilo vector + cómic, motor v2)."""
import math, os, sys, subprocess
import numpy as np
from PIL import Image, ImageDraw
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "motor"))
from vc import *
import vc as _vc
Lienzo = _vc.D

FPS = 30
OUT = sys.argv[1] if len(sys.argv) > 1 else "video_raw.mp4"
VOZ_DIR = os.path.join(HERE, "voz")
VOZ_F = sorted(f for f in os.listdir(VOZ_DIR) if f.endswith("_f.wav"))
VOZ = [wavfile.read(f"{VOZ_DIR}/{f}")[1].astype(np.float32) / 32768 for f in VOZ_F]
SR = 44100; LEAD = 0.1
DURS = [len(v) / SR + LEAD + 0.12 for v in VOZ]
DURS[0] += 0.3; DURS[5] += 0.5; DURS[10] += 0.8; DURS[11] += 0.3; DURS[12] += 0.7
STARTS = np.cumsum([0] + DURS).tolist(); TOTAL = STARTS[-1]
ENV = []
for v in VOZ:
    hop = SR // 60
    e = np.array([np.sqrt(np.mean(v[i:i + hop] ** 2)) for i in range(0, len(v), hop)])
    e = e / (np.percentile(e, 95) + 1e-6); ENV.append(np.convolve(e, np.ones(3) / 3, mode="same"))
def boca(k, t):
    i = int((t - LEAD) * 60)
    return float(np.clip(ENV[k][i] * 1.15 - 0.12, 0, 1)) if 0 <= i < len(ENV[k]) else 0.0


# quién habla en cada frase (etiqueta con el nombre junto al subtítulo)
QUIEN = ["", "", "N", "J", "N", "", "N", "", "", "", "N", "N", ""]
NOMBRE = {"N": ("NICO", TURQ), "J": ("SACERDOTE JAFRA", (170, 120, 40))}

CHUNKS = [
    [("¿Qué pasaría si", []), ("abres una tienda", []), ("de MASCOTAS", ["MASCOTAS"]), ("en el Antiguo EGIPTO?", ["EGIPTO?"])],
    [("Nico cruza el portal", ["portal"]), ("y cae al lado", []), ("de las PIRÁMIDES", ["PIRÁMIDES"])],
    [("¡Gatos en OFERTA!", ["OFERTA!"]), ("¡Llévese", []), ("DOS POR UNO!", ["DOS", "UNO!"])],
    [("¿¡Vendes GATOS!?", ["GATOS!?"]), ("¡Los gatos", []), ("son SAGRADOS!", ["SAGRADOS!"])],
    [("¿Sagrados?", ["¿Sagrados?"]), ("¡Si se pasan el día", []), ("DURMIENDO!", ["DURMIENDO!"])],
    [("Dato real:", ["real:"]), ("en Egipto,", []), ("cuando se moría", []), ("el GATO de la casa,", ["GATO"]), ("toda la familia", []), ("se afeitaba las CEJAS", ["CEJAS"])],
    [("¿Las CEJAS?", ["CEJAS?"]), ("Bueno…", []), ("cambio de PLAN", ["PLAN"])],
    [("Ahora los gatos", []), ("no se venden:", []), ("¡son los CLIENTES!", ["CLIENTES!"]), ("Cojines, pescado", ["pescado"]), ("y MASAJES", ["MASAJES"])],
    [("Todo Egipto", ["Egipto"]), ("hace fila con su gato…", []), ("hasta el FARAÓN", ["FARAÓN"])],
    [("Pero el gato", []), ("del faraón", ["faraón"]), ("se acuesta en la CAJA…", ["CAJA…"]), ("y se queda", []), ("con la TIENDA", ["TIENDA"])],
    [("¿Ahora trabajo", []), ("para un GATO?", ["GATO?"])],
    [("Bueno…", []), ("igual que", []), ("en mi CASA", ["CASA"])],
    [("¿Qué negocio llevo", ["negocio"]), ("a otra época?", ["época?"]), ("¡Coméntalo!", ["¡Coméntalo!"]), ("Nos vemos en otro", []), ("mundo hipotético", ["hipotético"])],
]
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
            if q in NOMBRE:
                nm, col = NOMBRE[q]; fn = font(40); wn = fn.getlength(nm) + 44
                d.rounded_rectangle([W / 2 - wn / 2, y - 130, W / 2 + wn / 2, y - 74], radius=18, fill=col, outline=INK, width=5)
                d.text((W / 2, y - 102), nm, font=fn, fill=(255, 255, 255), anchor="mm", stroke_width=4, stroke_fill=INK)
            return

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
    fz = font(size * k)
    lay = Image.new("RGBA", (int(fz.getlength(txt) + 140), int(size * k * 1.7)), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((70, 16), txt, font=fz, fill=col + (255,), stroke_width=int(15 * k), stroke_fill=INK)
    lay = lay.rotate(ang, resample=Image.BICUBIC, expand=True)
    img.paste(lay, (int(x - lay.width / 2), int(y - lay.height / 2)), lay)

def cartel(img, t, l1, l2, y=470):
    k = eob(t / 0.3); d = ImageDraw.Draw(img)
    d.rounded_rectangle([140, y, 940, y + 170], radius=30, fill=(236, 214, 160), outline=INK, width=8)
    d.text((540, y + 55), l1, font=font(70 * k + 1, F_SERIF), fill=(90, 50, 30), anchor="mm")
    d.text((540, y + 125), l2, font=font(48 * k + 1), fill=(200, 50, 40), anchor="mm")

def badge(img, T):
    d = ImageDraw.Draw(img); fz = font(36); txt = "¿QUÉ PASARÍA SI…?"
    d.rounded_rectangle([36, 110, 36 + fz.getlength(txt) + 44, 170], radius=16, fill=TURQ, outline=INK, width=5)
    d.text((58, 140), txt, font=fz, fill=(255, 255, 255), anchor="lm")

def tarjeta_nombre(img, t, nombre, sub, col=(200, 50, 50)):
    k = eob(t / 0.3)
    lay = Image.new("RGBA", (W, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    off = (1 - k) * -W
    d.polygon([(off, 80), (off + W, 20), (off + W, 300), (off, 360)], fill=col + (255,), outline=INK, width=10)
    d.text((off + 70, 120), nombre, font=font(92), fill=(255, 255, 255), stroke_width=8, stroke_fill=INK)
    d.text((off + 76, 236), sub, font=font(46), fill=(255, 222, 60), stroke_width=6, stroke_fill=INK)
    img.paste(lay, (0, 260), lay)

def ficha(img, t, txt, y, col=(255, 214, 10), fg=INK, size=72):
    k = eob(t / 0.3); d = ImageDraw.Draw(img)
    if k < 0.02: return
    d.rounded_rectangle([120, y, 960, y + 130], radius=30, fill=col, outline=INK, width=8)
    d.text((540, y + 65), txt, font=font(size * k + 1), fill=fg, anchor="mm")


# ------------------------------------------------------------ ANTIGUO EGIPTO
CIELO = ((70, 150, 225), (255, 214, 150))
ARENA, ARENA_D, ARENA_L = (232, 198, 132), (206, 166, 104), (246, 220, 166)
ORO = (236, 186, 60); LINO = (250, 248, 238); AZUL_E = (40, 70, 150)
MADERA, MADERA_D = (170, 112, 64), (130, 82, 46)

def piramide(dr, x, base, w):
    h = w * 0.62
    dr.poly([(x - w / 2, base), (x, base - h), (x + w * 0.12, base)], (240, 206, 132), nolin=True)
    dr.poly([(x + w * 0.12, base), (x, base - h), (x + w / 2, base)], (196, 148, 86), nolin=True)
    dr.poly([(x - w * 0.06, base - h * 0.9), (x, base - h), (x + w * 0.07, base - h * 0.9)], ORO, nolin=True)
    for k in range(1, 8):   # hileras de bloques
        yy = base - h * k / 8; half = w / 2 * (1 - k / 8)
        dr.line([(x - half, yy), (x + half, yy)], (214, 172, 104), max(2, w * 0.004), nolin=True)

def palmera(dr, x, y, s=1.0, t=0):
    S = lambda v: v * s
    pts = [(x + S(30) * math.sin(k / 6 * 1.2), y - S(k * 60)) for k in range(7)]
    for k in range(6):
        dr.poly([(pts[k][0] - S(20), pts[k][1]), (pts[k + 1][0] - S(17), pts[k + 1][1] + S(6)), (pts[k + 1][0] + S(17), pts[k + 1][1] + S(6)), (pts[k][0] + S(20), pts[k][1])], (150, 104, 60) if k % 2 else (128, 88, 50))
    tx, ty = pts[-1]
    for j in range(7):
        a = math.radians(-170 + j * 27) + math.sin(t * 1.4 + j) * 0.05
        ex, ey = tx + math.cos(a) * S(200), ty + math.sin(a) * S(90) + S(60)
        mx, my = tx + math.cos(a) * S(110), ty + math.sin(a) * S(60) - S(30)
        dr.poly([(tx, ty), (mx, my - S(22)), (ex, ey), (mx, my + S(18))], (70, 150, 80) if j % 2 else (96, 170, 90))
    for k in range(3): dr.ell(tx - S(20) + k * S(20), ty + S(16), S(16), S(16), (120, 70, 40))

def egipto(dr, t, gy=1350, pir=True, palmas=True):
    cielo_degradado(dr, -900, gy, CIELO[0], CIELO[1])
    dr.ell(880, 380, 120, 120, (255, 244, 200), nolin=True)
    colinas_capas(dr, gy - 260, [(236, 206, 170), (226, 190, 140), (214, 176, 120)], t, seed=3, amp=40)
    if pir:
        piramide(dr, 160, gy - 120, 900); piramide(dr, 820, gy - 140, 620); piramide(dr, -420, gy - 130, 480)
    if palmas:
        for xx, ss in ((-200, 1.0), (1260, 1.1), (1500, 0.9)): palmera(dr, xx, gy - 30, ss, t)
    dr.rrect(-900, gy - 60, 2000, 2800, 0, ARENA)
    for k in range(10):
        yy = gy + k * k * 10 + k * 46
        dr.chord(((k * 377) % 2400) - 600, yy, 260 + k * 30, 18 + k * 2, 180, 360, ARENA_L if k % 2 else ARENA_D)

def jaula(dr, x, y, s, t, col=(230, 150, 60), k=0):
    S = lambda v: v * s
    dr.rrect(x - S(120), y - S(200), x + S(120), y, S(10), (250, 236, 200))
    gato(dr, x, y - S(14), s * 0.5, t, k=k, col=col, sombra=False)
    for j in range(7): dr.line([(x - S(110) + j * S(36.6), y - S(196)), (x - S(110) + j * S(36.6), y - S(6))], (150, 110, 60), S(7), nolin=True)
    dr.rrect(x - S(130), y - S(220), x + S(130), y - S(196), S(8), MADERA_D)
    dr.rrect(x - S(130), y - S(8), x + S(130), y + S(14), S(6), MADERA_D)

def caja_reg(dr, x, y, s=1.0, t=0):
    S = lambda v: v * s
    dr.poly([(x - S(130), y), (x - S(110), y - S(120)), (x + S(110), y - S(120)), (x + S(130), y)], (150, 156, 170), shade=True)
    dr.rrect(x - S(90), y - S(200), x + S(70), y - S(120), S(10), (120, 126, 140))
    dr.rrect(x - S(70), y - S(186), x + S(50), y - S(140), S(6), (40, 60, 50))
    dr.text(x - S(10), y - S(163), "$ 2x1", S(30), (120, 255, 160), f=F_BLACK)
    for j in range(3):
        for i in range(4): dr.rrect(x - S(90) + i * S(46), y - S(100) + j * S(30), x - S(56) + i * S(46), y - S(78) + j * S(30), S(5), (240, 240, 244), nolin=True)

def tienda(dr, x, gy, s=1.0, t=0, spa=False):
    S = lambda v: v * s
    for sx in (-1, 1): dr.rrect(x + sx * S(420) - S(22), gy - S(1120), x + sx * S(420) + S(22), gy - S(480), 0, MADERA, shade=True)
    for k in range(8):   # toldo turquesa / lino
        x0 = x - S(480) + k * S(120)
        c = TURQ if k % 2 == 0 else LINO
        dr.poly([(x0, gy - S(1170)), (x0 + S(120), gy - S(1170)), (x0 + S(120), gy - S(1050)), (x0, gy - S(1050))], c)
        dr.chord(x0 + S(60), gy - S(1050), S(60), S(40), 0, 180, c)
    dr.rrect(x - S(340), gy - S(1330), x + S(340), gy - S(1190), S(16), (250, 236, 200))
    dr.text(x, gy - S(1262), "SPA GATUNO" if spa else "NICO PETS", S(78), AZUL_E, f=F_BLACK)
    for j in range(4):   # jeroglíficos decorativos (ojo, ankh, pájaro, líneas)
        hx = x - S(300) + j * S(200)
        dr.ell(hx, gy - S(1365), S(16), S(9), INK, nolin=True)
    dr.rrect(x - S(450), gy - S(500), x + S(450), gy, S(10), MADERA, shade=True)   # mostrador
    for k in range(8): dr.line([(x - S(450) + k * S(128), gy - S(500)), (x - S(450) + k * S(128), gy)], MADERA_D, S(8), nolin=True)
    if not spa:
        dr.rrect(x - S(240), gy - S(400), x + S(240), gy - S(290), S(12), LINO)
        dr.text(x, gy - S(345), "¡2 x 1!", S(56), (200, 50, 50), f=F_BLACK)

@personaje
def gato(dr, x, y, s, t, pose="sentado", col=(230, 150, 60), collar=False, corona=False, k=0, face=1, ojos=None, mouth=0.0):
    """Gato de caricatura. pose: sentado | dormido | acostado. (x, y) = base."""
    S = lambda v: v * s; F = lambda dx: x + face * S(dx)
    dk = tuple(int(c * 0.78) for c in col); lt = tuple(min(255, int(c * 1.12 + 20)) for c in col)
    sw = math.sin(t * 3 + k)
    if pose == "sentado":
        dr.line([(F(90), y - S(30)), (F(170), y - S(60)), (F(190 + sw * 20), y - S(170))], col, S(34))   # cola
        dr.ell(x, y - S(120), S(110), S(125), col, shade=True)
        dr.ell(x, y - S(90), S(60), S(70), lt, nolin=True)
        for sx in (-1, 1): dr.ell(x + sx * S(45), y - S(16), S(34), S(20), lt)
        hx, hy = x, y - S(290)
    else:
        dr.line([(F(-150), y - S(40)), (F(-230), y - S(30 + 20 * sw)), (F(-250), y - S(100))], col, S(32))
        dr.ell(x, y - S(80), S(170), S(85), col, shade=True)
        dr.ell(x + S(10) * face, y - S(60), S(90), S(40), lt, nolin=True)
        hx, hy = F(140), y - S(150) if pose == "acostado" else y - S(110)
    if collar: dr.chord(hx, hy + S(70), S(80), S(46), 0, 180, ORO)
    for sx in (-1, 1):   # orejas
        dr.poly([(hx + sx * S(30), hy - S(70)), (hx + sx * S(95), hy - S(150)), (hx + sx * S(100), hy - S(40))], col)
        dr.poly([(hx + sx * S(50), hy - S(80)), (hx + sx * S(88), hy - S(126)), (hx + sx * S(88), hy - S(60))], (240, 160, 170), nolin=True)
    dr.ell(hx, hy, S(110), S(92), col, shade=True)
    for j in range(3): dr.line([(hx - S(20) + j * S(20), hy - S(88)), (hx - S(16) + j * S(16), hy - S(55))], dk, S(10), nolin=True)   # rayas
    dr.ell(hx, hy + S(30), S(52), S(36), lt, nolin=True)
    o = ojos or ("cerrados" if pose == "dormido" else "abiertos")
    blink = (t + k * 0.9) % 3.3 < 0.12
    for sx in (-1, 1):
        ex, ey = hx + sx * S(42), hy - S(12)
        if o == "cerrados" or blink: dr.chord(ex, ey, S(22), S(14), 0, 180, INK)
        elif o == "flojos":
            dr.ell(ex, ey, S(24), S(22), (190, 220, 90)); dr.rrect(ex - S(26), ey - S(24), ex + S(26), ey, S(4), col, nolin=True); dr.ell(ex, ey + S(6), S(6), S(12), INK)
        else:
            dr.ell(ex, ey, S(26), S(28), (190, 220, 90)); dr.ell(ex, ey, S(8), S(22), INK); dr.ell(ex - S(6), ey - S(10), S(5), S(5), (255, 255, 255), nolin=True)
    dr.poly([(hx - S(12), hy + S(14)), (hx + S(12), hy + S(14)), (hx, hy + S(28))], (230, 110, 130))
    if mouth > 0.1: dr.ell(hx, hy + S(48), S(16), S(10 + 14 * mouth), (110, 30, 40))
    else:
        dr.chord(hx - S(14), hy + S(30), S(14), S(12), 0, 180, INK); dr.chord(hx + S(14), hy + S(30), S(14), S(12), 0, 180, INK)
        dr.chord(hx - S(14), hy + S(30), S(10), S(8), 0, 180, lt); dr.chord(hx + S(14), hy + S(30), S(10), S(8), 0, 180, lt)
    for sx in (-1, 1):
        for j in (-1, 1): dr.line([(hx + sx * S(50), hy + S(26) + j * S(8)), (hx + sx * S(130), hy + S(20) + j * S(22))], INK, S(3), nolin=True)
    if corona:
        dr.poly([(hx - S(60), hy - S(84)), (hx - S(66), hy - S(150)), (hx - S(30), hy - S(118)), (hx, hy - S(170)), (hx + S(30), hy - S(118)), (hx + S(66), hy - S(150)), (hx + S(60), hy - S(84))], ORO)
        dr.ell(hx, hy - S(110), S(14), S(14), TURQ)
    return dict(head=(hx, hy))

@personaje
def egipcio(dr, x, y, s, t, skin=(196, 140, 96), ropa=LINO, mujer=False, calvo=False, nemes=False, cejas=True, llora=False,
            expr="neutral", mouth=0.0, arms=(20, 20), look=(0, 0), k=0, pelo=(24, 20, 26), leopardo=False, baston=False):
    """Egipcio chibi (cabeza grande, ojos delineados con kohl). Sirve para sacerdote (calvo + leopardo) y faraón (nemes)."""
    S = lambda v: v * s; bob = S(5) * math.sin(t * 2.5 + k)
    skd = tuple(int(c * 0.82) for c in skin)
    for sx in (-1, 1):   # piernas + sandalias
        dr.line([(x + sx * S(40), y - S(200)), (x + sx * S(42), y - S(20))], skin, S(48))
        dr.ell(x + sx * S(50), y - S(10), S(44), S(16), (176, 130, 70))
    if mujer: dr.poly([(x - S(110), y - S(470) + bob), (x + S(110), y - S(470) + bob), (x + S(150), y - S(40)), (x - S(150), y - S(40))], ropa, shade=True)
    else:
        dr.poly([(x - S(100), y - S(470) + bob), (x + S(100), y - S(470) + bob), (x + S(96), y - S(260)), (x - S(96), y - S(260))], skin, shade=True)
        dr.poly([(x - S(104), y - S(280)), (x + S(104), y - S(280)), (x + S(130), y - S(150)), (x - S(130), y - S(150))], ropa)
        dr.rrect(x - S(106), y - S(300), x + S(106), y - S(270), S(6), ORO if nemes else (200, 170, 110))
    if leopardo:
        dr.poly([(x - S(100), y - S(460) + bob), (x - S(40), y - S(470) + bob), (x + S(110), y - S(220)), (x + S(40), y - S(200))], (232, 180, 90))
        for j in range(6): dr.ell(x - S(60) + j * S(28), y - S(420) + j * S(38) + bob, S(12), S(10), (110, 70, 30), nolin=True)
    for j, col in enumerate((ORO, TURQ, AZUL_E)):   # collar
        dr.chord(x, y - S(470) + bob, S(110 - j * 22), S(90 - j * 20), 0, 180, col)
    hands = []
    for sx, a in ((-1, arms[0]), (1, arms[1])):
        shx, shy = x + sx * S(100), y - S(440) + bob
        ar = math.radians(a); hx_, hy_ = shx + sx * math.sin(ar) * S(190), shy + math.cos(ar) * S(190)
        dr.line([(shx, shy), (hx_, hy_)], skin, S(40)); dr.ell(hx_, hy_, S(28), S(28), skin)
        dr.rrect(shx + sx * math.sin(ar) * S(120) - S(24), shy + math.cos(ar) * S(120) - S(14), shx + sx * math.sin(ar) * S(120) + S(24), shy + math.cos(ar) * S(120) + S(14), S(8), ORO, nolin=True)
        hands.append((hx_, hy_))
    if baston:
        hx_, hy_ = hands[1]; dr.line([(hx_, hy_ - S(260)), (hx_, y)], (120, 80, 40), S(20))
        dr.ell(hx_, hy_ - S(270), S(30), S(30), TURQ)
    hx, hy = x, y - S(680) + bob
    if nemes:   # tocado de franjas azul y oro
        dr.poly([(hx - S(200), hy - S(60)), (hx - S(230), hy + S(230)), (hx - S(120), hy + S(240)), (hx + S(120), hy + S(240)), (hx + S(230), hy + S(230)), (hx + S(200), hy - S(60)), (hx, hy - S(230))], ORO)
        for j in range(6):
            yy = hy - S(150) + j * S(66)
            dr.line([(hx - S(220), yy + S(40)), (hx + S(220), yy + S(40))], AZUL_E, S(22), nolin=True)
    elif not calvo:
        dr.ell(hx, hy - S(20), S(200), S(190), pelo)
        dr.rrect(hx - S(205), hy - S(40), hx + S(205), hy + S(150), S(20), pelo)
    dr.ell(hx, hy + S(10), S(165), S(170), skin, shade=True)
    if not nemes and not calvo:
        dr.chord(hx, hy - S(40), S(175), S(140), 180, 360, pelo)   # flequillo recto
        dr.rrect(hx - S(175), hy - S(50), hx + S(175), hy - S(30), 0, pelo, nolin=True)
    if nemes: dr.rrect(hx - S(170), hy - S(80), hx + S(170), hy - S(50), S(6), ORO)
    blink = (t + k * 0.7) % 3.4 < 0.12
    for sx in (-1, 1):
        ex, ey = hx + sx * S(62), hy + S(10)
        if blink or expr == "joy": dr.chord(ex, ey + S(6), S(30), S(22), 180, 360, INK)
        else:
            big = 1.3 if expr == "shock" else 1.0
            dr.ell(ex, ey, S(32) * big, S(28) * big, (255, 255, 255))
            dr.ell(ex + look[0] * S(10), ey + look[1] * S(8), S(16), S(18), INK)
            dr.ell(ex + look[0] * S(10) - S(5), ey + look[1] * S(8) - S(6), S(5), S(5), (255, 255, 255), nolin=True)
        dr.line([(ex - sx * S(34), ey), (ex + sx * S(48), ey - S(6)), (ex + sx * S(66), ey + S(4))], INK, S(7), nolin=True)   # kohl
        if cejas:
            tilt = {"angry": -18, "shock": 16, "sad": 14}.get(expr, 0)
            dr.line([(ex - S(36), ey - S(50) - S(tilt) * (0.5 if sx > 0 else -0.5) * (1 if expr != "sad" else -1)), (ex + S(36), ey - S(50) + S(tilt) * (0.5 if sx > 0 else -0.5) * (1 if expr != "sad" else -1))], INK, S(13))
        if llora:
            ph = (t * 1.4 + sx * 0.3) % 1
            dr.ell(ex + sx * S(10), ey + S(40) + ph * S(130), S(10), S(16), (120, 200, 250), nolin=True)
    dr.ell(hx, hy + S(60), S(18), S(14), skd, nolin=True)
    mo = clamp(mouth)
    if mo > 0.06: dr.ell(hx, hy + S(110), S(30 + 8 * mo), S(8 + 34 * mo), (110, 30, 40))
    elif expr == "shock": dr.ell(hx, hy + S(112), S(26), S(32), (110, 30, 40))
    elif expr in ("sad",) or llora: dr.chord(hx, hy + S(124), S(32), S(20), 180, 360, (110, 30, 40))
    elif expr in ("joy", "neutral"): dr.chord(hx, hy + S(100), S(36), S(24), 0, 180, (110, 30, 40))
    else: dr.line([(hx - S(30), hy + S(110)), (hx + S(30), hy + S(110))], (110, 30, 40), S(8))
    if nemes:   # barba postiza
        dr.rrect(hx - S(18), hy + S(160), hx + S(18), hy + S(250), S(8), AZUL_E)
    for sx in (-1, 1):
        if not nemes: dr.ell(hx + sx * S(165), hy + S(20), S(24), S(34), skin)
    return dict(head=(hx, hy), hands=hands)

def zzz(img, x, y, t, size=60):
    d = ImageDraw.Draw(img)
    for j in range(3):
        ph = (t * 0.7 + j / 3) % 1
        d.text((x + ph * 80 + j * 10, y - ph * 160), "z", font=font(size * (0.6 + ph)), fill=(255, 255, 255), stroke_width=5, stroke_fill=INK, anchor="mm")

SHOTS = []
def shot(fn): SHOTS.append(fn); return fn
def tl(k, frac): return LEAD + len(VOZ[k]) / SR * frac
def NE(dr, x, y, s, t, **kw): return nico(dr, x, y, s, t, traje="egipcio", **kw)
GATOS = [(230, 150, 60), (120, 120, 130), (246, 240, 230), (60, 56, 64), (200, 170, 120)]

@shot
def s01(t, D, T):   # gancho: Nico egipcio con un gato frente a NICO PETS
    cam = Cam(560, 1430 - t * 18, 1.12 + t * 0.03)
    dr = Lienzo(cam); egipto(dr, t, gy=1380)
    tienda(dr, 500, 2120, 0.95, t)
    for j in range(3): jaula(dr, 160 + j * 300, 1640, 0.7, t, GATOS[j + 1], k=j)
    info = NE(dr, 560, 2010, 0.74, t, arms=(95, 30), elbows=(-35, 0), expr="happy", look=(-0.4, -0.3))
    hx, hy = info["hands"][0]; gato(dr, hx - 20, hy + 120, 0.6, t, col=GATOS[0], sombra=False)
    f_ = tinta(dr); img = acabado(f_, T)
    if t > 0.8: burst(img, "¡NICO PETS!", 540, 460, 130, t - 0.8, col=(120, 240, 220), ang=-7)
    return img, 0

@shot
def s02(t, D, T):   # portal → pirámides
    cam = Cam(540, 1200 - t * 20, 0.95 + 0.02 * t)
    dr = Lienzo(cam); egipto(dr, t, gy=1350)
    o = ease(t / 0.4) * (1 - ease((t - D + 0.6) / 0.4))
    portal(dr, 250, 1500, 210, t, o)
    u = clamp((t - 0.5) / 0.8)
    for j in range(2): egipcio(dr, 860 + j * 190, 1820 - j * 30, 0.36, t, k=j, mujer=j == 1, skin=[(196, 140, 96), (170, 116, 80)][j], expr="shock" if t > 1.0 else "neutral", look=(-0.6, 0))
    if t > 0.5: NE(dr, lerp(250, 560, eob(u)), 1960, 0.7, t, arms=(30, 150) if t > 1.4 else (20, 20), elbows=(0, 30), expr="shock" if t < 1.2 else "happy", look=(0.4, -0.5))
    f_ = tinta(dr); img = acabado(f_, T)
    if t > 1.0: cartel(img, t - 1.0, "EGIPTO", "AÑO 1500 a. C.", y=330)
    return img, 0

@shot
def s03(t, D, T):   # "¡Gatos en oferta! ¡Dos por uno!"
    cam = Cam(540, 1500, 1.2 + t * 0.03)
    dr = Lienzo(cam); egipto(dr, t, gy=1380)
    tienda(dr, 500, 2120, 1.0, t)
    info = NE(dr, 560, 2020, 0.68, t, arms=(120, 120), elbows=(-25, -25), expr="happy", mouth=boca(2, t), look=(0.3, 0))
    for j, (hx, hy) in enumerate(info["hands"]): gato(dr, hx + (-30 if j == 0 else 30), hy + 110, 0.5, t, col=GATOS[j * 2], k=j, ojos="flojos", sombra=False)
    f_ = tinta(dr); img = acabado(f_, T)
    if t > tl(2, 0.5): burst(img, "¡2 x 1!", 300, 470, 140, t - tl(2, 0.5), col=(120, 240, 220), ang=6)
    return img, 0

@shot
def s04(t, D, T):   # Sacerdote Jafra escandalizado
    cam = Cam(540, 1150 - t * 12, 1.4 + t * 0.04)
    dr = Lienzo(cam); egipto(dr, t, gy=1380)
    egipcio(dr, 540, 2010, 0.95, t, calvo=True, leopardo=True, baston=True, expr="angry", mouth=boca(3, t), arms=(150, 20), skin=(180, 126, 86))
    f_ = tinta(dr); img = acabado(f_, T)
    tarjeta_nombre(img, t - 0.1, "JAFRA", "sumo sacerdote · ama a los gatos", col=(170, 120, 40))
    if t > tl(3, 0.55): burst(img, "¡SAGRADOS!", 560, 840, 110, t - tl(3, 0.55), col=(255, 90, 90), ang=8)
    return img, 3

@shot
def s05(t, D, T):   # Nico: "¿Sagrados? ¡Si se pasan el día durmiendo!"
    cam = Cam(540, 1500, 1.45 + t * 0.05)
    dr = Lienzo(cam); egipto(dr, t, gy=1380); tienda(dr, 500, 2120, 1.0, t)
    gato(dr, 740, 1700, 0.6, t, pose="dormido", col=GATOS[0])
    NE(dr, 460, 1980, 0.72, t, arms=(60, 20), elbows=(60, 0), expr="smug", mouth=boca(4, t), look=(0.6, 0))
    f_ = tinta(dr); img = acabado(f_, T)
    zzz(img, *[int(v) for v in cam.p(840, 1500)], t)
    return img, 0

@shot
def s06(t, D, T):   # dato real: familia llorando… y sin cejas
    cam = Cam(540, 1420, 1.15 + t * 0.02)
    dr = Lienzo(cam); egipto(dr, t, gy=1300, pir=True, palmas=False)
    sin = t > tl(5, 0.78)
    for j, (xx, ss, mj) in enumerate(((240, 0.62, False), (560, 0.66, True), (870, 0.5, False))):
        egipcio(dr, xx, 2020 - j * 0, ss, t, k=j, mujer=mj, skin=[(196, 140, 96), (176, 122, 84), (210, 156, 110)][j], cejas=not sin, llora=True, expr="shock" if sin else "sad", look=(0, -0.3) if sin else (0, 0))
    gy_ = 1250 - (t * 30)   # gatito fantasma con aureola que sube
    gato(dr, 720, gy_, 0.35, t, col=(250, 250, 255), sombra=False, ojos="cerrados")
    dr.ell(720, gy_ - 160, 50, 14, (255, 230, 120), nolin=True)
    f_ = tinta(dr); img = acabado(f_, T)
    ficha(img, max(0, t - 0.05), "DATO REAL", 300, col=(255, 214, 10))
    if sin:
        burst(img, "¡ZAS!", 820, 720, 120, t - tl(5, 0.78), col=(255, 120, 120), ang=-8)
        ficha(img, t - tl(5, 0.78), "¡SIN CEJAS DE LUTO!", 460, col=(250, 240, 210), fg=(170, 40, 40), size=58)
    return img, 2 if sin and t - tl(5, 0.78) < 0.3 else 0

@shot
def s07(t, D, T):   # Nico se tapa las cejas
    cam = Cam(540, 1470, 1.75 + t * 0.05)
    dr = Lienzo(cam); egipto(dr, t, gy=1380); tienda(dr, 500, 2120, 1.0, t)
    pose = (165, 165) if t < tl(6, 0.45) else (95, 30)
    NE(dr, 540, 1950, 0.72, t, arms=pose, elbows=(60, 60) if t < tl(6, 0.45) else (-35, 0), expr="shock" if t < tl(6, 0.45) else "smug", mouth=boca(6, t), sweat=t < tl(6, 0.45))
    f_ = tinta(dr); img = acabado(f_, T)
    burst(img, "¡MIS CEJAS!", 540, 470, 120, t, col=(255, 214, 10), ang=-6)
    return img, 5 if t < 0.3 else 0

@shot
def s08(t, D, T):   # SPA GATUNO: cojines, pescado y masajes
    cam = Cam(560, 1480, 1.18 + t * 0.03)
    dr = Lienzo(cam); egipto(dr, t, gy=1380)
    tienda(dr, 520, 2120, 1.0, t, spa=True)
    for j in range(3):
        cx = 150 + j * 380
        dr.ell(cx, 1640, 150, 44, [(200, 60, 80), (90, 60, 170), TURQ][j], shade=True)
        gato(dr, cx, 1630, 0.55, t, pose="dormido" if j != 1 else "acostado", col=GATOS[j + 1], k=j, ojos="cerrados", sombra=False)
    dr.ell(980, 1560, 60, 20, (240, 240, 250))
    dr.poly([(940, 1545), (1010, 1545), (1030, 1525), (1030, 1565), (1010, 1550)], (140, 170, 200))
    info = NE(dr, 500, 2020, 0.62, t, arms=(70 + 15 * math.sin(t * 8), 70 - 15 * math.sin(t * 8)), elbows=(50, 50), expr="happy_eyes")
    gato(dr, 500, 1900, 0.55, t, pose="dormido", col=GATOS[0], ojos="cerrados", sombra=False)
    f_ = tinta(dr); img = acabado(f_, T)
    if t > 0.3: burst(img, "¡PRRR!", 300, 470, 110, t - 0.3, col=(255, 170, 200), ang=-6)
    return img, 0

@shot
def s09(t, D, T):   # fila de egipcios con gatos… hasta el faraón
    cam = Cam(700 - t * 110, 1500, 1.1)
    dr = Lienzo(cam); egipto(dr, t, gy=1300)
    tienda(dr, -250, 2080, 0.7, t, spa=True)
    for j in range(5):
        xx = 120 + j * 260
        info = egipcio(dr, xx, 1960 + (j % 2) * 30, 0.48, t, k=j, mujer=j % 2 == 1, skin=[(196, 140, 96), (170, 116, 80), (214, 160, 112), (150, 100, 70), (190, 136, 92)][j], expr="joy", arms=(70, 70))
        hx, hy = info["hands"][0]; gato(dr, (hx + info["hands"][1][0]) / 2, hy + 110, 0.36, t, col=GATOS[j % 5], k=j, sombra=False)
    info = egipcio(dr, 1500, 1990, 0.55, t, nemes=True, expr="neutral", arms=(70, 70), skin=(186, 132, 90))
    gato(dr, 1500, info["hands"][0][1] + 50, 0.42, t, col=(40, 36, 44), collar=True, sombra=False)
    f_ = tinta(dr); img = acabado(f_, T)
    if t > tl(8, 0.6): ficha(img, t - tl(8, 0.6), "¡EL FARAÓN!", 300, col=(255, 214, 10))
    return img, 0

@shot
def s10(t, D, T):   # el gato del faraón se acuesta en la caja
    cam = Cam(540, 1430, 1.5 + t * 0.05)
    dr = Lienzo(cam); egipto(dr, t, gy=1380)
    tienda(dr, 540, 2120, 1.0, t)
    egipcio(dr, 790, 1990, 0.5, t, nemes=True, expr="joy", arms=(30, 30), skin=(186, 132, 90))
    caja_reg(dr, 440, 1640, 1.3, t)
    u = eob(clamp(t / 0.8))
    gato(dr, 440 - (1 - u) * 300, 1440 - (1 - u) * 120, 0.8, t, pose="acostado", col=(40, 36, 44), collar=True, corona=t > tl(9, 0.6), ojos="flojos", sombra=False)
    f_ = tinta(dr); img = acabado(f_, T)
    if t > tl(9, 0.6): ficha(img, t - tl(9, 0.6), "NUEVO DUEÑO", 300, col=(255, 214, 10))
    return img, 0

@shot
def s11(t, D, T):   # "¿Ahora trabajo para un gato?"
    cam = Cam(540, 1300, 1.45 + t * 0.06)
    dr = Lienzo(cam); egipto(dr, t, gy=1380); tienda(dr, 540, 2120, 1.0, t)
    caja_reg(dr, 820, 1640, 1.0, t)
    gato(dr, 820, 1480, 0.6, t, pose="acostado", col=(40, 36, 44), collar=True, corona=True, ojos="flojos", mouth=1.0 if t > D - 0.9 else 0, sombra=False, face=-1)
    NE(dr, 380, 1990, 0.72, t, arms=(130, 20), elbows=(-40, 0), expr="shock", mouth=boca(10, t), look=(0.6, 0), sweat=True)
    f_ = tinta(dr); img = acabado(f_, T)
    if t > D - 0.9: burst(img, "MIAU.", 780, 700, 110, t - D + 0.9, col=(250, 250, 250), ang=6)
    return img, 3 if t < 0.25 else 0

@shot
def s12(t, D, T):   # "Bueno… igual que en mi casa." (gato sentado en su cabeza)
    cam = Cam(540, 1430, 1.7 + t * 0.05)
    dr = Lienzo(cam); egipto(dr, t, gy=1380)
    info = NE(dr, 540, 1960, 0.72, t, arms=(60, 60), elbows=(70, 70), expr="smug", mouth=boca(11, t), look=(0, -0.4))
    hx, hy = info["top"]; gato(dr, hx + 10, hy + 40, 0.5, t, col=(40, 36, 44), collar=True, corona=True, ojos="flojos", sombra=False)
    f_ = tinta(dr); img = acabado(f_, T)
    return img, 0

@shot
def s13(t, D, T):   # cierre con pregunta + portal
    cam = Cam(540, 1380, 1.0)
    dr = Lienzo(cam, bg=(18, 10, 30)); egipto(dr, t, gy=1380)
    o = 1 - ease((t - D + 1.0) / 0.8)
    portal(dr, 540, 1400, 300, t, o)
    if t < D - 1.2:
        info = NE(dr, 540, 2000, 0.8, t, arms=(150, 20), elbows=(-20, 0), expr="happy", mouth=boca(12, t))
        hx, hy = info["top"]; gato(dr, hx + 10, hy + 40, 0.45, t, col=(40, 36, 44), collar=True, corona=True, ojos="flojos", sombra=False)
    f_ = tinta(dr); add_glow(f_, *cam.p(540, 1400), 420, (150, 120, 255), 0.5 * o)
    img = acabado(f_, T)
    if t < tl(12, 0.55):
        d = ImageDraw.Draw(img); k = eob(t / 0.3)
        d.rounded_rectangle([110, 300, 970, 510], radius=36, fill=(255, 214, 10), outline=INK, width=8)
        d.text((540, 365), "¿QUÉ NEGOCIO", font=font(68 * k + 1), fill=INK, anchor="mm")
        d.text((540, 450), "LLEVO A OTRA ÉPOCA?", font=font(60 * k + 1), fill=INK, anchor="mm")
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
    badge(img, T); caption(img, T)
    return img

# ------------------------------------------------------------ sonido

# ------------------------------------------------------------ sonido
def make_audio(path):
    from scipy.signal import butter, sosfilt
    sr = SR; n = int(TOTAL * sr) + sr; out = np.zeros(n)
    rng = np.random.default_rng(7)
    def add(s, sig, g=1.0):
        i0 = int(s * sr); i1 = min(n, i0 + len(sig))
        if 0 <= i0 < n: out[i0:i1] += g * sig[:i1 - i0]
    def seg(d): return np.arange(int(d * sr)) / sr
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    noise = rng.standard_normal(n)
    bp = lambda lo, hi: sosfilt(butter(2, [lo, hi], btype="band", fs=sr, output="sos"), noise)
    wh = bp(400, 3500)
    def oud(f0, d=0.6):
        x = seg(d); return np.exp(-x * 6) * (np.sin(2 * np.pi * f0 * x) + 0.6 * np.sin(4 * np.pi * f0 * x) + 0.3 * np.sin(6 * np.pi * f0 * x) + 0.15 * np.sin(8 * np.pi * f0 * x)) * (1 - np.exp(-x * 600))
    # escala hijaz en E (sonido "egipcio"), 116 bpm + darbuka (dum-tek)
    e8 = 60 / 116 / 2
    esc = [64, 65, 68, 69, 71, 72, 74, 76]
    mel = [0, 1, 2, 1, 2, 3, 4, None, 3, 2, 1, 2, 1, 0, None, 0]
    bajo = [52, 52, 53, 52, 50, 52, 53, 52]
    k = 0; s = STARTS[1]
    while s < TOTAL - 1.0:
        if k % 8 in (0, 3):   # dum
            x = seg(0.28); add(s, 0.17 * np.exp(-x * 11) * np.sin(2 * np.pi * (95 - 25 * x) * x))
        if k % 8 in (2, 5, 6):   # tek
            x = seg(0.08); add(s, 0.06 * np.exp(-x * 45) * bp(1800, 6000)[int(s * sr):int(s * sr) + len(x)])
        m = mel[k % len(mel)]
        if m is not None and k % 2 == 0: add(s, 0.045 * oud(hz(esc[m])))
        if k % 4 == 0: add(s, 0.04 * oud(hz(bajo[(k // 4) % len(bajo)]), 1.1))
        k += 1; s += e8
    S_ = STARTS
    for s0 in S_[1:-1]:
        x = seg(0.3); add(s0, 0.2 * wh[int(s0 * sr):int(s0 * sr) + len(x)] * np.sin(np.pi * x / 0.3) ** 2)
    def miau(s0, g=0.13, d=0.7):
        x = seg(d); f = 520 + 260 * np.sin(np.pi * x / d) - 120 * x
        ph = 2 * np.pi * np.cumsum(f) / sr
        add(s0, g * np.sin(np.pi * x / d) * (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)))
    x = seg(1.2); add(S_[1] + 0.2, 0.12 * np.sin(2 * np.pi * (200 + 600 * x) * x) * np.sin(np.pi * x / 1.2))   # portal
    x = seg(0.6); add(0.9, 0.15 * np.exp(-x * 5) * (np.sin(2 * np.pi * 659 * x) + np.sin(2 * np.pi * 988 * x)))
    x = seg(0.5); add(S_[2] + 0.2, 0.12 * np.exp(-x * 6) * (np.sin(2 * np.pi * 1047 * x) + np.sin(2 * np.pi * 1319 * x)))   # ding tienda
    miau(S_[2] + DURS[2] - 0.6, 0.08, 0.5)
    x = seg(2.0); add(S_[3] + 0.05, 0.2 * np.exp(-x * 1.6) * (np.sin(2 * np.pi * 110 * x) + 0.6 * np.sin(2 * np.pi * 163 * x) + 0.4 * np.sin(2 * np.pi * 247 * x)))   # gong
    for kk in range(2):   # ronquido del gato
        x = seg(0.9); add(S_[4] + 0.3 + kk * 1.1, 0.06 * np.sin(np.pi * x / 0.9) * bp(80, 400)[:len(x)])
    x = seg(1.5); add(S_[5] + 0.1, 0.12 * np.exp(-x * 1.5) * (np.sin(2 * np.pi * 330 * x) + 0.5 * np.sin(2 * np.pi * 495 * x)))
    x = seg(0.35); add(S_[5] + tl(5, 0.78), 0.14 * np.sin(np.pi * x / 0.35) * bp(3000, 9000)[:len(x)])   # ¡zas! (navaja)
    x = seg(0.7); add(S_[6] + 0.05, 0.16 * np.exp(-x * 3) * np.sin(2 * np.pi * (900 - 500 * x) * x))   # susto
    x = seg(2.2); add(S_[7] + 0.2, 0.05 * np.sin(np.pi * x / 2.2) * np.abs(np.sin(2 * np.pi * 22 * x)) * bp(60, 300)[:len(x)])   # ronroneo
    miau(S_[8] + 0.6, 0.06, 0.4); miau(S_[8] + 1.3, 0.05, 0.5)
    x = seg(1.4); add(S_[8] + tl(8, 0.6), 0.1 * np.exp(-x * 1.2) * (np.sin(2 * np.pi * 523 * x) + np.sin(2 * np.pi * 659 * x) + np.sin(2 * np.pi * 784 * x)))   # fanfarria faraón
    x = seg(0.5); add(S_[9] + tl(9, 0.55), 0.14 * np.exp(-x * 5) * (np.sin(2 * np.pi * 1175 * x) + np.sin(2 * np.pi * 1568 * x)))   # ¡cha-ching!
    miau(S_[10] + DURS[10] - 0.85, 0.16, 0.7)
    x = seg(1.2); add(S_[11] + 0.1, 0.12 * np.sin(2 * np.pi * (300 - 150 * x) * x) * np.exp(-x * 2))   # womp
    x = seg(1.0); add(S_[12] + DURS[12] - 0.9, 0.12 * np.sin(2 * np.pi * (300 + 600 * x) * x) * np.sin(np.pi * x))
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
        ts = [float(x) for x in os.environ["PREVIEW"].split(",")]
        ims = [frame(T).resize((270, 480)) for T in ts]
        sheet = Image.new("RGB", (270 * 6, 480 * ((len(ims) + 5) // 6)))
        for k, im in enumerate(ims): sheet.paste(im, ((k % 6) * 270, (k // 6) * 480))
        sheet.save("sheet_eg.png"); print("TOTAL", round(TOTAL, 2), [round(s, 2) for s in STARTS]); sys.exit()
    if os.environ.get("BIG"):
        for j, T in enumerate(os.environ["BIG"].split(",")): frame(float(T)).save(f"big{j}.png")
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
