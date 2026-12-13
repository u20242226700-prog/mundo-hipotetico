# -*- coding: utf-8 -*-
"""Escenarios, insertos y personajes de "Cocinero del rey en el Versalles de 1680" (motor/cine.py).
Paleta: dorado y crema con sombras de nogal; cocinas en ámbar de fuego; noches en azul pizarra."""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "motor"))
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter
import cine
from cine import (Lienzo, P, mix, shade, font, gradiente, textura, LW, LH, CW, CH, MX, MY, W, H,
                  F_TIT, F_OLD, F_TYPE, F_SUBB, definir_personaje, dibujar_persona)

cine.PALETA.update(ink=(20, 13, 8), dark=(58, 40, 26), mid=(132, 98, 62), light=(226, 204, 160),
                   paper=(246, 236, 214), red=(218, 172, 74), lamp=(255, 196, 110), cold=(120, 150, 200))
INK, DARK, MID, LIGHT, PAPER = P("ink"), P("dark"), P("mid"), P("light"), P("paper")
GOLD = (222, 176, 72)
GOLD2 = (250, 220, 140)
AMBER = (255, 178, 90)
WINE = (128, 30, 40)
LUNA = (150, 170, 220)
F_SER = "/usr/share/fonts/truetype/google-fonts/ofl/cardo/Cardo-Bold.ttf"
F_SYM = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_ITA = "/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/CrimsonText-BoldItalic.ttf"
if not os.path.exists(F_SER):
    F_SER = F_OLD
if not os.path.exists(F_ITA):
    F_ITA = F_OLD
SUELO = 1000

VOZ_A_PERS = {"TU": "tu", "GAS": "gaspard", "MAR": "margot", "QUI": "quintinie", "VAL": "valcourt", "REY": "rey",
              "MADRE": "madre"}

PIEL = (232, 196, 160)
BLANCO = (240, 234, 220)
# ------------------------------------------------------------------ personajes (proporciones adultas)
definir_personaje("tu", mangas_cortas=True, camisa=(232, 222, 198), chaleco=(112, 76, 44), pantalon=(92, 72, 52),
                  piel=PIEL, pelo=(104, 66, 36), pelo_estilo="coleta", mandibula=0.95, cejas=(84, 52, 30))
definir_personaje("tu_libre", mangas_cortas=True, camisa=BLANCO, delantal=(244, 240, 228), pantalon=(80, 64, 50),
                  piel=PIEL, pelo=(104, 66, 36), pelo_estilo="coleta", mandibula=0.95, cejas=(84, 52, 30), gorro_pan=True)
definir_personaje("tu_viejo", abrigo=True, saco=(40, 54, 108), bordado=GOLD, encaje=BLANCO, delantal=(244, 240, 228),
                  pantalon=(40, 40, 60), piel=(226, 188, 152), pelo=(236, 234, 228), pelo_estilo="coleta", edad=1,
                  cejas=(220, 218, 212), panza=0.2, ancho=1.05)
definir_personaje("gaspard", mangas_cortas=True, camisa=BLANCO, delantal=(236, 230, 214), pantalon=(70, 56, 44),
                  piel=(226, 160, 128), pelo=(70, 50, 40), bigote=(70, 48, 36), bigote_grande=True, gorro_pan=True,
                  ancho=1.28, panza=0.5, edad=1, mandibula=1.1, nariz=1.3, cejas=(60, 40, 30))
definir_personaje("margot", cab=6.9, kimono=(122, 86, 62), obi=(92, 62, 44), camisa=BLANCO, delantal=(240, 234, 220),
                  piel=(236, 200, 170), pelo=(150, 70, 40), mujer=True, sombrero="cofia", col_sombrero=(244, 240, 232),
                  mandibula=0.88, ancho=0.92, cejas=(120, 60, 34))
definir_personaje("madre", cab=6.9, kimono=(92, 100, 82), obi=(70, 76, 62), camisa=BLANCO, delantal=(214, 204, 180),
                  piel=(226, 188, 156), pelo=(160, 150, 140), mujer=True, sombrero="cofia", col_sombrero=(236, 230, 218),
                  mandibula=0.9, edad=1, ancho=0.98, cejas=(130, 120, 110))
definir_personaje("quintinie", abrigo=True, saco=(70, 92, 62), bordado=(200, 170, 100), encaje=BLANCO, pantalon=(60, 64, 50),
                  piel=(222, 184, 150), pelo=(128, 96, 66), pelo_estilo="peluca", edad=1, mandibula=1.02, nariz=1.15,
                  cejas=(100, 74, 50))
definir_personaje("valcourt", abrigo=True, saco=(98, 30, 64), bordado=GOLD, encaje=BLANCO, pantalon=(40, 20, 30),
                  piel=(236, 210, 190), pelo=(26, 22, 24), pelo_estilo="peluca", bigote=(26, 22, 24), mandibula=1.08,
                  nariz=1.2, cejas=(26, 22, 24), ancho=0.98)
definir_personaje("rey", abrigo=True, saco=(36, 46, 112), bordado=GOLD2, encaje=BLANCO, pantalon=(140, 30, 36),
                  capa=(120, 26, 40), piel=(232, 200, 172), pelo=(54, 36, 24), pelo_estilo="peluca", bigote=(54, 36, 24),
                  mandibula=1.06, nariz=1.25, cejas=(54, 36, 24), ancho=1.08)
definir_personaje("guardia", abrigo=True, saco=(44, 64, 138), bordado=(236, 236, 236), encaje=BLANCO, pantalon=(140, 40, 40),
                  piel=(220, 180, 146), pelo=(96, 70, 44), pelo_estilo="peluca", sombrero="ancho", col_sombrero=(30, 26, 30),
                  banda=GOLD, pluma=(240, 240, 236), bigote=(80, 56, 36), mandibula=1.08, ancho=1.08)


def _gente(r):
    noble = r.random() < 0.8
    if noble:
        return dict(abrigo=True, saco=r.choice([(130, 40, 60), (40, 80, 110), (150, 120, 60), (70, 100, 70), (110, 70, 120), (180, 150, 110)]),
                    bordado=r.choice([GOLD, None, (230, 230, 230)]), encaje=BLANCO, pantalon=(50, 40, 40),
                    piel=r.choice([(236, 206, 180), (226, 190, 156), (220, 180, 146)]),
                    pelo=r.choice([(40, 30, 24), (120, 90, 60), (200, 190, 170), (90, 60, 36)]), pelo_estilo="peluca",
                    sombrero=r.choice([None, None, "ancho"]), col_sombrero=(30, 26, 30), banda=GOLD,
                    pluma=r.choice([(240, 240, 236), (200, 60, 70), (90, 120, 200)]),
                    ancho=r.uniform(0.92, 1.12), panza=r.choice([0, 0, 0.25]), bigote=r.choice([None, (40, 30, 24)]))
    return dict(mangas_cortas=True, camisa=BLANCO, chaleco=r.choice([(110, 76, 44), (80, 70, 60), (120, 100, 70)]),
                pantalon=(80, 64, 50), piel=r.choice([(226, 186, 150), (214, 170, 130)]), pelo=(80, 56, 36),
                pelo_estilo=r.choice(["coleta", "desordenado"]), sombrero=r.choice([None, "ancho"]),
                col_sombrero=(80, 64, 50), ancho=r.uniform(0.95, 1.15))


cine.GENTE = _gente
cine.AMB["pajaros"] = lambda d: _pajaros(d)
cine.AMB["fuente"] = lambda d: (cine.ruido(d, 0.05, lp=2500, hp=500, seed=31) * 0.8).astype(np.float32)
cine.AMB["salon"] = lambda d: (cine.ruido(d, 0.025, lp=900, hp=150, seed=33)).astype(np.float32)


def _pajaros(d):
    n = int(d * cine.SR); out = np.zeros(n, np.float32); r = random.Random(7)
    t = 0.3
    while t < d - 0.5:
        f0 = r.uniform(2600, 4200)
        for k in range(r.randint(2, 5)):
            tt = np.arange(int(0.07 * cine.SR)) / cine.SR
            s = np.sin(2 * np.pi * (f0 + 900 * np.sin(tt * 60)) * tt) * np.hanning(len(tt)) * 0.05
            cine.add(out, s.astype(np.float32), t + k * 0.1)
        t += r.uniform(0.8, 2.2)
    return out


# ------------------------------------------------------------------ ayudas de dibujo
def vacia():
    return Lienzo(LW, LH)


def capa(L, textur=6, seed=0):
    img = L.final()
    if textur:
        img = textura(img, textur, 3, seed)
    return img


def resplandor(img, x, y, r, col, a=0.6):
    arr = np.zeros((int(2 * r), int(2 * r), 4), np.uint8)
    yy, xx = np.mgrid[0:int(2 * r), 0:int(2 * r)]
    d = np.sqrt((xx - r) ** 2 + (yy - r) ** 2) / r
    arr[..., :3] = col
    arr[..., 3] = (np.clip(1 - d, 0, 1) ** 2 * 255 * a).astype(np.uint8)
    img.alpha_composite(Image.fromarray(arr, "RGBA"), (int(x - r), int(y - r)))


def cielo(F, top, bot, curva=1.0):
    F.img.paste(gradiente(LW * F.ss, LH * F.ss, top, bot, curva))


def nubes(L, y, col, seed=0, n=7):
    r = random.Random(seed)
    for k in range(n):
        x = r.uniform(0, LW); w = r.uniform(180, 420)
        for j in range(5):
            L.ell(x + j * w * 0.22, y + r.uniform(-20, 20), w * 0.25, w * 0.11, col)


def piedra(L, x0, y0, x1, y1, col, alto=60, ancho=130, seed=0):
    """Muro de sillares con juntas."""
    r = random.Random(seed)
    L.rect(x0, y0, x1, y1, col)
    j = 0
    y = y0
    while y < y1:
        off = (ancho / 2) * (j % 2)
        x = x0 - off
        while x < x1:
            c = shade(col, r.uniform(0.88, 1.08))
            L.rect(max(x0, x + 3), y + 3, min(x1, x + ancho - 3), min(y1, y + alto - 3), c)
            x += ancho
        L.line([(x0, y), (x1, y)], shade(col, 0.62), 3)
        y += alto; j += 1


def tablones(L, x0, y0, x1, y1, col, ancho=70, seed=0):
    r = random.Random(seed)
    x = x0
    while x < x1:
        L.rect(x, y0, min(x1, x + ancho), y1, shade(col, r.uniform(0.86, 1.1)))
        L.line([(x, y0), (x, y1)], shade(col, 0.55), 3)
        for k in range(3):
            yy = r.uniform(y0, y1)
            L.line([(x + 10, yy), (x + ancho - 10, yy + r.uniform(-6, 6))], shade(col, 0.8), 2)
        x += ancho


def suelo_damero(L, y0, c1, c2, filas=6):
    """Suelo de baldosas en perspectiva (blanco y negro, como en los palacios)."""
    hor = LW / 2
    for j in range(filas):
        ya = y0 + (LH - y0) * (j / filas) ** 1.4
        yb = y0 + (LH - y0) * ((j + 1) / filas) ** 1.4
        for i in range(-14, 15):
            def px(ii, yy):
                k = 0.25 + 0.75 * (yy - y0) / (LH - y0)
                return hor + ii * 180 * (0.6 + 2.2 * k)
            L.poly([(px(i, ya), ya), (px(i + 1, ya), ya), (px(i + 1, yb), yb), (px(i, yb), yb)], c1 if (i + j) % 2 else c2)


def candelabro(L, x, y, s=1.0, col=GOLD):
    L.line([(x, 0), (x, y - 80 * s)], shade(col, 0.6), 5)
    L.ell(x, y, 170 * s, 38 * s, None, col, 8 * s)
    L.ell(x, y - 70 * s, 110 * s, 26 * s, None, col, 6 * s)
    L.ell(x, y + 30 * s, 30 * s, 30 * s, col, INK, 3)
    for k in range(9):
        a = k / 9 * 2 * math.pi
        cx = x + math.cos(a) * 170 * s; cy = y + math.sin(a) * 38 * s
        L.rect(cx - 7 * s, cy - 40 * s, cx + 7 * s, cy, (250, 244, 226))
        L.ell(cx, cy - 50 * s, 6 * s, 12 * s, (255, 220, 130))


def velas_resplandor(img, pts, r=90, a=0.5):
    for (x, y) in pts:
        resplandor(img, x, y, r, (255, 200, 110), a)


def marco_dorado(L, x0, y0, x1, y1, interior, grosor=26):
    L.rect(x0, y0, x1, y1, GOLD, INK, 4)
    L.rect(x0 + grosor * 0.35, y0 + grosor * 0.35, x1 - grosor * 0.35, y1 - grosor * 0.35, None, GOLD2, 3)
    L.rect(x0 + grosor, y0 + grosor, x1 - grosor, y1 - grosor, interior, INK, 3)


def pilastra(L, x, y0, y1, w=90, col=(236, 222, 190)):
    L.rect(x - w / 2, y0, x + w / 2, y1, col, INK, 3)
    for k in range(3):
        L.line([(x - w / 4 + k * w / 4, y0 + 60), (x - w / 4 + k * w / 4, y1 - 60)], shade(col, 0.8), 3)
    L.rect(x - w / 2 - 14, y0, x + w / 2 + 14, y0 + 40, GOLD, INK, 3)
    L.rect(x - w / 2 - 14, y1 - 40, x + w / 2 + 14, y1, shade(col, 0.85), INK, 3)


def ventanal(L, x, y0, y1, w, cielo_col=((90, 110, 160), (220, 190, 150)), noche=False):
    L.rect(x, y0, x + w, y1, (236, 222, 190), INK, 4)
    G = gradiente(int((w - 30) * L.ss), int((y1 - y0 - 30) * L.ss), *cielo_col)
    L.img.paste(G, (int((x + 15) * L.ss), int((y0 + 15) * L.ss)))
    L.chord(x + w / 2, y0, w / 2, 70, 180, 360, (236, 222, 190))
    for k in range(1, 3):
        L.line([(x + k * w / 3, y0 + 15), (x + k * w / 3, y1 - 15)], (236, 222, 190), 6)
    for k in range(1, 6):
        L.line([(x + 15, y0 + k * (y1 - y0) / 6), (x + w - 15, y0 + k * (y1 - y0) / 6)], (236, 222, 190), 5)


def arbol(L, x, yb, h, col, seed=0, frutos=None):
    r = random.Random(seed)
    L.poly([(x - 14, yb), (x - 8, yb - h * 0.45), (x + 8, yb - h * 0.45), (x + 16, yb)], (90, 64, 40), INK, 3)
    for k in range(9):
        cx = x + r.uniform(-h * 0.3, h * 0.3); cy = yb - h * 0.55 + r.uniform(-h * 0.3, h * 0.15)
        rr = r.uniform(h * 0.14, h * 0.22)
        L.ell(cx, cy, rr, rr * 0.85, shade(col, r.uniform(0.85, 1.12)), INK, 3)
    if frutos:
        for k in range(10):
            L.ell(x + r.uniform(-h * 0.3, h * 0.3), yb - h * 0.55 + r.uniform(-h * 0.25, h * 0.12), 9, 9, frutos, INK, 2)


def seto(L, x0, x1, y, h, col):
    L.rect(x0, y - h, x1, y, col, INK, 3)
    for k in range(int((x1 - x0) / 40)):
        L.ell(x0 + 20 + k * 40, y - h, 24, 14, shade(col, 1.12))


# ------------------------------------------------------------------ escenarios
def _negro():
    return [(Lienzo(LW, LH, (10, 7, 5), 1).final(), 0.0)]


def _palacio(L, y, esc=1.0, col=(232, 214, 176), techo=(70, 80, 100), obra=False, luces=None, seed=0, x0=None):
    """Fachada del palacio: cuerpo central y dos alas, ventanas altas, techo de pizarra."""
    r = random.Random(seed)
    cx = x0 if x0 is not None else LW / 2
    def bloque(xa, xb, ytop, nv):
        L.rect(xa, ytop, xb, y, col, INK, 3)
        L.poly([(xa - 10, ytop), (xb + 10, ytop), (xb - 30, ytop - 70 * esc), (xa + 30, ytop - 70 * esc)], techo, INK, 3)
        L.rect(xa, ytop + 10, xb, ytop + 24 * esc, GOLD)
        w = (xb - xa) / nv
        for i in range(nv):
            wx = xa + i * w + w * 0.25
            for j in range(2):
                wy = ytop + 50 * esc + j * 120 * esc
                c = (luces if (luces and r.random() < 0.75) else (64, 76, 104))
                L.rect(wx, wy, wx + w * 0.5, wy + 90 * esc, c, INK, 2)
                L.chord(wx + w * 0.25, wy, w * 0.25, 18 * esc, 180, 360, shade(col, 0.8))
    bloque(cx - 900 * esc, cx - 380 * esc, y - 330 * esc, 6)
    bloque(cx + 380 * esc, cx + 900 * esc, y - 330 * esc, 6)
    bloque(cx - 380 * esc, cx + 380 * esc, y - 380 * esc, 7)
    if obra:
        for xa in (cx - 900 * esc, cx + 560 * esc):   # andamios
            for i in range(5):
                L.line([(xa + i * 80 * esc, y - 470 * esc), (xa + i * 80 * esc, y)], (120, 86, 50), 6)
            for j in range(6):
                L.line([(xa - 10, y - j * 80 * esc), (xa + 330 * esc, y - j * 80 * esc)], (120, 86, 50), 5)
            for j in range(5):
                L.line([(xa, y - j * 80 * esc), (xa + 80 * esc, y - (j + 1) * 80 * esc)], (100, 70, 40), 3)


def _camino():
    F = Lienzo(LW, LH); cielo(F, (120, 150, 190), (246, 214, 160), 1.2)
    nubes(F, 260, (250, 238, 220), 3)
    for k in range(5):
        F.poly([(k * 600 - 200, 760), (k * 600 + 150, 610), (k * 600 + 520, 760)], (150, 160, 140))
    f = capa(F, 3, 1)
    resplandor(f, 1900, 520, 520, (255, 220, 150), 0.35)
    M = vacia()
    M.poly([(0, 820), (LW, 780), (LW, LH), (0, LH)], (130, 140, 86))
    M.poly([(1000, 790), (1360, 790), (2100, LH), (300, LH)], (196, 164, 116))      # camino de tierra
    for k in range(12):
        M.line([(1100 + k * 15, 800 + k * 40), (1080 + k * 30, 810 + k * 40)], (170, 140, 96), 3)
    for x, h, s in ((220, 520, 2), (520, 420, 3), (2200, 560, 4), (2480, 380, 5)):
        arbol(M, x, 860, h, (88, 110, 60), s)
    m = capa(M, 6, 2)
    N = vacia()
    for k in range(0, LW, 90):
        N.line([(k, LH), (k + 20, LH - 120)], (90, 110, 50), 4)
    N.rect(1700, 980, 1730, 1220, (100, 74, 46), INK, 3)          # mojón
    N.rect(1640, 940, 1790, 1010, (226, 210, 170), INK, 3)
    N.text((1715, 975), "VERSAILLES", font(F_SER, 26), INK)
    return [(f, 0.25), (m, 0.7), (N.final(), 1.1)]


def _palacio_obra():
    F = Lienzo(LW, LH); cielo(F, (110, 140, 190), (240, 212, 170), 1.1)
    nubes(F, 220, (248, 236, 214), 11)
    f = capa(F, 3, 10)
    M = vacia()
    M.rect(0, 860, LW, LH, (150, 130, 96))
    _palacio(M, 860, 1.25, obra=True, seed=12)
    for (x, h) in ((520, 560), (2050, 600)):                        # grúas de madera (cabrestantes)
        M.line([(x, 860), (x + 40, 860 - h)], (110, 76, 44), 14)
        M.line([(x + 40, 860 - h), (x + 300, 860 - h + 60)], (110, 76, 44), 10)
        M.line([(x + 300, 860 - h + 60), (x + 300, 860 - h + 300)], INK, 3)
        M.rect(x + 260, 860 - h + 300, x + 340, 860 - h + 350, (190, 180, 160), INK, 3)
        M.ell(x - 10, 830, 60, 60, None, (110, 76, 44), 10)
    m = capa(M, 5, 11)
    N = vacia()
    r = random.Random(13)
    N.rect(0, 1040, LW, LH, (122, 98, 70))
    for k in range(40):                                                # barro, piedras, carretillas
        x = r.uniform(0, LW); y = r.uniform(1050, LH)
        N.ell(x, y, r.uniform(20, 60), r.uniform(8, 20), (100, 80, 58))
    for (x, y) in ((300, 1080), (2300, 1100)):
        N.rect(x, y, x + 220, y + 90, (226, 214, 190), INK, 3)       # sillares
        N.rect(x + 40, y - 70, x + 200, y, (216, 204, 180), INK, 3)
    N.poly([(1500, 1110), (1700, 1110), (1680, 1180), (1520, 1180)], (120, 86, 50), INK, 3)
    N.ell(1500, 1190, 30, 30, (80, 60, 40), INK, 3)
    return [(f, 0.2), (m, 0.6), (N.final(), 1.1)]


def _palacio_noche():
    F = Lienzo(LW, LH); cielo(F, (14, 18, 40), (60, 60, 96), 1.0)
    r = random.Random(20)
    for k in range(160):
        F.ell(r.uniform(0, LW), r.uniform(0, 600), 1.6, 1.6, (230, 230, 250))
    F.ell(2200, 220, 70, 70, (240, 236, 220))
    f = capa(F, 2, 20)
    resplandor(f, 2200, 220, 260, (220, 220, 255), 0.25)
    M = vacia()
    M.rect(0, 880, LW, LH, (60, 56, 60))
    _palacio(M, 880, 1.3, col=(176, 160, 140), techo=(40, 46, 66), luces=(255, 206, 120), seed=21)
    m = capa(M, 4, 22)
    for x in range(400, 2300, 120):
        resplandor(m, x, 690, 70, (255, 190, 100), 0.25)
    N = vacia()
    N.rect(0, 1020, LW, LH, (70, 64, 66))
    for k in range(0, LW, 110):                                       # verja dorada
        N.line([(k, 1020), (k, 700)], (60, 50, 40), 10)
        N.poly([(k - 16, 712), (k, 670), (k + 16, 712)], GOLD, INK, 2)
    N.line([(0, 760), (LW, 760)], (60, 50, 40), 10)
    N.line([(0, 990), (LW, 990)], (60, 50, 40), 10)
    for x in (700, 1950):                                             # farolas de antorcha
        N.rect(x - 12, 620, x + 12, 1020, INK)
        N.ell(x, 600, 30, 40, (255, 200, 110))
    n = N.final()
    for x in (700, 1950):
        resplandor(n, x, 600, 200, AMBER, 0.45)
    return [(f, 0.2), (m, 0.6), (n, 1.08)]


def _granja(tarde=False):
    F = Lienzo(LW, LH)
    if tarde:
        cielo(F, (90, 80, 140), (255, 170, 100), 1.2)
    else:
        cielo(F, (130, 170, 210), (236, 230, 200), 1.0)
    nubes(F, 240, (255, 226, 200) if tarde else (250, 250, 244), 31)
    for k in range(6):
        F.ell(k * 520, 820, 420, 140, (110, 140, 90) if not tarde else (120, 110, 80))
    f = capa(F, 3, 30)
    if tarde:
        resplandor(f, 1900, 700, 600, (255, 170, 90), 0.5)
    M = vacia()
    M.rect(0, 860, LW, LH, (120, 140, 70) if not tarde else (130, 120, 66))
    # casa normanda con entramado de madera y techo de paja
    M.rect(1500, 520, 2280, 900, (234, 224, 200), INK, 4)
    for x in range(1500, 2290, 130):
        M.line([(x, 520), (x, 900)], (90, 60, 40), 14)
    M.line([(1500, 700), (2280, 700)], (90, 60, 40), 14)
    for x in range(1500, 2200, 130):
        M.line([(x, 700), (x + 130, 520)], (90, 60, 40), 10)
    M.poly([(1440, 540), (2340, 540), (2100, 300), (1680, 300)], (170, 140, 80), INK, 4)
    for k in range(30):
        M.line([(1460 + k * 30, 540), (1690 + k * 14, 306)], (140, 110, 60), 3)
    M.rect(1820, 730, 1940, 900, (100, 70, 44), INK, 4)
    M.rect(1580, 740, 1700, 830, (60, 70, 80), INK, 3)
    M.rect(2080, 740, 2200, 830, (60, 70, 80), INK, 3)
    for x, s in ((220, 1), (560, 2), (880, 3)):
        arbol(M, x, 900, 460, (90, 120, 60), s, frutos=(200, 40, 30))
    m = capa(M, 6, 32)
    N = vacia()
    N.rect(0, 1000, LW, LH, (100, 120, 56) if not tarde else (110, 100, 56))
    for row in range(3):                                              # filas de guisantes en espalderas
        y = 1030 + row * 60
        N.line([(80, y), (1300, y - 20)], (120, 90, 56), 4)
        for k in range(36):
            x = 90 + k * 34
            N.ell(x, y - 26, 16, 22, (110, 170, 70) if not tarde else (120, 150, 60), INK, 1)
            N.ell(x + 8, y - 30, 4, 4, (180, 230, 140))
    for x in range(1400, LW, 70):                                      # cerca de madera
        N.line([(x, 1000), (x, 1120)], (110, 80, 50), 10)
    N.line([(1380, 1030), (LW, 1030)], (110, 80, 50), 8)
    N.line([(1380, 1090), (LW, 1090)], (110, 80, 50), 8)
    return [(f, 0.25), (m, 0.65), (N.final(), 1.1)]


def _cocina(rey=False):
    F = Lienzo(LW, LH, (70, 52, 38))
    piedra(F, 0, 0, LW, LH, (104, 84, 64), 64, 140, 40)
    for k in range(4):                                                # bóvedas de arco
        x = 200 + k * 720
        F.chord(x + 300, 420, 360, 380, 180, 360, (50, 36, 26))
        F.arc(x + 300, 420, 360, 380, 180, 360, (140, 116, 90), 18)
    # chimenea enorme con fuego y asadores
    F.rect(160, 360, 1060, 960, (40, 28, 20), INK, 6)
    F.rect(120, 300, 1100, 380, (130, 108, 84), INK, 5)
    F.poly([(350, 960), (870, 960), (820, 820), (400, 820)], (255, 140, 50))
    F.poly([(420, 930), (800, 930), (740, 760), (480, 760)], (255, 200, 90))
    for k in range(3):
        F.line([(180, 600 + k * 90), (1040, 600 + k * 90)], (60, 60, 64), 8)
    F.ell(610, 600, 120, 60, (170, 100, 50), INK, 3)                     # asado en el espetón
    # ollas de cobre colgadas
    for k in range(7):
        x = 1250 + k * 160
        F.line([(x, 200), (x, 300)], INK, 3)
        F.chord(x, 300, 60 + (k % 3) * 10, 60, 0, 180, (190, 100, 50))
        F.arc(x, 300, 60 + (k % 3) * 10, 60, 0, 180, INK, 4)
        F.line([(x - 60, 300), (x + 60, 300)], (230, 150, 80), 5)
    F.rect(1220, 180, 2400, 196, (80, 60, 40), INK, 3)
    # estantes con platos (de plata en la cocina del rey)
    F.rect(1200, 560, 2420, 580, (90, 66, 44), INK, 3)
    for k in range(14):
        F.ell(1260 + k * 85, 530, 36, 36, (210, 210, 220) if rey else (200, 170, 120), INK, 3)
    if rey:
        F.text((1810, 450), "BOUCHE DU ROI", font(F_SER, 64), GOLD2, stroke=2, stroke_fill=INK)
    f = capa(F, 6, 41)
    resplandor(f, 610, 860, 620, (255, 150, 60), 0.55)
    resplandor(f, 1800, 300, 700, AMBER, 0.2)
    N = vacia()
    tablones(N, -20, 1000, LW + 20, 1060, (150, 110, 70), 90, 42)    # mesa larga
    N.rect(-20, 1060, LW + 20, LH, (90, 64, 42), INK, 4)
    for (x, c) in ((300, (110, 170, 70)), (520, (200, 50, 40)), (760, (230, 200, 120))):
        N.ell(x, 990, 80, 30, (170, 130, 90), INK, 3)
        for k in range(6):
            N.ell(x - 40 + k * 16, 975 - (k % 2) * 8, 14, 12, c, INK, 1)
    N.ell(1900, 980, 120, 40, (190, 100, 50), INK, 3)                  # olla de cobre
    N.chord(1900, 980, 120, 90, 0, 180, (180, 90, 44))
    N.rect(2150, 940, 2330, 1000, (236, 226, 200), INK, 3)             # harina
    return [(f, 0.45), (N.final(), 1.15)]


def _fregadero():
    F = Lienzo(LW, LH, (80, 66, 52))
    piedra(F, 0, 0, LW, LH, (120, 104, 86), 58, 120, 50)
    F.rect(1500, 140, 2200, 560, (60, 50, 40), INK, 5)                 # ventanuco con luz de día
    F.img.paste(gradiente(680 * 2, 400 * 2, (170, 190, 210), (236, 226, 200)), (1510 * 2, 150 * 2))
    for k in range(1, 4):
        F.line([(1500 + k * 175, 140), (1500 + k * 175, 560)], (60, 50, 40), 8)
    F.line([(1500, 350), (2200, 350)], (60, 50, 40), 8)
    for k in range(9):                                                 # pilas de platos y ollas
        x = 200 + k * 140
        for j in range(5):
            F.ell(x, 640 - j * 18, 56, 14, (214, 210, 200), INK, 2)
    f = capa(F, 6, 51)
    resplandor(f, 1850, 360, 600, (240, 236, 220), 0.35)
    N = vacia()
    N.rect(-20, 960, LW + 20, LH, (150, 140, 126), INK, 5)              # pila de piedra con agua
    N.rect(100, 990, LW - 100, 1080, (90, 110, 120), INK, 4)
    for k in range(10):
        N.ell(300 + k * 220, 1030, 70, 18, (140, 170, 180))
    N.ell(2100, 950, 90, 40, (190, 100, 50), INK, 3)
    N.chord(2100, 950, 90, 70, 0, 180, (170, 90, 44))
    return [(f, 0.45), (N.final(), 1.15)]


def _buhardilla():
    F = Lienzo(LW, LH, (60, 44, 32))
    tablones(F, 0, 0, LW, LH, (96, 72, 50), 80, 60)
    F.poly([(0, 0), (900, 0), (0, 700)], (50, 36, 26))                 # techo inclinado
    for k in range(6):
        F.line([(k * 160, 0), (0, k * 120 + 100)], (70, 50, 34), 18)
    F.rect(1500, 200, 1900, 560, (40, 40, 60), (80, 60, 40), 16)        # ventanita con luna
    F.img.paste(gradiente(370 * 2, 330 * 2, (20, 24, 50), (60, 64, 110)), (1515 * 2, 215 * 2))
    F.ell(1780, 300, 34, 34, (230, 228, 210))
    F.line([(1700, 200), (1700, 560)], (80, 60, 40), 10)
    f = capa(F, 6, 61)
    resplandor(f, 1780, 300, 180, (200, 210, 255), 0.25)
    N = vacia()
    N.rect(1100, 960, 1900, LH, (110, 80, 54), INK, 4)                  # mesita
    N.rect(1440, 860, 1470, 960, (246, 240, 220), INK, 2)              # vela
    N.ell(1455, 840, 12, 24, (255, 220, 120))
    N.rect(200, 980, 900, 1100, (170, 150, 120), INK, 4)               # catre
    N.rect(200, 950, 420, 1000, (226, 216, 196), INK, 3)
    n = N.final()
    resplandor(n, 1455, 840, 420, (255, 190, 100), 0.5)
    return [(f, 0.45), (n, 1.15)]


def _huerto(tarde=False):
    F = Lienzo(LW, LH)
    cielo(F, (110, 150, 200), (240, 226, 190), 1.0) if not tarde else cielo(F, (70, 70, 130), (255, 170, 100), 1.2)
    nubes(F, 200, (250, 246, 236) if not tarde else (255, 210, 180), 71)
    _palacio(F, 620, 0.55, col=(220, 206, 176) if not tarde else (200, 170, 140), seed=72)
    f = capa(F, 3, 70)
    if tarde:
        resplandor(f, 600, 560, 500, (255, 170, 90), 0.45)
    M = vacia()
    piedra(M, 0, 560, LW, 820, (196, 170, 130) if not tarde else (180, 140, 110), 46, 100, 73)   # muro del huerto
    M.rect(0, 540, LW, 570, (170, 146, 110), INK, 3)
    for k in range(9):                                                 # frutales en espaldera contra el muro
        x = 150 + k * 290
        M.line([(x, 800), (x, 600)], (100, 70, 44), 8)
        for j in range(3):
            M.line([(x - 110, 620 + j * 60), (x + 110, 620 + j * 60)], (100, 70, 44), 6)
            for q in range(5):
                M.ell(x - 100 + q * 50, 610 + j * 60, 18, 12, (90, 130, 60))
        M.ell(x - 50, 650, 12, 12, (230, 170, 60)); M.ell(x + 60, 710, 12, 12, (230, 170, 60))
    M.rect(0, 820, LW, LH, (120, 100, 70))
    m = capa(M, 5, 74)
    N = vacia()
    N.rect(0, 860, LW, LH, (110, 88, 60))
    r = random.Random(75)
    for row in range(4):                                               # bancales de hortalizas
        y = 900 + row * 80
        for k in range(32):
            x = 40 + k * 82 + (row % 2) * 40
            c = [(100, 160, 70), (130, 180, 80), (90, 140, 60)][row % 3]
            N.ell(x, y, 30, 22, c, INK, 1)
    for x in (500, 1200, 1900):                                        # campanas de vidrio
        N.chord(x, 1150, 90, 110, 180, 360, (200, 230, 236))
        N.arc(x, 1150, 90, 110, 180, 360, (240, 250, 255), 4)
        N.ell(x, 1040, 12, 10, (240, 250, 255))
        N.ell(x, 1120, 40, 24, (100, 170, 80))
    n = N.final()
    for x in (500, 1200, 1900):
        resplandor(n, x - 30, 1080, 70, (255, 255, 255), 0.35)
    return [(f, 0.2), (m, 0.65), (n, 1.1)]


def _salon(L, noche=True):
    """Antecámara dorada: pilastras, espejos, cuadros, cortinas rojas."""
    L.rect(0, 0, LW, LH, (226, 206, 160))
    for k in range(7):
        x = 120 + k * 400
        pilastra(L, x, 80, 900)
    for k in range(6):
        x = 320 + k * 400
        if k in (1, 4):
            marco_dorado(L, x - 130, 200, x + 130, 720, (150, 160, 180))        # espejos
            L.line([(x - 80, 250), (x + 40, 450)], (220, 230, 240), 6)
        else:
            marco_dorado(L, x - 140, 240, x + 140, 620, (90, 70, 50))           # cuadros
            L.ell(x, 400, 70, 90, (150, 110, 80)); L.rect(x - 90, 470, x + 90, 600, (60, 50, 90))
    L.rect(0, 0, LW, 80, (190, 160, 100), INK, 3)
    for k in range(0, LW, 60):
        L.ell(k, 80, 20, 12, GOLD)
    for x in (0, LW - 260):                                            # cortinas
        L.poly([(x, 0), (x + 260, 0), (x + 200, 960), (x + 40, 960)], (150, 30, 40), INK, 4)
        for k in range(5):
            L.line([(x + 30 + k * 45, 10), (x + 60 + k * 30, 950)], (110, 20, 30), 5)


def _antecamara():
    F = Lienzo(LW, LH)
    _salon(F)
    candelabro(F, 700, 260, 1.0); candelabro(F, 1900, 260, 1.0)
    f = capa(F, 5, 80)
    pts = []
    for x in (700, 1900):
        for k in range(9):
            a = k / 9 * 2 * math.pi
            pts.append((x + math.cos(a) * 170, 210 + math.sin(a) * 38))
    velas_resplandor(f, pts, 70, 0.45)
    resplandor(f, 1300, 500, 1100, (255, 200, 120), 0.18)
    M = vacia()
    suelo_damero(M, 900, (230, 222, 206), (70, 56, 48))
    m = M.final()
    N = vacia()
    # mesa real con mantel blanco, vajilla de oro y candelabros
    N.rect(500, 960, 2100, 1010, (246, 242, 232), INK, 4)
    N.poly([(500, 1010), (2100, 1010), (2140, LH), (460, LH)], (240, 234, 220), INK, 4)
    for k in range(10):
        N.line([(560 + k * 160, 1010), (540 + k * 166, LH)], (220, 212, 196), 4)
    for x in (650, 1050, 1550, 1950):
        N.ell(x, 965, 70, 16, GOLD, INK, 3)
        N.chord(x, 962, 50, 40, 180, 360, GOLD2)
    for x in (850, 1750):
        N.rect(x - 8, 860, x + 8, 960, GOLD, INK, 2)
        N.ell(x, 850, 8, 16, (255, 220, 130))
    n = N.final()
    velas_resplandor(n, [(850, 850), (1750, 850)], 120, 0.5)
    return [(f, 0.4), (m, 0.7), (n, 1.12)]


def _galeria():
    F = Lienzo(LW, LH)
    F.rect(0, 0, LW, LH, (216, 196, 150))
    # pasillo largo en perspectiva hacia un punto de fuga
    vx, vy = LW / 2, 520
    F.poly([(0, 0), (vx - 220, vy - 260), (vx - 220, vy + 200), (0, LH)], (200, 176, 130))
    F.poly([(LW, 0), (vx + 220, vy - 260), (vx + 220, vy + 200), (LW, LH)], (190, 166, 120))
    F.rect(vx - 220, vy - 260, vx + 220, vy + 200, (120, 96, 70))
    F.rect(vx - 90, vy - 160, vx + 90, vy + 200, (255, 220, 150), INK, 3)
    for k in range(6):                                                 # arcos/espejos a los lados
        t = k / 6
        x = t * (vx - 220); hgt = (1 - t) * 900 + t * 420
        yc = vy - 30
        F.rect(x + 30 * (1 - t), yc - hgt / 2, x + (200 - 120 * t), yc + hgt / 2, (160, 170, 190), GOLD, max(3, int(14 * (1 - t))))
        x2 = LW - x
        F.rect(x2 - (200 - 120 * t), yc - hgt / 2, x2 - 30 * (1 - t), yc + hgt / 2, (255, 214, 150), GOLD, max(3, int(14 * (1 - t))))
    f = capa(F, 5, 90)
    resplandor(f, vx, vy, 500, (255, 210, 140), 0.45)
    for k in range(6):
        t = k / 6
        x2 = LW - t * (vx - 220)
        resplandor(f, x2 - 100, vy - 30, int(260 * (1 - t) + 60), (255, 190, 100), 0.3)
    M = vacia()
    suelo_damero(M, 900, (226, 214, 196), (64, 52, 46), 7)
    for x in (300, LW - 300):                                          # candelabros de pie
        M.rect(x - 10, 600, x + 10, 1000, GOLD, INK, 2)
        M.ell(x, 1000, 70, 20, GOLD, INK, 3)
        for k in range(3):
            M.rect(x - 60 + k * 60 - 6, 560, x - 60 + k * 60 + 6, 610, (250, 244, 226))
            M.ell(x - 60 + k * 60, 548, 7, 14, (255, 220, 130))
        M.line([(x - 60, 610), (x + 60, 610)], GOLD, 8)
    m = M.final()
    for x in (300, LW - 300):
        resplandor(m, x, 548, 220, AMBER, 0.45)
    return [(f, 0.4), (m, 1.0)]


def _jardin_noche():
    F = Lienzo(LW, LH); cielo(F, (8, 12, 30), (40, 50, 86), 1.0)
    r = random.Random(100)
    for k in range(200):
        F.ell(r.uniform(0, LW), r.uniform(0, 650), 1.5, 1.5, (220, 226, 250))
    F.ell(600, 200, 60, 60, (236, 234, 220))
    _palacio(F, 700, 0.6, col=(110, 110, 130), techo=(30, 34, 50), luces=(255, 200, 120), seed=101)
    f = capa(F, 2, 102)
    resplandor(f, 600, 200, 260, (200, 210, 255), 0.3)
    M = vacia()
    M.rect(0, 760, LW, LH, (36, 46, 54))
    for x in range(0, LW, 380):                                         # tejos podados en cono
        M.poly([(x + 120, 900), (x + 190, 560), (x + 260, 900)], (24, 46, 40), INK, 3)
        M.ell(x + 190, 560, 22, 22, (24, 46, 40), INK, 2)
    seto(M, 0, LW, 930, 90, (30, 56, 44))
    m = capa(M, 4, 103)
    N = vacia()
    # fuente con estatua
    N.ell(1300, 1080, 620, 120, (120, 124, 140), INK, 5)
    N.ell(1300, 1070, 560, 96, (40, 60, 90))
    N.rect(1250, 760, 1350, 1060, (140, 144, 160), INK, 4)
    N.ell(1300, 760, 120, 30, (150, 154, 170), INK, 4)
    N.ell(1300, 700, 40, 50, (150, 154, 170), INK, 3)
    for k in range(5):
        N.arc(1300, 900, 80 + k * 70, 180 + k * 10, 200, 340, (190, 210, 240), 4)
    n = N.final()
    resplandor(n, 1300, 1060, 400, (120, 150, 220), 0.25)
    return [(f, 0.2), (m, 0.7), (n, 1.1)]


# ------------------------------------------------------------------ documentos a pantalla completa
def _papel(fondo=(30, 22, 16), papel=(236, 222, 190), seed=0):
    F = Lienzo(LW, LH, fondo, 1)
    p = Lienzo(1700, 1150, papel, 1)
    pi = textura(p.final(), 12, 2, seed)
    a = np.asarray(pi).astype(np.float32)                              # bordes envejecidos
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    d = np.minimum.reduce([xx, yy, a.shape[1] - xx, a.shape[0] - yy]).astype(np.float32)
    k = np.clip(d / 90, 0, 1)[..., None]
    a[..., :3] = a[..., :3] * (0.72 + 0.28 * k)
    F.img.paste(Image.fromarray(a.astype(np.uint8), "RGBA"), (430, 110))
    return F


DOCS = {
    # clave: (cabecera, fecha, titular, texto, estilo)  estilo: gaceta | carta | dato
    "gaceta_venenos": ("GAZETTE DE FRANCE", "PARÍS · 1677 – 1682", "EL ASUNTO DE LOS VENENOS",
                       "Adivinas, curanderas y nobles acusados de vender polvos y pócimas", "gaceta"),
    "dato_tribunal": ("CHAMBRE ARDENTE", "TRIBUNAL ESPECIAL DEL REY · 1679", "«LA CÁMARA ARDIENTE»",
                      "Así llamaron al tribunal creado solo para juzgar a los envenenadores", "dato"),
    "gaceta_voisin": ("GAZETTE DE FRANCE", "22 DE FEBRERO DE 1680", "CONDENADA «LA VOISIN»",
                      "La adivina más famosa de París, acusada de vender venenos", "gaceta"),
    "carta_guisantes": ("CARTAS DE LA CORTE", "MADAME DE SÉVIGNÉ · MADAME DE MAINTENON", "«LA LOCURA DE LOS GUISANTES»",
                        "Damas que cenan con el rey… y antes de dormir comen más guisantes a escondidas", "carta"),
    "dato_amor": ("CHAMBRE ARDENTE", "DECLARACIONES 1679 – 1680", "«SOLO ERA POLVO DE AMOR»",
                  "Lo que juraban muchos acusados ante el tribunal", "dato"),
    "dato_montespan": ("RUMOR EN LA CORTE", "1680", "MADAME DE MONTESPAN",
                       "La amante del rey fue acusada de comprar polvos de amor · Nunca la juzgaron", "gaceta"),
    "dato_cifras": ("CHAMBRE ARDENTE", "1677 – 1682", "442 SOSPECHOSOS",
                    "367 órdenes de arresto · 218 personas detenidas", "dato"),
    "dato_condenas": ("CHAMBRE ARDENTE", "SENTENCIAS", "36 EJECUTADOS",
                      "5 enviados a galeras · 23 desterrados", "dato"),
    "gaceta_fin": ("GAZETTE DE FRANCE", "1682", "EL REY CIERRA LA CÁMARA ARDIENTE",
                   "Termina el Asunto de los Venenos", "gaceta"),
    "carta_maintenon": ("MADAME DE MAINTENON · 1696", "SOBRE LOS GUISANTES", "«ES UNA MODA, UNA FURIA»",
                        "«C'est une mode, une fureur»", "carta"),
}


def _documento(ins):
    cab, fecha, tit, sub, est = DOCS.get(ins, DOCS["gaceta_venenos"])
    papel = (238, 226, 196) if est != "dato" else (230, 214, 180)
    F = _papel((30, 22, 16), papel, hash(ins) % 50)
    x0, y0 = 430, 110
    cx = x0 + 850
    if est == "carta":
        F.text((cx, y0 + 120), cab, font(F_ITA, 60), (90, 60, 40))
        F.text((cx, y0 + 200), fecha, font(F_ITA, 38), (120, 90, 60))
        fs = 150
        while font(F_ITA, fs).getlength(tit) > 1500 and fs > 60:
            fs -= 6
        F.text((cx, y0 + 470), tit, font(F_ITA, fs), (60, 30, 20))
        fs2 = 54
        while font(F_ITA, fs2).getlength(sub) > 1480 and fs2 > 28:
            fs2 -= 2
        F.text((cx, y0 + 680), sub, font(F_ITA, fs2), (90, 60, 40))
        r = random.Random(4)
        for k in range(6):
            w = r.uniform(900, 1400)
            F.line([(cx - w / 2, y0 + 800 + k * 46), (cx + w / 2, y0 + 806 + k * 46)], (150, 120, 90), 3)
        F.ell(cx + 520, y0 + 1000, 60, 60, (150, 30, 30), INK, 3)
        F.text((cx + 520, y0 + 1000), "✦", font(F_SYM, 50), (220, 160, 150))
    else:
        F.text((cx, y0 + 115), cab, font(F_SER, 96), INK)
        F.rect(x0 + 60, y0 + 190, x0 + 1640, y0 + 196, INK)
        F.text((cx, y0 + 232), fecha, font(F_TYPE, 32), INK)
        F.rect(x0 + 60, y0 + 268, x0 + 1640, y0 + 272, INK)
        fs = 190
        while font(F_TIT, fs).getlength(tit) > 1500 and fs > 70:
            fs -= 6
        F.text((cx, y0 + 440), tit, font(F_TIT, fs), WINE if est == "dato" else INK)
        fs2 = 52
        while font(F_SUBB, fs2).getlength(sub) > 1520 and fs2 > 26:
            fs2 -= 2
        F.text((cx, y0 + 620), sub, font(F_SUBB, fs2), (70, 50, 40))
        r = random.Random(3)
        if est == "gaceta":
            for col in range(3):
                ccx = x0 + 80 + col * 530
                for k in range(13):
                    w = r.uniform(380, 470)
                    F.rect(ccx, y0 + 720 + k * 28, ccx + w, y0 + 732 + k * 28, (140, 120, 100))
            # grabado: flor de lis
            F.text((x0 + 150, y0 + 115), "⚜", font(F_SYM, 80), INK)
            F.text((x0 + 1550, y0 + 115), "⚜", font(F_SYM, 80), INK)
        else:
            F.rect(cx - 500, y0 + 720, cx + 500, y0 + 1000, None, WINE, 6)
            F.text((cx, y0 + 800), "SELLO DEL TRIBUNAL", font(F_TYPE, 34), WINE)
            F.ell(cx, y0 + 910, 60, 60, None, WINE, 6)
            F.text((cx, y0 + 910), "⚜", font(F_SYM, 60), WINE)
    return [(textura(F.final(), 5, 3, 50), 0.5)]


CACHE = {}


def capas(esc, ins=None):
    k = (esc, ins if esc in ("periodico",) else None)
    if k in CACHE:
        return CACHE[k]
    fn = {
        "negro_titulo": _negro, "camino": _camino, "palacio_obra": _palacio_obra, "palacio_noche": _palacio_noche,
        "granja": lambda: _granja(False), "granja_tarde": lambda: _granja(True), "cocina": lambda: _cocina(False),
        "cocina_rey": lambda: _cocina(True), "fregadero": _fregadero, "buhardilla": _buhardilla,
        "huerto": lambda: _huerto(False), "huerto_tarde": lambda: _huerto(True), "antecamara": _antecamara,
        "galeria": _galeria, "jardin_noche": _jardin_noche, "periodico": lambda: _documento(ins),
    }[esc]
    out = []
    for img, prof in fn():
        if img.size != (LW, LH):
            img = img.resize((LW, LH))
        if esc == "periodico":
            f = 0.8
            sm = img.resize((int(LW * f), int(LH * f)), Image.LANCZOS)
            bg = Image.new("RGBA", (LW, LH), (24, 17, 12, 255))
            bg.paste(sm, ((LW - sm.width) // 2, (LH - sm.height) // 2 + 10))
            img = bg
        out.append((img, prof))
    CACHE[k] = out
    return out


_LUZ = {"antecamara": ((-1, -0.4), (255, 206, 120)), "galeria": ((1, -0.4), (255, 196, 110)),
        "cocina": ((-1, -0.3), (255, 150, 70)), "cocina_rey": ((-1, -0.3), (255, 160, 80)),
        "fregadero": ((1, -0.5), (236, 236, 226)), "buhardilla": ((1, -0.3), (255, 190, 100)),
        "jardin_noche": ((-1, -0.5), LUNA), "palacio_noche": ((1, -0.4), (255, 190, 100)),
        "granja": ((1, -0.6), (255, 240, 200)), "granja_tarde": ((1, -0.3), (255, 170, 90)),
        "huerto": ((-1, -0.6), (255, 240, 210)), "huerto_tarde": ((-1, -0.3), (255, 170, 90)),
        "camino": ((1, -0.5), (255, 226, 170)), "palacio_obra": ((1, -0.6), (255, 236, 200))}


def luz(esc):
    d, col = _LUZ.get(esc, ((-1, -0.4), AMBER))
    cine.PALETA["lamp"] = col
    return d


def tinte_fondo(esc):
    return {"antecamara": (120, 90, 50), "galeria": (110, 84, 50), "palacio_obra": (120, 110, 90), "palacio_noche": (30, 34, 56),
            "jardin_noche": (24, 30, 50), "camino": (110, 110, 80), "huerto": (110, 100, 70)}.get(esc, (80, 60, 40))


def col_niebla(esc):
    return (120, 130, 170) if esc in ("jardin_noche", "camino") else (200, 190, 170)


def mood(esc, ins=None):
    if ins in ("pregunta", "proximo"):
        return "minueto_final"
    if ins in ("gaceta_venenos", "dato_tribunal", "gaceta_voisin", "dato_amor", "dato_montespan", "dato_cifras",
               "dato_condenas", "frasco", "bolsa_oro"):
        return "intriga"
    if ins in ("carta_guisantes", "carta_maintenon", "menu_rey", "servicios"):
        return "barroco"
    if ins in ("titulo_video",):
        return "fanfarria"
    return {"granja": "campo", "camino": "campo", "huerto": "campo", "palacio_obra": "campo", "granja_tarde": "minueto_final",
            "cocina": "barroco", "fregadero": "barroco", "cocina_rey": "barroco", "antecamara": "barroco",
            "palacio_noche": "fanfarria", "galeria": "intriga", "jardin_noche": "intriga", "buhardilla": "intriga",
            "huerto_tarde": "intriga", "negro_titulo": "intriga"}.get(esc)


def musica_vol(m):
    return {"barroco": 0.85, "intriga": 1.5, "campo": 1.6, "fanfarria": 0.55, "minueto_final": 1.15}.get(m, 1.0)


def ambiente(esc, fx):
    a = []
    if esc in ("granja", "granja_tarde", "huerto", "camino", "palacio_obra"):
        a.append("pajaros")
    if esc in ("cocina", "cocina_rey"):
        a.append("fuego")
    if esc == "jardin_noche":
        a.append("fuente")
    if esc in ("antecamara", "galeria", "palacio_noche"):
        a.append("salon")
    return a


# ------------------------------------------------------------------ efectos en pantalla
_ov = {}


def _overlay(nombre):
    if nombre in _ov:
        return _ov[nombre]
    arr = np.zeros((H, W, 4), np.uint8)
    yy, xx = np.mgrid[0:H, 0:W]
    if nombre == "calida":
        arr[..., :3] = (255, 170, 80)
        arr[..., 3] = (np.clip(1 - yy / H, 0, 1) ** 2 * 40).astype(np.uint8)
    elif nombre == "luna":
        arr[..., :3] = (60, 80, 150)
        arr[..., 3] = 38
    img = Image.fromarray(arr, "RGBA")
    _ov[nombre] = img
    return img


def fx_pantalla(esc, fx, seed):
    vapor = "vapor" in fx
    velas = "velas" in fx
    noche = esc in ("jardin_noche",)
    if not (vapor or velas or noche):
        return None

    def f(img, t, u):
        d = ImageDraw.Draw(img, "RGBA")
        if vapor:
            for k in range(9):
                ph = (t * 0.22 + k / 9) % 1
                x = 300 + k * 160 + math.sin(t + k) * 40
                y = H * 0.85 - ph * 600
                rr = 50 + ph * 100
                d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, 246, 236, int(30 * (1 - ph))))
        if velas:
            a = 0.7 + 0.3 * math.sin(t * 11) * math.sin(t * 6.1 + 1)
            o = _overlay("calida").copy(); o.putalpha(o.getchannel("A").point(lambda v: int(v * a)))
            img.paste(o, (0, 0), o)
        if noche:
            o = _overlay("luna"); img.paste(o, (0, 0), o)
    return f


# ------------------------------------------------------------------ insertos en recuadro
_ins = {}


def _panel(w, h, x, y, contenido, fondo=PAPER):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    p = Lienzo(w, h, fondo, 2)
    contenido(p, w, h)
    pi = p.final()
    d = ImageDraw.Draw(img)
    d.rectangle([x + 14, y + 14, x + w + 14, y + h + 14], fill=(0, 0, 0, 150))
    img.paste(pi, (x, y))
    d.rectangle([x - 6, y - 6, x + w + 6, y + h + 6], outline=GOLD + (255,), width=6)
    d.rectangle([x, y, x + w, y + h], outline=INK + (255,), width=4)
    return img


def _frasco_dib(p, w, h, sello=False):
    p.rect(0, 0, w, h, (40, 26, 20))
    p.ell(w / 2, h * 0.88, w * 0.35, 26, (20, 12, 8))
    p.poly([(w * 0.38, h * 0.32), (w * 0.62, h * 0.32), (w * 0.7, h * 0.86), (w * 0.3, h * 0.86)], (150, 200, 190), INK, 5)
    p.poly([(w * 0.33, h * 0.6), (w * 0.67, h * 0.6), (w * 0.7, h * 0.86), (w * 0.3, h * 0.86)], (110, 160, 150))
    p.rect(w * 0.42, h * 0.18, w * 0.58, h * 0.32, (170, 30, 30), INK, 4)
    p.ell(w / 2, h * 0.2, w * 0.13, h * 0.06, (190, 40, 36), INK, 4)
    p.ell(w / 2, h * 0.2, w * 0.06, h * 0.035, None, (120, 20, 20), 4)
    p.line([(w / 2 - 14, h * 0.2), (w / 2 + 14, h * 0.2)], (120, 20, 20), 4)
    p.line([(w / 2, h * 0.2 - 14), (w / 2, h * 0.2 + 14)], (120, 20, 20), 4)
    p.line([(w * 0.42, h * 0.38), (w * 0.38, h * 0.8)], (230, 250, 245), 8)
    if sello:
        p.ell(w * 0.82, h * 0.25, 70, 70, (190, 40, 36), INK, 4)
        p.text((w * 0.82, h * 0.25), "V", font(F_SER, 70), (255, 200, 190))
        p.text((w * 0.82, h * 0.25 + 100), "ANILLO DEL MARQUÉS", font(F_TYPE, 18), GOLD2)


def inserto_overlay(ins):
    if ins in _ins:
        return _ins[ins]
    out = None
    if ins == "titulo_video":
        L = Lienzo(W, H, None, 2)
        L.text((W / 2, H / 2 - 230), "¿QUÉ PASARÍA SI FUERAS", font(F_TIT, 66), PAPER)
        L.text((W / 2, H / 2 - 60), "COCINERO DEL REY", font(F_TIT, 200), GOLD2, stroke=4, stroke_fill=INK)
        L.text((W / 2, H / 2 + 110), "EN VERSALLES?", font(F_SER, 110), PAPER, stroke=2, stroke_fill=INK)
        L.text((W / 2, H / 2 + 230), "· 1680 ·", font(F_TYPE, 46), GOLD)
        L.text((W / 2 - 640, H / 2 + 110), "⚜", font(F_SYM, 110), GOLD)
        L.text((W / 2 + 640, H / 2 + 110), "⚜", font(F_SYM, 110), GOLD)
        img = L.final()
        g = img.filter(ImageFilter.GaussianBlur(16))
        out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        out.alpha_composite(g); out.alpha_composite(img)
    elif ins == "carta":
        def c(p, w, h):
            p.rect(0, 0, w, h, (236, 222, 190))
            p.text((w / 2, 60), "Versailles, 1680", font(F_ITA, 40), (90, 60, 40))
            for k, t in enumerate(["Querida hermana:", "en las cocinas del rey", "falta gente. Que venga", "Étienne cuanto antes."]):
                p.text((w / 2, 140 + k * 62), t, font(F_ITA, 42), (60, 40, 30))
            p.ell(w - 90, h - 70, 44, 44, (160, 30, 30), INK, 3)
        out = _panel(620, 420, W - 760, 110, c, (236, 222, 190))
    elif ins == "dato_huerto":
        def c(p, w, h):
            p.rect(0, 0, w, h, (60, 80, 46))
            p.text((w / 2, 70), "EL HUERTO DEL REY", font(F_SER, 50), GOLD2)
            p.text((w / 2, 200), "9 ha", font(F_TIT, 170), PAPER)
            p.text((w / 2, 320), "≈ 12 canchas de fútbol", font(F_SUBB, 40), (220, 236, 190))
            p.text((w / 2, 390), "1678 – 1683", font(F_TYPE, 34), GOLD2)
        out = _panel(620, 450, W - 760, 110, c, (60, 80, 46))
    elif ins == "campanas":
        def c(p, w, h):
            p.rect(0, 0, w, h, (236, 226, 200))
            p.text((w / 2, 56), "CÓMO ENGAÑAR AL INVIERNO", font(F_TIT, 46), INK)
            for k, (t, dib) in enumerate([("MUROS", 0), ("CAMPANAS DE VIDRIO", 1), ("ESTIÉRCOL CALIENTE", 2)]):
                y = 150 + k * 110
                if dib == 0:
                    p.rect(50, y - 30, 150, y + 30, (196, 170, 130), INK, 3)
                elif dib == 1:
                    p.chord(100, y + 30, 50, 60, 180, 360, (200, 230, 236)); p.arc(100, y + 30, 50, 60, 180, 360, INK, 3)
                else:
                    p.ell(100, y + 10, 55, 28, (110, 80, 50), INK, 3)
                    for q in range(3):
                        p.line([(80 + q * 20, y - 20), (85 + q * 20, y - 45)], (200, 200, 200), 3)
                p.text((w / 2 + 70, y), t, font(F_TIT, 52), (70, 90, 50))
        out = _panel(700, 480, W - 840, 110, c, (236, 226, 200))
    elif ins == "menu_rey":
        def c(p, w, h):
            p.rect(0, 0, w, h, (240, 230, 206))
            p.text((w / 2, 58), "UNA CENA DE LUIS XIV", font(F_SER, 48), WINE)
            p.text((w / 2, 104), "según la princesa Palatina", font(F_ITA, 30), (110, 80, 60))
            items = ["4 platos de sopa", "1 faisán entero", "1 perdiz", "1 plato de ensalada", "2 lonchas de jamón",
                     "fruta", "huevos duros"]
            for k, t in enumerate(items):
                p.text((w / 2, 170 + k * 56), "· " + t + " ·", font(F_ITA, 42), (50, 34, 24))
        out = _panel(640, 580, W - 780, 90, c, (240, 230, 206))
    elif ins == "servicios":
        def c(p, w, h):
            p.rect(0, 0, w, h, (40, 30, 22))
            p.text((w / 2, 56), "LA CENA DEL REY · 22:00", font(F_TIT, 46), GOLD2)
            for k, t in enumerate(["1 · SOPAS Y ENTRADAS", "2 · ASADOS Y ENSALADAS", "3 · POSTRES", "4 · FRUTA"]):
                p.rect(40, 120 + k * 84, w - 40, 190 + k * 84, (70, 52, 36), GOLD, 3)
                p.text((w / 2, 155 + k * 84), t, font(F_TIT, 44), PAPER)
            p.text((w / 2, h - 40), "menos de una hora", font(F_ITA, 34), GOLD2)
        out = _panel(640, 540, W - 780, 100, c, (40, 30, 22))
    elif ins == "bolsa_oro":
        def c(p, w, h):
            p.rect(0, 0, w, h, (30, 34, 50))
            p.poly([(w * 0.3, h * 0.38), (w * 0.7, h * 0.38), (w * 0.82, h * 0.85), (w * 0.18, h * 0.85)], (120, 30, 60), INK, 5)
            p.poly([(w * 0.36, h * 0.38), (w * 0.3, h * 0.2), (w * 0.5, h * 0.3), (w * 0.7, h * 0.2), (w * 0.64, h * 0.38)], (140, 40, 74), INK, 4)
            p.line([(w * 0.33, h * 0.38), (w * 0.67, h * 0.38)], GOLD, 8)
            r = random.Random(5)
            for k in range(14):
                x = w * 0.15 + r.uniform(0, w * 0.7); y = h * 0.86 + r.uniform(-10, 20)
                p.ell(x, y, 30, 12, GOLD2, INK, 3)
            p.text((w / 2, h * 0.62), "200 LUISES DE ORO", font(F_TIT, 40), GOLD2)
        out = _panel(620, 440, W - 760, 110, c, (30, 34, 50))
    elif ins == "frasco":
        out = _panel(460, 560, W - 600, 100, lambda p, w, h: _frasco_dib(p, w, h))
    elif ins == "frasco_sello":
        out = _panel(560, 600, W - 700, 90, lambda p, w, h: _frasco_dib(p, w, h, True))
    elif ins == "carta_rey":
        def c(p, w, h):
            p.rect(0, 0, w, h, (236, 222, 190))
            p.text((w / 2, 70), "Para la granja de Normandía", font(F_ITA, 40), (90, 60, 40))
            p.text((w / 2, 170), "«Por unos guisantes", font(F_ITA, 50), (60, 40, 30))
            p.text((w / 2, 236), "servidos con valor.»", font(F_ITA, 50), (60, 40, 30))
            for k in range(6):
                p.ell(120 + k * 70, h - 90, 30, 12, GOLD2, INK, 2)
        out = _panel(640, 400, W - 780, 120, c, (236, 222, 190))
    elif ins == "sello_sol":
        def c(p, w, h):
            p.rect(0, 0, w, h, (236, 222, 190))
            p.ell(w / 2, h / 2, 150, 150, (170, 30, 30), INK, 5)
            for k in range(16):
                a = k / 16 * 2 * math.pi
                p.line([(w / 2 + math.cos(a) * 60, h / 2 + math.sin(a) * 60),
                        (w / 2 + math.cos(a) * 120, h / 2 + math.sin(a) * 120)], GOLD2, 10)
            p.ell(w / 2, h / 2, 55, 55, GOLD2, INK, 3)
            p.ell(w / 2 - 18, h / 2 - 8, 7, 7, INK); p.ell(w / 2 + 18, h / 2 - 8, 7, 7, INK)
            p.arc(w / 2, h / 2 + 8, 24, 16, 20, 160, INK, 4)
        out = _panel(480, 480, W - 620, 110, c, (236, 222, 190))
    elif ins == "pregunta":
        L = Lienzo(W, H, None, 2)
        L.text((W / 2, 220), "¿TÚ QUÉ HABRÍAS HECHO?", font(F_TIT, 110), PAPER)
        for i, t in enumerate(["1 · ECHAR LAS GOTAS Y SALVAR LA GRANJA", "2 · HUIR DEL PALACIO", "3 · ENFRENTAR AL MARQUÉS"]):
            L.rect(W / 2 - 620, 380 + i * 150, W / 2 + 620, 490 + i * 150, (50, 36, 26), GOLD, 6)
            L.text((W / 2, 435 + i * 150), t, font(F_TIT, 60), PAPER)
        out = L.final()
    elif ins == "proximo":
        L = Lienzo(W, H, None, 2)
        L.text((W / 2, 200), "¿PRÓXIMO DOMINGO?", font(F_TIT, 110), PAPER)
        L.rect(220, 310, 900, 770, (20, 50, 70), (90, 210, 220), 8)
        L.text((560, 500), "PIRATA", font(F_TIT, 120), (110, 230, 240))
        L.text((560, 640), "CARIBE · 1715", font(F_TYPE, 40), PAPER)
        L.rect(1020, 310, 1700, 770, (40, 40, 44), (220, 60, 60), 8)
        L.text((1360, 500), "ESPÍA", font(F_TIT, 120), (240, 90, 90))
        L.text((1360, 640), "BERLÍN · 1961", font(F_TYPE, 40), PAPER)
        L.text((W / 2, 860), "COMENTA 1 O 2 · MUNDO HIPOTÉTICO", font(F_TIT, 52), LIGHT)
        out = L.final()
    _ins[ins] = out
    return out
