#!/usr/bin/env python3
"""¿Qué pasaría si abres un CALL CENTER en la Antigua MESOPOTAMIA? — 08:00 del 2026-12-15 (vector + cómic, motor v2)."""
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
DURS = [len(v) / SR + LEAD + 0.1 for v in VOZ]
DURS[0] += 0.35; DURS[3] += 0.25; DURS[5] += 0.4; DURS[8] += 0.3; DURS[10] += 0.25; DURS[11] += 0.3; DURS[12] += 0.3; DURS[13] += 0.9; DURS[14] += 0.7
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
QUIEN = ["", "N", "C", "N", "C", "", "N", "E", "", "N", "C", "N", "", "C", "N"]
NOMBRE = {"N": ("NICO", TURQ), "C": ("NANNI", (60, 130, 70)), "E": ("EA-NASIR", (130, 50, 140))}

CHUNKS = [
    [("¿Qué pasaría si", []), ("abres un", []), ("CALL CENTER…", ["CALL", "CENTER…"]), ("en la antigua", []), ("MESOPOTAMIA?", ["MESOPOTAMIA?"])],
    [("¡Atención", []), ("al cliente NICO!", ["NICO!"]), ("¡Anotamos", []), ("su reclamo…", []), ("en BARRO!", ["BARRO!"])],
    [("¡Quiero poner", []), ("un RECLAMO!", ["RECLAMO!"]), ("¡Pagué COBRE", ["COBRE"]), ("FINO…", ["FINO…"]), ("y me dieron", []), ("BASURA!", ["BASURA!"])],
    [("Tranquilo,", []), ("señor NANNI.", ["NANNI."]), ("Del uno al cinco,", []), ("¿cuántas", []), ("ESTRELLAS le pone?", ["ESTRELLAS"])],
    [("¿Estrellas?", []), ("¡Le pongo", []), ("un LADRILLO", ["LADRILLO"]), ("en la cabeza!", [])],
    [("Y Nanni EXISTIÓ.", ["EXISTIÓ."]), ("Hace casi", []), ("4.000 AÑOS", ["4.000", "AÑOS"]), ("grabó su queja", []), ("en una tablilla", []), ("de BARRO:", ["BARRO:"]), ("el reclamo", []), ("de un cliente", []), ("MÁS ANTIGUO", ["MÁS", "ANTIGUO"]), ("que se conoce.", [])],
    [("¿Aló?", []), ("¿Señor EA-NASIR?", ["EA-NASIR?"]), ("¿Qué pasó", []), ("con el COBRE?", ["COBRE?"])],
    [("Si lo quiere,", []), ("que se lo LLEVE.", ["LLEVE."]), ("Y si no…", []), ("¡que se VAYA!", ["VAYA!"])],
    [("Esa respuesta", []), ("también está", []), ("en la TABLILLA.", ["TABLILLA."]), ("Y en la que", []), ("sería su CASA…", ["CASA…"]), ("¡aparecieron quejas", []), ("de MÁS clientes!", ["MÁS"])],
    [("¡Es el PEOR", ["PEOR"]), ("vendedor", []), ("de la historia!", []), ("¡Me quedé", []), ("SIN BARRO!", ["SIN", "BARRO!"])],
    [("¿Y mi DINERO?", ["DINERO?"])],
    [("Su reclamo es", []), ("MUY IMPORTANTE", ["MUY", "IMPORTANTE"]), ("para nosotros.", []), ("Por favor,", []), ("espere en la LÍNEA.", ["LÍNEA."])],
    [("Y casi 4.000 AÑOS", ["4.000", "AÑOS"]), ("después…", []), ("en un MUSEO…", ["MUSEO…"])],
    [("¡SIGO ESPERANDO!", ["¡SIGO", "ESPERANDO!"])],
    [("¿Qué negocio llevo", ["negocio"]), ("a otra época?", ["época?"]), ("¡Coméntalo!", ["¡Coméntalo!"]), ("Nos vemos en otro", []), ("mundo hipotético.", ["hipotético."])],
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
    d.text((540, y + 55), l1, font=font((70 if len(l1) < 13 else 62) * k + 1, F_SERIF), fill=(90, 50, 30), anchor="mm")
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


# ------------------------------------------------------------ UR, 1750 a. C.
def mix(a, b, k): return tuple(int(lerp(a[i], b[i], k)) for i in range(3))
LAD, LAD_D, LAD_L = (214, 160, 98), (176, 120, 70), (238, 196, 136)
BARRO, BARRO_D, BARRO_L = (200, 138, 88), (134, 82, 48), (226, 172, 122)
COBRE = (206, 108, 58)

def zigurat(dr, x, gy, s):
    S = lambda v: v * s
    for k, (w, h0, h1) in enumerate([(900, 0, 230), (660, 230, 400), (420, 400, 540)]):
        a, b = S(w / 2), S(w / 2 - 34)
        dr.poly([(x - a, gy - S(h0)), (x - b, gy - S(h1)), (x + b, gy - S(h1)), (x + a, gy - S(h0))], mix((226, 168, 112), (240, 196, 150), k / 3))
        dr.poly([(x + a * 0.55, gy - S(h0)), (x + b * 0.55, gy - S(h1)), (x + b, gy - S(h1)), (x + a, gy - S(h0))], mix((188, 128, 92), (210, 156, 120), k / 3), nolin=True)
        for j in range(int(w / 90)):
            xx = x - a + S(50 + j * 90)
            if abs(xx - x) > S(80): dr.line([(xx, gy - S(h0 + 24)), (xx, gy - S(h1 - 24))], (196, 138, 96), S(12), nolin=True)
    dr.rrect(x - S(90), gy - S(650), x + S(90), gy - S(540), 0, (70, 120, 176))   # templo azul en la cima
    dr.rrect(x - S(26), gy - S(620), x + S(26), gy - S(540), S(20), (60, 40, 50))
    dr.poly([(x - S(90), gy), (x - S(44), gy - S(400)), (x + S(44), gy - S(400)), (x + S(90), gy)], (246, 208, 156))
    for j in range(11):
        u = j / 11; ww = lerp(88, 46, u); dr.line([(x - S(ww), gy - S(400 * u + 12)), (x + S(ww), gy - S(400 * u + 12))], (196, 144, 100), S(7), nolin=True)

def palmera(dr, x, gy, s, t, ph=0):
    S = lambda v: v * s; sw = S(10) * math.sin(t * 1.3 + ph)
    dr.line([(x, gy), (x + S(16), gy - S(220)), (x + sw, gy - S(430))], (140, 92, 54), S(34))
    for j in range(6): dr.line([(x + S(6 - 12), gy - S(50 + j * 62)), (x + S(26), gy - S(60 + j * 62))], (108, 68, 40), S(7), nolin=True)
    cx, cy = x + sw, gy - S(430)
    for k, a in enumerate((200, 235, 270, 305, 340, 170, 10)):
        r = math.radians(a + 3 * math.sin(t * 2 + k)); ex, ey = cx + math.cos(r) * S(190), cy + math.sin(r) * S(120) + S(50)
        mx, my = cx + math.cos(r) * S(110), cy + math.sin(r) * S(130) - S(16)
        dr.poly([(cx, cy - S(14)), (mx, my - S(24)), (ex, ey), (mx, my + S(26)), (cx, cy + S(14))], (62, 140, 74) if k % 2 else (84, 168, 86))
    for dx in (-18, 16): dr.ell(cx + S(dx), cy + S(26), S(18), S(22), (160, 70, 40))

def casa(dr, x, gy, w, h, k=0, toldo=None):
    c = [(228, 178, 116), (212, 156, 100), (240, 196, 140)][k % 3]
    dr.rrect(x, gy - h, x + w, gy, 0, c)
    for j in range(int(w / 50) + 1): dr.rrect(x - 6 + j * (w + 12 - 30) / max(1, int(w / 50)), gy - h - 26, x + 24 + j * (w + 12 - 30) / max(1, int(w / 50)), gy - h + 8, 0, c)
    dr.rrect(x + w * 0.36, gy - h * 0.55, x + w * 0.64, gy, 24, (96, 58, 46))
    for dx in (0.14, 0.78): dr.rrect(x + w * dx, gy - h * 0.8, x + w * (dx + 0.1), gy - h * 0.62, 6, (96, 58, 46))
    if toldo: dr.poly([(x + w * 0.28, gy - h * 0.62), (x + w * 0.72, gy - h * 0.62), (x + w * 0.8, gy - h * 0.46), (x + w * 0.2, gy - h * 0.46)], toldo)

def ur(dr, t, gy=1400, zig=True, zx=640):
    dr.rrect(-1200, -1200, 2300, 40, 0, (70, 160, 196), nolin=True); cielo_degradado(dr, 20, 1120, (70, 160, 196), (255, 220, 160), bandas=11)
    dr.ell(210, 560, 110, 110, (255, 244, 200), nolin=True)
    for k, (x, y, w) in enumerate(((760, 330, 220), (180, 250, 170), (980, 620, 190))):
        xx = x + 18 * math.sin(t * 0.3 + k)
        dr.rrect(xx - w, y, xx + w, y + 34, 17, (255, 240, 214), nolin=True); dr.rrect(xx - w * 0.5, y - 28, xx + w * 0.6, y + 10, 17, (255, 240, 214), nolin=True)
    dr.rrect(-1200, 1090, 2300, 1180, 0, (70, 150, 170), nolin=True)   # Éufrates
    for j in range(16):
        x = -700 + j * 160 + 30 * math.sin(t + j); dr.rrect(x, 1120 + (j % 2) * 24, x + 70, 1127 + (j % 2) * 24, 4, (150, 210, 214), nolin=True)
    dr.rrect(-1200, 1160, 2300, 2900, 0, (232, 190, 128), nolin=True)
    if zig: zigurat(dr, zx, 1230, 1.0)
    casa(dr, -330, gy - 20, 330, 300, 0, (196, 62, 50)); casa(dr, 40, gy - 60, 220, 200, 1); casa(dr, 960, gy - 20, 330, 290, 2, TURQ)
    palmera(dr, 10, gy + 10, 0.95, t); palmera(dr, 1030, gy + 30, 1.1, t, 2)
    dr.rrect(-1200, gy, 2300, 2900, 0, (222, 174, 112))
    for r in range(14):   # ladrillos del piso
        y = gy + 50 + r * 92; dr.line([(-1200, y), (2300, y)], (200, 150, 92), 6, nolin=True)
        for j in range(12): x = -900 + j * 250 + (r % 2) * 125; dr.line([(x, y), (x, y + 92)], (200, 150, 92), 6, nolin=True)

_CU = np.random.default_rng(5).integers(0, 4, 600)
def cuna(dr, x, y, s, k, col=BARRO_D):
    """Un signo cuneiforme (cuñas)."""
    S = lambda v: v * s
    def h(ax, ay, L=40): dr.poly([(ax, ay - S(11)), (ax, ay + S(11)), (ax + S(14), ay + S(3)), (ax + S(L), ay), (ax + S(14), ay - S(3))], col, nolin=True)
    def v(ax, ay, L=44): dr.poly([(ax - S(11), ay), (ax + S(11), ay), (ax + S(3), ay + S(14)), (ax, ay + S(L)), (ax - S(3), ay + S(14))], col, nolin=True)
    if k == 0: h(x - S(20), y - S(12)); h(x - S(20), y + S(12))
    elif k == 1: v(x - S(12), y - S(22)); v(x + S(12), y - S(22))
    elif k == 2: h(x - S(20), y); v(x + S(4), y - S(22))
    else: dr.poly([(x - S(18), y), (x + S(8), y - S(18)), (x, y), (x + S(8), y + S(18))], col, nolin=True); v(x + S(18), y - S(20))

def tablilla(dr, x, y, s, prog=1.0, col=BARRO, cols=6, filas=9, seed=0, cara=None):
    """Tablilla de barro con escritura cuneiforme. (x, y) = centro; 400×600 a s = 1."""
    S = lambda v: v * s
    dr.rrect(x - S(212), y - S(292), x + S(222), y + S(312), S(70), BARRO_D)
    dr.rrect(x - S(220), y - S(305), x + S(210), y + S(298), S(70), col, shade=False)
    dr.rrect(x - S(190), y - S(276), x - S(160), y + S(230), S(15), BARRO_L if col == BARRO else mix(col, (255, 255, 255), 0.25), nolin=True)
    if cara:   # versión chiquita: carita enojada
        for sx in (-1, 1):
            dr.line([(x + sx * S(110), y - S(110)), (x + sx * S(30), y - S(60))], BARRO_D, S(30), nolin=True); dr.ell(x + sx * S(66), y - S(10), S(28), S(28), BARRO_D, nolin=True)
        dr.line([(x - S(80), y + S(130)), (x, y + S(90)), (x + S(80), y + S(130))], BARRO_D, S(28), nolin=True); return
    n = int(cols * filas * prog + 0.5)
    for k in range(n):
        r, c = divmod(k, cols); cuna(dr, x - S(140) + c * S(290 / (cols - 1)), y - S(240) + r * S(480 / (filas - 1)), s * 0.92, _CU[(k + seed * 7) % 600])
    for r in range(1, filas): yy = y - S(240) + (r - 0.5) * S(480 / (filas - 1)); dr.line([(x - S(185), yy), (x + S(178), yy)], mix(col, BARRO_D, 0.35), S(4), nolin=True)

def lingote(dr, x, y, s, col=COBRE, feo=False):
    S = lambda v: v * s
    dr.poly([(x - S(90), y), (x - S(64), y - S(56)), (x + S(64), y - S(56)), (x + S(90), y)], col); dr.poly([(x - S(64), y - S(56)), (x - S(46), y - S(76)), (x + S(80), y - S(76)), (x + S(64), y - S(56))], mix(col, (255, 255, 255), 0.3))
    if feo:
        for dx, dy, r in ((-30, -28, 16), (24, -36, 12), (46, -16, 10)): dr.ell(x + S(dx), y + S(dy), S(r), S(r * 0.8), (90, 160, 110), nolin=True)

def vaso(dr, x, y, s, face=1):
    """Teléfono de barro: vasito con cuerda."""
    S = lambda v: v * s
    dr.poly([(x - S(44), y - S(52)), (x + S(44), y - S(52)), (x + S(34), y + S(52)), (x - S(34), y + S(52))], BARRO)
    dr.rrect(x - S(50), y - S(64), x + S(50), y - S(40), S(10), BARRO_L); dr.rrect(x - S(40), y - S(10), x + S(40), y + S(12), 0, TURQ)

def letrero(dr, x, y, s, l1="ATENCIÓN", l2="AL CLIENTE"):
    S = lambda v: v * s
    for sx in (-1, 1): dr.rrect(x + sx * S(330) - S(24), y - S(560), x + sx * S(330) + S(24), y, S(8), (150, 92, 54))
    dr.rrect(x - S(400), y - S(720), x + S(400), y - S(470), S(26), (46, 92, 168))   # ladrillo vidriado azul (puerta de Ishtar)
    for k in range(9):
        for yy in (-702, -488): dr.ell(x - S(368) + k * S(92), y + S(yy), S(11), S(11), (246, 206, 80), nolin=True)
    dr.text(x, y - S(640), l1, S(92), (255, 250, 230), stroke=int(S(6))); dr.text(x, y - S(548), l2, S(78), (120, 236, 240), stroke=int(S(6)))

def mostrador(dr, x, gy, s, t, pila=3, cartel=True):
    S = lambda v: v * s
    a, b = dr.cam.p(x - S(430), gy - S(372)), dr.cam.p(x + S(430), gy + S(60))
    for m in (dr.ds, dr.dc): m.rectangle([a[0], a[1], b[0], b[1]], fill=0)   # el mostrador tapa las sombras de quien está detrás
    dr.rrect(x - S(420), gy - S(330), x + S(420), gy, S(8), LAD, shade=True)
    for r in range(4):
        y = gy - S(290) + r * S(76); dr.line([(x - S(414), y), (x + S(414), y)], LAD_D, S(6), nolin=True)
        for j in range(6): xx = x - S(340) + j * S(140) + (r % 2) * S(70); dr.line([(xx, y), (xx, min(gy, y + S(76)))], LAD_D, S(6), nolin=True)
    dr.rrect(x - S(445), gy - S(372), x + S(445), gy - S(318), S(14), LAD_L); dr.rrect(x - S(445), gy - S(330), x + S(445), gy - S(306), S(6), TURQ)
    for k in range(pila): dr.rrect(x + S(220 + 8 * (k % 2)), gy - S(412) - k * S(42), x + S(380 + 8 * (k % 2)), gy - S(374) - k * S(42), S(14), BARRO if k % 2 else BARRO_L)

@personaje
def sumerio(dr, x, y, s, t, mouth=0.0, expr="happy", arms=(20, 20), elbows=(0, 0), look=(0, 0), robe=(60, 130, 70), chal=(244, 226, 180),
            barba=(40, 28, 34), blen=1.0, gordo=0.0, gorro="cono", joyas=False, viejo=False, ph=0.0):
    """Mesopotámico: túnica larga con flecos, barba cuadrada de rizos, uniceja y narizota. (x, y) = pies, alto ≈ 960·s."""
    S = lambda v: v * s; bob = S(5) * math.sin(t * 2.3 + ph); skin = (222, 160, 112) if not viejo else (226, 184, 150)
    G = 1 + 0.45 * gordo
    for sx in (-1, 1):
        dr.ell(x + sx * S(70), y - S(16), S(62), S(26), skin); dr.line([(x + sx * S(40), y - S(22)), (x + sx * S(104), y - S(16))], (120, 70, 40), S(14))
    T, B = y - S(610) + bob, y - S(46)   # túnica acampanada
    pts = [(x - S(90) * G, T), (x - S(170) * G, T + S(70)), (x - S(178) * G - S(50) * gordo, T + S(300)), (x - S(210) * G, B), (x + S(210) * G, B), (x + S(178) * G + S(50) * gordo, T + S(300)), (x + S(170) * G, T + S(70)), (x + S(90) * G, T)]
    dr.poly(pts, robe)
    for r in range(2):
        yy = B - r * S(96); w = S(206 - r * 8) * G
        dr.rrect(x - w, yy - S(40), x + w, yy - S(22), 0, (240, 196, 70))
        for k in range(13): xx = x - w + S(8) + k * (2 * w - S(16)) / 12; dr.line([(xx, yy - S(22)), (xx + S(5) * math.sin(t * 4 + k), yy + S(18))], chal, S(12))
    dr.poly([(x - S(170) * G, T + S(60)), (x - S(60), T), (x + S(184) * G, T + S(270)), (x + S(184) * G, T + S(350))], chal)   # chal cruzado
    for k in range(8):
        u = k / 7; fx, fy = lerp(x - S(160) * G, x + S(180) * G, u), lerp(T + S(72), T + S(350), u); dr.line([(fx, fy), (fx - S(8), fy + S(38))], mix(chal, (120, 80, 40), 0.35), S(11))
    hands = []
    for sx, a, eb in ((-1, arms[0], elbows[0]), (1, arms[1], elbows[1])):
        shx, shy = x + sx * S(146) * G, T + S(74); a1, a2 = math.radians(a), math.radians(a + eb); L = S(140)
        ex, ey = shx + sx * math.sin(a1) * L, shy + math.cos(a1) * L; hx, hy = ex + sx * math.sin(a2) * L, ey + math.cos(a2) * L
        dr.line([(shx, shy), (ex, ey)], robe, S(84)); dr.line([(ex, ey), (hx, hy)], skin, S(54))
        dr.ell(ex, ey, S(48), S(48), robe)
        mx, my = lerp(ex, hx, 0.72), lerp(ey, hy, 0.72); dr.ell(mx, my, S(36), S(36), (240, 190, 60))
        dr.ell(hx, hy, S(44), S(42), skin)
        for k in (-1, 0, 1): fx = hx + math.cos(a2) * S(22) * k * sx; fy = hy - math.sin(a2) * S(22) * k; dr.line([(fx, fy), (fx + sx * math.sin(a2) * S(46), fy + math.cos(a2) * S(46))], skin, S(22))
        hands.append((hx, hy))
    hx, hy = x, y - S(775) + bob
    R = S(158) * (1 + 0.1 * gordo)
    if gorro == "cono": dr.ell(hx, hy - S(60), R * 1.1, R * 0.95, barba)
    for sx in (-1, 1):
        dr.ell(hx + sx * R, hy + S(10), S(34), S(46), skin)
        if joyas: dr.ell(hx + sx * (R + S(4)), hy + S(70), S(22), S(26), (250, 206, 70))
    dr.ell(hx, hy, R, S(172), skin)
    bw, bl = R * 0.98, S(250) * blen   # barba cuadrada con rizos en filas
    dr.poly([(hx - bw, hy - S(10)), (hx - bw * 1.02, hy + S(120)), (hx - bw * 0.82, hy + S(70) + bl), (hx + bw * 0.82, hy + S(70) + bl), (hx + bw * 1.02, hy + S(120)), (hx + bw, hy - S(10)), (hx + bw * 0.72, hy + S(58)), (hx - bw * 0.72, hy + S(58))], barba)
    nf = max(2, int((bl - S(40)) / S(50)))
    for r in range(nf):
        for k in range(6):
            xx = hx + (k - 2.5) * bw * 0.3 * (1 - 0.05 * r / nf); yy = hy + S(176) + r * S(50)
            if yy < hy + S(62) + bl: dr.ell(xx, yy, S(20), S(19), mix(barba, (255, 255, 255), 0.18) if not viejo else (222, 224, 232), nolin=True)
    mo = clamp(mouth)
    if mo > 0.06 or expr in ("shock", "furia"):
        mo = max(mo, 0.35 if expr != "furia" else 0.45)
        dr.ell(hx, hy + S(112), S(64), S(14 + 40 * mo), (110, 24, 32)); dr.chord(hx, hy + S(112) - S(6 + 22 * mo), S(50), S(16), 0, 180, (252, 250, 240))
        dr.ell(hx, hy + S(112 + 24 * mo), S(32), S(6 + 12 * mo), (232, 110, 116), nolin=True)
    elif expr == "smug": dr.line([(hx - S(46), hy + S(110)), (hx + S(10), hy + S(114)), (hx + S(54), hy + S(92))], (110, 24, 32), S(13))
    else: dr.line([(hx - S(50), hy + S(118)), (hx, hy + S(104)), (hx + S(50), hy + S(118))], (250, 200, 170) if not viejo else (110, 24, 32), S(13))
    for sx in (-1, 1): dr.poly([(hx, hy + S(62)), (hx + sx * S(60), hy + S(64)), (hx + sx * S(112), hy + S(84 - 30 * (expr == "smug"))), (hx + sx * S(50), hy + S(94))], barba)   # bigote
    blink = ((t + ph) % 3.4) < 0.12
    for sx in (-1, 1):
        ex, ey = hx + sx * S(62), hy - S(26); big = 1.2 if expr in ("shock", "furia") else 1.0
        if blink: dr.rrect(ex - S(34), ey - S(4), ex + S(34), ey + S(6), S(3), INK); continue
        dr.ell(ex, ey, S(42) * big, S(40) * big, (255, 255, 255))
        dr.ell(ex + look[0] * S(14), ey + look[1] * S(12) + S(2), S(17 if expr == "furia" else 20), S(19 if expr == "furia" else 23), INK); dr.ell(ex + look[0] * S(14) - S(6), ey + look[1] * S(12) - S(7), S(6), S(6), (255, 255, 255), nolin=True)
        if expr == "smug": dr.chord(ex, ey - S(2), S(48), S(46), 180, 360, mix(skin, (90, 50, 110), 0.3))
    dr.ell(hx, hy + S(34), S(40), S(48), mix(skin, (200, 80, 60), 0.22))   # narizota
    dy = {"angry": 22, "furia": 28, "smug": -4, "shock": -14, "happy": -10}.get(expr, 6); by = hy - S(88 if expr != "furia" else 80)
    dr.line([(hx - S(116), by - S(dy)), (hx - S(50), by + S(2)), (hx, by + S(dy * 0.8)), (hx + S(50), by + S(2)), (hx + S(116), by - S(dy))], barba if not viejo else (240, 240, 246), S(28))   # uniceja
    if expr == "furia":
        for k in range(2): u = (t * 1.6 + k * 0.5) % 1; dr.ell(hx + (1 if k else -1) * (R + S(50 + 40 * u)), hy - S(60 + 120 * u), S(26) * (1 - u * 0.5), S(22) * (1 - u * 0.5), (250, 250, 250))
    if gorro == "cono":   # gorro alto de fieltro con banda
        dr.poly([(hx - R * 1.06, hy - S(104)), (hx - S(84), hy - S(290)), (hx + S(10), hy - S(330)), (hx + S(92), hy - S(286)), (hx + R * 1.06, hy - S(104))], (196, 70, 52)); dr.rrect(hx - R * 1.12, hy - S(142), hx + R * 1.12, hy - S(98), S(14), (240, 196, 70))
    elif gorro == "rey":   # gorro redondo de ala gruesa (como el de Hammurabi)
        dr.chord(hx, hy - S(110), R * 1.02, S(170), 180, 360, (130, 50, 140)); dr.rrect(hx - R * 1.2, hy - S(168), hx + R * 1.2, hy - S(92), S(38), (166, 78, 172))
        dr.ell(hx, hy - S(130), S(26), S(26), (250, 206, 70)); dr.ell(hx, hy - S(130), S(12), S(12), (214, 50, 60), nolin=True)
    elif gorro == "calvo":
        for k in (-1, 0, 1): dr.line([(hx + S(k * 20), hy - S(165)), (hx + S(k * 34), hy - S(205))], (236, 236, 242), S(8))
    else:
        dr.chord(hx, hy - S(70), R * 1.06, S(130), 180, 360, barba); dr.rrect(hx - R * 1.06, hy - S(118), hx + R * 1.06, hy - S(86), S(12), chal)
    if joyas:
        for k in range(7): a = math.radians(20 + k * 23.3); dr.ell(hx + math.cos(a) * S(176), hy + S(150) + math.sin(a) * S(190) * blen, S(21), S(21), (250, 206, 70) if k % 2 else (214, 50, 60))
    return dict(hands=hands, head=(hx, hy))

def chispas(img, x, y, t, n=6, r=200, col=(255, 255, 255)):
    d = ImageDraw.Draw(img)
    for j in range(n):
        a = j * 2 * math.pi / n + t * 1.5; rr = r * (0.7 + 0.3 * math.sin(t * 8 + j)); sz = 26 + 14 * math.sin(t * 10 + j * 2)
        cx, cy = x + math.cos(a) * rr, y + math.sin(a) * rr
        d.polygon([(cx, cy - sz), (cx + sz * 0.3, cy - sz * 0.3), (cx + sz, cy), (cx + sz * 0.3, cy + sz * 0.3), (cx, cy + sz), (cx - sz * 0.3, cy + sz * 0.3), (cx - sz, cy), (cx - sz * 0.3, cy - sz * 0.3)], fill=col, outline=INK)


SHOTS = []
def shot(fn): SHOTS.append(fn); return fn
def tl(k, frac): return LEAD + len(VOZ[k]) / SR * frac
def NV(dr, x, y, s, t, **kw): return nico(dr, x, y, s, t, traje="mesopotamico", **kw)
EA = dict(robe=(130, 50, 140), chal=(250, 206, 110), gordo=1.0, gorro="rey", joyas=True, blen=0.72, barba=(58, 30, 26))
CLI = [dict(robe=(196, 62, 50), chal=(250, 226, 170), gorro="banda", barba=(90, 48, 30), ph=1), dict(robe=(52, 96, 170), chal=(244, 226, 180), gorro="cono", barba=(44, 32, 40), ph=2), dict(robe=(226, 150, 50), chal=(250, 244, 226), gorro="banda", barba=(150, 150, 160), ph=3)]

@shot
def s01(t, D, T):   # gancho: portal en Ur → Nico operador
    cam = Cam(540, 1330 - t * 14, 1.04 + 0.03 * t)
    dr = Lienzo(cam); ur(dr, t)
    o = ease(t / 0.3) * (1 - ease((t - 1.5) / 0.4)); portal(dr, 740, 1480, 230, t, o); u = clamp((t - 0.25) / 0.6)
    if t > 0.25: NV(dr, lerp(740, 480, eob(u)), 1960 - 160 * math.sin(math.pi * u), 0.82, t, arms=(30, 150) if t > 0.8 else (60, 60), elbows=(0, 20), expr="happy" if t > 0.8 else "shock", look=(0.2, -0.1))
    f_ = tinta(dr); add_glow(f_, *cam.p(210, 560), 260, (255, 230, 170), 0.45); img = acabado(f_, T)
    if t > 0.6: cartel(img, t - 0.6, "UR, MESOPOTAMIA", "AÑO 1750 a. C.", y=300)
    return img, 0

@shot
def s02(t, D, T):   # mostrador: atención al cliente
    cam = Cam(540, 1400, 1.12 + t * 0.02)
    dr = Lienzo(cam); ur(dr, t, zig=False); letrero(dr, 540, 1700, 1.0)
    b = t > tl(1, 0.55)
    inf = NV(dr, 500, 1990, 0.86, t, arms=(150, 150) if not b else (40, 120), elbows=(15, 15) if not b else (40, 30), expr="happy_eyes" if not b else "happy", mouth=boca(1, t), look=(0.3 if b else 0, 0))
    if b: hx, hy = inf["hands"][1]; tablilla(dr, hx + 40, hy - 60, 0.46 * eob((t - tl(1, 0.55)) / 0.3), 0.5)
    mostrador(dr, 540, 1990, 1.0, t)
    f_ = tinta(dr); img = acabado(f_, T)
    if b: burst(img, "¡EN BARRO!", 560, 330, 130, t - tl(1, 0.8), col=(255, 190, 110), ang=-6) if t > tl(1, 0.8) else None
    return img, 0

@shot
def s03(t, D, T):   # Nanni furioso con cobre malo
    b = t > tl(2, 0.45); cam = Cam(540, 1150 if not b else 1190, (1.5 if not b else 1.2) + t * 0.03)
    dr = Lienzo(cam); ur(dr, t, zx=820)
    inf = sumerio(dr, 520, 1960, 1.0, t, mouth=boca(2, t), expr="furia", arms=(35, 60) if not b else (30, 70), elbows=(70, 60) if not b else (80, 80), look=(0, 0.1) if not b else (0.6, 0.3))
    if b: hx, hy = inf["hands"][1]; lingote(dr, hx + 20, hy - 10, 1.25, (150, 112, 82), feo=True)
    f_ = tinta(dr); img = acabado(f_, T)
    if not b: tarjeta_nombre(img, t, "NANNI", "cliente muy, MUY enojado", col=(60, 130, 70))
    if t > tl(2, 0.8): burst(img, "¡BASURA!", 540, 430, 150, t - tl(2, 0.8), col=(150, 230, 120), ang=7)
    return img, 3 if t > tl(2, 0.8) and t < tl(2, 0.8) + 0.3 else 1.2

def estrella(d, x, y, r, col):
    d.polygon([(x + math.cos(-math.pi / 2 + k * math.pi / 5) * r * (1 if k % 2 == 0 else 0.45), y + math.sin(-math.pi / 2 + k * math.pi / 5) * r * (1 if k % 2 == 0 else 0.45)) for k in range(10)], fill=col, outline=INK, width=7)

@shot
def s04(t, D, T):   # ¿cuántas estrellas?
    cam = Cam(540, 1440 - t * 8, 1.5 + t * 0.03)
    dr = Lienzo(cam); ur(dr, t, zig=False)
    NV(dr, 540, 1980, 0.92, t, arms=(60, 140), elbows=(60, 20), expr="smug" if t < tl(3, 0.35) else "happy", mouth=boca(3, t), look=(0, -0.1))
    mostrador(dr, 540, 2040, 1.0, t)
    f_ = tinta(dr); img = acabado(f_, T); d = ImageDraw.Draw(img)
    for k in range(5):
        tk = t - tl(3, 0.42) - k * 0.13
        if tk > 0: estrella(d, 180 + k * 180, 400 + 12 * math.sin(t * 5 + k), 84 * eob(tk / 0.25) + 1, (255, 214, 10) if tk < 0.35 or int(t * 5) % 6 > k else (206, 200, 190))
    return img, 0

@shot
def s05(t, D, T):   # ¡le pongo un ladrillo!
    b = t > tl(4, 0.62); cam = Cam(540, 1200, 1.2 + t * 0.06)
    dr = Lienzo(cam); ur(dr, t)
    inf = sumerio(dr, 690, 2000, 0.95, t, mouth=boca(4, t), expr="angry" if t < tl(4, 0.3) else "furia", arms=(40, 165) if not b else (40, 70), elbows=(60, 10) if not b else (40, 10), look=(-0.5, 0.1))
    if not b and t > tl(4, 0.28): hx, hy = inf["hands"][1]; dr.rrect(hx - 100, hy - 100, hx + 100, hy - 10, 10, LAD_D); dr.rrect(hx - 100, hy - 112, hx + 100, hy - 60, 10, LAD)
    NV(dr, 235, 1980, 0.66, t, arms=(20, 20) if not b else (150, 150), elbows=(0, 0) if not b else (30, 30), expr="nervous" if not b else "shock", look=(0.7, -0.4), sweat=True, squash=1.0 if not b else 0.8)
    if b:   # ladrillo volando hacia la cámara
        u = clamp((t - tl(4, 0.62)) / 0.45); k = lerp(0.6, 3.4, u * u); bx, by = lerp(800, 430, u), lerp(1000, 1230, u) - 120 * math.sin(math.pi * u)
        if u < 1: dr.poly([(bx - 80 * k, by - 30 * k), (bx + 60 * k, by - 55 * k), (bx + 90 * k, by + 20 * k), (bx - 50 * k, by + 48 * k)], LAD); dr.poly([(bx - 50 * k, by + 48 * k), (bx + 90 * k, by + 20 * k), (bx + 90 * k, by + 46 * k), (bx - 48 * k, by + 74 * k)], LAD_D)
    f_ = tinta(dr); img = acabado(f_, T); t2 = t - tl(4, 0.62) - 0.42
    if t2 > 0: burst(img, "¡PUM!", 540, 560, 230, t2, col=(255, 120, 60), ang=-9)
    return img, 7 if 0 < t2 < 0.35 else 0

@shot
def s06(t, D, T):   # dato real: la tablilla
    z2 = t > tl(5, 0.62); cam = Cam(540, 1000, (1.0 + t * 0.03) if not z2 else 0.92 + (t - tl(5, 0.62)) * 0.03)
    dr = Lienzo(cam, bg=(60, 34, 30)); dr.rrect(-900, -900, 2000, 2900, 0, (126, 72, 52))
    for j in range(9): dr.line([(-900, 80 + j * 260), (2000, 60 + j * 260)], (108, 60, 44), 8, nolin=True)
    pr = clamp((t - 0.3) / (tl(5, 0.6) - 0.3)); tablilla(dr, 540, 960, 1.42, pr)
    if not z2:   # mano con punzón de caña
        n = int(54 * pr); r, c = divmod(min(n, 53), 6); px, py = 540 + (-140 + c * 58) * 1.42, 960 + (-240 + r * 60) * 1.42 + 8 * abs(math.sin(t * 22))
        dr.line([(px, py), (px + 190, py - 210)], (230, 200, 120), 26); dr.ell(px + 150, py - 90, 84, 72, (222, 160, 112)); dr.line([(px + 190, py - 70), (px + 620, py + 260)], (60, 130, 70), 170); dr.line([(px + 90, py - 130), (px + 150, py - 150)], (222, 160, 112), 44); dr.line([(px + 92, py - 78), (px + 150, py - 90)], (222, 160, 112), 44)
    f_ = tinta(dr); add_glow(f_, *cam.p(420, 700), 420, (255, 210, 150), 0.22); img = acabado(f_, T)
    ficha(img, t, "DATO REAL", 220)
    if z2: ficha(img, t - tl(5, 0.62), "RÉCORD GUINNESS", 1250, col=(250, 240, 210), fg=(40, 40, 60), size=70); ficha(img, t - tl(5, 0.74), "QUEJA DE CLIENTE MÁS ANTIGUA", 1400, col=(255, 120, 90), fg=(255, 255, 255), size=44) if t > tl(5, 0.74) else None
    return img, 0

@shot
def s07(t, D, T):   # Nico por el teléfono de barro
    cam = Cam(540, 1370, 1.75 + t * 0.05)
    dr = Lienzo(cam); ur(dr, t, zig=False, gy=1500)
    inf = NV(dr, 500, 1990, 0.95, t, arms=(40, 70), elbows=(40, 82), expr="nervous", mouth=boca(6, t), look=(0.6, 0), sweat=True)
    hx, hy = 735, 1400
    dr.line([(hx + 30, hy + 10), (900, 1440 + 12 * math.sin(t * 14)), (1250, 1380)], (250, 244, 226), 9); vaso(dr, hx - 6, hy, 1.15)
    f_ = tinta(dr); img = acabado(f_, T)
    if t < 0.8: burst(img, "¡RIIING!", 760, 420, 120, t, col=(120, 240, 240), ang=8)
    return img, 2 if t < 0.5 else 0

def bodega(dr, t):
    dr.rrect(-900, -900, 2000, 2900, 0, (112, 62, 70))
    for r in range(16):
        y = -60 + r * 110; dr.line([(-900, y), (2000, y)], (94, 50, 60), 7, nolin=True)
        for j in range(12): x = -700 + j * 220 + (r % 2) * 110; dr.line([(x, y), (x, y + 110)], (94, 50, 60), 7, nolin=True)
    dr.rrect(-40, 640, 240, 1060, 130, (255, 206, 130)); dr.ell(110, 820, 50, 50, (255, 244, 200), nolin=True)   # ventana al atardecer
    dr.rrect(-900, 1560, 2000, 2900, 0, (150, 92, 76))
    for r in range(5):
        for j in range(5 - r): lingote(dr, 730 + j * 175 + r * 88, 1620 - r * 74, 0.95, mix(COBRE, (255, 200, 120), 0.12 * (j % 2)))

@shot
def s08(t, D, T):   # Ea-nasir, el descarado
    b = t > tl(7, 0.6); cam = Cam(540 if not b else 480, 1180, (1.2 if not b else 1.55) + t * 0.03)
    dr = Lienzo(cam, bg=(80, 44, 50)); bodega(dr, t)
    inf = sumerio(dr, 450, 1990, 1.02, t, mouth=boca(7, t), expr="smug", arms=(35, 75) if not b else (35, 110), elbows=(60, 85) if not b else (60, -10 + 30 * math.sin(t * 9)), look=(0.4, 0), **EA)
    if not b: hx, hy = inf["hands"][1]; dr.line([(hx, hy), (900, 1400 + 10 * math.sin(t * 14)), (1300, 1250)], (250, 244, 226), 9); vaso(dr, hx - 6, hy - 10, 1.1)
    f_ = tinta(dr); add_glow(f_, *cam.p(110, 820), 260, (255, 210, 140), 0.4); img = acabado(f_, T)
    if not b: tarjeta_nombre(img, t, "EA-NASIR", "mercader de cobre… «fino»", col=(130, 50, 140))
    else: burst(img, "¡QUE SE VAYA!", 540, 430, 124, t - tl(7, 0.68), col=(255, 130, 220), ang=-6) if t > tl(7, 0.68) else None
    return img, 0

_RT = np.random.default_rng(3).random((40, 3))
@shot
def s09(t, D, T):   # sus quejas: excavación con muchas tablillas
    b = t > tl(8, 0.42); cam = Cam(540, 1080, 1.0 + t * 0.03)
    if not b:
        dr = Lienzo(cam, bg=(60, 34, 30)); dr.rrect(-900, -900, 2000, 2900, 0, (126, 72, 52)); tablilla(dr, 540, 1010, 1.5, 1.0, seed=2)
        k = clamp((t - 0.3) / 0.6)   # resaltador turquesa sobre dos renglones
        f_ = tinta(dr); img = acabado(f_, T); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for j in range(2): d.rounded_rectangle([250, 960 + j * 92, 250 + max(30, 590 * clamp(k * 2 - j)), 1038 + j * 92], radius=20, fill=(60, 230, 240, 120))
        img.paste(lay, (0, 0), lay)
        d = ImageDraw.Draw(img); d.rounded_rectangle([90, 250, 990, 470], radius=40, fill=(255, 255, 255), outline=INK, width=8); d.text((540, 318), "«Si los quieres, llévatelos.", font=font(54), fill=INK, anchor="mm"); d.text((540, 398), "Si no, ¡vete!»", font=font(64), fill=(200, 50, 46), anchor="mm")
        return img, 0
    t2 = t - tl(8, 0.42); dr = Lienzo(cam, bg=(90, 56, 40)); cielo_degradado(dr, -900, 760, (96, 170, 200), (255, 226, 170))
    dr.rrect(-900, 700, 2000, 2900, 0, (222, 174, 112)); dr.poly([(60, 780), (1020, 780), (930, 1900), (150, 1900)], (150, 96, 62))   # foso
    for r in range(5): dr.line([(80 + r * 14, 920 + r * 150), (1000 - r * 14, 920 + r * 150)], (128, 80, 52), 10, nolin=True)
    for sx, x0 in ((1, 60), (-1, 1020)):   # muros de su casa
        dr.poly([(x0, 700), (x0 + sx * 150, 700), (x0 + sx * 190, 1500), (x0 + sx * 60, 1500)], LAD, shade=True)
        for r in range(7): dr.line([(x0 + sx * (6 + r * 7), 780 + r * 100), (x0 + sx * (150 + r * 5), 780 + r * 100)], LAD_D, 7, nolin=True)
    n = min(26, int(t2 / 0.06))
    for k in range(n):
        r = 0 if k < 8 else 1 if k < 15 else 2 if k < 21 else 3 if k < 25 else 4; c = k - (0, 8, 15, 21, 25)[r]; m = (8, 7, 6, 4, 1)[r]
        u = clamp((t2 - k * 0.06) / 0.22); y = lerp(400, 1440 - r * 128, u * u); tablilla(dr, 540 + (c - (m - 1) / 2) * 112 + 12 * (_RT[k, 0] - 0.5), y, 0.24, col=mix(BARRO, BARRO_L, _RT[k, 1]), cara=True)
    f_ = tinta(dr); img = acabado(f_, T)
    ficha(img, t2, "LA CASA DE EA-NASIR", 230, col=(130, 50, 140), fg=(255, 255, 255), size=64)
    if t > tl(8, 0.78): burst(img, "¡MÁS QUEJAS!", 540, 520, 130, t - tl(8, 0.78), col=(255, 120, 80), ang=-5)
    return img, 2 if t2 < 1.4 else 0

@shot
def s10(t, D, T):   # caos: fila de clientes y Nico sin barro
    b = t > tl(9, 0.62); cam = Cam(540, 1330, 1.08 + t * 0.02) if not b else Cam(540, 1270, 1.7 + t * 0.03)
    dr = Lienzo(cam); ur(dr, t, zig=not b)
    if not b:
        for k, c in enumerate(CLI): sumerio(dr, (130, 940, 560)[k], (1800, 1790, 1500)[k], 0.74, t + k, mouth=abs(math.sin(t * 9 + k)), expr="furia", arms=(150, 150 - 20 * math.sin(t * 10 + k)), elbows=(10, 10), **c)
    NV(dr, 520, 2040 if not b else 1990, 0.86 if not b else 0.92, t, arms=(150, 150), elbows=(45, 45), expr="shock" if not b else "worried", mouth=boca(9, t), sweat=True, look=(0.5 * math.sin(t * 8), 0) if not b else (0, 0.3))
    mostrador(dr, 540, 2080, 1.0, t, pila=6 if not b else 0)
    f_ = tinta(dr)
    img = acabado(f_, T); d = ImageDraw.Draw(img)
    if not b: ficha(img, t, "TURNO 1.874", 230, col=(214, 50, 46), fg=(255, 255, 255))
    else: burst(img, "¡SIN BARRO!", 540, 400, 140, t - tl(9, 0.72), col=(255, 190, 110), ang=6) if t > tl(9, 0.72) else None
    return img, 2 if not b else 0

@shot
def s11(t, D, T):   # ¿y mi dinero?
    cam = Cam(540, 1190, 1.9 + t * 0.35)
    dr = Lienzo(cam); ur(dr, t, zig=False)
    sumerio(dr, 540, 1980, 1.0, t + 1, mouth=boca(10, t), expr="angry", arms=(20, 20), look=(0, 0))
    f_ = tinta(dr); return acabado(f_, T), 0

@shot
def s12(t, D, T):   # "su reclamo es muy importante": música de espera
    cam = Cam(540, 1420, 1.5 + t * 0.03)
    dr = Lienzo(cam); ur(dr, t, zig=False)
    NV(dr, 540, 1990, 0.92, t, arms=(50, 50), elbows=(95 + 4 * math.sin(t * 4), 95 - 4 * math.sin(t * 4)), expr="happy_eyes", mouth=boca(11, t), lean=0.12 * math.sin(t * 3))
    mostrador(dr, 540, 2080, 1.0, t, pila=0)
    f_ = tinta(dr); img = acabado(f_, T); d = ImageDraw.Draw(img)
    for k in range(6):   # notas de la música de espera
        u = (t * 0.45 + k / 6) % 1; x = (130 if k % 2 else 950) + 50 * math.sin(u * 7 + k); y = 1300 - 800 * u; r = 24
        d.ellipse([x - r, y - r * 0.75, x + r, y + r * 0.75], fill=TURQ, outline=INK, width=5); d.line([(x + r - 4, y), (x + r - 4, y - 92)], fill=INK, width=12); d.line([(x + r - 4, y - 90), (x + r + 30, y - 66)], fill=INK, width=14)
    if t > tl(11, 0.3): ficha(img, t - tl(11, 0.3), "TIEMPO DE ESPERA:", 220, col=(40, 44, 60), fg=(120, 240, 240), size=66)
    if t > tl(11, 0.6): n = int(lerp(1, 3775, ease((t - tl(11, 0.6)) / 1.2))); ficha(img, t - tl(11, 0.6), f"{n:,} AÑOS".replace(",", "."), 366, col=(255, 214, 10), size=92)
    return img, 0

def museo(dr, t):
    dr.rrect(-900, -900, 2000, 2900, 0, (44, 52, 84)); dr.rrect(-900, 1480, 2000, 2900, 0, (84, 72, 92))
    for j in range(-3, 9): dr.line([(540 + j * 150 - 450 + 0, 1480), (540 + (j * 150 - 450) * 2.4, 2500)], (70, 60, 80), 7, nolin=True)
    dr.rrect(-900, 1440, 2000, 1486, 0, (120, 108, 130))
    for x in (-160, 1000):   # cuadros y columnas
        dr.rrect(x, 620, x + 240, 960, 8, (200, 160, 70)); dr.rrect(x + 26, 646, x + 214, 934, 0, (70, 120, 150)); dr.ell(x + 120, 790, 60, 70, (226, 170, 120))
def vitrina(dr, x, gy, t):
    dr.rrect(x - 190, gy - 420, x + 190, gy, 10, (230, 228, 236), shade=True); dr.rrect(x - 210, gy - 450, x + 210, gy - 410, 8, (250, 250, 252))
    dr.rrect(x - 180, gy - 960, x + 180, gy - 450, 12, (120, 170, 196)); tablilla(dr, x, gy - 690, 0.66, 1.0, seed=0)
    dr.line([(x - 140, gy - 900), (x - 60, gy - 940)], (230, 250, 255), 12, nolin=True); dr.line([(x - 140, gy - 840), (x - 20, gy - 936)], (230, 250, 255), 7, nolin=True)
    dr.rrect(x - 130, gy - 350, x + 130, gy - 250, 8, (240, 200, 90)); dr.text(x, gy - 318, "UR", 44, INK); dr.text(x, gy - 276, "1750 a. C.", 34, INK)

@shot
def s13(t, D, T):   # museo, casi 4.000 años después
    cam = Cam(540, 1080, 1.05 + t * 0.1)
    dr = Lienzo(cam, bg=(30, 34, 60)); museo(dr, t); vitrina(dr, 540, 1720, t)
    f_ = tinta(dr); add_cono(f_, cam.p(540, 0)[0], cam.p(0, 120)[1], cam.p(0, 1300)[1], 120, 640, (255, 236, 190), 0.42); img = acabado(f_, T)
    cartel(img, t, "HOY", "EN UN MUSEO…", y=240)
    return img, 0

@shot
def s14(t, D, T):   # ¡sigo esperando!
    cam = Cam(540, 1230, 1.12 + 0.05 * eob(t / 0.3) + t * 0.02)
    dr = Lienzo(cam, bg=(30, 34, 60)); museo(dr, t); vitrina(dr, 880, 1760, t)
    u = eob(t / 0.35)
    inf = sumerio(dr, lerp(-100, 400, u), 2000, 1.0, t, mouth=boca(13, t), expr="furia" if t > 0.15 else "angry", arms=(30, 78), elbows=(60, 84), look=(0.3, 0), robe=(104, 140, 108), chal=(226, 220, 200), barba=(240, 240, 246), blen=2.9, gorro="calvo", viejo=True)
    hx, hy = inf["hands"][1]; dr.line([(hx, hy + 30), (hx + 60, hy + 320), (hx - 60, 2080)], (250, 244, 226), 9); vaso(dr, hx - 6, hy - 10, 1.1)
    f_ = tinta(dr); add_cono(f_, cam.p(400, 0)[0], cam.p(0, 100)[1], cam.p(0, 2000)[1], 160, 900, (255, 236, 190), 0.3); img = acabado(f_, T)
    ficha(img, t, "EN ESPERA: 3.775 AÑOS", 230, col=(255, 214, 10), size=64)
    return img, 3 if 0.2 < t < 0.6 else 0

@shot
def s15(t, D, T):   # cierre con pregunta + portal
    cam = Cam(540, 1380, 1.0)
    dr = Lienzo(cam, bg=(18, 10, 30)); ur(dr, t)
    o = eob(t / 0.4) * (1 - ease((t - D + 0.7) / 0.6)); portal(dr, 540, 1380, 320, t, o)
    if t < D - 0.8:
        sumerio(dr, 880, 1960, 0.62, t, expr="angry", arms=(40, 40), elbows=(70, 70), robe=(104, 140, 108), chal=(226, 220, 200), barba=(240, 240, 246), blen=2.6, gorro="calvo", viejo=True, look=(-0.7, 0))
        NV(dr, 420, 2000, 0.92, t, arms=(20, 150), elbows=(0, 20 + 15 * math.sin(t * 9)), expr="happy", mouth=boca(14, t))
    f_ = tinta(dr); add_glow(f_, *cam.p(540, 1380), 420, (150, 120, 255), 0.12 * max(0, o)); img = acabado(f_, T)
    if t < tl(14, 0.62):
        d = ImageDraw.Draw(img); k = eob(t / 0.3); d.rounded_rectangle([110, 280, 970, 490], radius=36, fill=(255, 214, 10), outline=INK, width=8)
        d.text((540, 345), "¿QUÉ NEGOCIO", font=font(68 * k + 1), fill=INK, anchor="mm"); d.text((540, 430), "LLEVO A OTRA ÉPOCA?", font=font(60 * k + 1), fill=INK, anchor="mm")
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
def make_audio(path):
    from scipy.signal import butter, sosfilt
    sr = SR; n = int(TOTAL * sr) + sr; out = np.zeros(n)
    rng = np.random.default_rng(13)
    def add(s, sig, g=1.0):
        i0 = int(s * sr); i1 = min(n, i0 + len(sig))
        if 0 <= i0 < n: out[i0:i1] += g * sig[:i1 - i0]
    def seg(d): return np.arange(int(d * sr)) / sr
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    noise = rng.standard_normal(n)
    bp = lambda lo, hi: sosfilt(butter(2, [lo, hi], btype="band", fs=sr, output="sos"), noise)
    wh = bp(400, 3500); clk = bp(1500, 6000)
    def violin(f0, d=0.3):   # violín nórdico (sierra suave con vibrato)
        x = seg(d); ph = 2 * np.pi * f0 * x + 0.3 * np.sin(2 * np.pi * 5.5 * x)
        return np.minimum(1, x * 30) * np.exp(-x * 3) * (np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph))
    def tambor(f0=80, d=0.35):
        x = seg(d); return np.exp(-x * 9) * np.sin(2 * np.pi * (f0 + 60 * np.exp(-x * 30)) * x)
    def oud(f0, d=0.4, b=1.0):   # laúd/lira mesopotámica (cuerda pulsada)
        x = seg(d); return b * np.exp(-x * 7) * (np.sin(2 * np.pi * f0 * x) + 0.5 * np.sin(4 * np.pi * f0 * x) + 0.3 * np.sin(6 * np.pi * f0 * x)) * np.minimum(1, x * 300)
    e8 = 60 / 124 / 2; S_ = STARTS
    esc = [62, 63, 66, 67, 69, 70, 73, 74]   # hijaz en re
    mel = [0, None, 2, 3, 4, 3, 2, 1, 2, None, 0, 2, 4, 5, 4, None, 7, None, 5, 4, 3, 4, 2, 1, 0, 1, 2, None, 0, None, None, None]
    k = 0; s = S_[1]; pausa = [(S_[11], S_[13])]
    while s < TOTAL - 1.0:
        if not any(a - 0.1 <= s < b for a, b in pausa):
            if k % 8 in (0, 3, 6): add(s, 0.17 * tambor(70 if k % 8 != 3 else 95))   # darbuka (maqsum)
            if k % 8 in (1, 4, 7):
                x = seg(0.06); add(s, 0.06 * np.exp(-x * 60) * clk[int(s * sr):int(s * sr) + len(x)])
            m = mel[k % 32]
            if m is not None: add(s, 0.06 * oud(hz(esc[m])))
            if k % 16 == 0: x = seg(16 * e8); add(s, 0.02 * np.sin(2 * np.pi * hz(38) * x) * np.minimum(1, x * 4) * np.minimum(1, (16 * e8 - x) * 4))
        k += 1; s += e8
    s = S_[11] + 0.1; k = 0   # música de espera de call center (vibráfono cursi)
    while s < S_[12] - 0.1:
        f0 = hz([72, 76, 79, 84, 83, 79, 76, 74, 77, 81, 84, 81, 79, 76, 74, 71][k % 16]); x = seg(0.5); add(s, 0.07 * np.exp(-x * 5) * (np.sin(2 * np.pi * f0 * x) + 0.2 * np.sin(8 * np.pi * f0 * x))); k += 1; s += 0.2
    for s0 in S_[1:-1]:
        x = seg(0.3); add(s0, 0.2 * wh[int(s0 * sr):int(s0 * sr) + len(x)] * np.sin(np.pi * x / 0.3) ** 2)
    x = seg(1.2); add(0.2, 0.12 * np.sin(2 * np.pi * (200 + 600 * x) * x) * np.sin(np.pi * x / 1.2))   # portal
    def ding(s0, f=1047, g=0.12): x = seg(0.6); add(s0, g * np.exp(-x * 6) * (np.sin(2 * np.pi * f * x) + np.sin(2 * np.pi * f * 1.26 * x)))
    ding(S_[1] + 0.1); add(S_[2] + 0.05, 0.25 * tambor(50, 0.5)); add(S_[2] + tl(2, 0.8), 0.25 * tambor(60, 0.4))
    for j in range(5): ding(S_[3] + tl(3, 0.42) + j * 0.13, 880 * 2 ** (j * 2 / 12), 0.09)
    x = seg(0.45); add(S_[4] + tl(4, 0.62), 0.15 * np.sin(2 * np.pi * (900 - 900 * x) * x) * np.sin(np.pi * x / 0.45))   # silbido del ladrillo
    add(S_[4] + tl(4, 0.62) + 0.42, 0.5 * tambor(45, 0.6)); x = seg(0.3); i0 = int((S_[4] + 2) * sr); add(S_[4] + tl(4, 0.62) + 0.42, 0.25 * np.exp(-x * 14) * clk[i0:i0 + len(x)])
    for j in range(16):   # punzón en el barro
        x = seg(0.06); i0 = int((S_[5] + j * 0.2) * sr); add(S_[5] + 0.35 + j * 0.19, 0.10 * np.exp(-x * 50) * wh[i0:i0 + len(x)])
    ding(S_[5] + tl(5, 0.62), 1319)
    for j in range(2): x = seg(0.3); add(S_[6] + j * 0.36, 0.08 * np.sin(2 * np.pi * 1400 * x) * np.sign(np.sin(2 * np.pi * 22 * x)) * np.minimum(1, (0.3 - x) * 20))   # ring
    add(S_[7] + tl(7, 0.68), 0.25 * tambor(55, 0.5))
    for j in range(26): add(S_[8] + tl(8, 0.42) + 0.2 + j * 0.06, 0.09 * tambor(170 + 12 * (j % 5), 0.12))   # tablillas que caen
    for j in range(5): add(S_[9] + 0.2 + j * 0.33, 0.1 * tambor(130, 0.2))
    x = seg(0.7); add(S_[9] + tl(9, 0.72), 0.12 * np.sin(2 * np.pi * (520 - 300 * x) * x) * np.exp(-x * 3))   # wah
    x = seg(2.4); add(S_[12], 0.06 * (np.sin(2 * np.pi * hz(50) * x) + np.sin(2 * np.pi * hz(57) * x)) * np.sin(np.pi * x / 2.4))   # museo
    add(S_[13] + 0.1, 0.35 * tambor(50, 0.6)); ding(S_[13] + 1.35, 660, 0.1)
    x = seg(1.0); add(S_[14] + DURS[14] - 0.9, 0.12 * np.sin(2 * np.pi * (300 + 600 * x) * x) * np.sin(np.pi * x))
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
