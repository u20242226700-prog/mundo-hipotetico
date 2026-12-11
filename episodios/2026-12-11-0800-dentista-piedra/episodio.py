#!/usr/bin/env python3
"""¿Qué pasaría si abres un DENTISTA en la Edad de Piedra? — 08:00 del 2026-12-11 (estilo vector + cómic, motor v2)."""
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
DURS[0] += 0.2; DURS[5] += 0.2; DURS[6] += 0.3; DURS[7] += 0.2; DURS[9] += 0.3; DURS[13] += 0.4; DURS[14] += 0.6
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
QUIEN = ["", "", "N", "G", "N", "G", "", "", "N", "", "", "", "N", "", "N"]
NOMBRE = {"N": ("NICO", TURQ), "G": ("GROK", (150, 96, 50))}

CHUNKS = [
    [("¿Qué pasaría si", []), ("abres un DENTISTA…", ["DENTISTA…"]), ("en la Edad", []), ("de PIEDRA?", ["PIEDRA?"])],
    [("Hace 14.000 años,", ["14.000"]), ("Nico abre", []), ("su consultorio:", []), ("NICO DENTAL", ["DENTAL"])],
    [("¡Siguiente", []), ("PACIENTE!", ["PACIENTE!"]), ("¡Sin DOLOR,", ["DOLOR,"]), ("lo prometo!", [])],
    [("¡Muela de Grok", ["Muela"]), ("DUELE!", ["DUELE!"]), ("¡Mucho, MUCHO!", ["MUCHO!"])],
    [("A ver,", []), ("abra grande…", []), ("¡UF!", ["¡UF!"]), ("¿Usted nunca", []), ("se CEPILLA?", ["CEPILLA?"])],
    [("¿Cepi…", []), ("¿QUÉ?", ["¿QUÉ?"])],
    [("Dato real:", ["real:"]), ("en ITALIA", ["ITALIA"]), ("hallaron una muela", []), ("de 14.000 años", ["14.000"]), ("con la caries raspada…", ["caries"]), ("con puntas de PIEDRA", ["PIEDRA"])],
    [("Y en PAKISTÁN,", ["PAKISTÁN,"]), ("dientes de 9.000 años", ["9.000"]), ("perforados con", []), ("un TALADRO de arco", ["TALADRO"])],
    [("¿O sea que", []), ("ya tengo", []), ("COMPETENCIA?", ["COMPETENCIA?"])],
    [("Pero Nico tiene", []), ("un arma secreta:", []), ("el CEPILLO", ["CEPILLO"]), ("de dientes.", []), ("¡Sonrisa BRILLANTE!", ["BRILLANTE!"])],
    [("Toda la tribu", []), ("hace FILA…", ["FILA…"]), ("y llega un MAMUT", ["MAMUT"]), ("con dolor de colmillo", [])],
    [("Porque los colmillos", []), ("del mamut", []), ("eran DIENTES.", ["DIENTES."]), ("Dientes GIGANTES", ["GIGANTES"])],
    [("Creo que voy", []), ("a necesitar", []), ("un cepillo", []), ("más GRANDE…", ["GRANDE…"])],
    [("Usa un PINO", ["PINO"]), ("de cepillo…", []), ("y al mamut", []), ("le dan COSQUILLAS", ["COSQUILLAS"])],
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


# ------------------------------------------------------------ EDAD DE PIEDRA (hace 14.000 años)
CIELO = ((96, 170, 214), (255, 214, 150))
ROCA, ROCA_D, ROCA_L = (150, 140, 128), (112, 104, 96), (184, 174, 158)
PASTO, PASTO_D = (120, 170, 80), (90, 138, 60)
MADERA, MADERA_D = (160, 104, 60), (120, 76, 44)
TIERRA = (196, 156, 104)
PIELES = [(214, 160, 116), (190, 136, 96), (170, 116, 80), (232, 184, 140), (150, 104, 74)]
LEO = (232, 168, 70); LEO_S = (120, 74, 36); PIEL_P = (176, 128, 84)
DIENTE = (252, 250, 242)

def volcan(dr, x, base, w, t):
    dr.poly([(x - w / 2, base), (x - w * 0.08, base - w * 0.55), (x + w * 0.08, base - w * 0.55), (x + w / 2, base)], (130, 110, 120), nolin=True)
    dr.poly([(x - w * 0.08, base - w * 0.55), (x + w * 0.08, base - w * 0.55), (x + w * 0.02, base - w * 0.42), (x - w * 0.04, base - w * 0.45)], (230, 110, 60), nolin=True)
    for j in range(4):
        dr.ell(x + math.sin(t + j) * 20 + j * 30, base - w * 0.6 - j * 70 - (t * 30) % 70, 50 + j * 12, 38 + j * 8, (180, 176, 184), nolin=True)

def helecho(dr, x, y, s, t, col=PASTO_D):
    for k in range(5):
        a = math.radians(-70 + k * 35 + 4 * math.sin(t * 2 + k))
        L = s * (170 - abs(k - 2) * 30)
        dr.line([(x, y), (x + math.sin(a) * L * 0.6, y - math.cos(a) * L * 0.7), (x + math.sin(a) * L, y - math.cos(a) * L * 0.8)], col, s * 18)

def cueva(dr, x, y, w, h):
    dr.poly([(x - w, y), (x - w * 0.95, y - h * 0.7), (x - w * 0.5, y - h * 1.1), (x + w * 0.3, y - h * 1.12), (x + w * 0.9, y - h * 0.8), (x + w, y)], ROCA, shade=True)
    dr.poly([(x - w * 0.6, y), (x - w * 0.55, y - h * 0.6), (x - w * 0.1, y - h * 0.82), (x + w * 0.35, y - h * 0.76), (x + w * 0.62, y - h * 0.5), (x + w * 0.64, y)], (40, 30, 30))
    dr.poly([(x - w * 0.3, y - h * 1.1), (x + w * 0.1, y - h * 1.12), (x - w * 0.05, y - h * 0.95)], ROCA_L, nolin=True)

def letrero(dr, x, y, s=1.0, txt1="NICO", txt2="DENTAL", col=TURQ):
    """Tabla de piedra con muela turquesa tallada. (x, y) = base del palo."""
    S = lambda v: v * s
    dr.rrect(x - S(16), y - S(420), x + S(16), y, S(6), MADERA_D)
    dr.poly([(x - S(230), y - S(640)), (x + S(220), y - S(660)), (x + S(240), y - S(400)), (x - S(220), y - S(390))], ROCA_L, shade=True)
    dr.text(x, y - S(590), txt1, S(78), (70, 60, 56)); dr.text(x, y - S(505), txt2, S(60), col)
    muela(dr, x + S(160), y - S(440), 0.25 * s, col)

def muela(dr, x, y, s, col=DIENTE, caries=False, brillo=False):
    """Muela de caricatura. (x, y) = centro."""
    S = lambda v: v * s
    dr.poly([(x - S(170), y - S(150)), (x - S(80), y - S(210)), (x, y - S(170)), (x + S(80), y - S(210)), (x + S(170), y - S(150)), (x + S(160), y + S(20)),
             (x + S(110), y + S(230)), (x + S(60), y + S(240)), (x + S(20), y + S(80)), (x - S(20), y + S(80)), (x - S(60), y + S(240)), (x - S(110), y + S(230)), (x - S(160), y + S(20))], col, shade=True)
    if caries: dr.ell(x + S(10), y - S(140), S(70), S(46), (70, 50, 40))
    if brillo: dr.ell(x - S(90), y - S(110), S(26), S(46), (255, 255, 255), nolin=True)

def valle(dr, t, gy=1350, cuevas=True, cartel=True):
    cielo_degradado(dr, -900, gy, CIELO[0], CIELO[1])
    dr.ell(860, 330, 110, 110, (255, 244, 200), nolin=True)
    volcan(dr, 150, gy - 260, 900, t)
    colinas_capas(dr, gy - 220, [(170, 186, 150), (140, 176, 110), (110, 160, 84)], t, seed=11, amp=60)
    for xx in (-200, 980, 1300): helecho(dr, xx, gy - 140, 1.6, t, (80, 130, 70))
    if cuevas: cueva(dr, 820, gy + 20, 420, 520)
    dr.rrect(-900, gy - 10, 2000, 2800, 0, TIERRA)
    for r in range(7):   # piedritas y pasto en el suelo
        yy = gy + 60 + r * (50 + r * 16)
        for j in range(8):
            xx = -700 + j * 330 + (r % 2) * 160 + (r * 37) % 90
            dr.ell(xx, yy, 40 + r * 6, 14 + r * 3, (176, 136, 90) if (j + r) % 3 else (150, 140, 128), nolin=True)
    if cartel: letrero(dr, 200, gy + 120, 0.8)

def silla(dr, x, y, s=1.0):
    """Sillón de dentista de piedra."""
    S = lambda v: v * s
    dr.rrect(x - S(260), y - S(240), x + S(260), y, S(40), ROCA, shade=True)
    dr.poly([(x + S(120), y - S(240)), (x + S(320), y - S(680)), (x + S(420), y - S(640)), (x + S(260), y - S(220))], ROCA_D, shade=True)
    dr.rrect(x - S(240), y - S(300), x + S(200), y - S(230), S(30), PIEL_P)

def cepillo(dr, x, y, s=1.0, ang=-40, col=TURQ):
    """Cepillo de dientes. (x, y) = mano."""
    S = lambda v: v * s; a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    x2, y2 = x + ux * S(260), y + uy * S(260)
    dr.line([(x - ux * S(40), y - uy * S(40)), (x2, y2)], col, S(30))
    px, py = -uy, ux
    dr.poly([(x2 - ux * S(70) + px * S(16), y2 - uy * S(70) + py * S(16)), (x2 + px * S(16), y2 + py * S(16)), (x2 + px * S(70), y2 + py * S(70)), (x2 - ux * S(70) + px * S(70), y2 - uy * S(70) + py * S(70))], (250, 250, 255))

@personaje
def caveman(dr, x, y, s, t, skin=(214, 160, 116), pelo=(70, 46, 30), expr="neutral", mouth=0.0, arms=(20, 20), look=(0, 0), k=0,
            barba=False, grande=False, venda=False, hinchado=False, mujer=False, garrote=False, ropa=None, boca_abierta=False):
    """Cavernícola chibi con túnica de piel, uniceja y pelo revuelto."""
    S = lambda v: v * s; bob = S(5) * math.sin(t * 2.5 + k)
    W_ = 1.3 if grande else 1.0
    ropa = ropa or [PIEL_P, LEO, (150, 110, 80), (200, 150, 100)][k % 4]
    for sx in (-1, 1):
        dr.line([(x + sx * S(42), y - S(200)), (x + sx * S(46), y - S(30))], skin, S(56))
        dr.ell(x + sx * S(56), y - S(16), S(54), S(22), skin)
    dr.poly([(x - S(115) * W_, y - S(470) + bob), (x + S(115) * W_, y - S(470) + bob), (x + S(135) * W_, y - S(170)), (x + S(100) * W_, y - S(140)), (x + S(60), y - S(175)), (x + S(10), y - S(140)), (x - S(40), y - S(178)), (x - S(90) * W_, y - S(140)), (x - S(135) * W_, y - S(170))], ropa, shade=True)
    if ropa == LEO:
        for (dx, dy, r) in ((-50, 400, 18), (40, 300, 20), (-20, 230, 15), (70, 400, 12)): dr.ell(x + S(dx), y - S(dy) + bob, S(r), S(r * 0.8), LEO_S, nolin=True)
    dr.line([(x - S(110) * W_, y - S(400) + bob), (x + S(60), y - S(470) + bob)], skin, S(36))   # hombro descubierto
    hands = []
    for sx, a in ((-1, arms[0]), (1, arms[1])):
        shx, shy = x + sx * S(112) * W_, y - S(440) + bob
        ar = math.radians(a); hx_, hy_ = shx + sx * math.sin(ar) * S(190), shy + math.cos(ar) * S(190)
        dr.line([(shx, shy), (hx_, hy_)], skin, S(48)); dr.ell(hx_, hy_, S(32), S(32), skin)
        hands.append((hx_, hy_))
    if garrote:
        hx_, hy_ = hands[1]; dr.line([(hx_, hy_ + S(40)), (hx_ + S(60), hy_ - S(260))], MADERA, S(40)); dr.ell(hx_ + S(70), hy_ - S(280), S(60), S(70), MADERA)
    hx, hy = x, y - S(690) + bob
    for j in range(9):   # pelo revuelto
        a = math.pi * (1.05 + j * 0.9 / 8)
        dr.ell(hx + math.cos(a) * S(160), hy - S(20) + math.sin(a) * S(150), S(70), S(60), pelo)
    if mujer:
        for sx in (-1, 1): dr.ell(hx + sx * S(170), hy + S(90), S(55), S(120), pelo)
    hw = S(165) * (1.1 if grande else 1)
    dr.ell(hx, hy + S(10), hw, S(168), skin, shade=True)
    if hinchado: dr.ell(hx + S(110), hy + S(80), S(90), S(80), skin, shade=True)
    if barba: dr.chord(hx, hy + S(70), S(160), S(130), 0, 180, pelo)
    blink = (t + k * 0.7) % 3.4 < 0.12
    for sx in (-1, 1):
        ex, ey = hx + sx * S(62), hy + S(10)
        if blink or expr == "joy": dr.chord(ex, ey + S(6), S(30), S(22), 180, 360, INK)
        elif expr == "pain": dr.line([(ex - S(28), ey - S(10) * sx * 0), (ex + S(28), ey + S(8)), (ex - S(28), ey + S(20))], INK, S(9))
        else:
            big = 1.3 if expr == "shock" else 1.0
            dr.ell(ex, ey, S(32) * big, S(30) * big, (255, 255, 255))
            dr.ell(ex + look[0] * S(10), ey + look[1] * S(8), S(16), S(18), INK)
            dr.ell(ex + look[0] * S(10) - S(5), ey + look[1] * S(8) - S(6), S(5), S(5), (255, 255, 255), nolin=True)
    tilt = {"angry": -16, "shock": 14, "pain": 18, "confused": 0}.get(expr, 0)
    if expr == "confused":
        dr.line([(hx - S(110), hy - S(56)), (hx - S(10), hy - S(40))], pelo, S(22)); dr.line([(hx + S(10), hy - S(70)), (hx + S(110), hy - S(90))], pelo, S(22))
    else:   # uniceja
        dr.line([(hx - S(110), hy - S(44) + S(tilt)), (hx, hy - S(56)), (hx + S(110), hy - S(44) + S(tilt))], pelo, S(24))
    dr.ell(hx, hy + S(62), S(30), S(22), tuple(int(c * 0.85) for c in skin))   # nariz grande
    mo = clamp(mouth)
    if boca_abierta:
        dr.ell(hx, hy + S(120), S(80), S(60), (110, 30, 40))
        for j in range(5): dr.rrect(hx - S(60) + j * S(26), hy + S(66), hx - S(44) + j * S(26), hy + S(92), S(4), DIENTE if j != 3 else (110, 90, 40), nolin=True)
    elif mo > 0.06: dr.ell(hx, hy + S(118), S(34 + 8 * mo), S(8 + 34 * mo), (110, 30, 40))
    elif expr == "shock": dr.ell(hx, hy + S(118), S(26), S(32), (110, 30, 40))
    elif expr == "joy": dr.chord(hx, hy + S(104), S(48), S(34), 0, 180, (110, 30, 40))
    elif expr in ("angry", "pain"): dr.line([(hx - S(40), hy + S(120)), (hx - S(14), hy + S(110)), (hx + S(14), hy + S(124)), (hx + S(40), hy + S(112))], (110, 30, 40), S(9))
    else: dr.chord(hx, hy + S(108), S(30), S(16), 0, 180, (110, 30, 40))
    for sx in (-1, 1): dr.ell(hx + sx * hw, hy + S(20), S(24), S(34), skin)
    if venda:   # curita en cruz sobre el cachete hinchado + bolsa de hielo de piel amarrada arriba
        cx_, cy_ = hx + S(120), hy + S(70)
        dr.poly([(cx_ - S(70), cy_ - S(30)), (cx_ + S(60), cy_ - S(50)), (cx_ + S(70), cy_ - S(10)), (cx_ - S(60), cy_ + S(10))], (250, 236, 210))
        dr.poly([(cx_ - S(20), cy_ - S(80)), (cx_ + S(20), cy_ - S(84)), (cx_ + S(30), cy_ + S(60)), (cx_ - S(10), cy_ + S(64))], (250, 236, 210))
    return dict(head=(hx, hy), hands=hands)

MF = (160, 92, 62); MF_D = (126, 68, 46); MF_L = (190, 120, 82)
def trompa_pts(x0, y0, s, face, curl=0.0, t=0.0, up=0.0, wig=0.0):
    pts = [(x0, y0)]; a = math.radians(15 + 10 * math.sin(t * 1.6))
    for i in range(10):
        u = i / 9
        a += math.radians((-14 if up > 0.5 else 9) + curl * 18 * u + wig * 25 * math.sin(t * 14 + i))
        pts.append((pts[-1][0] + face * math.sin(a) * s * 44, pts[-1][1] + math.cos(a) * s * 44 * (1 - 2 * up * u)))
    return pts

@personaje
def mamut(dr, x, y, s, t, mouth=0.0, face=1, expr="pain", look=(0, 0), venda=True, risa=False):
    """(x, y) = suelo. Alto ≈ 1100*s. Mamut con venda de dolor de colmillo."""
    S = lambda v: v * s
    F = lambda dx: x + face * S(dx)
    sh = S(14) * math.sin(t * 22) if risa else 0
    by = y - S(470) + S(8) * math.sin(t * 2) + sh
    for k, dx in enumerate((-250, -110, 120, 250)):
        dr.rrect(F(dx) - S(62), by + S(60), F(dx) + S(62), y, S(40), MF_D if k % 2 else MF)
        for j in range(3): dr.ell(F(dx) - S(34) + j * S(34), y - S(8), S(20), S(14), (236, 226, 206))
    dr.ell(F(-350), by - S(40), S(30), S(60), MF_D)
    dr.ell(x, by, S(400), S(300), MF, shade=True)
    for k in range(14):
        xx = -360 + k * 54
        dr.poly([(F(xx), by + S(150)), (F(xx + 30), by + S(290) + S(14) * math.sin(t * 2 + k)), (F(xx + 60), by + S(150))], MF_D)
    dr.ell(F(-60), by - S(250), S(230), S(110), MF_L)
    hx, hy = F(300), by - S(150)
    dr.ell(hx - face * S(60), hy + S(10), S(120), S(150), MF_D)
    dr.ell(hx, hy, S(220), S(230), MF, shade=True)
    dr.ell(hx + face * S(10), hy - S(210), S(110), S(70), MF_D)
    for sd, off in ((1, 0), (-1, -40)):   # colmillos
        pts = [(hx + face * S(110 + off), hy + S(110))]
        a = 0.2
        for i in range(8):
            a += 0.32
            pts.append((pts[-1][0] + face * math.cos(a) * S(62), pts[-1][1] + math.sin(-a + 1.4) * S(54)))
        dr.line(pts, (250, 244, 226), S(30) if sd > 0 else S(24))
    tp = trompa_pts(hx + face * S(150), hy + S(40), s, face, curl=1.0, t=t, wig=1.0 if risa else 0.0)
    for i in range(len(tp) - 1):
        dr.line([tp[i], tp[i + 1]], MF_L, S(84 - i * 5.5))
    for i in range(1, len(tp) - 1, 2):
        dr.line([(tp[i][0] - S(26 - i * 2), tp[i][1]), (tp[i][0] + S(26 - i * 2), tp[i][1])], MF_D, S(6))
    for k, dx in enumerate((60, 150)):
        ex, ey = hx + face * S(dx) - face * S(40), hy - S(60)
        if risa or expr == "joy" or (t % 3.1) < 0.12:
            dr.chord(ex, ey + S(8), S(30), S(22), 180, 360, (40, 24, 20))
        elif expr == "pain":
            dr.line([(ex - S(30), ey - S(14)), (ex + S(26), ey + S(2)), (ex - S(30), ey + S(18))], (40, 24, 20), S(10))
        else:
            dr.ell(ex, ey, S(32), S(36), (255, 255, 255))
            px, py = ex + (look[0] + face * 0.2) * S(10), ey + look[1] * S(10)
            dr.ell(px, py, S(15), S(18), (30, 20, 20)); dr.ell(px - S(5), py - S(6), S(5), S(5), (255, 255, 255))
    if venda:   # curita en cruz junto al colmillo
        cx_, cy_ = hx + face * S(150), hy + S(60)
        dr.poly([(cx_ - S(80), cy_ - S(30)), (cx_ + S(70), cy_ - S(55)), (cx_ + S(80), cy_ - S(10)), (cx_ - S(70), cy_ + S(15))], (250, 236, 210))
        dr.poly([(cx_ - S(22), cy_ - S(95)), (cx_ + S(22), cy_ - S(100)), (cx_ + S(34), cy_ + S(70)), (cx_ - S(10), cy_ + S(75))], (250, 236, 210))
    dr.ell(hx + face * S(40), hy + S(40), S(24), S(14), (230, 130, 120))
    mx, my = hx + face * S(70), hy + S(130)
    mo = clamp(mouth)
    if risa: dr.chord(mx, my - S(10), S(50), S(44), 0, 180, (110, 30, 40))
    elif mo > 0.06: dr.ell(mx, my, S(40), S(10 + 26 * mo), (110, 30, 40))
    else: dr.line([(mx - S(36), my + S(6)), (mx, my - S(2)), (mx + S(36), my + S(6))], (110, 30, 40), S(8))
    return dict(tp=tp[-1], head=(hx, hy))

def hedor(dr, x, y, t, s=1.0):
    for j in range(3):
        xx = x + (j - 1) * 70 * s
        pts = [(xx + math.sin(t * 6 + j + i * 0.8) * 26 * s, y - i * 44 * s - (t * 60) % 40) for i in range(6)]
        dr.line(pts, (130, 190, 80), 14 * s, nolin=True)

def chispas(img, x, y, t, n=6, r=200, col=(255, 255, 255)):
    d = ImageDraw.Draw(img)
    for j in range(n):
        a = j * 2 * math.pi / n + t * 1.5; rr = r * (0.7 + 0.3 * math.sin(t * 8 + j)); sz = 26 + 14 * math.sin(t * 10 + j * 2)
        cx, cy = x + math.cos(a) * rr, y + math.sin(a) * rr
        d.polygon([(cx, cy - sz), (cx + sz * 0.3, cy - sz * 0.3), (cx + sz, cy), (cx + sz * 0.3, cy + sz * 0.3), (cx, cy + sz), (cx - sz * 0.3, cy + sz * 0.3), (cx - sz, cy), (cx - sz * 0.3, cy - sz * 0.3)], fill=col, outline=INK)

SHOTS = []
def shot(fn): SHOTS.append(fn); return fn
def tl(k, frac): return LEAD + len(VOZ[k]) / SR * frac
def NC(dr, x, y, s, t, **kw): return nico(dr, x, y, s, t, traje="cavernicola", **kw)
GROK = dict(skin=(206, 150, 106), pelo=(56, 36, 24), barba=True, grande=True, ropa=PIEL_P, k=1)

@shot
def s01(t, D, T):   # gancho: Nico dentista cavernícola con cepillo gigante frente a la cueva
    cam = Cam(560, 1420 - t * 18, 1.12 + t * 0.03)
    dr = Lienzo(cam); valle(dr, t, gy=1400, cartel=False)
    info = NC(dr, 500, 2010, 0.78, t, arms=(30, 150), elbows=(0, 30), expr="happy", look=(0.3, -0.3))
    hx, hy = info["hands"][1]; cepillo(dr, hx, hy, 1.3, -55)
    f_ = tinta(dr); img = acabado(f_, T)
    if t > 0.6: burst(img, "¡DENTISTA!", 540, 470, 130, t - 0.6, col=(120, 240, 220), ang=-7)
    return img, 0

@shot
def s02(t, D, T):   # portal → valle prehistórico, abre NICO DENTAL
    cam = Cam(540, 1300 - t * 20, 0.98 + 0.02 * t)
    dr = Lienzo(cam); valle(dr, t, gy=1350, cartel=False)
    o = ease(t / 0.4) * (1 - ease((t - 1.3) / 0.4))
    portal(dr, 820, 1560, 200, t, o)
    letrero(dr, 260, 1980, 0.9)
    u = clamp((t - 0.4) / 0.8)
    if t > 0.4: NC(dr, lerp(820, 600, eob(u)), 2000, 0.6, t, arms=(150, 150) if t > 1.4 else (20, 20), elbows=(20, 20), expr="happy")
    for j in range(2): caveman(dr, 980 + j * 170, 1880 - j * 20, 0.34, t, k=j, skin=PIELES[j + 1], expr="shock" if t > 1 else "neutral", look=(-0.6, 0), garrote=j == 1)
    f_ = tinta(dr); img = acabado(f_, T)
    if t > 0.9: cartel(img, t - 0.9, "EDAD DE PIEDRA", "HACE 14.000 AÑOS", y=330)
    return img, 0

@shot
def s03(t, D, T):   # "¡Siguiente paciente! ¡Sin dolor!"
    cam = Cam(540, 1480, 1.3 + t * 0.03)
    dr = Lienzo(cam); valle(dr, t, gy=1380, cartel=False); silla(dr, 860, 2000, 0.9); letrero(dr, 150, 2050, 0.8)
    info = NC(dr, 500, 2030, 0.72, t, arms=(60, 150), elbows=(40, 20), expr="happy", mouth=boca(2, t))
    hx, hy = info["hands"][1]; cepillo(dr, hx, hy, 1.0, -50)
    f_ = tinta(dr); img = acabado(f_, T)
    if t > tl(2, 0.55): burst(img, "¡SIN DOLOR!", 540, 480, 110, t - tl(2, 0.55), col=(255, 214, 10), ang=5)
    return img, 0

@shot
def s04(t, D, T):   # Grok con dolor de muela
    cam = Cam(540, 1180 - t * 12, 1.4 + t * 0.04)
    dr = Lienzo(cam); valle(dr, t, gy=1380, cartel=False)
    caveman(dr, 540, 2030, 0.95, t, expr="pain", mouth=boca(3, t), arms=(150, 30), venda=True, hinchado=True, **GROK)
    f_ = tinta(dr); img = acabado(f_, T)
    tarjeta_nombre(img, t - 0.1, "GROK", "cavernícola · muela podrida", col=(150, 96, 50))
    if t > tl(3, 0.5): burst(img, "¡AUUU!", 800, 880, 110, t - tl(3, 0.5), col=(255, 120, 90), ang=8)
    return img, 2 if t > tl(3, 0.5) else 0

@shot
def s05(t, D, T):   # Nico revisa la boca: ¡uf!
    cam = Cam(560, 1380, 1.12 + t * 0.03)
    dr = Lienzo(cam); valle(dr, t, gy=1380, cartel=False)
    silla(dr, 720, 2140, 1.0)
    caveman(dr, 720, 1900, 0.74, t, expr="pain", boca_abierta=True, arms=(40, 40), venda=False, hinchado=True, **GROK)
    asco = t > tl(4, 0.5)
    if asco: hedor(dr, 720, 1060, t, 1.3)
    NC(dr, 340, 2120, 0.7, t, arms=(70, 20) if not asco else (160, 150), elbows=(30, 0) if not asco else (40, 60), expr="worried" if asco else "happy", mouth=boca(4, t), look=(0.6, 0), lean=-0.2 if asco else 0)
    f_ = tinta(dr); img = acabado(f_, T)
    if asco: burst(img, "¡PUAJ!", 820, 460, 130, t - tl(4, 0.5), col=(160, 230, 90), ang=-8)
    return img, 3 if 0 < t - tl(4, 0.5) < 0.25 else 0

@shot
def s06(t, D, T):   # Grok: "¿Cepi… qué?"
    cam = Cam(540, 1150, 1.75 + t * 0.06)
    dr = Lienzo(cam); valle(dr, t, gy=1380, cartel=False)
    caveman(dr, 540, 2030, 0.95, t, expr="confused", mouth=boca(5, t), arms=(160, 30), venda=True, hinchado=True, look=(0.4, -0.5), **GROK)
    f_ = tinta(dr); img = acabado(f_, T)
    burst(img, "?", 230, 560, 200, t, col=(255, 214, 10), ang=-12)
    if t > 0.4: burst(img, "?", 860, 500, 150, t - 0.4, col=(255, 214, 10), ang=10)
    return img, 0

def fondo_dato(dr, col=(40, 58, 72)):
    dr.rrect(-900, -1000, 2000, 2800, 0, col)
    for j in range(14): dr.rrect(-900, -800 + j * 260, 2000, -790 + j * 260, 0, tuple(c + 8 for c in col), nolin=True)

@shot
def s07(t, D, T):   # dato real: muela de Villabruna raspada con puntas de piedra
    cam = Cam(540, 1250, 1.0 + t * 0.02)
    dr = Lienzo(cam); fondo_dato(dr)
    muela(dr, 540, 1250, 1.5, (240, 232, 210), caries=True)
    u = math.sin(t * 9)
    px, py = 640 + u * 60, 980 + abs(u) * 20
    dr.poly([(px, py), (px + 60, py - 40), (px + 360, py - 300), (px + 330, py - 340), (px + 30, py - 90)], (120, 116, 130), shade=True)   # punta de sílex
    dr.poly([(px + 200, py - 180), (px + 360, py - 300), (px + 330, py - 340), (px + 180, py - 220)], (90, 80, 70))
    for j in range(5): dr.line([(500 + j * 18 - 40, 1050), (530 + j * 18 - 40, 1120)], (110, 90, 70), 5, nolin=True)
    f_ = tinta(dr); img = acabado(f_, T)
    ficha(img, max(0, t - 0.05), "DATO REAL", 260, col=(255, 214, 10))
    if t > tl(6, 0.2): ficha(img, t - tl(6, 0.2), "ITALIA · HACE 14.000 AÑOS", 420, col=(250, 240, 210), fg=(40, 40, 60), size=52)
    if t > tl(6, 0.7): ficha(img, t - tl(6, 0.7), "RASPADA CON PIEDRA", 1300, col=(255, 120, 90), fg=(255, 255, 255), size=60)
    return img, 0

@shot
def s08(t, D, T):   # Pakistán: taladro de arco
    cam = Cam(540, 1250, 1.05 + t * 0.02)
    dr = Lienzo(cam); fondo_dato(dr, (66, 48, 40))
    muela(dr, 540, 1420, 1.2, (240, 232, 210))
    sp = math.sin(t * 16)
    dr.line([(540, 1180), (540, 760)], MADERA, 34)                 # eje del taladro
    dr.poly([(522, 1180), (558, 1180), (540, 1240)], (110, 110, 120))   # punta de piedra
    dr.rrect(470, 700, 610, 770, 20, ROCA_D)                        # tapa de arriba
    bx = 540 + sp * 140
    dr.line([(bx - 330, 900), (bx - 200, 830), (bx, 810), (bx + 200, 830), (bx + 330, 900)], MADERA_D, 26)   # arco
    dr.line([(bx - 330, 900), (540, 960), (bx + 330, 900)], (240, 230, 200), 6)   # cuerda enrollada
    f_ = tinta(dr); img = acabado(f_, T)
    ficha(img, t, "PAKISTÁN · HACE 9.000 AÑOS", 260, col=(250, 240, 210), fg=(40, 40, 60), size=52)
    if t > tl(7, 0.55): ficha(img, t - tl(7, 0.55), "TALADRO DE ARCO", 1680 - 200, col=(255, 214, 10), size=70)
    return img, 1

@shot
def s09(t, D, T):   # "¿O sea que ya tengo competencia?" — el rival UGG con su taladro
    cam = Cam(540, 1450, 1.15 + t * 0.03)
    dr = Lienzo(cam); valle(dr, t, gy=1380, cartel=False)
    letrero(dr, 870, 1900, 0.75, "UGG", "DIENTES", col=(200, 60, 50))
    info = caveman(dr, 760, 2060, 0.55, t, k=2, skin=PIELES[4], pelo=(30, 24, 20), expr="joy", arms=(110, 60), ropa=LEO)
    hx, hy = info["hands"][0]
    dr.line([(hx - 40, hy - 10), (hx + 40, hy - 160)], MADERA, 16); dr.line([(hx - 120, hy - 60 + math.sin(t * 16) * 20), (hx + 60, hy - 90)], MADERA_D, 14)
    NC(dr, 300, 2080, 0.72, t, arms=(60, 120), elbows=(0, -40), expr="shock" if t < D * 0.5 else "angry", mouth=boca(8, t), look=(0.7, 0))
    f_ = tinta(dr); img = acabado(f_, T)
    if t > 0.3: burst(img, "¡BZZZ!", 800, 820, 100, t - 0.3, col=(255, 214, 10), ang=10)
    return img, 0

@shot
def s10(t, D, T):   # cepillo de dientes → sonrisa brillante
    cam = Cam(540, 1250, 1.5 + t * 0.05)
    dr = Lienzo(cam); valle(dr, t, gy=1380, cartel=False)
    fase2 = t > tl(9, 0.62)
    info = caveman(dr, 540, 2030, 0.9, t, expr="joy" if fase2 else "shock", boca_abierta=not fase2, arms=(40, 40), venda=False, **GROK)
    if not fase2:
        hx, hy = info["head"]; cepillo(dr, hx - 260 + math.sin(t * 24) * 40, hy + 200, 1.1, -20)
        for j in range(6): dr.ell(hx + math.sin(t * 5 + j) * 140, hy + 80 - j * 30 - (t * 120) % 60, 22, 22, (240, 250, 255))   # espuma
    f_ = tinta(dr)
    if fase2: add_glow(f_, *cam.p(540, 1440), 260, (255, 255, 220), 0.7)
    img = acabado(f_, T)
    if not fase2: burst(img, "¡CHUCU CHUCU!", 540, 470, 100, t, col=(150, 240, 255), ang=-6)
    else:
        chispas(img, 540, 1260, t, 7, 330); burst(img, "¡PLING!", 540, 470, 150, t - tl(9, 0.62), col=(255, 255, 255), ang=6)
    return img, 0

@shot
def s11(t, D, T):   # toda la tribu hace fila… y llega un mamut
    cam = Cam(540 + t * 40, 1450, 1.0 + t * 0.02)
    dr = Lienzo(cam); valle(dr, t, gy=1380, cartel=False)
    letrero(dr, 80, 1980, 0.7)
    mam = t > tl(10, 0.55)
    if mam: mamut(dr, lerp(2000, 1250, eob((t - tl(10, 0.55)) / 0.7)), 1960, 0.62, t, face=-1)
    for j in range(5):
        caveman(dr, 280 + j * 190, 2040 - (j % 2) * 30, 0.38, t, k=j, skin=PIELES[j], expr="shock" if mam else "neutral", look=(0.7 if mam else -0.6, 0), venda=j % 2 == 0, mujer=j in (1, 3), barba=j == 4)
    f_ = tinta(dr); img = acabado(f_, T)
    if mam: burst(img, "¡PUM! ¡PUM!", 640, 500, 100, t - tl(10, 0.55), col=(255, 214, 10), ang=-6)
    return img, 4 if mam and int(t * 4) % 2 == 0 else 0

@shot
def s12(t, D, T):   # los colmillos son dientes
    cam = Cam(660, 1250, 1.1 + t * 0.03)
    dr = Lienzo(cam); valle(dr, t, gy=1380, cartel=False, cuevas=False)
    mamut(dr, 420, 1860, 1.0, t, face=1, expr="pain")
    f_ = tinta(dr); img = acabado(f_, T)
    if t > tl(11, 0.3): ficha(img, t - tl(11, 0.3), "COLMILLO = DIENTE", 300, col=(255, 214, 10), size=74)
    if t > tl(11, 0.7): burst(img, "¡GIGANTE!", 540, 1350, 120, t - tl(11, 0.7), col=(255, 255, 255), ang=-6)
    return img, 0

@shot
def s13(t, D, T):   # Nico chiquito: "necesito un cepillo más grande"
    cam = Cam(540, 1250, 1.0 + t * 0.03)
    dr = Lienzo(cam); valle(dr, t, gy=1380, cartel=False)
    mamut(dr, 760, 1900, 1.0, t, face=-1, expr="pain")
    info = NC(dr, 330, 2120, 0.62, t, arms=(70, 20), elbows=(10, 0), expr="nervous", mouth=boca(12, t), look=(0.6, -0.8), sweat=True)
    hx, hy = info["hands"][0]; cepillo(dr, hx, hy, 0.6, -60)
    f_ = tinta(dr); img = acabado(f_, T)
    return img, 0

@shot
def s14(t, D, T):   # cepillo-pino y el mamut se ríe
    cam = Cam(540, 1250, 1.05 + t * 0.03)
    dr = Lienzo(cam); valle(dr, t, gy=1380, cartel=False)
    risa = t > tl(13, 0.55)
    m = mamut(dr, 760, 1900, 1.0, t, face=-1, expr="joy" if risa else "pain", risa=risa, venda=not risa)
    by = 1880 - 160 * abs(math.sin(t * (9 if risa else 4)))
    NC(dr, 200, by, 0.56, t, arms=(120, 150), elbows=(-30, 20), expr="shock" if risa else "happy")
    sw = math.sin(t * 12) * 60
    dr.line([(140, by - 520), (440 + sw, by - 820)], MADERA_D, 30)   # tronco del pino
    for j in range(4): dr.poly([(380 + sw - j * 40, by - 700 - j * 60), (560 + sw - j * 30, by - 920 - j * 40), (520 + sw - j * 40, by - 640 - j * 60)], (60, 130, 70))
    f_ = tinta(dr); img = acabado(f_, T)
    if risa:
        burst(img, "¡JA JA JA!", 700, 480, 120, t - tl(13, 0.55), col=(255, 214, 10), ang=8)
        burst(img, "¡COSQUILLAS!", 400, 1340, 90, t - tl(13, 0.55) - 0.2, col=(150, 240, 255), ang=-6)
    return img, 5 if risa else 0

@shot
def s15(t, D, T):   # cierre con pregunta + portal
    cam = Cam(540, 1380, 1.0)
    dr = Lienzo(cam, bg=(18, 10, 30)); valle(dr, t, gy=1380, cartel=False)
    o = 1 - ease((t - D + 1.0) / 0.8)
    portal(dr, 540, 1400, 300, t, o)
    if t < D - 1.2:
        mamut(dr, 980, 1980, 0.55, t, face=-1, expr="joy", venda=False)
        info = NC(dr, 480, 2020, 0.8, t, arms=(20, 150), elbows=(0, 20), expr="happy", mouth=boca(14, t))
        hx, hy = info["hands"][1]; cepillo(dr, hx, hy, 1.0, -45)
    f_ = tinta(dr); add_glow(f_, *cam.p(540, 1400), 420, (150, 120, 255), 0.5 * o)
    img = acabado(f_, T)
    if t < tl(14, 0.5):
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
    rng = np.random.default_rng(11)
    def add(s, sig, g=1.0):
        i0 = int(s * sr); i1 = min(n, i0 + len(sig))
        if 0 <= i0 < n: out[i0:i1] += g * sig[:i1 - i0]
    def seg(d): return np.arange(int(d * sr)) / sr
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    noise = rng.standard_normal(n)
    bp = lambda lo, hi: sosfilt(butter(2, [lo, hi], btype="band", fs=sr, output="sos"), noise)
    wh = bp(400, 3500); clk = bp(1500, 6000)
    def madera(f0, d=0.35):   # marimba de madera
        x = seg(d); return np.exp(-x * 14) * (np.sin(2 * np.pi * f0 * x) + 0.35 * np.sin(2 * np.pi * 4 * f0 * x) * np.exp(-x * 30))
    def tambor(f0=80, d=0.35):
        x = seg(d); return np.exp(-x * 9) * np.sin(2 * np.pi * (f0 + 60 * np.exp(-x * 30)) * x)
    # ritmo tribal juguetón a 112 bpm: tambores graves + marimba pentatónica
    e8 = 60 / 112 / 2
    esc = [60, 62, 64, 67, 69, 72, 74, 76]
    mel = [0, 2, 4, 2, 5, 4, 2, None, 3, 4, 2, 0, 1, 2, 0, None]
    k = 0; s = STARTS[1]
    while s < TOTAL - 1.0:
        if k % 4 == 0 or k % 8 == 3: add(s, 0.17 * tambor(70))
        if k % 4 == 2: add(s, 0.10 * tambor(140, 0.2))
        if k % 2 == 1:
            x = seg(0.05); add(s, 0.04 * np.exp(-x * 80) * clk[int(s * sr):int(s * sr) + len(x)])
        m = mel[k % len(mel)]
        if m is not None and k % 2 == 0: add(s, 0.06 * madera(hz(esc[m])))
        if k % 8 == 0: add(s, 0.05 * madera(hz(esc[[0, 3, 1, 4][(k // 8) % 4]] - 12), 0.6))
        k += 1; s += e8
    S_ = STARTS
    for s0 in S_[1:-1]:
        x = seg(0.3); add(s0, 0.2 * wh[int(s0 * sr):int(s0 * sr) + len(x)] * np.sin(np.pi * x / 0.3) ** 2)
    x = seg(1.2); add(S_[1] + 0.1, 0.12 * np.sin(2 * np.pi * (200 + 600 * x) * x) * np.sin(np.pi * x / 1.2))   # portal
    for j, m in enumerate([60, 64, 67, 72]): add(0.5 + j * 0.12, 0.08 * madera(hz(m)))
    x = seg(0.5); add(S_[2] + 0.2, 0.12 * np.exp(-x * 6) * (np.sin(2 * np.pi * 1047 * x) + np.sin(2 * np.pi * 1319 * x)))   # ding
    add(S_[3] + tl(3, 0.5), 0.2 * tambor(60, 0.5))
    x = seg(0.6); add(S_[4] + tl(4, 0.5), 0.12 * np.sin(2 * np.pi * (500 - 300 * x) * x) * np.exp(-x * 4))   # puaj
    for j in range(2): add(S_[5] + 0.1 + j * 0.35, 0.08 * madera(hz(72 + j * 5)))
    for j in range(10):   # raspado
        x = seg(0.07); add(S_[6] + 0.3 + j * 0.2, 0.06 * np.exp(-x * 40) * clk[int((S_[6] + j) * sr):int((S_[6] + j) * sr) + len(x)])
    x = seg(DURS[7] - 0.2); add(S_[7] + 0.1, 0.03 * np.sin(2 * np.pi * 220 * x + 3 * np.sin(2 * np.pi * 16 * x)))   # taladro
    x = seg(0.6); add(S_[8] + 0.05, 0.12 * np.exp(-x * 3) * np.sin(2 * np.pi * (900 - 500 * x) * x))
    x = seg(DURS[9] * 0.6); add(S_[9] + 0.1, 0.05 * wh[:len(x)] * (0.5 + 0.5 * np.sin(2 * np.pi * 12 * x)))   # cepillado
    x = seg(1.0); add(S_[9] + tl(9, 0.62), 0.14 * np.exp(-x * 4) * (np.sin(2 * np.pi * 2093 * x) + np.sin(2 * np.pi * 2637 * x)))   # ¡pling!
    for j in range(4): add(S_[10] + tl(10, 0.55) + j * 0.45, 0.28 * tambor(45, 0.6))   # pasos del mamut
    x = seg(1.2); add(S_[11] + 0.1, 0.08 * np.sin(2 * np.pi * (180 + 40 * np.sin(2 * np.pi * 5 * x)) * x) * np.sin(np.pi * x / 1.2))   # barrito
    for j in range(6):   # risas del mamut
        x = seg(0.16); add(S_[13] + tl(13, 0.55) + j * 0.18, 0.08 * np.exp(-x * 12) * np.sin(2 * np.pi * (300 + 40 * j) * x))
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
