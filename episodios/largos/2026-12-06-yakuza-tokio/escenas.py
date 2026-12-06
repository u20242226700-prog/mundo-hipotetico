# -*- coding: utf-8 -*-
"""Escenarios, insertos y personajes de "Yakuza en el Tokio de los 80" (motor/cine.py).
Paleta: azul noche + neón magenta/cian; interiores cálidos (soba) en ámbar."""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "motor"))
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter
import cine
from cine import (Lienzo, P, mix, shade, font, gradiente, textura, LW, LH, CW, CH, MX, MY, W, H,
                  F_TIT, F_OLD, F_TYPE, F_SUBB, definir_personaje, dibujar_persona)

cine.PALETA.update(ink=(10, 10, 20), dark=(28, 30, 54), mid=(72, 74, 120), light=(164, 170, 210),
                   paper=(238, 232, 240), red=(236, 50, 140), lamp=(255, 90, 190), cold=(80, 210, 236))
INK, DARK, MID, LIGHT, PAPER, MAG = P("ink"), P("dark"), P("mid"), P("light"), P("paper"), P("red")
CYAN = (80, 214, 240)
AMBER = (255, 176, 90)
GOLD = (232, 186, 80)
F_JP = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
F_JPS = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
SUELO = 1000

VOZ_A_PERS = {"TU": "tu", "RYU": "ryu", "KUR": "kuroda", "HANA": "hana", "MORI": "mori"}

PIEL = (226, 186, 148)
# ------------------------------------------------------------------ personajes (proporciones adultas)
definir_personaje("tu", saco=(64, 84, 120), camisa=(232, 228, 220), pantalon=(44, 46, 66), piel=PIEL,
                  pelo=(20, 18, 24), pelo_estilo="desordenado", mandibula=0.96, cejas=(20, 18, 24))
definir_personaje("tu_traje", saco=(52, 50, 74), camisa=(236, 232, 236), corbata=(170, 30, 100), pantalon=(40, 38, 58),
                  piel=PIEL, pelo=(16, 14, 20), pelo_estilo="peinado", ancho=1.12, mandibula=0.97, cejas=(16, 14, 20))
definir_personaje("tu_viejo", mangas_cortas=True, camisa=(232, 228, 216), delantal=(60, 66, 110), pantalon=(50, 48, 60),
                  piel=(222, 180, 142), pelo=(232, 232, 236), cejas=(220, 220, 224), edad=1, pelo_estilo="peinado", ancho=1.05, panza=0.2)
definir_personaje("ryu", saco=(236, 234, 228), camisa=(26, 24, 36), pantalon=(228, 226, 220), piel=(220, 178, 136),
                  pelo=(16, 14, 18), pelo_estilo="punch", gafas=True, ancho=1.1, palillo=True, mandibula=1.06,
                  cadena=GOLD, cejas=(16, 14, 18))
definir_personaje("kuroda", kimono=(36, 34, 44), obi=(110, 92, 60), camisa=(200, 196, 190), piel=(214, 172, 132),
                  pelo=(150, 150, 156), pelo_estilo="peinado", edad=1, mandibula=1.06, ancho=1.1, panza=0.25,
                  cejas=(120, 120, 126), nariz=1.1)
definir_personaje("hana", cab=6.9, kimono=(104, 62, 78), obi=(60, 70, 110), camisa=(236, 228, 214), delantal=(236, 232, 222),
                  piel=(230, 194, 164), pelo=(212, 212, 218), pelo_estilo="mono", edad=1, mandibula=0.9, mujer=True,
                  cejas=(190, 190, 196), ancho=0.95)
definir_personaje("mori", abrigo=True, saco=(146, 128, 96), camisa=(214, 210, 200), corbata=(50, 46, 60), pantalon=(56, 54, 62),
                  piel=(214, 174, 136), pelo=(54, 52, 58), pelo_estilo="desordenado", edad=1, barba=True, mandibula=1.1,
                  cejas=(40, 38, 44))


def _gente(r):
    sal = r.random() < 0.75
    return dict(saco=r.choice([(50, 54, 74), (70, 72, 84), (40, 42, 56), (90, 80, 70)]) if sal else r.choice([(150, 60, 90), (60, 120, 150), (180, 160, 120)]),
                camisa=(220, 220, 226), corbata=r.choice([(120, 30, 60), (40, 60, 110), None]), pantalon=(36, 38, 50),
                piel=r.choice([(226, 186, 148), (214, 172, 134), (232, 196, 160)]), pelo=(20, 18, 24),
                pelo_estilo=r.choice(["peinado", "desordenado", None]), gafas=r.random() < 0.15,
                ancho=r.uniform(0.9, 1.1), panza=r.choice([0, 0, 0.2]), mangas_cortas=False)


cine.GENTE = _gente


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


def brillo(img, dibujar, radio=14, veces=2):
    """Halo de neón: dibuja con dibujar(Lienzo) en una capa, la desenfoca y la suma, luego encima lo nítido."""
    G = Lienzo(LW, LH, None, 1)
    dibujar(G)
    g = G.final()
    blur = g.filter(ImageFilter.GaussianBlur(radio))
    for _ in range(veces):
        img.alpha_composite(blur)
    img.alpha_composite(g)


def cielo_noche(F, top=(14, 14, 34), bot=(60, 34, 84)):
    F.img.paste(gradiente(LW * F.ss, LH * F.ss, top, bot, 0.9))


def skyline(L, y, col, seed=0, alto=1.0, ventanas=None, x0=-20, x1=None):
    r = random.Random(seed)
    x = x0
    x1 = x1 or LW + 20
    while x < x1:
        w = r.uniform(70, 190); h = r.uniform(120, 420) * alto
        L.rect(x, y - h, x + w, y + 20, col)
        if ventanas:
            for j in range(int(h / 26)):
                for i in range(int(w / 22)):
                    if r.random() < 0.28:
                        L.rect(x + 6 + i * 22, y - h + 10 + j * 26, x + 16 + i * 22, y - h + 20 + j * 26, ventanas)
        if r.random() < 0.15:
            L.rect(x + w * 0.45, y - h - 60 * alto, x + w * 0.5, y - h, col)
            L.ell(x + w * 0.475, y - h - 60 * alto, 4, 4, (255, 60, 60))
        x += w + r.uniform(-14, 8)


def edificio(L, x, w, ytop, ybot, col, seed=0, luz=(255, 226, 160), prob=0.4, vidrio=False):
    r = random.Random(seed)
    L.rect(x, ytop, x + w, ybot, col, INK, 3)
    cols = max(2, int(w / 90)); filas = int((ybot - ytop - 40) / 70)
    cw = (w - 30) / cols
    for i in range(cols):
        for j in range(filas):
            wx = x + 15 + i * cw; wy = ytop + 25 + j * 70
            lit = r.random() < prob
            c = luz if lit else shade(col, 0.55)
            if vidrio:
                L.rect(wx, wy, wx + cw - 6, wy + 50, c if lit else shade(col, 0.75))
            else:
                L.rect(wx, wy, wx + cw - 16, wy + 44, c, INK, 2)


def letrero(L, x, y, w, h, txt, col, vertical=True, bg=(16, 14, 26), fs=None):
    L.rect(x, y, x + w, y + h, bg, col, 5)
    if vertical:
        n = len(txt); fs = fs or int(min(w * 0.7, (h - 20) / max(1, n) * 0.85))
        for k, ch in enumerate(txt):
            L.text((x + w / 2, y + 14 + (k + 0.5) * (h - 28) / n), ch, font(F_JP, fs), col)
    else:
        fs = fs or int(h * 0.62)
        L.text((x + w / 2, y + h / 2), txt, font(F_JP, fs), col)


def letrero_glow(img, specs):
    def dib(G):
        for (x, y, w, h, txt, col, vert) in specs:
            G.rect(x, y, x + w, y + h, None, col, 8)
            if vert:
                n = len(txt); fs = int(min(w * 0.7, (h - 20) / max(1, n) * 0.85))
                for k, ch in enumerate(txt):
                    G.text((x + w / 2, y + 14 + (k + 0.5) * (h - 28) / n), ch, font(F_JP, fs), col)
            else:
                G.text((x + w / 2, y + h / 2), txt, font(F_JP, int(h * 0.62)), col)
    brillo(img, dib, 16, 2)


def suelo_mojado(L, y0, base=(22, 22, 40), reflejos=(), seed=0):
    L.img.paste(gradiente(LW * L.ss, int((LH - y0) * L.ss), shade(base, 1.0), shade(base, 0.6)), (0, int(y0 * L.ss)))
    r = random.Random(seed)
    for (x, col, w) in reflejos:
        for k in range(14):
            yy = y0 + 10 + k * 26 + r.uniform(-4, 4)
            ww = w * r.uniform(0.4, 1.0)
            L.rect(x - ww / 2, yy, x + ww / 2, yy + 6, col + (int(150 * (1 - k / 14)),))
    for k in range(40):
        yy = r.uniform(y0, LH); xx = r.uniform(0, LW)
        L.line([(xx, yy), (xx + r.uniform(60, 220), yy)], shade(base, 1.5) + (90,), 2)


def madera(L, x0, y0, x1, y1, col, ancho=46, seed=0):
    r = random.Random(seed)
    x = x0
    while x < x1:
        L.rect(x, y0, min(x1, x + ancho - 3), y1, shade(col, r.uniform(0.85, 1.06)))
        for k in range(2):
            yy = r.uniform(y0, y1)
            L.line([(x + 6, yy), (x + ancho - 10, yy + r.uniform(-20, 20))], shade(col, 0.75), 2)
        x += ancho


def tatami(L, y0, col=(170, 160, 96)):
    L.rect(0, y0, LW, LH, col)
    for k in range(-6, 14):
        L.line([(LW / 2 + k * 260, y0), (LW / 2 + k * 520, LH)], shade(col, 0.6), 6)
    for j, yy in enumerate((y0 + 90, y0 + 260)):
        L.line([(0, yy), (LW, yy)], shade(col, 0.6), 6)
    r = random.Random(5)
    for k in range(400):
        x = r.uniform(0, LW); y = r.uniform(y0, LH)
        L.line([(x, y), (x + 30, y)], shade(col, 0.88), 1)


def farola(L, x, yb, h=560):
    L.rect(x - 8, yb - h, x + 8, yb, INK)
    L.line([(x, yb - h), (x + 70, yb - h - 10)], INK, 8)
    L.poly([(x + 50, yb - h - 4), (x + 110, yb - h - 14), (x + 100, yb - h + 8), (x + 56, yb - h + 14)], (240, 236, 220), INK, 3)


def auto(L, x, y, s=1.0, col=(16, 16, 22)):
    """Sedán negro de los 80 (genérico, sin marca)."""
    L.poly([(x - 420 * s, y - 60 * s), (x - 400 * s, y - 150 * s), (x - 200 * s, y - 165 * s), (x - 120 * s, y - 260 * s),
            (x + 170 * s, y - 262 * s), (x + 260 * s, y - 165 * s), (x + 420 * s, y - 150 * s), (x + 430 * s, y - 60 * s)], col, INK, 4)
    L.poly([(x - 100 * s, y - 245 * s), (x + 20 * s, y - 248 * s), (x + 20 * s, y - 172 * s), (x - 170 * s, y - 170 * s)], (70, 80, 120), INK, 3)
    L.poly([(x + 40 * s, y - 248 * s), (x + 160 * s, y - 246 * s), (x + 230 * s, y - 172 * s), (x + 40 * s, y - 172 * s)], (70, 80, 120), INK, 3)
    L.line([(x - 400 * s, y - 120 * s), (x + 420 * s, y - 120 * s)], (150, 150, 170), 3)
    for xx in (x - 250 * s, x + 260 * s):
        L.ell(xx, y - 55 * s, 70 * s, 70 * s, (12, 12, 16), INK, 3)
        L.ell(xx, y - 55 * s, 34 * s, 34 * s, (150, 150, 166), INK, 2)
    L.rect(x + 400 * s, y - 140 * s, x + 432 * s, y - 112 * s, (255, 240, 200))
    L.rect(x - 424 * s, y - 140 * s, x - 404 * s, y - 112 * s, (220, 30, 40))


def rascacielos_vidrio(L, x, w, ytop, ybot, col, seed=0, noche=True):
    L.rect(x, ytop, x + w, ybot, col, INK, 3)
    r = random.Random(seed)
    for j in range(int((ybot - ytop) / 34)):
        yy = ytop + 10 + j * 34
        L.line([(x + 6, yy), (x + w - 6, yy)], shade(col, 0.75), 3)
        if noche:
            for i in range(int(w / 40)):
                if r.random() < 0.35:
                    L.rect(x + 10 + i * 40, yy + 6, x + 40 + i * 40, yy + 26, (230, 220, 170))
    for i in range(1, int(w / 120) + 1):
        L.line([(x + i * 120, ytop), (x + i * 120, ybot)], shade(col, 0.7), 3)


# ------------------------------------------------------------------ escenarios
def _negro():
    return [(Lienzo(LW, LH, (6, 6, 12), 1).final(), 0.0)]


def _shinjuku():
    F = Lienzo(LW, LH); cielo_noche(F)
    skyline(F, 760, (30, 26, 56), 3, 1.1, (120, 100, 150))
    f = capa(F, 3, 1)
    M = vacia()
    # edificios laterales con letreros verticales
    edificio(M, 120, 420, 60, SUELO, (36, 34, 60), 4, (255, 210, 140), 0.35)
    edificio(M, 560, 260, 260, SUELO, (44, 40, 70), 5, (255, 200, 150), 0.3)
    edificio(M, 1760, 300, 200, SUELO, (40, 38, 66), 6, (200, 220, 255), 0.3)
    edificio(M, 2080, 440, 40, SUELO, (34, 32, 56), 7, (255, 210, 150), 0.35)
    # pantalla gigante
    M.rect(1000, 160, 1560, 470, (20, 18, 30), INK, 6)
    M.img.paste(gradiente(540 * M.ss, 290 * M.ss, (40, 90, 170), (200, 60, 150)), (1010 * M.ss, 170 * M.ss))
    M.text((1280, 300), "SUPER SALE", font(F_TIT, 90), PAPER, stroke=3, stroke_fill=INK)
    M.text((1280, 410), "大バーゲン", font(F_JP, 54), (255, 230, 120))
    M.rect(1000, 470, 1560, 1000, (30, 28, 48), INK, 4)
    for i in range(5):
        M.rect(1040 + i * 100, 520, 1120 + i * 100, 960, (255, 214, 150) if i % 2 else (60, 56, 80), INK, 2)
    m = capa(M, 4, 2)
    specs = [(300, 140, 110, 620, "歌舞伎町", MAG, True), (600, 300, 90, 470, "パチンコ", CYAN, True),
             (1800, 260, 100, 520, "カラオケ", (255, 210, 80), True), (2150, 120, 120, 600, "スナック", MAG, True),
             (1040, 500, 480, 60, "居酒屋 · BAR", CYAN, False)]
    Ls = Lienzo(LW, LH, None, 2)
    for (x, y, w, h, t, c, v) in specs:
        letrero(Ls, x, y, w, h, t, c, v)
    m.alpha_composite(Ls.final())
    letrero_glow(m, specs)
    N = vacia()
    suelo_mojado(N, SUELO, (24, 22, 44), [(355, MAG, 120), (645, CYAN, 90), (1280, (200, 80, 160), 400),
                                         (1850, (255, 210, 80), 100), (2210, MAG, 120)], 9)
    farola(N, 2380, 1250, 700)
    n = N.final()
    resplandor(n, 2470, 560, 160, (230, 230, 255), 0.35)
    return [(f, 0.3), (m, 0.65), (n, 1.0)]


def _soba_fachada(hoy=False):
    F = Lienzo(LW, LH)
    if hoy:
        F.img.paste(gradiente(LW * 2, LH * 2, (110, 160, 220), (210, 226, 240)))
        skyline(F, 780, (150, 170, 200), 21, 1.6)
    else:
        cielo_noche(F, (10, 10, 28), (40, 30, 70))
        skyline(F, 780, (26, 24, 50), 21, 1.4, (110, 100, 150))
    f = capa(F, 3, 20)
    M = vacia()
    gc = (150, 170, 196) if hoy else (40, 44, 70)
    rascacielos_vidrio(M, 60, 760, -100, SUELO, gc, 3, not hoy)
    rascacielos_vidrio(M, 1720, 780, -140, SUELO, shade(gc, 0.92), 4, not hoy)
    # la casita de madera
    wd = (96, 64, 42) if hoy else (70, 46, 32)
    M.rect(840, 420, 1700, SUELO, wd, INK, 5)
    madera(M, 850, 430, 1690, SUELO - 4, wd, 40, 8)
    M.poly([(800, 440), (1740, 440), (1660, 330), (880, 330)], (50, 54, 70), INK, 5)       # tejado
    for k in range(18):
        M.line([(880 + k * 44, 335), (830 + k * 50, 438)], (34, 36, 50), 3)
    M.poly([(800, 640), (1740, 640), (1700, 590), (840, 590)], (50, 54, 70), INK, 4)
    M.rect(900, 470, 1640, 570, (40, 30, 24), INK, 3)
    M.text((1270, 520), "そば  花", font(F_JPS, 72), (240, 226, 196))
    # puerta corrediza con luz cálida + noren
    luzp = (255, 214, 150) if not hoy else (230, 210, 170)
    M.rect(1000, 660, 1540, SUELO, luzp, INK, 5)
    for k in range(1, 4):
        M.line([(1000 + k * 135, 660), (1000 + k * 135, SUELO)], (110, 74, 46), 6)
    for k in range(1, 6):
        M.line([(1000, 660 + k * 56), (1540, 660 + k * 56)], (140, 100, 64), 3)
    for k in range(3):
        M.rect(1010 + k * 176, 650, 1180 + k * 176, 820, (40, 50, 96), INK, 3)
    M.text((1092, 740), "そ", font(F_JPS, 70), PAPER); M.text((1270, 740), "ば", font(F_JPS, 70), PAPER)
    M.text((1446, 740), "花", font(F_JPS, 70), PAPER)
    # farolito rojo
    M.line([(900, 640), (900, 690)], INK, 4)
    M.ell(900, 760, 52, 74, (220, 50, 40), INK, 4)
    for k in range(5):
        M.line([(852, 712 + k * 24), (948, 712 + k * 24)], (150, 30, 30), 2)
    M.text((900, 760), "酒", font(F_JPS, 44), (255, 230, 200))
    m = capa(M, 5, 22)
    resplandor(m, 1270, 830, 420, (255, 190, 110), 0.35 if not hoy else 0.1)
    resplandor(m, 900, 760, 160, (255, 80, 60), 0.5 if not hoy else 0.15)
    N = vacia()
    if hoy:
        N.rect(0, SUELO, LW, LH, (170, 166, 160))
        for k in range(-10, 30):
            N.line([(k * 120, SUELO), (k * 120 - 240, LH)], (150, 146, 140), 3)
    else:
        suelo_mojado(N, SUELO, (24, 20, 36), [(1270, AMBER, 520), (900, (230, 70, 50), 100)], 23)
    return [(f, 0.3), (m, 0.7), (N.final(), 1.05)]


def _soba():
    F = Lienzo(LW, LH, (90, 60, 40))
    madera(F, 0, 0, LW, LH, (104, 70, 46), 54, 30)
    # menú de tablillas
    menu = ["かけそば", "ざるそば", "天ぷら", "月見", "きつね", "たぬき", "鴨南蛮", "熱燗"]
    for k, t in enumerate(menu):
        x = 1060 + k * 150
        F.rect(x, 140, x + 110, 560, (226, 210, 170), INK, 3)
        for j, ch in enumerate(t):
            F.text((x + 55, 190 + j * (360 / max(4, len(t)))), ch, font(F_JPS, 54), INK)
        F.text((x + 55, 530), "¥%d" % (400 + k * 50), font(F_TYPE, 22), (140, 30, 30))
    # olla grande con fuego
    F.rect(220, 560, 760, 1000, (60, 50, 46), INK, 5)
    F.ell(490, 560, 290, 60, (40, 36, 34), INK, 5)
    F.ell(490, 556, 250, 44, (200, 190, 170))
    F.rect(260, 900, 720, 990, (255, 140, 60))
    # repisa con tazones
    F.rect(1040, 640, 2300, 660, (70, 46, 30), INK, 3)
    for k in range(10):
        F.chord(1100 + k * 120, 640, 46, 40, 180, 360, (150, 40, 36) if k % 2 else (40, 50, 90))
    # lámpara colgante
    F.line([(1800, 0), (1800, 120)], INK, 4)
    F.poly([(1720, 120), (1880, 120), (1920, 200), (1680, 200)], (240, 200, 140), INK, 4)
    # foto vieja enmarcada (la pareja en 1946)
    F.rect(2160, 220, 2420, 420, (60, 40, 28), INK, 6)
    F.rect(2180, 240, 2400, 400, (190, 170, 130))
    F.ell(2250, 300, 28, 32, (120, 100, 80)); F.ell(2330, 296, 30, 34, (120, 100, 80))
    F.rect(2220, 330, 2280, 400, (120, 100, 80)); F.rect(2300, 330, 2360, 400, (100, 84, 70))
    f = capa(F, 6, 31)
    resplandor(f, 1800, 220, 700, AMBER, 0.42)
    resplandor(f, 490, 950, 360, (255, 140, 60), 0.4)
    N = vacia()
    N.rect(-20, 1040, LW + 20, LH, (120, 82, 52), INK, 5)      # mostrador
    N.rect(-20, 1010, LW + 20, 1050, (160, 116, 76), INK, 4)
    N.ell(2150, 1010, 90, 24, (40, 50, 90), INK, 3)
    N.rect(380, 960, 400, 1012, (220, 210, 190)); N.rect(410, 960, 430, 1012, (220, 210, 190))   # palillos
    return [(f, 0.4), (N.final(), 1.2)]


def _tren():
    F = Lienzo(LW, LH, (30, 32, 44))
    F.rect(0, 0, LW, 200, (40, 42, 56))
    for k in range(6):
        F.rect(140 + k * 420, 150, 380 + k * 420, 170, (240, 246, 230))
    # tren
    F.rect(0, 360, LW, 900, (214, 206, 176), INK, 5)
    F.rect(0, 720, LW, 790, (60, 120, 80))
    F.rect(0, 800, LW, 820, (60, 120, 80))
    for k in range(9):
        x = 60 + k * 300
        F.rect(x, 430, x + 220, 640, (40, 50, 70), INK, 4)
        F.rect(x + 10, 440, x + 210, 630, (255, 226, 160) if k % 3 else (70, 80, 110))
    F.rect(1200, 420, 1380, 900, (180, 172, 146), INK, 4)
    f = capa(F, 4, 40)
    resplandor(f, 1280, 160, 700, (230, 240, 230), 0.25)
    M = vacia()
    M.rect(0, 900, LW, LH, (90, 88, 96))
    M.rect(0, 900, LW, 930, (230, 200, 60))
    for x in (640, 1960):
        M.rect(x - 30, 0, x + 30, 940, (70, 70, 84), INK, 4)
    M.rect(510, 230, 770, 330, (24, 30, 60), PAPER, 4)
    M.text((640, 262), "上野", font(F_JP, 50), PAPER); M.text((640, 310), "UENO", font(F_TYPE, 26), PAPER)
    M.ell(1960, 300, 70, 70, PAPER, INK, 6)
    M.line([(1960, 300), (1960, 250)], INK, 6); M.line([(1960, 300), (1995, 315)], INK, 5)
    return [(f, 0.35), (capa(M, 5, 41), 1.0)]


def _obra(vacia_=False):
    F = Lienzo(LW, LH)
    if vacia_:
        F.img.paste(gradiente(LW * 2, LH * 2, (110, 112, 126), (170, 168, 172)))
        skyline(F, 820, (120, 122, 138), 50, 1.3)
    else:
        F.img.paste(gradiente(LW * 2, LH * 2, (40, 40, 90), (240, 130, 110), 1.3))
        skyline(F, 820, (60, 50, 90), 50, 1.3)
    f = capa(F, 3, 50)
    M = vacia()
    col = (70, 66, 90) if not vacia_ else (110, 110, 120)
    if not vacia_:
        for (x, w, top) in ((300, 380, 260), (1500, 460, 120)):     # esqueletos de edificios
            for j in range(int((SUELO - top) / 90) + 1):
                M.line([(x, top + j * 90), (x + w, top + j * 90)], col, 10)
            for i in range(5):
                M.line([(x + i * w / 4, top), (x + i * w / 4, SUELO)], col, 12)
        for (x, h) in ((900, 820), (2150, 900)):                   # grúas
            M.rect(x - 16, SUELO - h, x + 16, SUELO, (230, 180, 60), INK, 3)
            for j in range(int(h / 50)):
                M.line([(x - 16, SUELO - j * 50), (x + 16, SUELO - j * 50 - 50)], INK, 2)
            M.rect(x - 360, SUELO - h - 20, x + 220, SUELO - h + 10, (230, 180, 60), INK, 3)
            M.line([(x - 300, SUELO - h + 10), (x - 300, SUELO - h + 300)], INK, 3)
            M.rect(x - 330, SUELO - h + 300, x - 270, SUELO - h + 340, (90, 90, 100), INK, 2)
    M.rect(0, SUELO - 120, LW, SUELO, (60, 70, 80) if not vacia_ else (130, 90, 60), INK, 3)   # cerca
    for k in range(0, LW, 160):
        M.line([(k, SUELO - 120), (k, SUELO)], INK, 3)
    if vacia_:
        M.rect(1100, SUELO - 330, 1480, SUELO - 130, (240, 236, 220), INK, 4)
        M.text((1290, SUELO - 260), "売 地", font(F_JP, 80), (190, 30, 30))
        M.text((1290, SUELO - 170), "SE VENDE", font(F_TIT, 40), INK)
    else:
        M.rect(1100, SUELO - 330, 1480, SUELO - 130, (240, 236, 220), INK, 4)
        M.text((1290, SUELO - 260), "建設中", font(F_JP, 72), INK)
        M.text((1290, SUELO - 170), "EN CONSTRUCCIÓN", font(F_TIT, 34), INK)
    M.rect(0, SUELO, LW, LH, (80, 74, 70) if not vacia_ else (120, 110, 96))
    if vacia_:
        r = random.Random(9)
        for k in range(220):
            x = r.uniform(0, LW); y = r.uniform(SUELO, LH)
            M.line([(x, y), (x + r.uniform(-8, 8), y - r.uniform(14, 40))], (90, 110, 60), 3)
    return [(f, 0.3), (capa(M, 6, 51), 0.8)]


def _callejon():
    F = Lienzo(LW, LH); cielo_noche(F, (8, 8, 22), (30, 24, 50))
    f = capa(F, 2, 60)
    M = vacia()
    M.poly([(0, 0), (900, 200), (900, SUELO), (0, LH)], (34, 32, 52), INK, 4)
    M.poly([(LW, 0), (1650, 200), (1650, SUELO), (LW, LH)], (30, 28, 48), INK, 4)
    M.rect(900, 200, 1650, SUELO, (16, 16, 30))
    for k in range(5):        # aires acondicionados y tubos
        M.rect(120 + k * 120, 300 + k * 110, 300 + k * 110, 400 + k * 100, (90, 92, 104), INK, 3)
        M.line([(2400 - k * 120, 100), (2400 - k * 140, LH)], (60, 60, 76), 10)
    m = capa(M, 5, 61)
    specs = [(700, 260, 90, 360, "スナック", MAG, True), (1720, 300, 80, 320, "麻雀", CYAN, True),
             (1050, 420, 440, 70, "BAR  夜", (255, 200, 90), False)]
    Ls = Lienzo(LW, LH, None, 2)
    for (x, y, w, h, t, c, v) in specs:
        letrero(Ls, x, y, w, h, t, c, v)
    m.alpha_composite(Ls.final()); letrero_glow(m, specs)
    N = vacia()
    suelo_mojado(N, SUELO, (20, 18, 34), [(745, MAG, 90), (1760, CYAN, 80), (1270, (255, 200, 90), 300)], 62)
    for x in (300, 2250):
        N.ell(x, SUELO + 120, 110, 80, (24, 24, 30), INK, 3)
    return [(f, 0.2), (m, 0.7), (N.final(), 1.05)]


def _cuartito():
    F = Lienzo(LW, LH, (170, 150, 120))
    F.rect(0, 0, LW, LH, (196, 176, 140))
    F.rect(1500, 160, 2300, 760, (40, 30, 60), (90, 64, 40), 14)        # ventana shoji abierta con neón
    F.img.paste(gradiente(780 * 2, 580 * 2, (40, 30, 80), (200, 60, 140)), (1510 * 2, 170 * 2))
    for i in range(1, 4):
        F.line([(1500 + i * 200, 160), (1500 + i * 200, 760)], (230, 220, 200), 10)
    for j in range(1, 3):
        F.line([(1500, 160 + j * 200), (2300, 160 + j * 200)], (230, 220, 200), 10)
    F.rect(380, 240, 660, 640, (226, 220, 200), INK, 4)     # póster
    F.text((520, 330), "TOKYO", font(F_TIT, 64), MAG); F.text((520, 420), "1985", font(F_TIT, 64), INK)
    F.rect(860, 300, 1080, 600, (140, 150, 170), (90, 64, 40), 10)  # espejo
    tatami(F, 880)
    f = capa(F, 6, 70)
    resplandor(f, 1900, 460, 600, (255, 80, 170), 0.3)
    N = vacia()
    N.rect(200, 980, 1100, 1120, (210, 206, 220), INK, 4)    # futón
    N.rect(200, 960, 520, 1010, (240, 236, 240), INK, 3)
    return [(f, 0.45), (N.final(), 1.15)]


def _pachinko():
    F = Lienzo(LW, LH, (40, 20, 50))
    r = random.Random(80)
    for fila in range(2):
        for k in range(11):
            x = 40 + k * 230; y = 120 + fila * 20
            F.rect(x, y, x + 210, y + 760, (230, 200, 70) if (k + fila) % 2 else (200, 60, 120), INK, 4)
            F.rect(x + 18, y + 40, x + 192, y + 420, (30, 30, 60), INK, 3)
            F.img.paste(gradiente(160 * 2, 360 * 2, (60, 140, 220), (240, 90, 180)), (int((x + 25) * 2), int((y + 50) * 2)))
            for q in range(26):
                F.ell(x + 30 + r.uniform(0, 150), y + 60 + r.uniform(0, 340), 5, 5, (230, 230, 240))
            F.ell(x + 105, y + 520, 50, 50, (250, 230, 120), INK, 3)
            F.rect(x + 20, y + 620, x + 190, y + 700, (200, 200, 210), INK, 3)
    f = capa(F, 3, 81)
    for k in range(11):
        resplandor(f, 145 + k * 230, 300, 160, (255, 220, 120), 0.25)
    N = vacia()
    N.rect(0, 960, LW, LH, (120, 30, 60))
    for k in range(0, LW, 70):
        N.ell(k, 1100 + (k % 140) / 2, 14, 8, (200, 160, 60))
    N.rect(0, 940, LW, 980, (60, 60, 70), INK, 3)
    return [(f, 0.5), (N.final(), 1.1)]


def emblema(L, cx, cy, r, col=GOLD, fondo=None):
    if fondo:
        L.ell(cx, cy, r * 1.15, r * 1.15, fondo)
    L.ell(cx, cy, r, r, None, col, r * 0.08)
    L.ell(cx, cy, r * 0.22, r * 0.28, col)
    L.ell(cx, cy - r * 0.32, r * 0.14, r * 0.14, col)
    for s in (-1, 1):
        for k, (a, b) in enumerate(((0.2, -0.6), (0.3, -0.15), (0.3, 0.2), (0.2, 0.55))):
            L.line([(cx + s * r * 0.15, cy + r * b * 0.4), (cx + s * r * 0.55, cy + r * (b - 0.2)), (cx + s * r * 0.8, cy + r * b)], col, r * 0.06)


def _oficina_puerta():
    F = Lienzo(LW, LH, (80, 82, 96))
    for j in range(0, LH, 90):
        F.line([(0, j), (LW, j)], (70, 72, 86), 3)
    F.rect(860, 150, 1700, SUELO, (30, 28, 34), INK, 6)
    F.rect(900, 190, 1660, SUELO, (52, 44, 40), INK, 4)
    emblema(F, 1280, 470, 190, GOLD, (24, 20, 20))
    F.rect(1740, 260, 1900, 800, (220, 206, 170), INK, 5)
    for j, ch in enumerate("雲組事務所"):
        F.text((1820, 320 + j * 104), ch, font(F_JPS, 84), INK)
    F.rect(560, 300, 760, 440, (40, 40, 50), INK, 4)       # cámara de seguridad
    F.rect(1480, 640, 1520, 720, GOLD)
    F.rect(0, SUELO, LW, LH, (60, 60, 70))
    f = capa(F, 6, 90)
    resplandor(f, 1280, 100, 520, (240, 240, 210), 0.3)
    return [(f, 0.7)]


def _oficina():
    F = Lienzo(LW, LH, (40, 26, 22))
    madera(F, 0, 0, LW, LH, (60, 36, 28), 70, 100)
    F.rect(1650, 120, 2420, 760, (20, 20, 40), (30, 20, 16), 14)   # ventana con ciudad
    F.img.paste(gradiente(750 * 2, 620 * 2, (20, 20, 50), (90, 40, 110)), (1660 * 2, 130 * 2))
    sk = Lienzo(750, 620, None, 1)
    r = random.Random(4); x = 0
    while x < 750:
        w = r.uniform(40, 110); h = r.uniform(150, 500)
        sk.rect(x, 620 - h, x + w, 620, (30, 28, 60))
        for j in range(int(h / 20)):
            for i in range(int(w / 16)):
                if r.random() < 0.3:
                    sk.rect(x + 3 + i * 16, 620 - h + 6 + j * 20, x + 9 + i * 16, 620 - h + 12 + j * 20, (255, 220, 150))
        x += w
    F.img.paste(sk.final().resize((750 * 2, 620 * 2)), (1660 * 2, 130 * 2), sk.final().resize((750 * 2, 620 * 2)))
    emblema(F, 900, 360, 170, GOLD, (20, 14, 12))
    F.rect(300, 180, 520, 700, (226, 214, 180), (50, 30, 20), 10)     # caligrafía
    for j, ch in enumerate("仁義"):
        F.text((410, 330 + j * 220), ch, font(F_JPS, 170), INK)
    F.rect(1200, 170, 1520, 200, (90, 60, 30), INK, 3)                # altar kamidana
    F.poly([(1240, 170), (1480, 170), (1420, 110), (1300, 110)], (120, 86, 44), INK, 3)
    F.rect(0, 960, LW, LH, (36, 22, 18))
    f = capa(F, 6, 101)
    resplandor(f, 900, 120, 500, (255, 200, 130), 0.25)
    N = vacia()
    N.rect(-40, 960, 760, 1200, (16, 14, 18), INK, 4)                # sofá de cuero
    N.rect(-40, 860, 760, 980, (24, 20, 26), INK, 4)
    for k in range(4):
        N.line([(k * 200, 870), (k * 200, 1190)], (40, 36, 44), 3)
    N.rect(1900, 1000, 2600, 1100, (60, 34, 24), INK, 4)              # escritorio
    N.ell(2100, 990, 50, 14, (200, 200, 210))
    return [(f, 0.45), (N.final(), 1.2)]


def _calle_coche():
    F = Lienzo(LW, LH); cielo_noche(F)
    skyline(F, 820, (30, 28, 56), 110, 1.2, (150, 130, 170))
    f = capa(F, 3, 110)
    M = vacia()
    edificio(M, 0, 760, 120, SUELO, (40, 38, 62), 111, (255, 210, 140), 0.4)
    M.rect(0, SUELO - 300, 760, SUELO - 220, (20, 18, 30), MAG, 5)
    M.text((380, SUELO - 260), "CLUB  銀座", font(F_JP, 52), MAG)
    edificio(M, 1900, 660, 80, SUELO, (36, 34, 58), 112, (255, 210, 140), 0.4)
    m = capa(M, 4, 113)
    N = vacia()
    suelo_mojado(N, SUELO, (22, 20, 40), [(380, MAG, 300), (1500, (255, 240, 200), 200)], 114)
    auto(N, 1700, 1170, 1.1)
    farola(N, 950, 1240, 760)
    n = N.final()
    resplandor(n, 1060, 470, 180, (240, 240, 255), 0.35)
    return [(f, 0.3), (m, 0.65), (n, 1.0)]


def _coche_interior():
    F = Lienzo(LW, LH, (10, 10, 22))
    F.img.paste(gradiente(LW * 2, LH * 2, (14, 14, 34), (50, 30, 70)))
    r = random.Random(120)
    for k in range(70):    # bokeh de la ciudad
        x = r.uniform(0, LW); y = r.uniform(200, 900); rr = r.uniform(18, 70)
        c = r.choice([MAG, CYAN, AMBER, (255, 240, 200), (255, 80, 80)])
        F.ell(x, y, rr, rr, c + (int(r.uniform(50, 120)),))
    f = F.final().filter(ImageFilter.GaussianBlur(6))
    N = vacia()
    N.poly([(0, 0), (LW, 0), (LW, 110), (0, 160)], (12, 12, 16))           # techo
    N.poly([(0, 0), (260, 0), (520, LH), (0, LH)], (16, 16, 20), INK, 4)   # poste
    N.rect(0, 1020, LW, LH, (18, 18, 24), INK, 4)                          # tablero
    N.rect(1500, 1050, 1800, 1110, (40, 200, 140))
    N.text((1650, 1080), "88 km/h", font(F_TYPE, 34), INK)
    N.arc(800, 1240, 300, 220, 200, 340, (20, 20, 26), 34)                 # volante
    return [(f, 0.3), (N.final(), 1.2)]


def _ceremonia():
    F = Lienzo(LW, LH, (60, 40, 30))
    F.rect(0, 0, LW, 880, (176, 150, 110))
    for i in range(0, LW, 320):
        F.rect(i, 0, i + 26, 880, (70, 46, 30))
    F.rect(1060, 100, 1500, 820, (234, 226, 206), (90, 50, 30), 12)     # pergamino
    for j, ch in enumerate("義理人情"):
        F.text((1280, 200 + j * 160), ch, font(F_JPS, 136), INK)
    for x in (700, 1860):                                                # velas
        F.rect(x - 22, 520, x + 22, 800, (236, 230, 216), INK, 3)
        F.poly([(x, 450), (x + 16, 500), (x, 520), (x - 16, 500)], (255, 200, 90))
    tatami(F, 880, (176, 166, 100))
    f = capa(F, 5, 130)
    for x in (700, 1860):
        resplandor(f, x, 490, 420, (255, 170, 80), 0.45)
    M = vacia()       # testigos arrodillados (siluetas)
    for k, x in enumerate((240, 470, 2080, 2310)):
        M.ell(x, 690, 52, 62, (30, 22, 20))
        M.poly([(x - 130, 1000), (x - 100, 760), (x + 100, 760), (x + 130, 1000)], (30, 22, 20))
    N = vacia()
    N.rect(700, 1050, 1860, 1110, (130, 30, 30), INK, 4)                 # mesa baja
    N.rect(740, 1110, 790, 1260, (100, 24, 24)); N.rect(1770, 1110, 1820, 1260, (100, 24, 24))
    for x in (1150, 1410):
        N.ell(x, 1040, 70, 18, (190, 30, 34), INK, 3)
    return [(f, 0.4), (capa(M, 0, 0), 0.7), (N.final(), 1.2)]


def _azotea():
    F = Lienzo(LW, LH); cielo_noche(F, (8, 10, 30), (90, 40, 100))
    r = random.Random(140)
    for k in range(80):
        F.ell(r.uniform(0, LW), r.uniform(0, 500), 2, 2, (220, 220, 255, 160))
    skyline(F, 940, (36, 30, 66), 141, 1.0, (255, 210, 150))
    # Torre de Tokio
    tx = 1650
    F.poly([(tx - 190, 940), (tx - 20, 120), (tx + 20, 120), (tx + 190, 940)], (230, 90, 40), INK, 3)
    for j in range(16):
        y = 940 - j * 52; w = 190 - j * 11
        F.line([(tx - w, y), (tx + w, y - 52)], (250, 236, 220) if j % 4 in (2, 3) else (200, 70, 30), 4)
        F.line([(tx + w, y), (tx - w, y - 52)], (250, 236, 220) if j % 4 in (2, 3) else (200, 70, 30), 4)
    F.rect(tx - 100, 640, tx + 100, 670, (250, 236, 220), INK, 3)
    F.rect(tx - 60, 380, tx + 60, 404, (250, 236, 220), INK, 3)
    F.line([(tx, 120), (tx, 40)], (250, 236, 220), 6)
    f = capa(F, 3, 142)
    resplandor(f, tx, 560, 520, (255, 140, 60), 0.35)
    N = vacia()
    N.rect(0, 960, LW, LH, (40, 40, 56))
    N.rect(0, 900, LW, 916, (120, 122, 140), INK, 2)
    for x in range(0, LW, 90):
        N.rect(x, 900, x + 10, 980, (120, 122, 140))
    N.rect(0, 970, LW, 984, (120, 122, 140))
    return [(f, 0.3), (N.final(), 1.1)]


def _disco():
    F = Lienzo(LW, LH, (14, 8, 26))
    for k in range(9):
        F.rect(100 + k * 270, 120, 260 + k * 270, 820, (30, 16, 50), (120, 40, 160), 4)
    F.line([(1280, 0), (1280, 180)], INK, 4)
    F.ell(1280, 260, 90, 90, (200, 200, 220), INK, 4)
    for i in range(-4, 5):
        F.line([(1280 + i * 20, 172), (1280 + i * 20, 348)], (120, 120, 140), 2)
        F.line([(1192, 260 + i * 20), (1368, 260 + i * 20)], (120, 120, 140), 2)
    f = capa(F, 3, 150)
    N = vacia()
    cols = [MAG, CYAN, (255, 220, 80), (120, 80, 255)]
    for j in range(5):
        for i in range(14):
            x0 = i * 190 - j * 40; y0 = 900 + j * 90
            N.poly([(x0, y0), (x0 + 190, y0), (x0 + 190 + 40, y0 + 90), (x0 + 40, y0 + 90)], cols[(i + j) % 4] + (150,), INK, 3)
    return [(f, 0.4), (N.final(), 1.05)]


def _cafeteria():
    F = Lienzo(LW, LH, (90, 60, 40))
    madera(F, 0, 0, LW, LH, (96, 64, 42), 60, 160)
    F.rect(300, 140, 1500, 720, (210, 200, 180), (60, 40, 26), 16)     # ventana a la calle
    F.img.paste(gradiente(1170 * 2, 560 * 2, (170, 180, 196), (220, 214, 200)), (316 * 2, 156 * 2))
    for k in range(6):
        F.rect(340 + k * 200, 360, 460 + k * 200, 700, (150, 156, 170))
    F.line([(900, 140), (900, 720)], (60, 40, 26), 12)
    F.text((900, 420), "喫茶", font(F_JPS, 120), (90, 50, 30, 160))
    F.rect(1700, 200, 2300, 260, (60, 40, 26), INK, 3)
    for k in range(6):
        F.rect(1720 + k * 96, 120, 1790 + k * 96, 200, [(180, 60, 50), (60, 90, 70), (200, 170, 90)][k % 3], INK, 3)
    f = capa(F, 6, 161)
    resplandor(f, 900, 430, 700, (255, 236, 200), 0.3)
    N = vacia()
    N.ell(1280, 1100, 700, 90, (60, 36, 24), INK, 5)                    # mesa
    N.rect(1010, 1010, 1090, 1090, (240, 236, 226), INK, 3)            # taza
    N.ell(1050, 1010, 40, 10, (90, 50, 30))
    N.poly([(2200, 600), (2260, 1060), (2140, 1060)], (50, 100, 60), INK, 3)   # planta
    return [(f, 0.4), (N.final(), 1.15)]


def _bolsa():
    F = Lienzo(LW, LH, (10, 12, 18))
    r = random.Random(170)
    F.rect(160, 120, 2400, 900, (6, 8, 10), (90, 90, 100), 8)
    for j in range(9):
        for i in range(6):
            x = 280 + i * 340; y = 140 + j * 72
            F.text((x + 70, y + 30), "%04d" % r.randint(1000, 9999), font(F_TYPE, 34), (240, 200, 80), anchor="lm")
            up = r.random() < 0.85
            F.text((x + 210, y + 30), ("▲" if up else "▼") + "%d" % r.randint(10, 990), font(F_TYPE, 34),
                   (60, 230, 110) if up else (240, 60, 60), anchor="lm")
    F.rect(160, 800, 2400, 900, (30, 10, 14), INK, 4)
    F.text((1280, 850), "日経平均  NIKKEI  38,915.87  ▲", font(F_JP, 64), (255, 220, 90))
    f = capa(F, 3, 171)
    resplandor(f, 1280, 520, 900, (60, 200, 120), 0.12)
    N = vacia()
    N.rect(0, 1040, LW, LH, (20, 20, 26))
    return [(f, 0.5), (N.final(), 1.1)]


def _comisaria():
    F = Lienzo(LW, LH, (110, 116, 120))
    for j in range(10):
        y = 220 + j * 76
        F.line([(0, y), (LW, y)], (70, 74, 80), 3)
        F.text((140, y - 20), "%d" % (190 - j * 10), font(F_TYPE, 34), (40, 44, 50))
    F.rect(0, 980, LW, LH, (60, 62, 66))
    f = capa(F, 6, 180)
    resplandor(f, 1280, 300, 700, (230, 240, 230), 0.3)
    N = vacia()
    for x in range(-40, LW + 40, 200):   # barrotes delante
        N.rect(x, 0, x + 26, LH, (40, 42, 48, 230), INK, 2)
    return [(f, 0.5), (N.final(), 1.35)]


def _papel(fondo=(18, 16, 30), papel=(232, 226, 210), seed=0):
    F = Lienzo(LW, LH, fondo, 1)
    p = Lienzo(1700, 1150, papel, 1)
    F.img.paste(textura(p.final(), 10, 2, seed), (430, 110))
    return F


PERIODICOS = {
    "periodico_plaza": ("東京日報 · DIARIO DE TOKIO", "23 DE SEPTIEMBRE DE 1985", "ACUERDO PLAZA", "Las grandes potencias acuerdan bajar el dólar · El yen se dispara"),
    "dato_miembros": ("POLICÍA NACIONAL · 警察庁", "FINALES DE LOS AÑOS 80", "≈ 90.000", "yakuzas y asociados en todo Japón, según la policía"),
    "dato_jiageya": ("地上げ屋", "JIAGEYA", "«LEVANTA-TIERRAS»", "Sacaban a vecinos y tiendas de terrenos que querían las constructoras"),
    "dato_palacio": ("東京日報 · DIARIO DE TOKIO", "1989", "PALACIO IMPERIAL > CALIFORNIA", "Así de caro se decía que estaba el suelo de Tokio en plena burbuja"),
    "hamon": ("破門状", "AVISO A TODAS LAS FAMILIAS · ENERO DE 1990", "KENJI · EXPULSADO", "Desde hoy no pertenece a la familia Kumo · Nadie debe tratar con él"),
    "periodico_ley": ("東京日報 · DIARIO DE TOKIO", "1 DE MARZO DE 1992", "LEY CONTRA LAS BANDAS", "Aprobada en 1991 · Desde hoy entra en vigor en todo Japón"),
}


def _periodico(ins):
    nom, fecha, tit, sub = PERIODICOS.get(ins, PERIODICOS["periodico_plaza"])
    postal = ins == "hamon"
    F = _papel((18, 16, 30), (238, 230, 214) if not postal else (226, 214, 190), hash(ins) % 50)
    x0, y0 = 430, 110
    F.text((x0 + 850, y0 + 110), nom, font(F_JPS, 96), INK if not postal else (150, 20, 20))
    F.rect(x0 + 60, y0 + 190, x0 + 1640, y0 + 196, INK)
    F.text((x0 + 850, y0 + 230), fecha, font(F_TYPE, 32), INK)
    F.rect(x0 + 60, y0 + 265, x0 + 1640, y0 + 269, INK)
    fs = 200
    while font(F_TIT, fs).getlength(tit) > 1500 and fs > 70:
        fs -= 6
    F.text((x0 + 850, y0 + 440), tit, font(F_TIT, fs), (170, 20, 60) if ins.startswith("dato") else INK)
    fs2 = 52
    while font(F_SUBB, fs2).getlength(sub) > 1520 and fs2 > 26:
        fs2 -= 2
    F.text((x0 + 850, y0 + 620), sub, font(F_SUBB, fs2), (60, 50, 60))
    r = random.Random(3)
    if postal:
        emblema(F, x0 + 850, y0 + 880, 150, (150, 20, 20))
        F.rect(x0 + 1350, y0 + 760, x0 + 1600, y0 + 1010, None, (190, 30, 30), 8)
        F.text((x0 + 1475, y0 + 885), "破門", font(F_JPS, 90), (190, 30, 30))
    else:
        for col in range(3):
            cx = x0 + 80 + col * 530
            for k in range(14):
                w = r.uniform(380, 470)
                F.rect(cx, y0 + 720 + k * 26, cx + w, y0 + 732 + k * 26, (130, 120, 120))
    return [(textura(F.final(), 5, 3, 50), 0.5)]


CACHE = {}


def capas(esc, ins=None):
    k = (esc, ins if esc in ("periodico",) else None)
    if k in CACHE:
        return CACHE[k]
    fn = {
        "negro_titulo": _negro, "shinjuku_neon": _shinjuku, "soba_fachada": lambda: _soba_fachada(False),
        "soba_fachada_hoy": lambda: _soba_fachada(True), "soba": _soba, "tren_ueno": _tren, "obra": lambda: _obra(False),
        "obra_vacia": lambda: _obra(True), "callejon_lluvia": _callejon, "cuartito": _cuartito, "pachinko": _pachinko,
        "oficina_puerta": _oficina_puerta, "oficina": _oficina, "calle_coche": _calle_coche, "coche_interior": _coche_interior,
        "ceremonia": _ceremonia, "azotea": _azotea, "disco": _disco, "cafeteria": _cafeteria, "bolsa": _bolsa,
        "comisaria": _comisaria, "periodico": lambda: _periodico(ins),
    }[esc]
    out = []
    for img, prof in fn():
        if img.size != (LW, LH):
            img = img.resize((LW, LH))
        if esc == "periodico":
            f = 0.8
            sm = img.resize((int(LW * f), int(LH * f)), Image.LANCZOS)
            bg = Image.new("RGBA", (LW, LH), (14, 12, 24, 255))
            bg.paste(sm, ((LW - sm.width) // 2, (LH - sm.height) // 2 + 10))
            img = bg
        out.append((img, prof))
    CACHE[k] = out
    return out


_LUZ = {"soba": ((-1, -0.4), AMBER), "soba_fachada": ((1, -0.5), AMBER), "cuartito": ((1, -0.4), MAG),
        "shinjuku_neon": ((-1, -0.5), MAG), "callejon_lluvia": ((1, -0.6), CYAN), "pachinko": ((0.3, -1), (255, 220, 120)),
        "oficina": ((1, -0.3), (255, 190, 120)), "oficina_puerta": ((0, -1), (240, 240, 210)), "calle_coche": ((-1, -0.5), MAG),
        "coche_interior": ((1, -0.3), CYAN), "ceremonia": ((-1, -0.3), (255, 170, 80)), "azotea": ((1, -0.4), (255, 140, 60)),
        "disco": ((0, -1), CYAN), "cafeteria": ((-1, -0.4), (255, 236, 200)), "comisaria": ((0.2, -1), (230, 240, 230)),
        "tren_ueno": ((0, -1), (230, 240, 230)), "obra": ((1, -0.3), (255, 150, 110)), "soba_fachada_hoy": ((1, -0.6), (255, 240, 210))}


def luz(esc):
    d, col = _LUZ.get(esc, ((-1, -0.4), MAG))
    cine.PALETA["lamp"] = col     # luz de contorno de los personajes según la escena
    return d


def tinte_fondo(esc):
    return {"soba": (90, 60, 40), "soba_fachada": (30, 26, 44), "obra": (70, 50, 70), "pachinko": (80, 30, 70),
            "disco": (40, 20, 60), "tren_ueno": (60, 64, 76), "oficina": (40, 26, 22)}.get(esc, (30, 30, 56))


def col_niebla(esc):
    return (120, 110, 150)


def mood(esc, ins=None):
    if ins in ("pregunta", "proximo", "cuadro_contrato"):
        return "nostalgia"
    return {"shinjuku_neon": "neon", "calle_coche": "neon", "coche_interior": "neon", "callejon_lluvia": "neon",
            "oficina": "neon", "oficina_puerta": "neon", "cafeteria": "neon", "comisaria": "neon", "negro_titulo": "neon",
            "soba": "koto", "soba_fachada": "koto", "cuartito": "koto", "ceremonia": "koto", "tren_ueno": "koto",
            "obra_vacia": "koto", "pachinko": "citypop", "disco": "citypop", "azotea": "citypop", "obra": "citypop",
            "bolsa": "citypop", "soba_fachada_hoy": "nostalgia"}.get(esc)


def musica_vol(m):
    return {"citypop": 0.85, "koto": 1.1, "neon": 1.0, "nostalgia": 1.1}.get(m, 1.0)


def ambiente(esc, fx):
    a = []
    if "lluvia" in fx:
        a.append("lluvia")
    if esc in ("shinjuku_neon", "callejon_lluvia"):
        a.append("neon")
    if esc == "pachinko":
        a.append("pachinko")
    if esc == "tren_ueno":
        a.append("tren")
    if esc in ("soba",):
        a.append("fuego")
    if esc in ("calle_coche", "obra"):
        a.append("calle")
    return a


# ------------------------------------------------------------------ efectos en pantalla
_ov = {}


def _overlay(nombre):
    if nombre in _ov:
        return _ov[nombre]
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    if nombre == "persiana":
        for k in range(-10, 30):
            y = k * 70
            d.polygon([(0, y), (W, y - 500), (W, y - 470), (0, y + 30)], fill=(0, 0, 0, 90))
        img = img.filter(ImageFilter.GaussianBlur(3))
    elif nombre == "calida":
        arr = np.zeros((H, W, 4), np.uint8); arr[..., :3] = (255, 160, 70)
        yy, xx = np.mgrid[0:H, 0:W]
        arr[..., 3] = (np.clip(1 - yy / H, 0, 1) ** 2 * 45).astype(np.uint8)
        img = Image.fromarray(arr, "RGBA")
    _ov[nombre] = img
    return img


def fx_pantalla(esc, fx, seed):
    vapor = "vapor" in fx
    velas = "velas" in fx
    disco = "luces_disco" in fx
    pers = "persiana" in fx
    neon = esc in ("shinjuku_neon", "callejon_lluvia", "calle_coche")
    if not (vapor or velas or disco or pers or neon):
        return None

    def f(img, t, u):
        if pers:
            o = _overlay("persiana"); img.paste(o, (0, 0), o)
        d = ImageDraw.Draw(img, "RGBA")
        if vapor:
            for k in range(9):
                ph = (t * 0.22 + k / 9) % 1
                x = 300 + k * 160 + math.sin(t + k) * 40
                y = H * 0.82 - ph * 560
                rr = 50 + ph * 90
                d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, 246, 236, int(34 * (1 - ph))))
        if velas:
            a = 0.7 + 0.3 * math.sin(t * 11) * math.sin(t * 6.1 + 1)
            o = _overlay("calida").copy(); o.putalpha(o.getchannel("A").point(lambda v: int(v * a)))
            img.paste(o, (0, 0), o)
        if disco:
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
            for k, c in enumerate([MAG, CYAN, (255, 220, 80), (130, 90, 255)]):
                ang = t * (0.9 + k * 0.3) + k * 1.6
                x2 = W / 2 + math.cos(ang) * W * 0.8; y2 = H * 1.1
                dl.polygon([(W / 2, 90), (x2 - 160, y2), (x2 + 160, y2)], fill=c + (60,))
            lay = lay.filter(ImageFilter.GaussianBlur(10))
            img.paste(lay, (0, 0), lay)
        if neon:   # parpadeo leve de neón magenta en el borde
            a = int(18 + 14 * (math.sin(t * 9) > 0.92))
            d.rectangle([0, 0, W, H], fill=(255, 60, 170, a // 3))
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
    d.rectangle([x, y, x + w, y + h], outline=INK + (255,), width=8)
    return img


def _contrato_dib(p, w, h, roto=False):
    p.rect(0, 0, w, h, (120, 80, 50))
    madera(p, 0, 0, w, h, (110, 72, 46), 60, 3) if False else None

    def hoja(x0, y0, x1, y1):
        p.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (242, 238, 228), INK, 4)
    if not roto:
        hoja(w * 0.22, 40, w * 0.78, h - 40)
        p.text((w / 2, 100), "売買契約書", font(F_JPS, 54), INK)
        p.text((w / 2, 160), "CONTRATO DE VENTA", font(F_TIT, 38), INK)
        for k in range(7):
            p.line([(w * 0.28, 210 + k * 34), (w * 0.72, 210 + k * 34)], (120, 120, 130), 4)
        p.rect(w * 0.55, h - 130, w * 0.72, h - 70, None, (200, 30, 40), 4)
        p.text((w * 0.635, h - 100), "FIRMA", font(F_TYPE, 22), (200, 30, 40))
    else:
        p.poly([(w * 0.12, 60), (w * 0.47, 50), (w * 0.44, 140), (w * 0.49, 230), (w * 0.43, h - 40), (w * 0.1, h - 60)], (242, 238, 228), INK, 4)
        p.poly([(w * 0.55, 40), (w * 0.9, 56), (w * 0.92, h - 50), (w * 0.53, h - 30), (w * 0.58, 230), (w * 0.52, 140)], (242, 238, 228), INK, 4)
        p.text((w * 0.3, 110), "売買契", font(F_JPS, 46), INK); p.text((w * 0.72, 110), "約書", font(F_JPS, 46), INK)
        for k in range(6):
            p.line([(w * 0.16, 190 + k * 34), (w * 0.4, 190 + k * 34)], (120, 120, 130), 4)
            p.line([(w * 0.6, 190 + k * 34), (w * 0.86, 190 + k * 34)], (120, 120, 130), 4)


def inserto_overlay(ins):
    if ins in _ins:
        return _ins[ins]
    out = None
    if ins == "titulo_video":
        L = Lienzo(W, H, None, 2)
        L.text((W / 2, H / 2 - 200), "¿QUÉ PASARÍA SI FUERAS DE LA", font(F_TIT, 66), PAPER)
        def dib(G):
            G.text((W / 2, H / 2 - 10), "YAKUZA", font(F_TIT, 270), MAG)
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        G = Lienzo(W, H, None, 1); dib(G); g = G.final()
        img.alpha_composite(g.filter(ImageFilter.GaussianBlur(18))); img.alpha_composite(g.filter(ImageFilter.GaussianBlur(18)))
        L.text((W / 2, H / 2 - 10), "YAKUZA", font(F_TIT, 270), (255, 120, 200), stroke=3, stroke_fill=INK)
        L.text((W / 2, H / 2 + 190), "TOKIO · AÑOS 80", font(F_TYPE, 48), CYAN)
        L.text((W / 2 + 560, H / 2 - 20), "極道", font(F_JPS, 90), (255, 255, 255, 120))
        img.alpha_composite(L.final())
        out = img
    elif ins == "tarjeta":
        def c(p, w, h):
            p.rect(0, 0, w, h, (14, 12, 16))
            emblema(p, 150, h / 2, 95, GOLD)
            p.text((w * 0.62, h / 2 - 50), "雲組", font(F_JPS, 92), GOLD)
            p.text((w * 0.62, h / 2 + 50), "FAMILIA KUMO", font(F_TIT, 40), GOLD)
            p.text((w * 0.62, h / 2 + 100), "Ryu · ☎ 03-XXXX", font(F_TYPE, 22), (180, 160, 120))
        out = _panel(620, 340, W - 760, 120, c, (14, 12, 16))
    elif ins == "copas":
        def c(p, w, h):
            p.rect(0, 0, w, h, (70, 20, 20))
            p.ell(w / 2, h / 2 + 30, w * 0.42, h * 0.28, (40, 12, 12), INK, 4)
            for x in (w * 0.34, w * 0.66):
                p.ell(x, h / 2 + 20, 90, 30, (200, 34, 40), INK, 4)
                p.chord(x, h / 2 + 20, 90, 50, 0, 180, (170, 26, 30))
                p.ell(x, h / 2 + 16, 74, 20, (236, 230, 210))
            p.text((w / 2, 60), "盃 · SAKAZUKI", font(F_JPS, 44), GOLD)
        out = _panel(640, 380, W - 780, 110, c)
    elif ins == "plano_torre":
        def c(p, w, h):
            p.rect(0, 0, w, h, (30, 60, 120))
            for k in range(0, w, 40):
                p.line([(k, 0), (k, h)], (60, 90, 150), 1)
            for k in range(0, h, 40):
                p.line([(0, k), (w, k)], (60, 90, 150), 1)
            p.rect(w * 0.36, 60, w * 0.64, h - 50, None, PAPER, 4)
            for j in range(20):
                p.line([(w * 0.36, 60 + j * (h - 110) / 20), (w * 0.64, 60 + j * (h - 110) / 20)], PAPER, 2)
            p.text((w * 0.82, h / 2 - 30), "40", font(F_TIT, 110), PAPER)
            p.text((w * 0.82, h / 2 + 50), "PISOS", font(F_TIT, 40), PAPER)
        out = _panel(560, 520, W - 700, 100, c)
    elif ins == "mapa_cuadra":
        def c(p, w, h):
            p.rect(0, 0, w, h, (230, 224, 206))
            for i in range(4):
                for j in range(3):
                    x = 40 + i * 150; y = 40 + j * 120
                    vend = not (i == 2 and j == 1)
                    p.rect(x, y, x + 130, y + 100, (190, 186, 176) if vend else (240, 80, 120), INK, 3)
                    if vend:
                        p.line([(x + 45, y + 52), (x + 60, y + 68), (x + 90, y + 32)], (60, 130, 60), 7)
            p.text((40 + 2 * 150 + 65, 40 + 120 + 50), "そば花", font(F_JPS, 34), INK)
            p.ell(40 + 2 * 150 + 65, 40 + 120 + 50, 80, 70, None, (200, 20, 40), 6)
        out = _panel(680, 440, W - 820, 110, c)
    elif ins == "calendario":
        def c(p, w, h):
            p.rect(0, 0, w, 90, (200, 30, 60))
            p.text((w / 2, 45), "DICIEMBRE 1989 · 十二月", font(F_JP, 36), PAPER)
            p.text((w / 2, 230), "29", font(F_TIT, 200), INK)
            p.text((w / 2, 370), "FECHA LÍMITE", font(F_TIT, 46), (200, 30, 60))
        out = _panel(440, 440, W - 580, 110, c)
    elif ins in ("contrato", "contrato_mesa"):
        out = _panel(620, 460, W - 760, 100, lambda p, w, h: _contrato_dib(p, w, h)) if ins == "contrato" else \
            _panel(900, 640, (W - 900) // 2, 160, lambda p, w, h: _contrato_dib(p, w, h))
    elif ins == "contrato_roto":
        out = _panel(900, 640, (W - 900) // 2, 160, lambda p, w, h: _contrato_dib(p, w, h, True))
    elif ins == "foto":
        def c(p, w, h):
            p.rect(0, 0, w, h, (240, 240, 236))
            p.rect(30, 30, w - 30, h - 110, (60, 50, 70))
            p.rect(60, 80, 300, h - 140, (90, 60, 40)); p.rect(110, 200, 250, h - 140, (255, 210, 150))
            q = Lienzo(1, 1)
            p.poly([(320, h - 150), (330, h - 220), (420, h - 260), (560, h - 260), (620, h - 220), (640, h - 150)], (14, 14, 20), INK, 3)
            p.ell(420, h - 150, 26, 26, (10, 10, 10)); p.ell(580, h - 150, 26, 26, (10, 10, 10))
            p.text((w / 2, h - 60), "1989-11-14  23:40", font(F_TYPE, 30), (200, 80, 40))
        out = _panel(680, 480, W - 820, 110, c, (240, 240, 236))
    elif ins == "dos_tarjetas":
        def c(p, w, h):
            p.rect(0, 0, w, h, (70, 50, 36))
            p.rect(40, 50, 380, 250, (14, 12, 16), GOLD, 3); emblema(p, 120, 150, 55, GOLD)
            p.text((280, 150), "雲組", font(F_JPS, 54), GOLD)
            p.rect(420, 110, 760, 310, (240, 238, 230), INK, 3)
            p.text((590, 170), "警視庁", font(F_JPS, 46), INK)
            p.text((590, 230), "Det. MORI", font(F_TYPE, 30), INK); p.text((590, 275), "☎ 110", font(F_TYPE, 26), (40, 40, 140))
        out = _panel(800, 360, W - 940, 110, c)
    elif ins == "periodico_nikkei":
        def c(p, w, h):
            p.rect(0, 0, w, h, (10, 12, 16))
            p.text((w / 2, 70), "日経平均 · 29/12/1989", font(F_JP, 40), (200, 200, 200))
            p.text((w / 2, 200), "38.915", font(F_TIT, 170), (90, 240, 130))
            p.text((w / 2, 320), "▲ RÉCORD HISTÓRICO", font(F_TIT, 52), (90, 240, 130))
        out = _panel(700, 400, W - 840, 110, c, (10, 12, 16))
    elif ins == "grafica_caida":
        def c(p, w, h):
            p.rect(0, 0, w, h, (10, 12, 16))
            for k in range(1, 5):
                p.line([(60, k * h / 5), (w - 30, k * h / 5)], (40, 44, 50), 2)
            pts = [(60, 300), (140, 250), (220, 170), (300, 90), (380, 160), (460, 230), (540, 300), (620, 330), (700, 390)]
            p.line(pts, (240, 60, 60), 10)
            p.text((300, 60), "1989", font(F_TYPE, 30), PAPER); p.text((680, 440), "1992", font(F_TYPE, 30), PAPER)
            p.text((w / 2 + 120, 120), "−60 %", font(F_TIT, 100), (240, 60, 60))
        out = _panel(780, 480, W - 920, 110, c, (10, 12, 16))
    elif ins == "cuadro_contrato":
        def c(p, w, h):
            p.rect(0, 0, w, h, (110, 74, 46))
            p.rect(40, 40, w * 0.42, h - 40, (60, 40, 28), INK, 6)
            p.rect(64, 64, w * 0.42 - 24, h - 64, (196, 180, 150))
            p.ell(w * 0.21, h * 0.42, 70, 84, (130, 110, 96))
            p.rect(w * 0.21 - 90, h * 0.58, w * 0.21 + 90, h - 70, (110, 80, 90))
            p.rect(w * 0.47, 40, w - 40, h - 40, (60, 40, 28), INK, 6)
            p.poly([(w * 0.5, 80), (w * 0.72, 74), (w * 0.7, 200), (w * 0.73, h - 80), (w * 0.5, h - 70)], (242, 238, 228), INK, 3)
            p.poly([(w * 0.76, 74), (w - 70, 84), (w - 70, h - 74), (w * 0.77, h - 80), (w * 0.79, 200)], (242, 238, 228), INK, 3)
            p.text((w * 0.61, 130), "売買契", font(F_JPS, 34), INK); p.text((w * 0.86, 130), "約書", font(F_JPS, 34), INK)
        out = _panel(860, 480, (W - 860) // 2, 120, c)
    elif ins == "pregunta":
        L = Lienzo(W, H, None, 2)
        L.text((W / 2, 220), "¿TÚ QUÉ HABRÍAS HECHO?", font(F_TIT, 110), PAPER)
        for i, t in enumerate(["1 · FIRMAR Y SUBIR EN LA FAMILIA", "2 · HUIR DE TOKIO", "3 · ROMPER EL CONTRATO"]):
            L.rect(W / 2 - 560, 380 + i * 150, W / 2 + 560, 490 + i * 150, (30, 26, 50), MAG, 6)
            L.text((W / 2, 435 + i * 150), t, font(F_TIT, 64), PAPER)
        out = L.final()
    elif ins == "proximo":
        L = Lienzo(W, H, None, 2)
        L.text((W / 2, 200), "¿PRÓXIMO DOMINGO?", font(F_TIT, 110), PAPER)
        L.rect(220, 310, 900, 770, (70, 56, 30), (230, 190, 90), 8)
        L.text((560, 500), "CHEF REAL", font(F_TIT, 110), (240, 200, 100))
        L.text((560, 640), "VERSALLES · 1680", font(F_TYPE, 40), PAPER)
        L.rect(1020, 310, 1700, 770, (20, 50, 70), (90, 210, 220), 8)
        L.text((1360, 500), "PIRATA", font(F_TIT, 120), (110, 230, 240))
        L.text((1360, 640), "CARIBE · 1715", font(F_TYPE, 40), PAPER)
        L.text((W / 2, 860), "COMENTA 1 O 2 · MUNDO HIPOTÉTICO", font(F_TIT, 52), LIGHT)
        out = L.final()
    _ins[ins] = out
    return out
