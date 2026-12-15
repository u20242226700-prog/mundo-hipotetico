#!/usr/bin/env python3
"""LA RULETA DE NICO · T9: ¡A BORDO DEL TITANIC! · Capítulo 1/3.
La ruleta cae en TITANIC. Nico cruza el portal vestido de BOTONES (traje nuevo): 14 de abril de 1912, 8 p. m. Regla: el portal de
regreso está en Nueva York; si el barco no llega, se queda en 1912 para siempre. El choque es a las 11:40 p. m. (reloj en pantalla).
Personajes nuevos (ficticios): Don Pompón (jefe de mayordomos, bigote gigante) y Duquesa (pomerania de primera clase que habla).
La ruleta cae en SIN BINOCULARES (David Blair se llevó la llave del armario). Dilema: 1 romper el armario / 2 convencer al capitán."""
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


QUIEN = [f.split("_")[1][0] for f in VOZ_F]
NOMBRE = {"C": ("NICO", TURQ), "P": ("DON POMPÓN", (120, 60, 140)), "D": ("DUQUESA", (226, 90, 140))}
def _c(s):   # "texto|texto *clave*" → trozos de subtítulo con palabras resaltadas
    out = []
    for p in s.split("|"):
        w = p.strip().split(" "); out.append((" ".join(x.strip("*") for x in w), [x.strip("*") for x in w if x.startswith("*")]))
    return out
CHUNKS = [_c(s) for s in (
    "¿Y si despertaras|en el *Titanic…*|horas antes|del *iceberg?*|La *ruleta* de Nico|empieza a girar",
    "*¡Titanic!*|Nico cruza|el *portal…*|y aparece vestido|de *botones*",
    "¡Qué *elegante!*|¿Y a qué hora|es el *bufé?*",
    "Es el *14* de abril|de *1912…*|y son las *ocho*|de la noche",
    "¿*Catorce* de abril?|¡¿El día|del *iceberg?!*",
    "La *regla:*|el *portal* de regreso|está en *Nueva* *York.*|Si el barco|*no* *llega…*|Nico se queda|en *1912*|para *siempre*",
    "Y el *choque*|es a las *11:40.*|Le quedan menos|de *cuatro* *horas*",
    "*¡Botones!*|¡Deja de gritar|y sube esas *maletas!*",
    "Es *Don* *Pompón,*|el jefe|de mayordomos.|Su *bigote* viaja|en *primera* *clase*",
    "¡Señor,|este barco|se va a *hundir!*",
    "¿Hundirse? *¡Ja!*|¡Muchacho,|aquí hasta tenemos|*piscina!*",
    "Dato *real:*|tenía *piscina,*|*gimnasio*|y *baño* *turco…*|pero botes *salvavidas,*|solo para|la *mitad*",
    "¿Para la *mitad?*|¿Y *nadie*|dijo nada?",
    "Es que *tapaban*|la *vista* al mar",
    "Yo sí *te* *creo,*|niño",
    "¡¿Una *perrita*|que *habla?!*",
    "*Duquesa,* por favor.|Y huelo *hielo*|desde el almuerzo",
    "Dato *real:*|en el *Titanic* viajaban|al menos *doce* *perros.*|Y esa noche|ya habían llegado|*cinco* *avisos*|de *hielo*",
    "Pero el barco sigue|casi a *toda* *velocidad.*|Y la *ruleta*|gira *otra* vez…",
    "¡Sin *binoculares!*|Los *vigías*|no tienen|con qué mirar|a lo lejos",
    "Están en un *armario*|con *llave.*|Y la llave…|se quedó|en *Inglaterra*",
    "Y es *verdad:*|el oficial|que tenía la *llave*|se bajó|antes de *zarpar…*|con ella|en el *bolsillo*",
    "¡Ya son|las *diez!*|¿Qué *hacemos,*|Duquesa?",
    "*Uno:*|romper el *armario*|y sacar|los *binoculares.*|*Dos:*|colarse en el *puente*|y convencer|al *capitán*|de *frenar*",
    "¿Qué haría *Nico?*|Comenta|*uno* o *dos.*|En la próxima parte|verás si|elegiste *bien*",
)]
RK = 18
DURS[0] += 1.0; DURS[8] += 0.3; DURS[RK] += 1.7; DURS[23] += 0.8; DURS[24] += 1.8
STARTS = np.cumsum([0] + DURS).tolist(); TOTAL = STARTS[-1]
assert len(CHUNKS) == len(VOZ), (len(CHUNKS), len(VOZ))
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
            if q in NOMBRE:   # etiqueta con el nombre de quien habla
                nm, col = NOMBRE[q]; fn = font(40); wn = fn.getlength(nm) + 44
                d.rounded_rectangle([W / 2 - wn / 2, y - 130, W / 2 + wn / 2, y - 74], radius=18, fill=col, outline=INK, width=5)
                d.text((W / 2, y - 102), nm, font=fn, fill=(255, 255, 255), anchor="mm", stroke_width=4, stroke_fill=INK)
            return

def escenario_ruleta(dr, t, luces=1.0):
    dr.rrect(-400, -400, 1480, 2400, 0, (34, 18, 52))
    for k in range(9):
        x = -60 + k * 150
        dr.rrect(x, 200, x + 120, 1250, 20, (44, 24, 66))
    dr.ell(540, 1520, 820, 210, (58, 30, 86))
    dr.ell(540, 1510, 700, 160, (78, 42, 112))
    dr.rrect(-400, 1600, 1480, 2400, 0, (24, 12, 36))
    for sx in (-1, 1):
        for k in range(5):
            x0 = (540 + sx * 560) + sx * k * 70
            dr.poly([(x0, -100), (x0 + sx * 90, -100), (x0 + sx * 60 + 20 * math.sin(t + k), 1800), (x0 - sx * 10, 1800)], (160, 26, 40) if k % 2 else (130, 18, 32))
    dr.rrect(-400, -100, 1480, 60, 0, (130, 18, 32))
    if luces > 0.5 and dr.cam.z < 1.1:
        dr.text(540, 250, "LA RULETA", 120, (255, 230, 90), stroke=6)
        dr.text(540, 370, "DE NICO", 120, (90, 236, 255), stroke=6)

SEG = []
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
        dr.text(tx, ty, name, 24 if len(name) > 8 else (28 if len(name) > 6 else 36), (255, 255, 255), stroke=4)
    for k in range(16):
        a = math.radians(k * 22.5)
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

def tarjeta_nombre(img, t, nombre, sub, col=(230, 40, 50)):
    k = eob(t / 0.3)
    lay = Image.new("RGBA", (W, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    off = (1 - k) * -W
    d.polygon([(off, 80), (off + W, 20), (off + W, 300), (off, 360)], fill=col + (255,), outline=INK, width=10)
    d.text((off + 70, 120), nombre, font=font(92), fill=(255, 255, 255), stroke_width=8, stroke_fill=INK)
    d.text((off + 76, 236), sub, font=font(46), fill=(255, 222, 60), stroke_width=6, stroke_fill=INK)
    img.paste(lay, (0, 310), lay)

def D_(cam, bg=(0, 0, 0)): return D(cam, bg)

SEG_SERIE = [("TITANIC", (40, 60, 110)), ("ZOMBIS", (90, 120, 60)), ("SELVA", (60, 140, 70)), ("???", (30, 26, 40)),
             ("ROBOT IA", (120, 90, 200)), ("VOLCÁN", (230, 110, 40)), ("CASTILLO", (130, 120, 110)), ("CIRCO", (210, 60, 80))]
SEG_BARCO = [("NIEBLA", (120, 140, 160)), ("POLIZÓN", (150, 90, 60)), ("BINOCULARES", (200, 60, 60)), ("???", (30, 26, 40)),
             ("ORQUESTA", (120, 70, 150)), ("RADIO ROTA", (60, 120, 160)), ("INCENDIO", (230, 110, 40)), ("APAGÓN", (50, 60, 90))]
def ang_spin(T, k, enc, f0=0.3, f1=0.92):
    t0, t1 = STARTS[k] + LEAD + len(VOZ[k]) / SR * f0, STARTS[k] + DURS[k] * f1
    final = -45 * enc - 360 * 4
    if T < t0: return 0.0
    u = clamp((T - t0) / (t1 - t0))
    return final * (1 - (1 - u) ** 3)
def spin_t(k, f0=0.3, f1=0.92): return STARTS[k] + LEAD + len(VOZ[k]) / SR * f0, STARTS[k] + DURS[k] * f1

def ruleta_con(dr, segs, *a, **kw):
    global SEG
    old = SEG; SEG = segs
    try: ruleta(dr, *a, **kw)
    finally: SEG = old

# ------------------------------------------------------------ TITANIC: escenarios
def mezcla(a, b, k): return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))
NOCHE = ((14, 20, 52), (52, 74, 128)); MAR = (20, 42, 84)
CASCO = (34, 34, 44); BLANCO = (238, 236, 226); OCRE = (222, 158, 70); CALIDA = (255, 222, 130)
MADERA = (176, 118, 70); MADERA_D = (136, 86, 50)

def estrellas(dr, y1, n=60, seed=3):
    for k in range(n):
        x = (k * 337 + seed * 71) % 1900 - 400; y = (k * 211 + seed * 53) % int(y1 + 900) - 900
        dr.ell(x, y, 3 + k % 3, 3 + k % 3, (220, 230, 255), nolin=True)

def mar(dr, t, hor, col=MAR):
    dr.rrect(-2000, hor, 3000, 4000, 0, col)
    for k in range(34):
        y = hor + 24 + (k * 37 % 100) / 100 * 900; w = 40 + (y - hor) * 0.22
        x = (k * 271 + t * (30 + k % 5 * 12)) % 2400 - 700
        dr.line([(x, y), (x + w, y)], (58, 92, 146) if k % 3 else (120, 150, 196), 5, nolin=True)

def iceberg(dr, x, y, s, col=(206, 230, 244)):
    S = lambda v: v * s
    dr.poly([(x - S(330), y), (x - S(250), y - S(230)), (x - S(120), y - S(290)), (x - S(40), y - S(520)), (x + S(70), y - S(430)), (x + S(160), y - S(250)), (x + S(300), y - S(140)), (x + S(350), y)], col)
    dr.poly([(x - S(40), y - S(520)), (x + S(70), y - S(430)), (x + S(160), y - S(250)), (x + S(300), y - S(140)), (x + S(350), y), (x + S(60), y), (x + S(20), y - S(240))], mezcla(col, (60, 110, 170), 0.42))
    dr.poly([(x - S(250), y - S(230)), (x - S(120), y - S(290)), (x - S(150), y - S(120)), (x - S(210), y)], mezcla(col, (60, 110, 170), 0.2))

def barco(dr, x, y, s, t, face=1):
    """Titanic de perfil. (x, y) = centro de la línea de agua. Largo ≈ 1700*s."""
    S = lambda v: v * s; F = lambda dx: x + face * S(dx)
    R_ = lambda a, b, c, d, col, r=0: dr.rrect(min(F(a), F(c)), y - S(b), max(F(a), F(c)), y - S(d), S(r), col)
    for k, dx in enumerate((-390, -150, 90, 330)):   # 4 chimeneas
        dr.poly([(F(dx - 44), y - S(300)), (F(dx + 44), y - S(300)), (F(dx + 26), y - S(540)), (F(dx - 62), y - S(540))], OCRE)
        dr.poly([(F(dx - 57), y - S(490)), (F(dx + 31), y - S(490)), (F(dx + 26), y - S(544)), (F(dx - 62), y - S(544))], (30, 28, 34))
        if k < 3:
            for j in range(5):
                u = ((t * 0.35 + j / 5 + k * 0.13) % 1)
                dr.ell(F(dx - 20 - 420 * u), y - S(560 + 150 * u), S(26 + 70 * u), S(20 + 44 * u), mezcla((70, 74, 96), (40, 54, 98), u), nolin=True)
    for dx, h in ((-640, 620), (640, 660)): dr.line([(F(dx), y - S(180)), (F(dx - 14), y - S(h))], (120, 84, 56), S(12))
    R_(-560, 300, 520, 180, BLANCO, 8); R_(-470, 350, 470, 290, BLANCO, 6)
    for k in range(8): R_(-420 + k * 112, 372, -350 + k * 112, 344, (250, 250, 246), 10)   # botes
    dr.poly([(F(-840), y - S(200)), (F(860), y - S(224)), (F(800), y + S(6)), (F(-760), y + S(6))], CASCO)
    dr.poly([(F(-840), y - S(200)), (F(860), y - S(224)), (F(858), y - S(206)), (F(-838), y - S(182))], (230, 190, 80))
    dr.poly([(F(-764), y - S(20)), (F(806), y - S(20)), (F(800), y + S(8)), (F(-758), y + S(8))], (150, 40, 40))
    for r in range(2):
        for k in range(26):
            if (k * 7 + r * 5) % 9: dr.ell(F(-700 + k * 56), y - S(140 - r * 56), S(10), S(10), CALIDA, nolin=True)
    for k in range(18): R_(-530 + k * 58, 262, -500 + k * 58, 222, CALIDA if k % 5 else (150, 130, 100), 4)
    for j in range(6): dr.ell(F(800 - j * 60), y + S(4), S(50), S(14 + 5 * math.sin(t * 5 + j)), (200, 220, 244), nolin=True)

def cubierta(dr, t, piso=1380, bote=True):
    """Cubierta de botes de noche: cielo, mar, baranda, tablas, un bote y una chimenea."""
    cielo_degradado(dr, -900, 1120, *NOCHE); estrellas(dr, 1000); mar(dr, t, 1110)
    dr.rrect(-2000, piso, 3000, 4000, 0, MADERA)
    for k in range(-14, 24): dr.line([(540 + k * 90, piso), (540 + k * 260, piso + 1200)], MADERA_D, 7, nolin=True)
    for yy in (1150, 1250): dr.line([(-900, yy), (2000, yy)], (236, 236, 230), 13)
    for k in range(-5, 12): dr.line([(k * 190 - 40, 1140), (k * 190 - 40, piso + 6)], (236, 236, 230), 16)
    dr.rrect(-2000, piso - 14, 3000, piso + 14, 0, (214, 206, 190))
    if bote:
        for dx in (740, 1080): dr.line([(dx, piso), (dx, 820), (dx - 60, 760)], (200, 200, 200), 18)
        dr.chord(910, 900, 270, 190, 0, 180, (250, 248, 240)); dr.rrect(640, 880, 1180, 906, 8, (150, 96, 60))
        dr.text(900, 975, "TITANIC", 50, (40, 40, 60))

def lampara(dr, x, y, s=1.0):
    dr.line([(x, y - 500 * s), (x, y)], (220, 180, 70), 8 * s)
    for k in (-2, -1, 0, 1, 2):
        dr.line([(x, y - 30 * s), (x + k * 70 * s, y + 30 * s - abs(k) * 14 * s)], (220, 180, 70), 9 * s)
        dr.ell(x + k * 70 * s, y + 54 * s - abs(k) * 14 * s, 24 * s, 30 * s, (255, 240, 180))

def salon(dr, t, piso=1400, hora=(8, 0), reloj=True):
    """Gran salón de primera clase: paneles de madera, arcos, reloj, escalera y alfombra roja."""
    dr.rrect(-2000, -900, 3000, piso, 0, (142, 88, 54))
    for k in range(-4, 10):
        x = k * 250 - 60
        dr.rrect(x, 420, x + 200, piso - 250, 90, (166, 108, 66)); dr.rrect(x + 26, 460, x + 174, piso - 290, 70, (120, 72, 46))
        dr.rrect(x + 10, piso - 210, x + 190, piso - 40, 8, (166, 108, 66))
        dr.rrect(x + 208, 300, x + 242, piso, 6, (222, 176, 84))
    dr.rrect(-2000, 250, 3000, 320, 0, (222, 176, 84)); dr.rrect(-2000, -900, 3000, 250, 0, (232, 218, 190))
    dr.rrect(-2000, piso, 3000, 4000, 0, (170, 36, 48))
    for k in range(-9, 18): dr.poly([(540 + k * 120, piso + 60), (580 + k * 130, piso + 100), (540 + k * 140, piso + 150), (500 + k * 130, piso + 100)], (226, 170, 70), nolin=True)
    dr.rrect(-2000, piso, 3000, piso + 22, 0, (222, 176, 84))
    if reloj: reloj_pared(dr, 540, 660, 130, hora)

def reloj_pared(dr, x, y, r, hora):
    dr.ell(x, y, r * 1.2, r * 1.2, (222, 176, 84)); dr.ell(x, y, r, r, (252, 246, 226))
    for k in range(12):
        a = math.radians(k * 30); dr.line([(x + math.sin(a) * r * 0.78, y - math.cos(a) * r * 0.78), (x + math.sin(a) * r * 0.9, y - math.cos(a) * r * 0.9)], INK, r * 0.06, nolin=True)
    h, m = hora
    for a, l, w in ((h * 30 + m / 2, 0.5, 0.11), (m * 6, 0.74, 0.07)):
        a = math.radians(a); dr.line([(x, y), (x + math.sin(a) * r * l, y - math.cos(a) * r * l)], (30, 24, 34), r * w)
    dr.ell(x, y, r * 0.09, r * 0.09, (200, 50, 50))

@personaje
def maletas(dr, x, y, s, n=4):
    S = lambda v: v * s; yy = y
    for k in range(n):
        w = S(210 - k * 24); h = S(120 - (k % 2) * 26); ox = S(math.sin(k * 2.1) * 18)
        c = ((150, 90, 50), (60, 110, 120), (170, 60, 60), (200, 160, 90))[k % 4]
        dr.rrect(x - w + ox, yy - h, x + w + ox, yy, S(14), c, shade=True)
        for dx in (-0.6, 0.6): dr.rrect(x + w * dx - S(12) + ox, yy - h, x + w * dx + S(12) + ox, yy, 0, mezcla(c, (30, 20, 20), 0.4))
        dr.rrect(x - S(30) + ox, yy - h - S(6), x + S(30) + ox, yy - h + S(16), S(6), (230, 190, 80))
        yy -= h

def extra(dr, x, y, s, t, col=(70, 60, 90), dama=False):   # pasajeros elegantes de fondo
    S = lambda v: v * s; b = S(6) * math.sin(t * 2 + x)
    if dama: dr.poly([(x - S(150), y), (x - S(60), y - S(400) + b), (x + S(60), y - S(400) + b), (x + S(150), y)], col)
    else:
        dr.rrect(x - S(60), y - S(220), x + S(60), y, S(8), (40, 38, 50)); dr.rrect(x - S(84), y - S(440) + b, x + S(84), y - S(190), S(40), col)
        dr.poly([(x - S(34), y - S(436) + b), (x + S(34), y - S(436) + b), (x, y - S(300) + b)], (240, 240, 236))
    dr.ell(x, y - S(520) + b, S(88), S(92), (236, 190, 150))
    for e in (-30, 30): dr.ell(x + S(e), y - S(522) + b, S(9), S(12), INK, nolin=True)
    if dama: dr.ell(x, y - S(600) + b, S(150), S(40), mezcla(col, (255, 255, 255), 0.3)); dr.ell(x + S(60), y - S(640) + b, S(50), S(40), (240, 220, 120))
    else: dr.rrect(x - S(66), y - S(720) + b, x + S(66), y - S(590) + b, S(8), (30, 28, 36)); dr.rrect(x - S(110), y - S(604) + b, x + S(110), y - S(584) + b, S(8), (30, 28, 36))

# ------------------------------------------------------------ DON POMPÓN (jefe de mayordomos)
@personaje
def pompon(dr, x, y, s, t, mouth=0.0, expr="smug", look=(0, 0), arms=(20, 20), elbows=(0, 0), tic=0.0):
    """(x, y) = pies. Alto ≈ 980*s. Cuerpo de huevo con frac negro, bigote gigante que se mueve al hablar, monóculo."""
    S = lambda v: v * s; b = S(6) * math.sin(t * 2.2)
    FR = (44, 40, 62); PIEL = (246, 190, 160); BIG = (238, 236, 230); BIG_D = (196, 192, 196)
    for sx in (-1, 1):
        dr.rrect(x + sx * S(60) - S(34), y - S(190), x + sx * S(60) + S(34), y - S(20), S(12), (64, 60, 84))
        dr.ell(x + sx * S(78), y - S(18), S(66), S(26), (20, 18, 24))
    for sx in (-1, 1): dr.poly([(x + sx * S(60), y - S(330) + b), (x + sx * S(190), y - S(330) + b), (x + sx * S(170), y - S(90)), (x + sx * S(110), y - S(80))], FR)   # faldones
    dr.ell(x, y - S(350) + b, S(212), S(226), FR, shade=True)
    dr.ell(x, y - S(340) + b, S(132), S(196), (250, 248, 240))
    for k in range(3): dr.ell(x, y - S(430 - k * 70) + b, S(13), S(13), (246, 200, 60))
    for sx in (-1, 1): dr.poly([(x, y - S(528) + b), (x + sx * S(80), y - S(566) + b), (x + sx * S(80), y - S(492) + b)], (150, 60, 150))   # corbatín
    dr.line([(x + S(10), y - S(350) + b), (x + S(90), y - S(300) + b), (x + S(150), y - S(340) + b)], (246, 200, 60), S(8), nolin=True)
    for sx, a0, e0 in ((-1, arms[0], elbows[0]), (1, arms[1], elbows[1])):
        shx, shy = x + sx * S(178), y - S(460) + b
        a = math.radians(a0); a2 = math.radians(a0 + e0)
        ex, ey = shx + sx * math.sin(a) * S(120), shy + math.cos(a) * S(120)
        hx, hy = ex + sx * math.sin(a2) * S(110), ey + math.cos(a2) * S(110)
        dr.line([(shx, shy), (ex, ey), (hx, hy)], FR, S(64)); dr.ell(hx, hy, S(38), S(38), (250, 250, 250))
        dr.line([(hx, hy), (hx + sx * math.sin(a2) * S(62), hy + math.cos(a2) * S(62))], (250, 250, 250), S(24))
    hx, hy = x, y - S(720) + b
    for sx in (-1, 1):
        dr.ell(hx + sx * S(160), hy - S(6), S(34), S(46), PIEL)
        for k in range(3): dr.ell(hx + sx * S(150 + k * 8), hy - S(60 + k * 34), S(50), S(38), BIG_D)   # mechones
    dr.ell(hx, hy - S(10), S(166), S(180), PIEL, shade=True)
    dr.ell(hx - S(50), hy - S(140), S(36), S(16), (255, 226, 206), nolin=True)   # brillo de la calva
    blink = (t % 3.9) < 0.12
    for k, dx in enumerate((-62, 62)):
        ex, ey = hx + S(dx) + look[0] * S(8), hy - S(22)
        r = S(42) * (1.2 if expr == "shock" else 1)
        if k: dr.ell(ex, ey, S(60), S(62), (246, 200, 60))
        if blink and expr != "shock": dr.line([(ex - S(32), ey), (ex + S(32), ey)], INK, S(9)); continue
        dr.ell(ex, ey, r, r * 1.1, (255, 255, 255)); dr.ell(ex + look[0] * S(16), ey + look[1] * S(16), S(17), S(20), INK)
        dr.ell(ex + look[0] * S(16) - S(6), ey + look[1] * S(16) - S(7), S(6), S(6), (255, 255, 255), nolin=True)
        if expr in ("smug", "angry"): dr.chord(ex, ey, r * 1.08, r * 1.2, 185, 355, mezcla(PIEL, (190, 110, 90), 0.25))
        tl_ = {"angry": 26, "smug": 4, "shock": -18}.get(expr, 0) * (1 if k == 0 else -1)
        yb = ey - S(74 if expr != "shock" else 96)
        dr.line([(ex - S(42), yb - S(tl_)), (ex + S(42), yb + S(tl_))], BIG, S(24))
    if not blink: dr.line([(hx + S(118), hy), (hx + S(150), hy + S(150)), (hx + S(90), hy + S(260))], (246, 200, 60), S(6), nolin=True)
    m = clamp(mouth)
    dr.ell(hx, hy + S(126), S(46), S(8 + 38 * m), (100, 24, 36))
    if m > 0.35: dr.ell(hx, hy + S(140 + 10 * m), S(26), S(12), (234, 104, 118), nolin=True)
    up = S(26) * m + S(10) * math.sin(t * 9) * tic   # el bigote salta con la voz
    for sx in (-1, 1):   # bigote gigante con puntas enroscadas
        dr.poly([(hx, hy + S(52) - up * .3), (hx + sx * S(120), hy + S(46) - up), (hx + sx * S(230), hy + S(70) - up * 1.6), (hx + sx * S(286), hy + S(6) - up * 2),
                 (hx + sx * S(270), hy + S(100) - up * 1.6), (hx + sx * S(170), hy + S(136) - up), (hx + sx * S(50), hy + S(112) - up * .4), (hx, hy + S(92) - up * .3)], BIG)
        dr.ell(hx + sx * S(280), hy + S(0) - up * 2, S(26), S(26), BIG); dr.ell(hx + sx * S(276), hy + S(2) - up * 2, S(10), S(10), BIG_D)
    dr.ell(hx, hy + S(34), S(46), S(40), (240, 140, 120)); dr.ell(hx - S(12), hy + S(22), S(11), S(8), (255, 214, 196), nolin=True)
    return dict(head=(hx, hy))

# ------------------------------------------------------------ DUQUESA (pomerania de primera clase)
@personaje
def duquesa(dr, x, y, s, t, mouth=0.0, expr="smug", look=(0, 0), face=1, cola=1.0):
    """(x, y) = patas. Alto ≈ 640*s. Bola de pelo naranja, collar de perlas, moño turquesa y tiara."""
    S = lambda v: v * s; F = lambda d: x + face * S(d); b = S(5) * math.sin(t * 3)
    N = (240, 150, 64); ND = (206, 112, 44); CR = (255, 226, 180)
    w = math.sin(t * 9) * 16 * cola
    for k in range(6): dr.ell(F(-190 - 12 * k) + S(w * k / 5), y - S(250 + k * 34), S(70), S(54), CR if k > 3 else N)   # cola
    for dx in (-90, 80): dr.rrect(F(dx) - S(30), y - S(90), F(dx) + S(30), y, S(26), CR)
    def pelusa(cx, cy, rx, ry, col, n=15, r=44):
        for k in range(n):
            a = 2 * math.pi * k / n + 0.05 * math.sin(t * 4 + k)
            dr.ell(cx + math.cos(a) * S(rx), cy + math.sin(a) * S(ry), S(r), S(r), col)
        dr.ell(cx, cy, S(rx + 8), S(ry + 8), col, nolin=True)
    pelusa(x, y - S(190) + b, 150, 104, N)
    pelusa(F(40), y - S(170) + b, 70, 72, CR, 11, 30)
    hx, hy = F(30), y - S(400) + b
    for sx in (-1, 1): dr.poly([(hx + sx * S(60), hy - S(110)), (hx + sx * S(140), hy - S(220)), (hx + sx * S(170), hy - S(70))], N); dr.poly([(hx + sx * S(90), hy - S(120)), (hx + sx * S(134), hy - S(186)), (hx + sx * S(148), hy - S(90))], (246, 170, 160))
    pelusa(hx, hy, 136, 108, N, 17, 46)
    dr.ell(hx, hy + S(40), S(84), S(62), CR)
    # collar de perlas
    for k in range(9):
        a = math.radians(200 - k * 27.5 + 180); dr.ell(hx + math.cos(a) * S(-124), hy + S(96) + abs(math.sin(a)) * S(54), S(17), S(17), (252, 250, 244))
    dr.ell(hx, hy + S(166), S(24), S(28), TURQ)
    blink = (t % 3.1) < 0.12
    for k, dx in enumerate((-62, 62)):
        ex, ey = hx + S(dx) + look[0] * S(8), hy - S(14)
        if blink and expr != "shock": dr.line([(ex - S(28), ey), (ex + S(28), ey)], INK, S(10)); continue
        r = 1.15 if expr == "shock" else 1.0
        dr.ell(ex, ey, S(36) * r, S(42) * r, (40, 24, 24)); dr.ell(ex - S(10) + look[0] * S(8), ey - S(14) + look[1] * S(8), S(13), S(13), (255, 255, 255), nolin=True)
        dr.ell(ex + S(12), ey + S(14), S(6), S(6), (255, 255, 255), nolin=True)
        o = -1 if k == 0 else 1
        if expr == "smug": dr.chord(ex, ey - S(4), S(42), S(44), 180, 360, ND); dr.line([(ex - S(40), ey - S(4)), (ex + S(40), ey - S(4))], INK, S(8))
        for j in range(3): dr.line([(ex + o * S(26), ey - S(16)), (ex + o * S(50 + j * 4), ey - S(16 + j * 16))], INK, S(7), nolin=True)   # pestañas
    dr.ell(hx, hy + S(20), S(25), S(18), (40, 26, 30)); dr.ell(hx - S(7), hy + S(14), S(7), S(5), (255, 255, 255), nolin=True)
    m = clamp(mouth)
    if m > 0.06:
        dr.ell(hx, hy + S(64), S(34), S(10 + 30 * m), (110, 26, 40)); dr.ell(hx, hy + S(70 + 16 * m), S(20), S(8 + 10 * m), (240, 110, 130), nolin=True)
    else:
        for sx in (-1, 1): dr.line([(hx, hy + S(40)), (hx + sx * S(14), hy + S(58)), (hx + sx * S(36), hy + S(52))], (90, 30, 40), S(8))
    # tiara
    dr.poly([(hx - S(74), hy - S(128)), (hx - S(84), hy - S(196)), (hx - S(38), hy - S(160)), (hx, hy - S(222)), (hx + S(38), hy - S(160)), (hx + S(84), hy - S(196)), (hx + S(74), hy - S(128))], (250, 206, 70))
    dr.ell(hx, hy - S(160), S(16), S(16), TURQ)
    return dict(head=(hx, hy))

# ------------------------------------------------------------ hora e insignias
HORA_K = [(3, 20.0), (7, 20.2), (14, 20.8), (17, 21.2), (18, 21.4), (22, 22.0), (25, 22.0)]
def hora(T):
    pts = [(STARTS[k], h) for k, h in HORA_K]
    for (a, x), (b, y) in zip(pts, pts[1:]):
        if a <= T <= b: return x + (y - x) * (T - a) / (b - a)
    return 20.0 if T < pts[0][0] else 22.0
def badge(img, T):
    d = ImageDraw.Draw(img); f = font(36)
    d.rounded_rectangle([36, 110, 36 + f.getlength("LA RULETA DE NICO") + 44, 170], radius=16, fill=(230, 40, 50), outline=INK, width=5)
    d.text((58, 140), "LA RULETA DE NICO", font=f, fill=(255, 255, 255), anchor="lm")
    txt = "CAPÍTULO 1/3"; x1 = W - 36; x0 = x1 - f.getlength(txt) - 44
    d.rounded_rectangle([x0, 110, x1, 170], radius=16, fill=(255, 214, 10), outline=INK, width=5)
    d.text((x0 + 22, 140), txt, font=f, fill=INK, anchor="lm")
    f2 = font(30); t2 = "¡A BORDO DEL TITANIC!"
    d.rounded_rectangle([36, 182, 36 + f2.getlength(t2) + 40, 230], radius=14, fill=(40, 70, 130), outline=INK, width=4)
    d.text((56, 206), t2, font=f2, fill=(255, 255, 255), anchor="lm", stroke_width=3, stroke_fill=INK)
    if T < STARTS[3] or T >= STARTS[23]: return
    h = hora(T); mm = int(round((h - int(h)) * 60)) // 5 * 5; hh = int(h) - 12
    d.rounded_rectangle([W - 336, 182, W - 36, 252], radius=14, fill=(20, 26, 50), outline=INK, width=5)
    d.text((W - 186, 218), f"{hh}:{mm:02d} P. M.", font=font(46), fill=(255, 226, 120), anchor="mm")
    if T >= STARTS[6] + 0.3:   # barra hacia el choque
        u = (h - 20) / (23 + 40 / 60 - 20)
        d.rounded_rectangle([W - 336, 264, W - 36, 304], radius=13, fill=(40, 50, 84), outline=INK, width=4)
        d.rounded_rectangle([W - 330, 270, W - 330 + 288 * max(u, 0.07), 298], radius=9, fill=(240, 80, 70))
        d.text((W - 186, 284), "CHOQUE 11:40", font=font(26), fill=(255, 255, 255), anchor="mm", stroke_width=4, stroke_fill=INK)

SHOTS = []
def shot(fn): SHOTS.append(fn); return fn
def tl(k, frac): return LEAD + len(VOZ[k]) / SR * frac
TR = "botones"
def card_dato(d, y=385):
    d.polygon([(0, y - 10), (W, y - 60), (W, y + 100), (0, y + 150)], fill=(255, 214, 10), outline=INK, width=8)
    d.text((540, y + 45), "DATO REAL", font=font(76), fill=INK, anchor="mm")
def ficha(d, cx, cy, txt, t, size=70, fill=(255, 214, 10), col=INK):
    if t <= 0: return
    k = eob(t / 0.28); f = font(max(1, size * k)); w = f.getlength(txt) / 2 + 34
    d.rounded_rectangle([cx - w, cy - size * 0.8 * k, cx + w, cy + size * 0.8 * k], radius=26, fill=fill, outline=INK, width=8)
    d.text((cx, cy), txt, font=f, fill=col, anchor="mm")
def luces(f, cam, pts, r=120, a=0.35, col=(255, 200, 110)):
    for x, y in pts: add_glow(f, *cam.p(x, y), cam.s(r), col, a)

# ------------------------------------------------------------ planos
@shot
def s01(t, D, T):    # barco de noche + iceberg gigante → la ruleta cae en TITANIC
    cut_ = tl(0, 0.56)
    if t < cut_:
        u = t / cut_; cam = Cam(lerp(500, 590, u), lerp(1000, 960, u), lerp(1.0, 1.22, ease(u)))
        dr = D_(cam); cielo_degradado(dr, -600, 1180, *NOCHE); estrellas(dr, 1000); mar(dr, t, 1160)
        barco(dr, 130 + 90 * u, 1250, 0.52, t)
        iceberg(dr, 1030, 1400, 1.12)
        mar_f = [(-600 + i * 60, 1400 + 14 * math.sin(i * 0.8 + t * 4)) for i in range(40)]
        dr.poly(mar_f + [(1800, 2600), (-600, 2600)], (16, 34, 72))
        f = tinta(dr); luces(f, cam, [(60, 1150), (300, 1150)], 170, 0.35)
        img = acabado(f, T)
        burst(img, "14 ABRIL 1912", 540, 470, 108, t - 0.1, col=(255, 226, 120), ang=-4)
        return img, 0
    t0, t1 = spin_t(0, 0.58, 0.9); stop = T > t1
    cam = Cam(540, 930, lerp(1.0, 1.12, ease((t - cut_) / (D - cut_))))
    dr = D_(cam); escenario_ruleta(dr, t); ruleta_con(dr, SEG_SERIE, 540, 1080, 340, ang_spin(T, 0, 0, 0.58, 0.9), t, glow_seg=0 if stop else None)
    f = tinta(dr)
    for x in (300, 780): add_cono(f, x, -50, 1700, 60, 520, (255, 236, 180), 0.3)
    if stop: add_glow(f, 540, 760, 260, (120, 180, 255), 0.6)
    img = acabado(f, T)
    if stop: burst(img, "¡TITANIC!", 540, 1500, 150, T - t1, col=(130, 210, 255), ang=-5)
    return img, (2 * math.sin(T * 40) if t0 < T < t1 else (6 * math.exp(-(T - t1) * 5) if stop else 0))

@shot
def s02(t, D, T):    # portal en la cubierta → sale Nico de botones
    u = t / D; cam = Cam(540, lerp(1180, 1120, ease(u)), lerp(0.98, 1.15, ease(u)))
    dr = D_(cam); cubierta(dr, t)
    o = 1.0 if u < 0.65 else 1 - ease((u - 0.65) / 0.3)
    portal(dr, 480, 1180, 310, t, o)
    k = ease((u - 0.22) / 0.33)
    if k > 0: nico(dr, 480, lerp(1380, 1740, k), lerp(0.2, 0.74, k), t, traje=TR, arms=(150, 150) if u < 0.6 else (35, 150), elbows=(20, 20), expr="shock" if u < 0.55 else "happy", look=(0, -0.2))
    f = tinta(dr); add_glow(f, *cam.p(480, 1180), 380, (160, 120, 255), 0.5 * o); img = acabado(f, T)
    burst(img, "¡BOTONES!", 540, 440, 130, t - tl(1, 0.72), col=(255, 120, 110), ang=-6)
    return img, (3 if u < 0.25 else 0)

@shot
def s03(t, D, T):    # ¡qué elegante! (salón, pasajeros de fondo)
    cam = Cam(540, 1150, 1.5 + 0.06 * t)
    dr = D_(cam); salon(dr, t, 1420, reloj=False); lampara(dr, 540, 560)
    extra(dr, 230, 1480, 0.62, t, (90, 60, 120), dama=True); extra(dr, 880, 1480, 0.64, t, (50, 60, 90))
    nico(dr, 540, 1650 - 30 * abs(math.sin(t * 5)), 0.72, t, traje=TR, arms=(70, 120), elbows=(60, 30), expr="happy", mouth=boca(2, t), look=(0.4 * math.sin(t * 3), -0.2))
    f = tinta(dr); luces(f, cam, [(540, 600)], 220, 0.35); img = acabado(f, T)
    burst(img, "¿BUFÉ?", 800, 500, 110, t - tl(2, 0.6), col=(255, 214, 60), ang=7)
    return img, 0

@shot
def s04(t, D, T):    # calendario + reloj: 14 abril 1912, 8 pm
    cam = Cam(540, 900, lerp(1.0, 1.12, ease(t / D)))
    dr = D_(cam); salon(dr, t, 1560, hora=(8, 0), reloj=False)
    reloj_pared(dr, 540, 1230, 200, (8, 0))
    dr.rrect(250, 470, 830, 960, 24, (252, 248, 232)); dr.rrect(250, 470, 830, 590, 24, (200, 44, 50))
    dr.text(540, 532, "ABRIL 1912", 74, (255, 255, 255), stroke=5); dr.text(540, 775, "14", 300, (30, 26, 40))
    f = tinta(dr); luces(f, cam, [(540, 1230)], 260, 0.2); img = acabado(f, T)
    ficha(ImageDraw.Draw(img), 540, 1480, "8:00 P. M.", t - tl(3, 0.6), 64)
    return img, 0

@shot
def s05(t, D, T):    # Nico: ¡el del iceberg!
    m = t > tl(4, 0.5); cam = Cam(540, 1130, 1.55 if not m else 2.15)
    dr = D_(cam); salon(dr, t, 1420, reloj=False)
    nico(dr, 540, 1650, 0.72, t, traje=TR, arms=(20, 130) if not m else (150, 150), elbows=(0, 60) if not m else (-40, -40), expr="worried" if not m else "shock", mouth=boca(4, t), look=(0.3, -0.5) if not m else (0, 0), sweat=m)
    f = tinta(dr); img = acabado(f, T)
    if m: burst(img, "¡¿ICEBERG?!", 540, 480, 140, t - tl(4, 0.5), col=(140, 220, 255), ang=-6)
    return img, (7 * math.exp(-(t - tl(4, 0.5)) * 3) if m else 0)

@shot
def s06(t, D, T):    # regla: mapa Southampton → Nueva York, portal allá
    u = t / D; cam = Cam(540, 960, 1.0)
    if t > tl(5, 0.66):   # Nico imagina 1912 para siempre (foto antigua)
        dr = D_(Cam(540, 1150, 1.25)); salon(dr, t, 1420, reloj=False)
        dr.rrect(170, 560, 910, 1560, 20, (222, 176, 84)); dr.rrect(220, 610, 860, 1510, 10, (190, 170, 130))
        nico(dr, 540, 1500, 0.8, t, traje=TR, arms=(10, 10), expr="nervous", look=(0, 0), sweat=True)
        f = tinta(dr); g = f.mean(axis=2, keepdims=True); f = f * 0.25 + g * 0.75 * np.array([1.12, 0.98, 0.76], np.float32)
        img = acabado(f, T); burst(img, "1912… ¿PARA SIEMPRE?", 540, 440, 78, t - tl(5, 0.66), col=(255, 226, 120), ang=-4)
        return img, 0
    dr = D_(cam); dr.rrect(-100, -100, 1200, 2100, 0, (120, 84, 56)); dr.rrect(50, 420, 1030, 1480, 30, (236, 214, 164))
    dr.rrect(80, 450, 1000, 1450, 20, (150, 196, 206), nolin=True)
    dr.poly([(80, 450), (330, 450), (300, 640), (360, 760), (270, 900), (300, 1060), (200, 1180), (230, 1450), (80, 1450)], (170, 186, 110))
    dr.poly([(1000, 450), (860, 520), (820, 640), (880, 720), (840, 820), (900, 960), (850, 1130), (900, 1450), (1000, 1450)], (170, 186, 110))
    pts = [(840 - 500 * k / 14, 720 + 170 * math.sin(math.pi * (1 - k / 14) * 0.9) + 60 * k / 14) for k in range(15)]
    for a, b in zip(pts[::2], pts[1::2]): dr.line([a, b], (200, 50, 50), 10)
    portal(dr, 290, 830, 92, t, 1.0)
    iceberg(dr, 530, 800, 0.22)
    kx = lerp(800, 655, ease(u / 0.6)); ky = 720 + 170 * math.sin(math.pi * (1 - (840 - kx) / 500) * 0.9)
    barco(dr, kx, ky + 34, 0.16, t, face=-1)
    f = tinta(dr); add_glow(f, 290, 830, 150, (160, 120, 255), 0.45); img = acabado(f, T); d = ImageDraw.Draw(img)
    ficha(d, 300, 1010, "NUEVA YORK", t - tl(5, 0.22), 48, (255, 255, 255)); ficha(d, 860, 620, "INGLATERRA", t - 0.1, 34, (255, 255, 255))
    d.text((540, 1340), "LA REGLA", font=font(120), fill=(255, 222, 40), anchor="mm", stroke_width=12, stroke_fill=INK)
    if t > tl(5, 0.45): d.line([(450, 640), (610, 800)], fill=(230, 40, 50), width=22); d.line([(610, 640), (450, 800)], fill=(230, 40, 50), width=22)
    return img, 0

@shot
def s07(t, D, T):    # el choque es a las 11:40 (reloj gigante que corre)
    u = ease(t / (D * 0.6)); h = lerp(8, 11 + 40 / 60, u)
    cam = Cam(540, 900, lerp(1.0, 1.1, t / D)); dr = D_(cam); salon(dr, t, 1600, reloj=False)
    reloj_pared(dr, 540, 900, 360, (int(h), (h % 1) * 60))
    f = tinta(dr); add_glow(f, 540, 900, 500, (255, 60, 50), 0.25 + 0.15 * math.sin(t * 8)); img = acabado(f, T)
    burst(img, "¡CHOQUE 11:40!", 540, 1420, 112, t - tl(6, 0.4), col=(255, 90, 80), ang=-5)
    return img, (4 * math.exp(-abs(t - D * 0.6) * 5))

@shot
def s08(t, D, T):    # Don Pompón aparece gritando
    cam = Cam(540, 1090, 1.2 + 0.1 * ease(t / 0.4))
    dr = D_(cam); salon(dr, t, 1440, hora=(8, 5)); maletas(dr, 880, 1640, 0.75, 4)
    pompon(dr, 480, 1680, 0.86, t, mouth=boca(7, t), expr="angry", arms=(30, 80 + 15 * math.sin(t * 12)), elbows=(-10, 20), look=(-0.2, 0.3), tic=1)
    f = tinta(dr); img = acabado(f, T)
    burst(img, "¡BOTONES!", 540, 450, 140, t - 0.05, col=(255, 90, 90), ang=-6)
    return img, 5 * math.exp(-t * 4)

@shot
def s09(t, D, T):    # tarjeta Don Pompón, zoom al bigote
    u = t / D; z = lerp(1.35, 2.1, ease((u - 0.5) / 0.25)); cam = Cam(540, lerp(1060, 1130, ease((u - 0.5) / 0.25)), z)
    dr = D_(cam); salon(dr, t, 1440, reloj=False)
    pompon(dr, 540, 1760, 0.86, t, expr="smug", arms=(40, 130), elbows=(-60, 100) if u > 0.4 else (-60, 60), look=(0.3, -0.4), tic=1.6 if u > 0.5 else 0.3)
    f = tinta(dr); img = acabado(f, T)
    if u < 0.58: tarjeta_nombre(img, t, "DON POMPÓN", "Jefe de mayordomos · 1.ª clase", (120, 60, 140))
    else: burst(img, "★ PRIMERA CLASE ★", 540, 480, 84, t - 0.58 * D, col=(255, 222, 80), ang=-3)
    return img, 0

@shot
def s10(t, D, T):    # Nico cargado de maletas: ¡se va a hundir!
    cam = Cam(540, 1120, 1.4)
    dr = D_(cam); salon(dr, t, 1440, hora=(8, 10))
    maletas(dr, 190, 1650, 0.6, 3)
    nico(dr, 540, 1650 + 8 * math.sin(t * 20), 0.74, t, traje=TR, arms=(140 + 20 * math.sin(t * 14), 140 - 20 * math.sin(t * 14)), elbows=(20, 20), expr="shock" if t > D * 0.5 else "worried", mouth=boca(9, t), look=(0.5, -0.3), sweat=True)
    f = tinta(dr); img = acabado(f, T)
    burst(img, "¡HUNDIR!", 540, 480, 150, t - tl(9, 0.62), col=(120, 210, 255), ang=-7)
    return img, 3

@shot
def s11(t, D, T):    # Pompón: ¡tenemos piscina!
    cam = Cam(540, 1110, 1.45)
    dr = D_(cam); salon(dr, t, 1440, reloj=False); lampara(dr, 180, 560, 0.8)
    pompon(dr, 540, 1720, 0.84, t, mouth=boca(10, t), expr="smug", arms=(45, 150), elbows=(-60, 10), look=(0.2, 0.2), tic=1)
    f = tinta(dr); img = acabado(f, T)
    burst(img, "¡JA!", 820, 520, 150, t - tl(10, 0.28), col=(255, 222, 40), ang=8) if t < tl(10, 0.62) else burst(img, "¡PISCINA!", 540, 480, 140, t - tl(10, 0.62), col=(110, 220, 255), ang=-5)
    return img, 0

@shot
def s12(t, D, T):    # DATO: piscina, gimnasio, baño turco… botes para la mitad
    if t < tl(11, 0.55):
        cam = Cam(540, 960, 1.0); dr = D_(cam)
        dr.rrect(-100, -100, 1200, 2100, 0, (206, 222, 216))
        for k in range(14):
            for j in range(9): 
                if (k + j) % 2: dr.rrect(j * 130 - 20, 480 + k * 60, j * 130 + 110, 540 + k * 60, 0, (186, 208, 204), nolin=True)
        dr.poly([(60, 1180), (1020, 1180), (1200, 2000), (-120, 2000)], (70, 180, 214))
        for k in range(8): dr.line([(100 + k * 110, 1280 + 60 * (k % 3) + 10 * math.sin(t * 4 + k)), (190 + k * 110, 1280 + 60 * (k % 3) + 10 * math.sin(t * 4 + k))], (190, 236, 246), 8, nolin=True)
        with dr.actor():   # Pompón en flotador
            dr.ell(540, 1400, 260, 80, (240, 90, 90))
        pompon(dr, 540, 1640 + 10 * math.sin(t * 3), 0.6, t, expr="smug", arms=(80, 80), elbows=(30, 30), tic=0.5, sombra=False)
        dr.poly([(150, 1420 + 10 * math.sin(t * 3)), (930, 1420 + 10 * math.sin(t * 3)), (1200, 2000), (-120, 2000)], (70, 180, 214), nolin=True); dr.ds.rectangle([0, 0, W, H], fill=0)
        with dr.actor(): dr.rrect(290, 1380, 790, 1450, 34, (240, 90, 90)); [dr.rrect(340 + k * 130, 1380, 390 + k * 130, 1450, 0, (250, 250, 250)) for k in range(4)]
        f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img); card_dato(d)
        for tx, fr, x, y in (("PISCINA", 0.14, 250, 600), ("GIMNASIO", 0.26, 800, 640), ("BAÑO TURCO", 0.38, 300, 760)): ficha(d, x, y, tx, t - tl(11, fr), 50, (255, 255, 255))
        return img, 0
    cam = Cam(540, 960, 1.0); dr = D_(cam); cielo_degradado(dr, -100, 1250, *NOCHE); mar(dr, t, 1250)
    v = t - tl(11, 0.55)
    for k in range(4):   # botes
        x = 170 + k * 250; yb = 900 + 8 * math.sin(t * 3 + k)
        dr.chord(x, yb, 112, 92, 0, 180, (250, 248, 240)); dr.rrect(x - 118, yb - 12, x + 118, yb + 6, 6, (150, 96, 60))
    for k in range(20):   # gente: la mitad con chaleco, la otra mitad sin bote
        x = 110 + (k % 10) * 96; y = 1180 + (k // 10) * 170; ok = k < 10
        with dr.actor():
            dr.rrect(x - 32, y, x + 32, y + 90, 18, (90, 200, 120) if ok else (120, 120, 136)); dr.ell(x, y - 26, 34, 36, (240, 196, 156))
            for e in (-11, 11): dr.ell(x + e, y - 28, 5, 7, INK, nolin=True)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img); card_dato(d)
    ficha(d, 540, 640, "1.178 PUESTOS", v - 0.05, 76); ficha(d, 540, 780, "≈ 2.200 PERSONAS", v - 0.7, 66, (240, 70, 70), (255, 255, 255))
    return img, 0

@shot
def s13(t, D, T):    # Nico indignado
    cam = Cam(540, 1150, 1.75)
    dr = D_(cam); cubierta(dr, t)
    nico(dr, 540, 1640, 0.72, t, traje=TR, arms=(95, 95), elbows=(50, 50), expr="angry" if t < D * 0.55 else "shock", mouth=boca(12, t), look=(0.5, 0))
    f = tinta(dr); img = acabado(f, T)
    burst(img, "¡¿LA MITAD?!", 540, 490, 128, t - tl(12, 0.25), col=(255, 110, 90), ang=6)
    return img, 2 * math.exp(-t * 3)

@shot
def s14(t, D, T):    # Pompón: tapaban la vista al mar (junto al bote)
    cam = Cam(600, 1060, 1.2)
    dr = D_(cam); cubierta(dr, t)
    pompon(dr, 480, 1650, 0.8, t, mouth=boca(13, t), expr="smug", arms=(30, 100), elbows=(-30, 10), look=(0.7, -0.1), tic=0.5)
    nico(dr, 880, 1660, 0.5, t, traje=TR, arms=(10, 10), expr="smug", look=(-0.8, -0.2))
    f = tinta(dr); luces(f, cam, [(900, 800)], 130, 0.25); img = acabado(f, T)
    burst(img, "«LA VISTA»", 540, 480, 120, t - tl(13, 0.55), col=(130, 220, 255), ang=-4)
    return img, 0

@shot
def s15(t, D, T):    # una voz detrás: Duquesa
    u = ease(t / 0.5); cam = Cam(540, lerp(1330, 1390, u), 1.75)
    dr = D_(cam); cubierta(dr, t, bote=False)
    dr.rrect(230, 1560, 850, 1700, 30, (150, 50, 110)); dr.rrect(230, 1540, 850, 1590, 24, (246, 200, 60))   # cojín
    duquesa(dr, 530, 1570, 0.72, t, mouth=boca(14, t), expr="smug", look=(0.4, 0))
    f = tinta(dr); add_glow(f, *cam.p(540, 1330), 330, (255, 200, 120), 0.18); img = acabado(f, T)
    for k in range(6):
        a = k * 60 + t * 60; r = 400; x, y = 540 + math.cos(math.radians(a)) * r, 960 + math.sin(math.radians(a)) * r * 0.9
        q = 14 + 8 * math.sin(t * 8 + k); ImageDraw.Draw(img).polygon([(x, y - q * 2), (x + q / 2, y - q / 2), (x + q * 2, y), (x + q / 2, y + q / 2), (x, y + q * 2), (x - q / 2, y + q / 2), (x - q * 2, y), (x - q / 2, y - q / 2)], fill=(255, 240, 150))
    return img, 0

@shot
def s16(t, D, T):    # ¡¿una perrita que habla?!
    cam = Cam(540, 1160, 2.0)
    dr = D_(cam); cubierta(dr, t, bote=False)
    nico(dr, 540, 1640, 0.72, t, traje=TR, arms=(150, 150), elbows=(-30, -30), expr="shock", mouth=boca(15, t), look=(0.2, 0.6))
    f = tinta(dr); img = acabado(f, T); burst(img, "¡¿HABLA?!", 540, 470, 160, t - 0.1, col=(255, 222, 40), ang=-7)
    return img, 6 * math.exp(-t * 3)

@shot
def s17(t, D, T):    # tarjeta Duquesa; huele hielo
    m = t > tl(16, 0.48); cam = Cam(540, 1380 if not m else 1400, 1.6 if not m else 2.0)
    dr = D_(cam); cubierta(dr, t, bote=False)
    dr.rrect(230, 1560, 850, 1700, 30, (150, 50, 110)); dr.rrect(230, 1540, 850, 1590, 24, (246, 200, 60))
    duquesa(dr, 530, 1570, 0.72, t, mouth=boca(16, t), expr="smug" if not m else "happy", look=(0, 0) if not m else (0.8, -0.5))
    f = tinta(dr); img = acabado(f, T)
    if not m: tarjeta_nombre(img, t, "DUQUESA", "Pomerania · olfato de 1.ª clase", (226, 90, 140))
    else:
        d = ImageDraw.Draw(img)
        for j in range(3):
            pts = [(1040 - k * 24 - ((t * 120 + j * 40) % 60), 700 + j * 90 + 18 * math.sin(k * 0.8 + t * 6 + j)) for k in range(13)]
            d.line(pts, fill=(190, 236, 255), width=12, joint="curve")
        burst(img, "SNIF SNIF", 540, 480, 120, t - tl(16, 0.48), col=(170, 230, 255), ang=5)
    return img, 0

@shot
def s18(t, D, T):    # DATO: 12 perros / 5 avisos de hielo
    if t < tl(17, 0.48):
        cam = Cam(540, 1150, 1.0); dr = D_(cam); cubierta(dr, t, 1300, bote=False)
        cols = [(240, 150, 64), (120, 90, 70), (230, 226, 216), (70, 66, 76)]
        for k in range(12):   # desfile de 12 perros
            fi = k // 4; x = 150 + (k % 4) * 260 + (fi % 2) * 40; y = 1390 + fi * 170; c = cols[(k * 5 + fi) % 4]; j = abs(math.sin(t * 6 + k)) * 16
            if t < 0.1 * k: continue
            with dr.actor():
                cl = mezcla(c, (255, 255, 255), 0.35)
                dr.rrect(x - 70, y - 70 - j, x + 60, y - 10 - j, 30, c)
                for q in (-50, 36): dr.rrect(x + q - 12, y - 30 - j, x + q + 12, y + 14, 8, c)
                dr.line([(x - 64, y - 50 - j), (x - 100, y - 96 - j + 10 * math.sin(t * 14 + k))], c, 16)
                dr.ell(x + 54, y - 96 - j, 46, 42, c); dr.ell(x + 78, y - 82 - j, 26, 20, cl)
                for q in (24, 78): dr.ell(x + q, y - 112 - j, 15, 30, mezcla(c, (30, 20, 20), 0.35))
                dr.ell(x + 52, y - 104 - j, 6, 8, INK, nolin=True); dr.ell(x + 98, y - 90 - j, 9, 7, INK, nolin=True)
                dr.rrect(x + 20, y - 66 - j, x + 70, y - 54 - j, 5, TURQ if k % 3 == 0 else (220, 60, 70))
        f = tinta(dr, 5); img = acabado(f, T); d = ImageDraw.Draw(img); card_dato(d); ficha(d, 540, 640, "AL MENOS 12 PERROS", t - tl(17, 0.26), 66, (255, 255, 255))
        return img, 0
    v = t - tl(17, 0.48); cam = Cam(540, 960, lerp(1.0, 1.06, v / 2.5)); dr = D_(cam)
    dr.rrect(-200, -200, 1300, 2200, 0, (96, 66, 50)); dr.rrect(-200, 1330, 1300, 2200, 0, (150, 100, 62))
    dr.rrect(120, 1140, 420, 1400, 16, (60, 56, 66)); dr.ell(270, 1230, 66, 66, (230, 190, 80)); dr.ell(270, 1230, 24, 24, INK)
    dr.line([(560, 1380), (900, 1350 - 20 * (int(t * 9) % 2))], (230, 190, 80), 26); dr.ell(900, 1340 - 20 * (int(t * 9) % 2), 46, 24, INK); dr.rrect(540, 1370, 960, 1420, 10, (90, 56, 40))
    for k in range(5):   # telegramas que caen
        e = eob((v - 0.15 - k * 0.28) / 0.25)
        if v < 0.15 + k * 0.28: continue
        x = 300 + (k % 2) * 400 + (k == 4) * 120; y = 620 + (k // 2) * 190 - (1 - e) * 300
        dr.poly([(x - 190, y - 66), (x + 190, y - 78), (x + 196, y + 66), (x - 184, y + 78)], (252, 244, 214)); dr.text(x, y - 34, f"TELEGRAMA {k + 1}", 34, (120, 60, 50)); dr.text(x, y + 26, "¡HIELO!", 62, (40, 90, 170))
    f = tinta(dr); add_glow(f, 270, 1120, 140, (140, 220, 255), 0.4 * (int(t * 9) % 2)); img = acabado(f, T); card_dato(ImageDraw.Draw(img))
    return img, 0

@shot
def s19(t, D, T):    # barco a toda velocidad → la ruleta
    cut_ = tl(18, 0.5)
    if t < cut_:
        u = t / cut_; cam = Cam(540, 1020, 1.15); dr = D_(cam); cielo_degradado(dr, -600, 1160, *NOCHE); estrellas(dr, 1000); mar(dr, t * 9, 1140)
        barco(dr, lerp(330, 640, u), 1330, 0.66, t * 2)
        f = tinta(dr); luces(f, cam, [(400, 1200), (700, 1200)], 200, 0.3); img = acabado(f, T); d = ImageDraw.Draw(img)
        for j in range(9): y = 700 + j * 95; x = (j * 331 - t * 1900) % 1500 - 300; d.line([(x, y), (x + 260, y)], fill=(220, 236, 255), width=6)
        ficha(d, 540, 520, "22 NUDOS ≈ 41 km/h", t - 0.3, 66)
        return img, 3
    t0, t1 = spin_t(RK, 0.52, 0.9); stop = T > t1
    cam = Cam(540, 930, lerp(1.0, 1.12, ease((t - cut_) / (D - cut_))))
    dr = D_(cam); escenario_ruleta(dr, t); ruleta_con(dr, SEG_BARCO, 540, 1080, 340, ang_spin(T, RK, 2, 0.52, 0.9), t, glow_seg=2 if stop else None)
    f = tinta(dr)
    for x in (300, 780): add_cono(f, x, -50, 1700, 60, 520, (255, 236, 180), 0.3)
    if stop: add_glow(f, 540, 760, 260, (255, 90, 80), 0.6)
    img = acabado(f, T)
    if stop: burst(img, "¡SIN BINOCULARES!", 540, 1500, 96, T - t1, col=(255, 110, 90), ang=-4)
    return img, (2 * math.sin(T * 40) if t0 < T < t1 else (6 * math.exp(-(T - t1) * 5) if stop else 0))

@shot
def s20(t, D, T):    # la cofa: dos vigías achican los ojos
    u = t / D; cam = Cam(540, lerp(1000, 1060, u), lerp(1.1, 1.25, ease(u)))
    dr = D_(cam); cielo_degradado(dr, -900, 1500, *NOCHE); estrellas(dr, 1200, 90, 8); mar(dr, t, 1500)
    iceberg(dr, 900, 1512, 0.16, (70, 96, 150))
    dr.rrect(500, 200, 580, 2400, 10, (130, 92, 60))
    for k, x in enumerate((370, 710)):   # vigías
        with dr.actor():
            b = 6 * math.sin(t * 3 + k); dr.rrect(x - 110, 1130 + b, x + 110, 1400, 50, (84, 104, 168))
            dr.ell(x, 1010 + b, 122, 120, (246, 196, 156), shade=True); dr.chord(x, 960 + b, 130, 110, 180, 360, (30, 34, 60)); dr.rrect(x - 136, 944 + b, x + 136, 972 + b, 10, (30, 34, 60)); dr.ell(x, 856 + b, 22, 18, (220, 60, 60))
            for e in (-44, 44): dr.line([(x + e - 28, 1012 + b), (x + e + 28, 1012 + b)], INK, 12); dr.line([(x + e - 30, 984 + b + (8 if e < 0 else 18)), (x + e + 30, 984 + b + (18 if e < 0 else 8))], (90, 56, 40), 13)
            dr.ell(x, 1040 + b, 20, 16, (226, 160, 126)); dr.line([(x - 26, 1078 + b), (x + 26, 1074 + b)], (110, 40, 40), 9)
            sx = -1 if k == 0 else 1
            dr.line([(x + sx * 100, 1200 + b), (x + sx * 170, 1080 + b), (x + sx * 96, 966 + b)], (84, 104, 168), 46); dr.ell(x + sx * 92, 968 + b, 40, 22, (246, 196, 156))   # mano de visera
    with dr.actor():
        dr.poly([(180, 1330), (900, 1330), (840, 1660), (240, 1660)], (236, 232, 220)); dr.rrect(160, 1310, 920, 1362, 14, (200, 190, 170)); dr.rrect(206, 1480, 874, 1510, 0, TURQ)
    f = tinta(dr); img = acabado(f, T)
    burst(img, "¿VES ALGO?", 300, 560, 84, t - tl(19, 0.4), col=(255, 255, 255), ang=-6); burst(img, "NI MI NARIZ", 760, 690, 84, t - tl(19, 0.68), col=(255, 222, 80), ang=5)
    return img, 0

def armario(dr, x, y, s, t, sacude=0.0):
    S = lambda v: v * s; x += S(6) * math.sin(t * 40) * sacude
    dr.rrect(x - S(230), y - S(820), x + S(230), y, S(16), (120, 76, 48), shade=True); dr.rrect(x - S(196), y - S(780), x + S(196), y - S(40), S(10), (160, 104, 64))
    dr.rrect(x - S(170), y - S(740), x + S(170), y - S(560), S(10), (252, 244, 214)); 
    dr.text(x, y - S(690), "COFA", S(60), (30, 40, 80)); dr.text(x, y - S(620), "BINOCULARES", S(42), (30, 40, 80))
    dr.line([(x - S(196), y - S(420)), (x + S(196), y - S(300))], (150, 154, 166), S(26)); dr.line([(x - S(196), y - S(300)), (x + S(196), y - S(420))], (150, 154, 166), S(26))
    dr.line([(x - S(44), y - S(340)), (x - S(44), y - S(420)), (x + S(44), y - S(420)), (x + S(44), y - S(340))], (190, 194, 206), S(22))
    dr.rrect(x - S(82), y - S(350), x + S(82), y - S(210), S(22), (240, 186, 50), shade=True); dr.ell(x, y - S(296), S(20), S(20), INK); dr.rrect(x - S(9), y - S(292), x + S(9), y - S(244), S(4), INK)

def pasillo(dr, t, piso=1480):
    dr.rrect(-2000, -900, 3000, piso, 0, (226, 224, 210)); dr.rrect(-2000, 1120, 3000, piso, 0, (70, 110, 120))
    for k in range(-5, 12):
        for q in range(9): dr.ell(k * 220 - 60, 360 + q * 130, 9, 9, (176, 176, 168), nolin=True)
        dr.line([(k * 220 - 80, -600), (k * 220 - 80, piso)], (190, 190, 180), 8, nolin=True)
    for yy, c in ((420, (190, 90, 60)), (480, (160, 160, 166))): dr.line([(-900, yy), (2000, yy)], c, 30)
    dr.rrect(-2000, piso, 3000, 4000, 0, (120, 84, 60)); dr.rrect(-2000, piso - 16, 3000, piso + 10, 0, (60, 56, 60))

@shot
def s21(t, D, T):    # Duquesa junto al armario con candado
    m = t > tl(20, 0.55); cam = Cam(540, 1190, 1.15) if not m else Cam(330, 1330, 1.9)
    dr = D_(cam); pasillo(dr, t); armario(dr, 760, 1600, 0.95, t)
    dr.rrect(130, 1560, 530, 1640, 20, (150, 110, 70)); dr.rrect(130, 1540, 530, 1570, 8, (180, 136, 90))
    duquesa(dr, 310, 1555, 0.66, t, mouth=boca(20, t), expr="happy" if not m else "smug", look=(0.8, -0.2) if not m else (0, 0))
    f = tinta(dr); luces(f, cam, [(540, 560)], 260, 0.2); img = acabado(f, T)
    if not m: burst(img, "¡CON LLAVE!", 540, 480, 124, t - tl(20, 0.3), col=(255, 200, 70), ang=-5)
    else: burst(img, "…EN INGLATERRA", 540, 480, 92, t - tl(20, 0.7), col=(255, 130, 150), ang=4)
    return img, 0

@shot
def s22(t, D, T):    # verdad: el oficial se va caminando por el muelle con la llave en el bolsillo
    u = t / D; m = t > tl(21, 0.66); cam = Cam(540, 1060, 1.0) if not m else Cam(lerp(330, 360, u) + 70, 1330, 2.1)
    dr = D_(cam); cielo_degradado(dr, -600, 1150, (120, 190, 226), (236, 226, 190)); mar(dr, t, 1130, (60, 130, 160))
    barco(dr, 940, 1260, 0.75, t, face=1)
    dr.rrect(-2000, 1500, 3000, 4000, 0, (170, 150, 126)); dr.rrect(-2000, 1490, 3000, 1530, 0, (120, 104, 90))
    for k in range(5): dr.rrect(-100 + k * 300, 1440, -50 + k * 300, 1510, 10, (70, 66, 70))
    x = lerp(520, 330, u); w = math.sin(t * 9)
    with dr.actor():   # oficial silbando
        NV = (36, 48, 92)
        for q in (-1, 1): dr.line([(x + q * 30, 1460), (x + q * 40 * w, 1680 - 10 * abs(w))], NV, 56); dr.ell(x + q * 40 * w - 14, 1690 - 10 * abs(w), 44, 20, (24, 22, 28))
        dr.rrect(x - 96, 1190, x + 96, 1490, 44, NV, shade=True)
        for k in range(3): dr.ell(x - 30, 1260 + k * 60, 10, 10, (246, 200, 60))
        dr.rrect(x - 4, 1386, x + 78, 1462, 12, (50, 66, 120))   # bolsillo
        dr.ell(x + 36, 1352, 24, 24, (250, 206, 70)); dr.ell(x + 36, 1352, 10, 10, NV); dr.line([(x + 36, 1374), (x + 36, 1410)], (250, 206, 70), 13); dr.rrect(x - 2, 1398, x + 80, 1462, 12, (50, 66, 120))
        dr.line([(x - 80, 1230), (x - 130, 1340 + 20 * w), (x - 120, 1440)], NV, 46); dr.ell(x - 120, 1450, 28, 28, (246, 196, 156))
        dr.ell(x, 1080, 120, 118, (246, 196, 156), shade=True); dr.ell(x, 990, 150, 46, (250, 250, 248)); dr.rrect(x - 118, 990, x + 118, 1024, 8, (30, 34, 60)); dr.chord(x - 20, 1024, 110, 30, 0, 180, (24, 24, 34))
        for e in (-62, 14): dr.chord(x + e, 1086, 24, 22, 180, 360, INK)
        dr.ell(x - 32, 1112, 20, 16, (226, 160, 126)); dr.ell(x - 30, 1150, 14, 14, (130, 40, 50))
    f = tinta(dr)
    if m: add_glow(f, *cam.p(x + 36, 1352), 90, (255, 220, 90), 0.5 + 0.2 * math.sin(t * 9))
    img = acabado(f, T); d = ImageDraw.Draw(img)
    if not m: card_dato(d); burst(img, "¡FIU, FIU!", 400, 640, 74, t - 0.5, col=(255, 255, 255), ang=-6)
    else: burst(img, "¡UPS!", 760, 560, 160, t - tl(21, 0.66), col=(255, 222, 40), ang=8)
    return img, 0

@shot
def s23(t, D, T):    # ¡ya son las diez!
    cam = Cam(540, 1150, 1.5)
    dr = D_(cam); pasillo(dr, t, 1500); reloj_pared(dr, 790, 880, 92, (10, 0))
    nico(dr, 450, 1660, 0.72, t, traje=TR, arms=(150, 60), elbows=(-40, 60), expr="worried" if t < D * 0.5 else "nervous", mouth=boca(22, t), look=(0.7, -0.2) if t < D * 0.5 else (0.7, 0.6), sweat=True)
    duquesa(dr, 790, 1660, 0.46, t, expr="shock", look=(-0.6, -0.5), face=-1)
    f = tinta(dr); img = acabado(f, T)
    burst(img, "¡LAS DIEZ!", 400, 490, 120, t - 0.2, col=(255, 110, 90), ang=-6)
    return img, 2

@shot
def s24(t, D, T):    # dilema
    u = t / D; cam = Cam(540, 960, 1.0); dr = D_(cam)
    cielo_degradado(dr, 0, 1500, *NOCHE)
    pasillo(dr, t, 1440); dr.poly([(560, -100), (1200, -100), (1200, 2100), (520, 2100)], (40, 60, 110))
    # derecha: puente con timón y capitán de espaldas
    for k in range(3): dr.rrect(590 + k * 170, 860, 740 + k * 170, 1110, 14, (24, 36, 80)); dr.ell(640 + k * 170, 920 + 30 * k, 4, 4, (230, 236, 255), nolin=True)
    dr.rrect(540, 1440, 1200, 2100, 0, (130, 86, 56))
    with dr.actor():
        dr.rrect(850, 1180, 1030, 1500, 60, (30, 40, 80)); dr.ell(940, 1120, 84, 82, (236, 236, 232)); dr.ell(940, 1062, 118, 40, (250, 250, 248)); dr.rrect(850, 1066, 1030, 1100, 8, (30, 34, 60))
        a0 = math.sin(t * 1.5) * 0.4
        for k in range(8): a = a0 + k * math.pi / 4; dr.line([(730, 1330), (730 + math.cos(a) * 120, 1330 + math.sin(a) * 120)], (150, 92, 54), 18)
        for k in range(24): a = k * math.pi / 12; dr.line([(730 + math.cos(a) * 88, 1330 + math.sin(a) * 88), (730 + math.cos(a + .28) * 88, 1330 + math.sin(a + .28) * 88)], (180, 116, 66), 20, nolin=True)
        dr.ell(730, 1330, 26, 26, (246, 200, 60)); dr.rrect(712, 1420, 748, 1560, 6, (120, 76, 48))
    armario(dr, 230, 1500, 0.72, t, sacude=1.0 if (t % 1.2) < 0.3 else 0)
    dr.line([(530, 800), (530, 2100)], (255, 214, 10), 14)
    nico(dr, 530, 1800, 0.5, t, traje=TR, arms=(100, 100), elbows=(0, 0), expr="nervous", look=(-1 if u < 0.5 else 1, -0.2), sweat=True)
    f = tinta(dr); img = acabado(f, T); d = ImageDraw.Draw(img)
    d.text((540, 340), "¿QUÉ HACE NICO?", font=font(84), fill=(255, 222, 40), anchor="mm", stroke_width=12, stroke_fill=INK)
    for ok, x, n, l1, l2, col in ((t > 0.1, 270, "1", "ROMPER", "EL ARMARIO", (150, 90, 50)), (t > tl(23, 0.47), 810, "2", "HABLAR CON", "EL CAPITÁN", (40, 100, 180))):
        if not ok: continue
        p = 1 + 0.08 * math.sin(t * 8 + int(n) * 3); r = 80 * p
        d.ellipse([x - r, 500 - r, x + r, 500 + r], fill=(255, 214, 10), outline=INK, width=10); d.text((x, 500), n, font=font(110 * p), fill=INK, anchor="mm")
        d.rounded_rectangle([x - 225, 600, x + 225, 760], radius=26, fill=col, outline=INK, width=7)
        d.text((x, 650), l1, font=font(54), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=INK); d.text((x, 715), l2, font=font(50), fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=INK)
    return img, 0

@shot
def s25(t, D, T):    # COMENTA 1 o 2 + capítulo 2 mañana
    cam = Cam(540, 1000, 1.12); dr = D_(cam); escenario_ruleta(dr, t, luces=0)
    ruleta_con(dr, SEG_BARCO, 540, 1060, 270, -t * 70, t)
    nico(dr, 250, 1660, 0.6, t, traje=TR, arms=(60, 165), elbows=(-20, 0), expr="happy", look=(0.5, -0.4))
    duquesa(dr, 810, 1660, 0.6, t, expr="smug", face=-1, look=(-0.3, -0.2))
    f = tinta(dr)
    for x in (300, 780): add_cono(f, x, -50, 1700, 60, 520, (255, 236, 180), 0.3)
    img = acabado(f, T); d = ImageDraw.Draw(img)
    d.text((540, 340), "COMENTA", font=font(110), fill=(255, 255, 255), anchor="mm", stroke_width=12, stroke_fill=INK)
    for x, n in ((330, "1"), (750, "2")):
        p = 1 + 0.1 * math.sin(t * 8 + int(n) * 3); r = 95 * p
        d.ellipse([x - r, 530 - r, x + r, 530 + r], fill=(255, 214, 10), outline=INK, width=10); d.text((x, 530), n, font=font(130 * p), fill=INK, anchor="mm")
    d.text((540, 530), "o", font=font(90), fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=INK)
    if t > D - 2.6:
        k = eob((t - D + 2.6) / 0.3); y = 770
        d.rounded_rectangle([540 - 390 * k, y - 85, 540 + 390 * k, y + 85], radius=36, fill=(255, 214, 10), outline=INK, width=8)
        if k > 0.8: d.text((540, y - 28), "CAPÍTULO 2", font=font(62), fill=INK, anchor="mm"); d.text((540, y + 38), "MAÑANA · 6 P. M.", font=font(44), fill=(200, 40, 50), anchor="mm")
    return img, 0
assert len(SHOTS) == len(VOZ), (len(SHOTS), len(VOZ))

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
    rng = np.random.default_rng(31)
    def add(s, sig, g=1.0):
        i0 = int(s * sr); i1 = min(n, i0 + len(sig))
        if 0 <= i0 < n: out[i0:i1] += g * sig[:i1 - i0]
    def seg(d): return np.arange(int(max(0.01, d) * sr)) / sr
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    noise = rng.standard_normal(n)
    bp = lambda lo, hi: sosfilt(butter(2, [lo, hi], btype="band", fs=sr, output="sos"), noise)
    wh = bp(400, 3500); low = sosfilt(butter(2, 160, btype="low", fs=sr, output="sos"), noise)
    viento_n = sosfilt(butter(2, [150, 900], btype="band", fs=sr, output="sos"), noise)
    S_ = STARTS
    def piano(s, m, d=0.5, g=0.06):
        x = seg(d); f0 = hz(m); add(s, g * sum(np.sin(2 * np.pi * f0 * h * x) / h ** 1.5 for h in (1, 2, 3, 4)) * np.exp(-x * 6))
    def musica(s, tend, g=1.0, dark=False):   # 1912: piano ragtime (bajo-acorde + melodía sincopada); dark = la misma en menor y lenta
        e = 0.165 if not dark else 0.23
        prog = [(48, (60, 64, 67)), (45, (61, 64, 67)), (50, (60, 62, 66)), (43, (59, 62, 65))] if not dark else [(45, (57, 60, 64)), (41, (57, 60, 65)), (38, (57, 62, 65)), (40, (56, 59, 64))]
        mel = [[76, None, 79, 76, None, 79, 84, None], [73, None, 76, 81, None, 79, 76, None], [78, 74, None, 78, 81, None, 78, 74], [79, None, 77, 74, None, 71, 74, None]]
        if dark: mel = [[76, None, None, 72, None, None, 71, 72], [77, None, None, 72, None, None, 69, None], [74, None, None, 77, None, 76, 74, None], [71, None, None, 76, None, None, 80, None]]
        k = 0
        while s < tend:
            b, ch = prog[(k // 8) % 4]; i = k % 8
            if i % 4 == 0: piano(s, b - 12 * (i == 0), 0.5, g * 0.13)
            if i % 4 == 2:
                for m in ch: piano(s, m, 0.22, g * 0.045)
            m = mel[(k // 8) % 4][i]
            if m: piano(s, m, 0.45, g * 0.085)
            k += 1; s += e
    def tic(s, tend, g=0.1):
        k = 0
        while s + k * 0.5 < tend:
            x = seg(0.04); add(s + k * 0.5, g * np.sin(2 * np.pi * (2400 if k % 2 else 1900) * x) * np.exp(-x * 160)); k += 1
    def sirena(s, d=1.6, g=0.2):   # bocina grave de barco
        x = seg(d); add(s, g * sum(np.sin(2 * np.pi * f0 * x + 0.6 * np.sin(2 * np.pi * f0 * 2 * x)) for f0 in (98, 123.5)) / 2 * np.clip(x / 0.15, 0, 1) * np.clip((d - x) / 0.3, 0, 1))
    def campana(s, m=88, g=0.14):
        x = seg(1.2); add(s, g * (np.sin(2 * np.pi * hz(m) * x) + 0.5 * np.sin(2 * np.pi * hz(m) * 2.76 * x)) * np.exp(-x * 4))
    def guau(s, g=0.2):
        x = seg(0.16); f0 = 620 * np.exp(-x * 5); add(s, g * np.sign(np.sin(2 * np.pi * np.cumsum(f0) / sr)) * 0.4 * np.sin(np.pi * x / 0.16))
    def dron(s, tend, g=0.08):
        xd = seg(tend - s); add(s, g * (np.sin(2 * np.pi * 41 * xd) + 0.5 * np.sin(2 * np.pi * 61.7 * xd)) * np.clip(xd / 1.5, 0, 1))
    def golpe(s, g=0.5):
        x = seg(0.6); add(s, g * (np.sin(2 * np.pi * (40 + 30 * np.exp(-x * 12)) * x) * np.exp(-x * 6) + 0.4 * low[:len(x)] * np.exp(-x * 8)))
    def viento(s, tend, g=0.05):
        i0 = int(s * sr); x = seg(tend - s); add(s, g * viento_n[i0:i0 + len(x)] * (0.6 + 0.4 * np.sin(2 * np.pi * x / 3.1)))
    def zuup(s, d=1.2, g=0.25, down=True):
        x = seg(d); f0 = (1200 * np.exp(-x * 2.5) + 150) if down else (150 + 900 * x / d)
        add(s, g * np.sin(2 * np.pi * np.cumsum(f0) / sr) * np.sin(np.pi * x / d))
    def bip(s, f=1800, d=0.08, g=0.12):
        x = seg(d); add(s, g * np.sin(2 * np.pi * f * x) * np.exp(-x * 20))
    def motor(s, tend, g=0.05):
        x = seg(tend - s); add(s, g * np.sin(2 * np.pi * np.cumsum(90 + 15 * np.sin(2 * np.pi * 3 * x)) / sr) * np.clip(x / 0.2, 0, 1))
    def latido(s, tend, g=0.2):
        k = 0
        while s + k * 0.8 < tend:
            for o in (0, 0.18):
                x = seg(0.15); add(s + k * 0.8 + o, g * np.sin(2 * np.pi * 55 * x) * np.exp(-x * 25))
            k += 1
    def girar(k, f0, f1, enc):
        t0, t1 = spin_t(k, f0, f1)
        xr = seg(t1 - t0); add(t0, 0.06 * bp(150, 600)[:len(xr)] * (0.6 + 0.4 * np.sin(2 * np.pi * 18 * xr)))
        prev = int(ang_spin(t0, k, enc, f0, f1) / 22.5)
        for j in range(int((t1 - t0) * FPS) + 2):
            T = t0 + j / FPS; a = ang_spin(T, k, enc, f0, f1)
            if int(a / 22.5) != prev:
                prev = int(a / 22.5); xc = seg(0.03); add(T, 0.25 * np.exp(-xc * 200) * np.sin(2 * np.pi * 2500 * xc))
        x = seg(1.2); add(t1, 0.35 * np.exp(-x * 2.5) * (np.sin(2 * np.pi * 392 * x) + np.sin(2 * np.pi * 466 * x) + np.sin(2 * np.pi * 587 * x)) / 3)
    # 1: barco de noche → ruleta
    viento(S_[0], S_[1], 0.06); sirena(S_[0] + 0.05, 1.9, 0.28); dron(S_[0], S_[1], 0.06); girar(0, 0.58, 0.9, 0)
    zuup(S_[1] + 0.05, 1.2, 0.25, down=True)
    musica(S_[1] + 0.7, S_[4] + DURS[4] * 0.5, 0.8); viento(S_[1], S_[2], 0.04)
    campana(S_[3] + tl(3, 0.6)); golpe(S_[4] + tl(4, 0.5), 0.6)
    dron(S_[4] + DURS[4] * 0.5, S_[7], 0.08); musica(S_[5], S_[6], 0.5, dark=True); zuup(S_[5] + tl(5, 0.2), 0.8, 0.12)
    tic(S_[6], S_[7], 0.2); golpe(S_[6] + tl(6, 0.4), 0.6); campana(S_[6] + tl(6, 0.4), 70, 0.2)
    golpe(S_[7] + 0.03, 0.5); musica(S_[7] + 0.1, S_[14], 0.75)
    golpe(S_[9] + tl(9, 0.62), 0.4)
    for k in range(3): bip(S_[11] + tl(11, 0.14 + 0.12 * k), 1500 + 200 * k, 0.1, 0.14)
    golpe(S_[11] + tl(11, 0.55), 0.35); golpe(S_[12] + tl(12, 0.25), 0.35); viento(S_[12], S_[18], 0.035)
    for k in range(4): bip(S_[14] + 0.05 + k * 0.07, 1800 + 300 * k, 0.12, 0.1)
    golpe(S_[15] + 0.05, 0.5); musica(S_[16], S_[18] - 0.1, 0.7)
    for k in range(5): guau(S_[17] + 0.15 + k * 0.34, 0.14)
    for k in range(22): bip(S_[17] + tl(17, 0.48) + 0.08 * k + 0.1 * (k // 3), 900, 0.05 + 0.06 * (k % 3 == 0), 0.12)   # morse
    sirena(S_[18], 1.3, 0.2); motor(S_[18], S_[18] + tl(18, 0.5), 0.08); dron(S_[RK], S_[RK + 1], 0.09); girar(RK, 0.52, 0.9, 2)
    viento(S_[19], S_[20], 0.08); musica(S_[19], S_[21], 0.55, dark=True); golpe(S_[19] + 0.05, 0.5); golpe(S_[20] + tl(20, 0.3), 0.4)
    musica(S_[21], S_[22], 0.7); campana(S_[21] + tl(21, 0.66), 96, 0.16)
    tic(S_[22], S_[24], 0.16); latido(S_[22], S_[24], 0.2); musica(S_[22], S_[24], 0.55, dark=True); campana(S_[22] + 0.2, 82, 0.16)
    musica(S_[24], TOTAL, 0.8)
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
        sheet.save(os.environ.get("SHEET", "sheet.png")); print("TOTAL", round(TOTAL, 2), [round(s, 2) for s in STARTS]); sys.exit()
    if os.environ.get("BIG"):
        for k, T in enumerate(os.environ["BIG"].split(",")): frame(float(T)).save(os.path.join(os.environ.get("BIGDIR", "."), f"big{k}.png"))
        sys.exit()
    if os.environ.get("AUDIO"):
        make_audio(os.environ.get("AUDIO_OUT", "audio.wav")); sys.exit()
    if os.environ.get("RANGE"):
        a, b = [int(v) for v in os.environ["RANGE"].split(",")]
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-tune", "animation", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
        for k in range(a, b):
            p.stdin.write(frame(k / FPS).convert("RGB").tobytes())
            if k % 300 == 0: print(f"{k}/{b}", flush=True)
        p.stdin.close(); p.wait(); print("tramo listo", OUT); sys.exit()
    print("NFRAMES", int(TOTAL * FPS))

