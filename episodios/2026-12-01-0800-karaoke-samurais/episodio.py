#!/usr/bin/env python3
"""¿Qué pasaría si abres un KARAOKE en el Japón de los samuráis? — 08:00 del 2026-12-01 (estilo vector + cómic)."""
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
VOZ_F = sorted(f for f in os.listdir(VOZ_DIR) if f.endswith(".wav"))
VOZ = [wavfile.read(f"{VOZ_DIR}/{f}")[1].astype(np.float32) / 32768 for f in VOZ_F]
SR = 44100; LEAD = 0.1
DURS = [len(v) / SR + LEAD + 0.3 for v in VOZ]
DURS[0] += 0.5; DURS[1] += 0.4; DURS[3] += 0.3; DURS[6] += 0.6; DURS[8] += 0.8; DURS[9] += 0.3; DURS[10] += 0.5; DURS[11] += 1.2
STARTS = np.cumsum([0] + DURS).tolist(); TOTAL = STARTS[-1]
ENV = []
for v in VOZ:
    hop = SR // 60
    e = np.array([np.sqrt(np.mean(v[i:i + hop] ** 2)) for i in range(0, len(v), hop)])
    e = e / (np.percentile(e, 95) + 1e-6); ENV.append(np.convolve(e, np.ones(3) / 3, mode="same"))
def boca(k, t):
    i = int((t - LEAD) * 60)
    return float(np.clip(ENV[k][i] * 1.15 - 0.12, 0, 1)) if 0 <= i < len(ENV[k]) else 0.0

CHUNKS = [
    [("¿Qué pasaría si", []), ("abres un", []), ("KARAOKE…", ["KARAOKE…"]), ("en el Japón", ["Japón"]), ("de los samuráis?", ["samuráis?"])],
    [("Nico cruza el portal", ["portal"]), ("y aparece en", []), ("JAPÓN", ["JAPÓN"]), ("en el año 1600", ["1600"])],
    [("¡Karaoke abierto!", ["¡Karaoke"]), ("¡La primera canción", []), ("es GRATIS!", ["GRATIS!"])],
    [("¿Cantar?", ["¿Cantar?"]), ("Un samurái", []), ("no canta.", ["no"]), ("Un samurái…", []), ("MEDITA", ["MEDITA"])],
    [("Dato real:", ["real:"]), ("karaoke es", []), ("una palabra JAPONESA", ["JAPONESA"]), ("Significa", []), ("ORQUESTA VACÍA", ["ORQUESTA", "VACÍA"])],
    [("Pero Kenji", ["Kenji"]), ("agarra el micrófono…", ["micrófono…"]), ("solo para probar", ["probar"])],
    [("¡Ooooh,", []), ("mi espaaada…", ["espaaada…"]), ("mi amooooor!", ["amooooor!"])],
    [("Y no lo suelta.", ["suelta."]), ("El shogun", ["shogun"]), ("manda a sus NINJAS", ["NINJAS"]), ("a callarlo…", [])],
    [("…pero los ninjas", ["ninjas"]), ("también se ponen", []), ("a CANTAR", ["CANTAR"])],
    [("¡Ya cerramos!", ["cerramos!"]), ("¡Por favor,", []), ("son las TRES", ["TRES"]), ("de la mañana!", [])],
    [("Por algo, en 2004,", ["2004,"]), ("el inventor del karaoke", ["karaoke"]), ("ganó el premio", []), ("Ig Nobel…", ["Nobel…"]), ("¡de la PAZ!", ["PAZ!"])],
    [("¿Qué negocio llevo", ["negocio"]), ("a otra época?", ["época?"]), ("¡Coméntalo!", ["¡Coméntalo!"]), ("Nos vemos en otro", []), ("mundo hipotético", ["hipotético"])],
]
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

def reloj(img, x, y, txt, col=(255, 255, 255), t=1.0):
    k = eob(t / 0.25); d = ImageDraw.Draw(img); r = 120 * k
    if r < 2: return
    d.ellipse([x - r, y - r, x + r, y + r], fill=(250, 250, 250), outline=INK, width=10)
    d.rectangle([x - 18 * k, y - r - 34 * k, x + 18 * k, y - r], fill=INK)
    d.text((x, y), txt, font=font(70 * k), fill=col, anchor="mm", stroke_width=int(6 * k), stroke_fill=INK)



# ------------------------------------------------------------ Japón 1600
ATARD = ((120, 70, 150), (255, 170, 120))
NOCHE = ((18, 20, 60), (70, 50, 110))
def cielo(dr, t, top=ATARD[0], bot=ATARD[1], sol=(800, 820), solr=120, solc=(255, 220, 160), estrellas=False):
    dr.rrect(-700, 1000, 1800, 2700, 0, bot, nolin=True)
    for k in range(6):
        u = k / 5; c = tuple(int(lerp(top[i], bot[i], u)) for i in range(3))
        dr.rrect(-700, -900 + k * 330, 1800, -900 + (k + 1) * 330 + 2, 0, c, nolin=True)
    if estrellas:
        for k in range(40):
            x = (k * 397) % 2200 - 600; y = (k * 211) % 1100 - 500
            if (t * 2 + k) % 3 > 0.4: dr.ell(x, y, 5, 5, (255, 250, 220), nolin=True)
    if sol: dr.ell(sol[0], sol[1], solr, solr, solc, nolin=True)

def fuji(dr, gy, col=(110, 96, 150), cold=(90, 78, 126)):
    cx, w, h = 640, 900, 620
    dr.poly([(cx - w, gy), (cx - 90, gy - h), (cx + 90, gy - h), (cx + w, gy)], col)
    dr.poly([(cx + 10, gy - h), (cx + 90, gy - h), (cx + w, gy), (cx + 200, gy)], cold, nolin=True)
    dr.poly([(cx - 90, gy - h), (cx + 90, gy - h), (cx + 200, gy - h + 170), (cx + 90, gy - h + 120), (cx + 20, gy - h + 190), (cx - 60, gy - h + 120), (cx - 200, gy - h + 170)], (250, 246, 255))

def pagoda(dr, x, base, s=1.0, col=(170, 50, 50), roof=(54, 50, 66)):
    S = lambda v: v * s
    for k in range(4):
        w = S(170 - k * 26); y0 = base - S(k * 150)
        dr.rrect(x - w * 0.62, y0 - S(110), x + w * 0.62, y0, 0, col, shade=True)
        dr.poly([(x - w - S(40), y0 - S(110)), (x + w + S(40), y0 - S(110)), (x + w * 0.5, y0 - S(160)), (x - w * 0.5, y0 - S(160))], roof)
        dr.poly([(x - w - S(40), y0 - S(110)), (x - w - S(60), y0 - S(140)), (x - w, y0 - S(120))], roof)
        dr.poly([(x + w + S(40), y0 - S(110)), (x + w + S(60), y0 - S(140)), (x + w, y0 - S(120))], roof)
    dr.line([(x, base - S(600)), (x, base - S(760))], (200, 170, 80), S(10))
    for k in range(4): dr.ell(x, base - S(630 + k * 30), S(18 - k * 2), S(7), (200, 170, 80), nolin=True)

def cerezo(dr, x, gy, s=1.0, t=0):
    S = lambda v: v * s
    dr.poly([(x - S(22), gy), (x + S(22), gy), (x + S(10), gy - S(260)), (x + S(80), gy - S(380)), (x + S(60), gy - S(390)), (x - S(5), gy - S(300)), (x - S(70), gy - S(370)), (x - S(86), gy - S(356)), (x - S(14), gy - S(250))], (90, 56, 50))
    for (dx, dy, r) in ((-120, -400, 110), (0, -460, 130), (120, -400, 110), (-60, -340, 90), (70, -330, 90)):
        dr.ell(x + S(dx), gy + S(dy), S(r), S(r * 0.8), (250, 176, 206), shade=True)
    for k in range(6):
        ph = (t * 0.35 + k * 0.17) % 1
        dr.ell(x + S(-200 + k * 80) + math.sin(t * 2 + k) * S(30), gy - S(380) + ph * S(500), S(10), S(7), (255, 196, 220), nolin=True)

def casa(dr, x, gy, s=1.0, luz=False):
    S = lambda v: v * s
    dr.rrect(x - S(200), gy - S(240), x + S(200), gy, 0, (236, 224, 196), shade=True)
    for k in range(5): dr.line([(x - S(200) + k * S(100), gy - S(240)), (x - S(200) + k * S(100), gy)], (110, 74, 50), S(10))
    dr.line([(x - S(200), gy - S(120)), (x + S(200), gy - S(120))], (110, 74, 50), S(8))
    if luz:
        for k in range(4): dr.rrect(x - S(190) + k * S(100), gy - S(230), x - S(110) + k * S(100), gy - S(130), 0, (255, 220, 140), nolin=True)
    dr.poly([(x - S(270), gy - S(230)), (x + S(270), gy - S(230)), (x + S(160), gy - S(360)), (x - S(160), gy - S(360))], (60, 58, 74))
    dr.poly([(x - S(270), gy - S(230)), (x - S(300), gy - S(270)), (x - S(240), gy - S(250))], (60, 58, 74))
    dr.poly([(x + S(270), gy - S(230)), (x + S(300), gy - S(270)), (x + S(240), gy - S(250))], (60, 58, 74))

def farol(dr, x, y, s=1.0, col=(220, 60, 50), t=0):
    S = lambda v: v * s; sw = math.sin(t * 2 + x) * S(6)
    dr.line([(x, y - S(80)), (x + sw, y - S(40))], INK, S(4))
    dr.ell(x + sw, y, S(46), S(58), col, shade=True)
    for k in (-1, 0, 1): dr.line([(x + sw + k * S(22), y - S(50)), (x + sw + k * S(22), y + S(50))], tuple(int(v * 0.75) for v in col), S(3), nolin=True)
    dr.rrect(x + sw - S(30), y - S(64), x + sw + S(30), y - S(50), S(3), INK)
    dr.rrect(x + sw - S(30), y + S(50), x + sw + S(30), y + S(64), S(3), INK)

def aldea(dr, t, gy=1250, noche=False, pag=True):
    if noche: cielo(dr, t, *NOCHE, sol=(820, 300), solr=90, solc=(250, 246, 220), estrellas=True)
    else: cielo(dr, t)
    fuji(dr, gy - 120, *(((60, 60, 110), (48, 48, 92)) if noche else ((140, 110, 160), (116, 90, 138))))
    if pag: pagoda(dr, 880, gy - 60, 0.75, col=(120, 40, 50) if noche else (176, 56, 52))
    for k, x in enumerate((-240, 150, 560, 1300)):
        casa(dr, x, gy - 20 + (k % 2) * 20, 0.8, luz=noche or k % 2 == 0)
    dr.rrect(-700, gy, 1800, 2700, 0, (120, 104, 120) if noche else (206, 180, 150))
    for k in range(9):
        yy = gy + 30 + k * k * 12 + k * 26
        dr.line([(-700, yy), (1800, yy + 6)], (100, 88, 104) if noche else (186, 160, 132), 4, nolin=True)

def mic(dr, x, y, s=1.0, ang=0.0):
    S = lambda v: v * s; a = math.radians(ang)
    ex, ey = x + math.sin(a) * S(150), y + math.cos(a) * S(150)
    dr.line([(x, y), (ex, ey)], (40, 40, 50), S(34))
    dr.ell(x + math.sin(a) * S(14), y + math.cos(a) * S(14), S(24), S(12), TURQ)
    dr.ell(x - math.sin(a) * S(40), y - math.cos(a) * S(40), S(50), S(50), (170, 176, 190), shade=True)
    for k in (-1, 0, 1): dr.line([(x - math.sin(a) * S(40) + k * S(20), y - math.cos(a) * S(40) - S(44)), (x - math.sin(a) * S(40) + k * S(20), y - math.cos(a) * S(40) + S(44))], (120, 126, 140), S(4), nolin=True)

def pantalla(dr, x, y, w, h, t, lineas=3, prog=0.0):
    dr.rrect(x - w / 2 - 20, y - h / 2 - 20, x + w / 2 + 20, y + h / 2 + 20, 10, (110, 74, 50))
    dr.rrect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, 6, (250, 242, 220))
    for k in range(lineas):
        yy = y - h / 2 + h * (k + 0.6) / (lineas + 0.4)
        L = w * (0.75 - 0.12 * (k % 2))
        dr.rrect(x - L / 2, yy - 10, x + L / 2, yy + 10, 8, (90, 80, 90), nolin=True)
        if k == 0: dr.rrect(x - L / 2, yy - 10, x - L / 2 + L * clamp(prog), yy + 10, 8, TURQ, nolin=True)
    dr.ell(x + w / 2 - 40, y - h / 2 + 40, 16, 16, (220, 40, 40), nolin=True)

def nota(dr, x, y, s=1.0, col=(255, 230, 80)):
    S = lambda v: v * s
    dr.ell(x, y, S(26), S(20), col); dr.line([(x + S(22), y), (x + S(22), y - S(80))], col, S(9)); dr.line([(x + S(22), y - S(80)), (x + S(52), y - S(56))], col, S(9))

def kenji(dr, x, y, s, t, mouth=0.0, expr="angry", arms=(20, 20), look=(0, 0), eyes_closed=False):
    """Samurái viejo gruñón: kimono rojo oscuro con hombreras, barba y bigote canosos, moño, katana."""
    S = lambda v: v * s; skin = (236, 190, 150); bob = S(5) * math.sin(t * 2.1)
    for sx in (-1, 1):
        dr.poly([(x + sx * S(10), y - S(260)), (x + sx * S(150), y - S(20)), (x + sx * S(30), y - S(20))], (50, 50, 64))
        dr.ell(x + sx * S(90), y - S(10), S(50), S(18), (196, 160, 110))
    dr.rrect(x - S(150), y - S(560) + bob, x + S(150), y - S(220), S(70), (150, 36, 44), shade=True)
    dr.poly([(x - S(60), y - S(560) + bob), (x - S(30), y - S(560) + bob), (x + S(40), y - S(330)), (x + S(10), y - S(330))], (246, 244, 236))
    dr.rrect(x - S(152), y - S(320), x + S(152), y - S(270), S(8), (230, 190, 60))
    # katana en la cintura
    dr.line([(x - S(220), y - S(250)), (x + S(120), y - S(330))], (30, 26, 34), S(22))
    dr.line([(x + S(100), y - S(326)), (x + S(200), y - S(350))], (200, 60, 50), S(18))
    for sx in (-1, 1):   # hombreras de armadura
        dr.rrect(x + sx * S(150) - S(80), y - S(580) + bob, x + sx * S(150) + S(80), y - S(470) + bob, S(18), (60, 56, 70))
        for k in range(3): dr.line([(x + sx * S(150) - S(76), y - S(550) + bob + k * S(30)), (x + sx * S(150) + S(76), y - S(550) + bob + k * S(30))], (200, 160, 60), S(5), nolin=True)
    hands = []
    for sx, a in ((-1, arms[0]), (1, arms[1])):
        shx, shy = x + sx * S(140), y - S(500) + bob
        ar = math.radians(a); hx_, hy_ = shx + sx * math.sin(ar) * S(220), shy + math.cos(ar) * S(220)
        dr.line([(shx, shy), (hx_, hy_)], (150, 36, 44), S(56)); dr.ell(hx_, hy_, S(32), S(32), skin); hands.append((hx_, hy_))
    hx, hy = x, y - S(720) + bob
    dr.ell(hx, hy, S(158), S(160), skin, shade=True)
    dr.chord(hx, hy - S(40), S(160), S(140), 200, 340, (200, 200, 206))
    dr.rrect(hx - S(26), hy - S(230), hx + S(26), hy - S(150), S(14), (200, 200, 206))
    dr.rrect(hx - S(50), hy - S(244), hx + S(50), hy - S(214), S(12), (200, 200, 206))
    for sx in (-1, 1): dr.ell(hx + sx * S(150), hy - S(20), S(40), S(70), (200, 200, 206))
    dr.poly([(hx - S(90), hy + S(100)), (hx + S(90), hy + S(100)), (hx + S(40), hy + S(250)), (hx, hy + S(270)), (hx - S(40), hy + S(250))], (226, 226, 232))
    dr.ell(hx, hy + S(40), S(30), S(28), (220, 168, 130))
    mo = clamp(mouth)
    if mo > 0.06: dr.ell(hx, hy + S(115), S(40 + 10 * mo), S(10 + 40 * mo), (110, 30, 40))
    else: dr.line([(hx - S(34), hy + S(115)), (hx + S(34), hy + S(112))], (110, 30, 40), S(9))
    for sx in (-1, 1): dr.poly([(hx, hy + S(80)), (hx + sx * S(120), hy + S(110)), (hx + sx * S(130), hy + S(140)), (hx + sx * S(20), hy + S(98))], (236, 236, 240))
    blink = (t % 3.1) < 0.12
    for sx in (-1, 1):
        ex, ey = hx + sx * S(60), hy - S(10)
        if eyes_closed or blink:
            dr.chord(ex, ey + S(4), S(30), S(18), 0, 180, INK) if eyes_closed else dr.rrect(ex - S(30), ey - S(4), ex + S(30), ey + S(6), S(4), INK)
            if eyes_closed: dr.chord(ex, ey, S(28), S(14), 0, 180, skin)
        else:
            big = 1.25 if expr == "shock" else 1.0
            dr.ell(ex, ey, S(26) * big, S(30) * big, (255, 255, 255)); dr.ell(ex + look[0] * S(9), ey + look[1] * S(9), S(12), S(15), INK)
        tilt = {"angry": 24, "happy": -10, "shock": -14, "sing": -20}.get(expr, 0) * sx
        dr.line([(ex - S(40), ey - S(48) + S(tilt) * 0.5), (ex + S(40), ey - S(48) - S(tilt) * 0.5)], (236, 236, 240), S(18))
    return dict(head=(hx, hy), hands=hands)

def ninja(dr, x, y, s, t, k=0, mouth=0.0, arms=(30, 30), jump=0.0, face=1):
    S = lambda v: v * s; col = (34, 32, 44); bob = S(8) * abs(math.sin(t * 4 + k))
    y = y - jump - bob
    for sx in (-1, 1): dr.rrect(x + sx * S(40) - S(22), y - S(220), x + sx * S(40) + S(22), y, S(14), col)
    dr.rrect(x - S(100), y - S(480), x + S(100), y - S(190), S(60), col, shade=True)
    dr.rrect(x - S(104), y - S(300), x + S(104), y - S(270), S(6), (110, 40, 120))
    for sx, a in ((-1, arms[0]), (1, arms[1])):
        shx, shy = x + sx * S(90), y - S(440)
        ar = math.radians(a); dr.line([(shx, shy), (shx + sx * math.sin(ar) * S(200), shy + math.cos(ar) * S(200))], col, S(40))
    hx, hy = x, y - S(600)
    dr.ell(hx, hy, S(130), S(130), col, shade=True)
    dr.rrect(hx - S(110), hy - S(40), hx + S(110), hy + S(30), S(30), (236, 196, 160))
    for sx in (-1, 1):
        dr.ell(hx + sx * S(46) + face * S(6), hy - S(4), S(22), S(24), (255, 255, 255)); dr.ell(hx + sx * S(46) + face * S(12), hy - S(2), S(10), S(13), INK)
    dr.poly([(hx - face * S(120), hy - S(40)), (hx - face * S(240), hy - S(90) + math.sin(t * 8 + k) * S(20)), (hx - face * S(230), hy - S(40)), (hx - face * S(120), hy - S(20))], (110, 40, 120))
    mo = clamp(mouth)
    if mo > 0.05: dr.ell(hx, hy + S(76), S(26), S(8 + 22 * mo), (70, 20, 30))

def puesto(dr, x, gy, s=1.0, t=0, noche=False):
    S = lambda v: v * s
    for sx in (-1, 1): dr.line([(x + sx * S(330), gy), (x + sx * S(330), gy - S(860))], (110, 60, 40), S(26))
    dr.poly([(x - S(420), gy - S(800)), (x + S(420), gy - S(800)), (x + S(330), gy - S(900)), (x - S(330), gy - S(900))], (60, 58, 74))
    for k in range(7):   # noren (cortinitas)
        x0 = x - S(320) + k * S(92)
        dr.rrect(x0, gy - S(800), x0 + S(84), gy - S(640), S(4), TURQ if k % 2 == 0 else (250, 246, 236))
    dr.rrect(x - S(310), gy - S(960), x + S(310), gy - S(880), S(14), (250, 240, 210))
    dr.text(x, gy - S(920), "KARAOKE NICO", S(54), (170, 40, 40), f=F_BLACK)
    for k, xx in enumerate((-370, 370)): farol(dr, x + S(xx), gy - S(700), s * 0.9, t=t)
    dr.rrect(x - S(330), gy - S(220), x + S(330), gy, S(10), (150, 100, 60), shade=True)

def notas(dr, t, n=8, x0=200, x1=900, y0=500, y1=1300, col=(255, 230, 80), s=1.0):
    for k in range(n):
        ph = (t * 0.5 + k / n) % 1
        nota(dr, x0 + (k * 137) % max(1, (x1 - x0)) + math.sin(t * 3 + k) * 30, y1 - ph * (y1 - y0), s * (0.7 + 0.3 * (k % 3)), col if k % 2 else (120, 230, 255))

def tag(img, txt, col=(170, 40, 40), y=300):
    d = ImageDraw.Draw(img); f = font(38); w = f.getlength(txt) + 60
    d.rounded_rectangle([50, y, 50 + w, y + 80], radius=18, fill=(250, 240, 210), outline=INK, width=6)
    d.text((50 + w / 2, y + 40), txt, font=f, fill=col, anchor="mm")

SHOTS = []
def shot(fn): SHOTS.append(fn); return fn
def tl(k, frac): return LEAD + len(VOZ[k]) / SR * frac

@shot
def s01(t, D, T):   # gancho: Nico samurái con micrófono frente a su karaoke, atardecer y Fuji
    cam = Cam(540, 1080 + 300 - t * 15, 1.12 + t * 0.03)
    dr = Lienzo(cam); aldea(dr, t); cerezo(dr, 60, 1300, 1.0, t)
    puesto(dr, 560, 2050, 0.95, t)
    info = nico(dr, 560, 1960, 0.72, t, traje="samurai", arms=(150, 30), elbows=(-40, 0), expr="happy", look=(-0.3, -0.3))
    hx, hy = info["hands"][0]; mic(dr, hx, hy - 20, 0.9, 200)
    notas(dr, t, 6, 150, 950, 500, 1200)
    f_ = tinta(dr)
    for xx in (-370 * 0.95 + 560, 370 * 0.95 + 560): add_glow(f_, *cam.p(xx, 2050 - 700 * 0.95), 140, (255, 150, 80), 0.5)
    img = acabado(f_, T)
    if t > 0.9: burst(img, "¡KARAOKE!", 540, 470, 150, t - 0.9, col=(255, 210, 60), ang=-7)
    return img, 0

@shot
def s02(t, D, T):   # portal → aldea japonesa
    cam = Cam(540, 1080 + 150 - t * 20, 0.95 + 0.02 * t)
    dr = Lienzo(cam); aldea(dr, t); cerezo(dr, 1000, 1350, 1.1, t)
    o = ease(t / 0.4) * (1 - ease((t - 2.8) / 0.4))
    portal(dr, 260, 1450, 210, t, o)
    u = clamp((t - 0.5) / 0.8)
    if t > 0.5:
        nico(dr, lerp(260, 580, eob(u)), 1900, 0.68, t, traje="samurai", arms=(30, 150) if t > 2 else (20, 20), elbows=(0, 30), expr="shock" if t < 1.8 else "happy", look=(0.4, -0.5))
    f_ = tinta(dr); img = acabado(f_, T)
    if t > 1.5: cartel(img, t - 1.5, "JAPÓN", "AÑO 1600", y=400)
    return img, 0

@shot
def s03(t, D, T):   # Nico en su puesto: karaoke abierto, primera canción gratis
    cam = Cam(540, 1080 + 380, 1.2 + t * 0.03)
    dr = Lienzo(cam); aldea(dr, t, pag=False); pagoda(dr, 980, 1190, 0.6)
    puesto(dr, 540, 2000, 1.0, t)
    pantalla(dr, 300, 1560, 220, 160, t, 3, (t * 0.4) % 1)
    info = nico(dr, 600, 1880, 0.64, t, traje="samurai", arms=(150, 120), elbows=(-50, -30), expr="happy", mouth=boca(2, t), look=(0.3, 0))
    hx, hy = info["hands"][0]; mic(dr, hx, hy - 20, 0.8, 200)
    for k, x in enumerate((60, 1020)):   # aldeanos curiosos
        ninja_like = False
        dr.rrect(x - 80, 2080 - 360, x + 80, 2080, 50, (190, 170, 120) if k else (120, 140, 170), shade=True)
        dr.ell(x, 2080 - 450, 95, 95, (236, 196, 160), shade=True)
        dr.poly([(x - 170, 2080 - 470), (x + 170, 2080 - 470), (x, 2080 - 600)], (200, 176, 110))
        for sx in (-1, 1): dr.ell(x + sx * 34, 2080 - 440, 11, 14, INK, nolin=True)
    f_ = tinta(dr); img = acabado(f_, T)
    if t > tl(2, 0.6): burst(img, "¡GRATIS!", 780, 440, 130, t - tl(2, 0.6), col=(120, 240, 140), ang=6)
    return img, 0

@shot
def s04(t, D, T):   # Kenji: un samurái no canta… medita
    cam = Cam(540, 1060 + 80 - t * 12, 1.5 + t * 0.04)
    dr = Lienzo(cam); aldea(dr, t, pag=False); cerezo(dr, 120, 1300, 1.0, t)
    med = t > tl(3, 0.78)
    kenji(dr, 560, 1880, 1.0, t, mouth=boca(3, t), expr="angry", arms=(20, 20) if not med else (60, 60), look=(-0.5, 0), eyes_closed=med)
    f_ = tinta(dr); img = acabado(f_, T)
    tag(img, "KENJI · samurái")
    if med: burst(img, "…ZEN", 760, 520, 120, t - tl(3, 0.78), col=(180, 220, 255), ang=-4)
    return img, 0

@shot
def s05(t, D, T):   # dato: karaoke = orquesta vacía
    cam = Cam(540, 1080 + 320, 1.05)
    dr = Lienzo(cam, bg=(30, 20, 40))
    dr.rrect(-700, -900, 1800, 2700, 0, (60, 30, 50))
    for k in range(7): dr.rrect(-700 + k * 380, -900, -520 + k * 380, 1400, 0, (90, 36, 56), nolin=True)
    dr.rrect(-700, 1400, 1800, 2700, 0, (120, 80, 56))
    # orquesta vacía: sillas e instrumentos sin músicos
    for k, x in enumerate((200, 450, 700, 950)):
        dr.rrect(x - 70, 1700, x + 70, 1720, 6, (150, 90, 50)); dr.rrect(x - 70, 1560, x - 50, 1860, 4, (150, 90, 50)); dr.rrect(x + 50, 1720, x + 70, 1860, 4, (150, 90, 50))
        if k == 0: dr.ell(x, 1660, 60, 50, (200, 60, 50), shade=True); dr.ell(x, 1625, 60, 16, (240, 230, 210))
        if k == 1: dr.line([(x - 60, 1690), (x + 60, 1590)], (200, 170, 120), 16)
        if k == 2: dr.ell(x, 1640, 50, 70, (180, 120, 60), shade=True); dr.line([(x, 1580), (x, 1440)], (110, 70, 40), 12)
        if k == 3: dr.rrect(x - 60, 1620, x + 60, 1700, 10, (230, 200, 120), shade=True)
    dr.text(540, 1200, "?", 260, (255, 255, 255), stroke=8)
    f_ = tinta(dr); add_cono(f_, 540, 0, 1900, 120, 900, (255, 230, 160), 0.25); img = acabado(f_, T)
    d = ImageDraw.Draw(img)
    if t > tl(4, 0.3):
        k = eob((t - tl(4, 0.3)) / 0.3)
        d.rounded_rectangle([140, 290, 940, 420], radius=30, fill=(255, 214, 10), outline=INK, width=8)
        d.text((540, 355), "KARA = VACÍA", font=font(78 * k + 1), fill=INK, anchor="mm")
    if t > tl(4, 0.7):
        k = eob((t - tl(4, 0.7)) / 0.3)
        d.rounded_rectangle([140, 450, 940, 580], radius=30, fill=(250, 240, 210), outline=INK, width=8)
        d.text((540, 515), "OKE = ORQUESTA", font=font(70 * k + 1), fill=(170, 40, 40), anchor="mm")
    return img, 0

@shot
def s06(t, D, T):   # Kenji agarra el micrófono "solo para probar"
    cam = Cam(540, 1080 + 330, 1.2 + t * 0.04)
    dr = Lienzo(cam); aldea(dr, t, pag=False); puesto(dr, 540, 2000, 1.0, t)
    look = (math.sin(t * 5), 0)
    info = kenji(dr, 380, 1990, 0.62, t, expr="smug" if False else "happy", arms=(20, 140), look=look)
    hx, hy = info["hands"][1]; mic(dr, hx, hy - 30, 0.9, 190)
    nico(dr, 820, 1960, 0.6, t, traje="samurai", arms=(20, 20), expr="smug", look=(-0.6, 0))
    f_ = tinta(dr); img = acabado(f_, T)
    if t > tl(5, 0.6): burst(img, "*solo para probar*", 540, 380, 70, t - tl(5, 0.6), col=(255, 255, 255), ang=4)
    return img, 0

@shot
def s07(t, D, T):   # Kenji canta desafinado; Nico se tapa los oídos; faroles tiemblan
    cam = Cam(500, 1180, 1.45 + t * 0.05, sx=6 * math.sin(t * 40))
    dr = Lienzo(cam); aldea(dr, t, pag=False)
    for x in (120, 400, 680, 960): farol(dr, x + 8 * math.sin(t * 30 + x), 640, 1.1, t=t * 8)
    nico(dr, 950, 2000, 0.6, t, traje="samurai", arms=(170, 170), elbows=(60, 60), expr="nervous", look=(-0.6, 0), sweat=True)
    info = kenji(dr, 460, 1900, 0.95, t, mouth=boca(6, t), expr="sing", arms=(20, 150), eyes_closed=True)
    hx, hy = info["hands"][1]; mic(dr, hx - 20, hy - 20, 1.2, 150)
    notas(dr, t, 10, 80, 1000, 300, 1100, col=(255, 120, 120), s=1.2)
    f_ = tinta(dr); img = acabado(f_, T)
    if t > 0.5: burst(img, "¡DESAFINADO!", 560, 420, 110, t - 0.5, col=(255, 90, 90), ang=-8)
    return img, 6

@shot
def s08(t, D, T):   # noche: los ninjas saltan por los tejados
    cam = Cam(540 + t * 30, 1180, 1.15)
    dr = Lienzo(cam); aldea(dr, t, noche=True)
    for k in range(3):
        u = (t * 0.45 + k * 0.33) % 1
        x = -250 + u * 1600; jump = math.sin(u * math.pi) * 300
        ninja(dr, x, 1500 + k * 140, 0.85, t, k, jump=jump, arms=(130, 50))
    f_ = tinta(dr); add_glow(f_, *cam.p(820, 300), 260, (230, 230, 200), 0.4)
    img = acabado(f_, T)
    if t > tl(7, 0.45): burst(img, "¡NINJAS!", 540, 460, 130, t - tl(7, 0.45), col=(200, 140, 255), ang=-6)
    return img, 0

@shot
def s09(t, D, T):   # los ninjas también cantan con Kenji
    cam = Cam(540, 1080 + 350, 1.12 + t * 0.03)
    dr = Lienzo(cam); aldea(dr, t, noche=True, pag=False); puesto(dr, 540, 2000, 1.0, t, noche=True)
    sing = t > tl(8, 0.3)
    for k, x in enumerate((150, 390, 700, 940)):
        ninja(dr, x, 2040, 0.62, t, k, mouth=(0.5 + 0.5 * math.sin(t * 9 + k)) if sing else 0, arms=(150, 20) if sing and k % 2 else (20, 20), face=1 if x < 540 else -1)
    info = kenji(dr, 540, 2080, 0.6, t, mouth=0.6 + 0.4 * math.sin(t * 7), expr="sing", arms=(20, 150), eyes_closed=True)
    hx, hy = info["hands"][1]; mic(dr, hx - 10, hy - 20, 0.8, 160)
    if sing: notas(dr, t, 12, 60, 1020, 500, 1350)
    f_ = tinta(dr)
    for xx in (170, 910): add_glow(f_, *cam.p(xx, 1370), 160, (255, 150, 80), 0.6)
    img = acabado(f_, T)
    if sing: burst(img, "¡TODOS CANTAN!", 540, 460, 100, t - tl(8, 0.3), col=(255, 220, 60), ang=5)
    return img, 0

@shot
def s10(t, D, T):   # Nico agotado: ¡ya cerramos, son las tres de la mañana!
    cam = Cam(540, 1500, 1.85 + t * 0.06)
    dr = Lienzo(cam); aldea(dr, t, noche=True, pag=False); puesto(dr, 540, 2000, 1.0, t, noche=True)
    notas(dr, t, 6, 200, 900, 900, 1500, s=0.7)
    nico(dr, 540, 1930, 0.7, t, traje="samurai", arms=(160, 160), elbows=(40, 40), expr="worried", mouth=boca(9, t), look=(0, -0.2), sweat=True)
    f_ = tinta(dr); img = acabado(f_, T)
    if t > tl(9, 0.5): reloj(img, 830, 560, "3:00", col=(255, 90, 90), t=t - tl(9, 0.5))
    return img, 0

@shot
def s11(t, D, T):   # Ig Nobel de la Paz: todos abrazados cantando al amanecer
    sk = clamp(t / 1.5)
    top = tuple(int(lerp(a, b, sk)) for a, b in zip(NOCHE[0], (150, 110, 190)))
    bot = tuple(int(lerp(a, b, sk)) for a, b in zip(NOCHE[1], (255, 200, 150)))
    cam = Cam(540, 1700, 1.35)
    dr = Lienzo(cam)
    cielo(dr, t, top=top, bot=bot, sol=(540, 1150 - 120 * sk), solr=130, solc=(255, 230, 170))
    fuji(dr, 1130); dr.rrect(-700, 1250, 1800, 2700, 0, (206, 180, 150))
    for k, x in enumerate((140, 940)): ninja(dr, x, 2080, 0.55, t, k, mouth=0.5 + 0.5 * math.sin(t * 6 + k), arms=(150, 150), face=1 if x < 540 else -1)
    kenji(dr, 380, 2080, 0.56, t, mouth=0.4 + 0.4 * math.sin(t * 6), expr="happy", arms=(120, 120), eyes_closed=True)
    nico(dr, 700, 2060, 0.6, t, traje="samurai", arms=(150, 150), elbows=(10, 10), expr="happy_eyes")
    f_ = tinta(dr); img = acabado(f_, T)
    d = ImageDraw.Draw(img)
    if t > tl(10, 0.45):
        k = eob((t - tl(10, 0.45)) / 0.3)
        d.ellipse([440, 280, 640, 480], fill=(240, 196, 60), outline=INK, width=8)
        d.text((540, 380), "IG", font=font(80 * k + 1), fill=INK, anchor="mm")
        d.rounded_rectangle([110, 510, 970, 690], radius=30, fill=(250, 240, 210), outline=INK, width=8)
        d.text((540, 565), "PREMIO IG NOBEL", font=font(64 * k + 1), fill=(170, 40, 40), anchor="mm")
        d.text((540, 640), "DE LA PAZ · 2004", font=font(56 * k + 1), fill=INK, anchor="mm")
    return img, 0

@shot
def s12(t, D, T):   # cierre con pregunta + portal
    cam = Cam(540, 1080 + 300, 1.0)
    dr = Lienzo(cam, bg=(18, 10, 30)); aldea(dr, t)
    o = 1 - ease((t - D + 1.0) / 0.8)
    portal(dr, 540, 1350, 300, t, o)
    if t < D - 1.2:
        info = nico(dr, 540, 1900, 0.62, t, traje="samurai", arms=(150, 20), elbows=(30, 0), expr="happy", mouth=boca(11, t))
        hx, hy = info["hands"][0]; mic(dr, hx, hy - 20, 0.8, 200)
    f_ = tinta(dr); add_glow(f_, *cam.p(540, 1350), 420, (150, 120, 255), 0.5 * o)
    img = acabado(f_, T)
    if t < tl(11, 0.5):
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
    def koto(f0, d=0.9):
        x = seg(d); return np.exp(-x * 4) * (np.sin(2 * np.pi * f0 * x) + 0.4 * np.sin(4 * np.pi * f0 * x) + 0.15 * np.sin(6 * np.pi * f0 * x)) * (1 - np.exp(-x * 400))
    # escala miyako-bushi (E F A B C), taiko, 96 bpm
    e8 = 60 / 96 / 2
    esc = [64, 65, 69, 71, 72, 76, 77, 81]
    mel = [4, 3, 2, 1, 2, None, 0, 1, 2, 4, 5, 4, 3, None, 2, 1]
    k = 0; s = STARTS[1]
    while s < STARTS[11] + DURS[11] - 1.0:
        night = s > STARTS[7]
        if k % 4 == 0:
            x = seg(0.4); add(s, 0.2 * np.exp(-x * 8) * np.sin(2 * np.pi * (80 - 25 * x) * x))
        if k % 8 == 6:
            x = seg(0.25); add(s, 0.1 * np.exp(-x * 12) * np.sin(2 * np.pi * 130 * x))
        m = mel[k % len(mel)]
        in6 = STARTS[6] <= s < STARTS[7]
        if m is not None and not in6 and k % 2 == 0:
            add(s, 0.045 * koto(hz(esc[m])))
        if in6 and k % 2 == 0:   # pista de "balada" para el canto de Kenji, desafinada
            add(s, 0.04 * koto(hz(esc[m or 0] - 12) * 1.03, 1.2)); add(s, 0.03 * koto(hz(esc[(m or 0)] ) * 0.97, 1.2))
        if night and k % 2 == 1:
            x = seg(0.08); add(s, 0.03 * np.exp(-x * 40) * bp(3000, 8000)[int(s * sr):int(s * sr) + len(x)])
        k += 1; s += e8
    S_ = STARTS
    for s0 in S_[1:-1]:
        x = seg(0.3); add(s0, 0.2 * wh[int(s0 * sr):int(s0 * sr) + len(x)] * np.sin(np.pi * x / 0.3) ** 2)
    x = seg(1.2); add(S_[1] + 0.2, 0.12 * np.sin(2 * np.pi * (200 + 600 * x) * x) * np.sin(np.pi * x / 1.2))
    x = seg(0.6); add(0.9, 0.15 * np.exp(-x * 5) * (np.sin(2 * np.pi * 659 * x) + np.sin(2 * np.pi * 988 * x)))
    x = seg(0.4); add(S_[2] + tl(2, 0.6), 0.15 * np.exp(-x * 6) * np.sin(2 * np.pi * (600 + 500 * x) * x))
    x = seg(2.0); add(S_[3] + tl(3, 0.78), 0.2 * np.exp(-x * 1.5) * (np.sin(2 * np.pi * 220 * x) + 0.5 * np.sin(2 * np.pi * 330 * x)))   # gong zen
    x = seg(1.0); add(S_[5] + tl(5, 0.3), 0.12 * np.sin(2 * np.pi * 180 * x) * (np.sin(2 * np.pi * 3 * x) > 0) * np.exp(-x * 2))   # feedback de micrófono
    x = seg(0.6); add(S_[6] + 0.2, 0.08 * np.sin(2 * np.pi * (2400 + 300 * np.sin(2 * np.pi * 20 * x)) * x) * np.exp(-x * 3))
    for kk in range(4):
        x = seg(0.3); add(S_[7] + 0.3 + kk * 0.5, 0.12 * bp(500, 4000)[:len(x)] * np.sin(np.pi * x / 0.3) ** 2)
    x = seg(1.0); add(S_[8] + tl(8, 0.3), 0.18 * np.exp(-x * 2) * (np.sin(2 * np.pi * 523 * x) + np.sin(2 * np.pi * 659 * x) + np.sin(2 * np.pi * 784 * x)))
    x = seg(1.0); add(S_[9] + tl(9, 0.5), 0.12 * np.exp(-x * 2) * np.sin(2 * np.pi * 1000 * x) * (np.sin(2 * np.pi * 8 * x) > 0))
    x = seg(1.4); add(S_[10] + tl(10, 0.45), 0.2 * np.exp(-x * 1.3) * (np.sin(2 * np.pi * 784 * x) + np.sin(2 * np.pi * 1047 * x)))
    x = seg(1.0); add(S_[11] + DURS[11] - 0.9, 0.12 * np.sin(2 * np.pi * (300 + 600 * x) * x) * np.sin(np.pi * x))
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
        frame(float(os.environ["BIG"])).save("big.png"); sys.exit()
    make_audio("audio.wav")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", "audio.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-tune", "animation", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    N = int(TOTAL * FPS)
    for k in range(N):
        p.stdin.write(frame(k / FPS).convert("RGB").tobytes())
        if k % 300 == 0: print(f"{k}/{N}", flush=True)
    p.stdin.close(); p.wait(); print("listo", OUT, TOTAL)
