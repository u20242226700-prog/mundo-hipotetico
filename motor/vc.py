"""vc.py — motor de animación VECTOR + CÓMIC de Mundo Hipotético.
Cada cuadro: 1) formas planas (sin degradados) dibujadas a través de una cámara, 2) pase de tinta:
contorno negro donde cambia el color + trama de puntos en las sombras + saturación, 3) efectos de luz,
texto y partículas encima, 4) grano y viñeta."""
import math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
F_BLACK = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
F_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
_FC = {}
def font(s, f=F_BLACK):
    k = (f, int(s))
    if k not in _FC: _FC[k] = ImageFont.truetype(f, max(1, int(s)))
    return _FC[k]

INK = (18, 12, 20)
TURQ = (40, 186, 204); TURQ_D = (28, 140, 160)
SKIN = (248, 196, 150); HAIR = (66, 40, 30)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def eob(x):
    x = clamp(x); c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def lerp(a, b, k): return a + (b - a) * k

class Cam:
    def __init__(self, cx=540, cy=960, z=1.0, sx=0.0, sy=0.0, rot=0.0):
        self.cx, self.cy, self.z, self.sx, self.sy = cx, cy, z, sx, sy
    def p(self, x, y): return ((x - self.cx) * self.z + W / 2 + self.sx, (y - self.cy) * self.z + H / 2 + self.sy)
    def s(self, v): return v * self.z

class D:
    """Lienzo plano + máscaras, con cámara.
    Además del color guarda un BÚFER DE ORDEN (qué forma está encima de cuál) y una máscara de ACTORES
    (personajes). Con eso el pase `tinta` calcula solo: luz de borde, sombra propia en dos tonos,
    sombras proyectadas de los actores y sombras de contacto en el suelo (motor de luz v2, 2026-12-02)."""
    def __init__(self, cam, bg=(0, 0, 0)):
        self.cam = cam
        self.img = Image.new("RGB", (W, H), bg); self.d = ImageDraw.Draw(self.img)
        self.sh = Image.new("L", (W, H), 0); self.ds = ImageDraw.Draw(self.sh)
        self.nolin = Image.new("L", (W, H), 0); self.dn = ImageDraw.Draw(self.nolin)
        self.idb = Image.new("I", (W, H), 0); self.di = ImageDraw.Draw(self.idb)
        self.act = Image.new("L", (W, H), 0); self.da = ImageDraw.Draw(self.act)
        self.cs = Image.new("L", (W, H), 0); self.dc = ImageDraw.Draw(self.cs)
        self.fino = Image.new("L", (W, H), 0); self.dfi = ImageDraw.Draw(self.fino)   # zonas de personajes chiquitos: tinta más fina
        self.n = 0; self.capa = 0; self.first_act = None
    def actor(self):
        """`with dr.actor():` → lo que se dibuje dentro cuenta como personaje (luz y sombras propias)."""
        dr = self
        class _A:
            def __enter__(s): s.prev = dr.capa; dr.capa = 1
            def __exit__(s, *a): dr.capa = s.prev
        return _A()
    def _id(self, fn, nolin=False):
        if not nolin: fn(self.dn, 0)   # una forma normal encima de una zona "sin línea" vuelve a llevar contorno
        self.n += 1
        if self.capa and self.first_act is None: self.first_act = self.n
        fn(self.di, self.n)
        fn(self.da, 255 if self.capa else 0)
    def sombra(self, x, y, rx, ry, a=200):
        """Sombra de contacto suave (se difumina en `tinta`)."""
        X, Y = self.cam.p(x, y); rx, ry = self.cam.s(rx), self.cam.s(ry)
        self.dc.ellipse([X - rx, Y - ry, X + rx, Y + ry], fill=a)
    def P(self, pts): return [self.cam.p(x, y) for x, y in pts]
    def poly(self, pts, col, shade=False, nolin=False):
        q = self.P(pts); self.d.polygon(q, fill=col)
        self._id(lambda d, v: d.polygon(q, fill=v), nolin)
        if shade: self.ds.polygon(q, fill=255)
        if nolin: self.dn.polygon(q, fill=255)
    def ell(self, cx, cy, rx, ry, col, shade=None, nolin=False):
        x, y = self.cam.p(cx, cy); rx, ry = self.cam.s(rx), self.cam.s(ry)
        b = [x - rx, y - ry, x + rx, y + ry]
        self.d.ellipse(b, fill=col)
        self._id(lambda d, v: d.ellipse(b, fill=v), nolin)
        if shade:   # sombra en media luna (luz desde arriba-izquierda)
            self.ds.ellipse(b, fill=255)
            self.ds.ellipse([b[0] - rx * 0.3, b[1] - ry * 0.25, b[2] - rx * 0.3, b[3] - ry * 0.25], fill=0)
        if nolin: self.dn.ellipse(b, fill=255)
    def rrect(self, x0, y0, x1, y1, r, col, shade=False, nolin=False):
        a = self.cam.p(x0, y0); b = self.cam.p(x1, y1)
        bb = [min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])]
        rr = max(0, min(int(self.cam.s(r)), int((bb[2] - bb[0]) / 2), int((bb[3] - bb[1]) / 2)))
        self.d.rounded_rectangle(bb, radius=rr, fill=col)
        self._id(lambda d, v: d.rounded_rectangle(bb, radius=rr, fill=v), nolin)
        if shade: self.ds.rounded_rectangle([bb[0] + (bb[2] - bb[0]) * 0.62, bb[1], bb[2], bb[3]], radius=rr, fill=255)
        if nolin: self.dn.rounded_rectangle(bb, radius=rr, fill=255)
    def line(self, pts, col, w, nolin=False):
        q = self.P(pts); ww = max(1, int(self.cam.s(w)))
        def _f(d, v):
            d.line(q, fill=v, width=ww, joint="curve")
            for x, y in (q[0], q[-1]):
                d.ellipse([x - ww / 2, y - ww / 2, x + ww / 2, y + ww / 2], fill=v)
        _f(self.d, col)
        self._id(_f, nolin)
        if nolin: self.dn.line(q, fill=255, width=ww)
    def chord(self, cx, cy, rx, ry, a0, a1, col):
        x, y = self.cam.p(cx, cy); rx, ry = self.cam.s(rx), self.cam.s(ry)
        bb = [x - rx, y - ry, x + rx, y + ry]
        self.d.chord(bb, a0, a1, fill=col)
        self._id(lambda d, v: d.chord(bb, a0, a1, fill=v))
    def pie(self, cx, cy, r, a0, a1, col):
        x, y = self.cam.p(cx, cy); r = self.cam.s(r)
        bb = [x - r, y - r, x + r, y + r]
        self.d.pieslice(bb, a0, a1, fill=col)
        self._id(lambda d, v: d.pieslice(bb, a0, a1, fill=v))
    def text(self, x, y, s, size, col, anchor="mm", stroke=0, f=F_BLACK, nolin=True):
        X, Y = self.cam.p(x, y); fz = font(self.cam.s(size), f)
        self.d.text((X, Y), s, font=fz, fill=col, anchor=anchor, stroke_width=int(self.cam.s(stroke)), stroke_fill=INK)
        if nolin:
            bb = self.d.textbbox((X, Y), s, font=fz, anchor=anchor, stroke_width=int(self.cam.s(stroke)))
            self.dn.rectangle([bb[0] - 4, bb[1] - 4, bb[2] + 4, bb[3] + 4], fill=255)   # margen: evita rayitas de tinta junto al texto

_YY, _XX = np.mgrid[0:H, 0:W]
_DOTS = (((_XX % 12) - 6) ** 2 + ((_YY % 12) - 6) ** 2) < 13
_DOTS2 = (((_XX % 8) - 4) ** 2 + ((_YY % 8) - 4) ** 2) < 5
_VIG = (1 - 0.38 * (((_XX - W / 2) / W) ** 2 + ((_YY - H / 2) / H) ** 2) * 2).astype(np.float32)[..., None]
_GR = [np.random.default_rng(k).normal(0, 1, (H // 2, W // 2)).astype(np.float32) for k in range(4)]
# papel: textura fija muy suave (fibras) para que los colores planos no se vean "de computador"
_PAP = cv2.GaussianBlur(np.random.default_rng(7).normal(0, 1, (H, W)).astype(np.float32), (0, 0), 2.2)
_PAP = (_PAP / (np.abs(_PAP).max() + 1e-6))[..., None]
# luz ambiental: arriba un poco más cálida y clara, abajo un poco más fría y oscura (da profundidad a todo)
_u = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
_AMB = (np.array([1.05, 1.03, 0.99], np.float32) * (1 - _u) + np.array([0.90, 0.92, 0.98], np.float32) * _u)

# Luz global (se puede cambiar por escena: vc.LUZ["dir"] = (0.7, -0.7) → luz desde arriba-derecha)
LUZ = dict(on=True, dir=(-0.55, -0.83), rim=(255, 236, 200), rim_a=0.30, rim_px=7, form_px=20, form_k=0.86,
           form_tint=(0.92, 0.88, 0.98), cast_px=26, cast_k=0.78, contacto=0.55, bloom=0.22, dof=2.6)

def personaje(fn=None, *, suelo=True):
    """Decorador para funciones de personajes `fn(dr, x, y, s, t, ...)`: los dibuja como ACTOR (luz de borde,
    sombra propia, sombra proyectada) y, si `suelo`, les pone sombra de contacto en (x, y) = pies.
    Uso: `@personaje` o `@personaje(suelo=False)` (para los que vuelan o nadan)."""
    import functools
    def deco(fn):
        @functools.wraps(fn)
        def w(dr, x, y, s, *a, sombra=suelo, **k):
            if not hasattr(dr, "capa"): return fn(dr, x, y, s, *a, **k)
            if sombra: dr.sombra(x, y - s * 6, s * 320, s * 40)
            prev = dr.capa; dr.capa = 1
            try: return fn(dr, x, y, s, *a, **k)
            finally: dr.capa = prev
        return w
    return deco(fn) if fn is not None else deco

def cielo_degradado(dr, y0, y1, top, bot, bandas=9, x0=-2000, x1=3000):
    """Cielo en bandas posterizadas (degradado de ilustración vectorial), sin contornos entre bandas."""
    h = (y1 - y0) / bandas
    for k in range(bandas):
        u = k / max(1, bandas - 1)
        c = tuple(int(top[i] + (bot[i] - top[i]) * u) for i in range(3))
        dr.rrect(x0, y0 + k * h, x1, y0 + (k + 1) * h + 2, 0, c, nolin=True)

def colinas_capas(dr, hor, cols, t=0.0, seed=1, amp=90, x0=-2000, x1=3000):
    """Colinas en capas con perspectiva atmosférica: `cols` de lejos (claro, azulado) a cerca (oscuro, saturado).
    Cada capa queda un poco más abajo. Los cerros lejanos no llevan contorno (como en ilustración de fondo)."""
    n = len(cols)
    for k, c in enumerate(cols):
        base = hor + k * 70; a = amp * (1 + k * 0.4)
        pts = [(x0, base + 900)]
        for i in range(41):
            x = x0 + (x1 - x0) * i / 40
            y = base - a * (0.55 + 0.45 * math.sin(x * 0.004 * (1 + k * 0.3) + seed * 1.7 + k)) * (0.7 + 0.3 * math.sin(x * 0.011 + k * 2.1))
            pts.append((x, y))
        pts.append((x1, base + 900))
        dr.poly(pts, c, nolin=k < n - 1)

def _shift(a, dy, dx, fill=0):
    """b[y, x] = a[y + dy, x + dx] (lo de fuera = fill)."""
    dy, dx = int(round(dy)), int(round(dx))
    b = np.full_like(a, fill)
    ys0, ys1 = max(0, dy), H + min(0, dy); xs0, xs1 = max(0, dx), W + min(0, dx)
    b[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx] = a[ys0:ys1, xs0:xs1]
    return b

def tinta(dr, ink_w=6, sat=1.3):
    """Pase de cómic + luz: contornos con grosor variable, luz de borde, sombra propia en 2 tonos,
    sombras proyectadas de los personajes, sombras de contacto, trama y saturación. Devuelve float32 (H, W, 3)."""
    a = np.asarray(dr.img).astype(np.int32)
    key = (a[..., 0] << 16) | (a[..., 1] << 8) | a[..., 2]
    e = np.zeros((H, W), np.uint8)
    e[:, 1:] |= (key[:, 1:] != key[:, :-1]); e[1:, :] |= (key[1:, :] != key[:-1, :])
    nl = np.asarray(dr.nolin) > 0
    e[nl] = 0
    f = a.astype(np.float32)
    if sat != 1.0:
        hsv = cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
        hsv[..., 1] = np.clip(hsv[..., 1] * sat, 0, 255)
        f = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB).astype(np.float32)
    sh = np.asarray(dr.sh) > 0
    if LUZ["on"] and hasattr(dr, "act"): sh &= ~(np.asarray(dr.act) > 0)   # en personajes manda la luz nueva
    f[sh] *= 0.84
    f[sh & _DOTS] *= 0.62
    act = None
    if LUZ["on"] and hasattr(dr, "idb"):
        ids = np.asarray(dr.idb, dtype=np.int32)
        act = np.asarray(dr.act) > 0
        z = max(0.5, min(2.5, dr.cam.z))
        lx, ly = LUZ["dir"]
        area = np.bincount(ids.ravel(), minlength=dr.n + 1)
        A = area[ids]
        big = A > 900
        # 1) luz de borde (rim): mi vecino hacia la luz es una forma de ATRÁS → estoy en el borde iluminado
        r = LUZ["rim_px"] * z
        tw = _shift(ids, ly * r, lx * r)
        rim = act & big & (tw < ids) & (_shift(key, ly * r, lx * r, -1) != key) & ~nl
        # el borde iluminado conserva el color de la forma (más claro y un poco cálido), no se vuelve gris
        f[rim] = f[rim] * (1 + LUZ["rim_a"]) + np.array(LUZ["rim"], np.float32) * LUZ["rim_a"] * 0.25
        # 2) sombra propia en dos tonos (cel): mi vecino lejos de la luz es una forma de atrás
        d = LUZ["form_px"] * z
        aw = _shift(ids, -ly * d, -lx * d)
        aw2 = _shift(ids, -ly * d * 0.5, -lx * d * 0.5)
        kd = (_shift(key, -ly * d, -lx * d, -1) != key) | (_shift(key, -ly * d * 0.5, -lx * d * 0.5, -1) != key)
        form = act & (A > 2500) & ((aw < ids) | (aw2 < ids)) & kd & ~nl & ~rim
        f[form] *= np.array(LUZ["form_tint"], np.float32) * LUZ["form_k"]
        f[form & _DOTS2] *= 0.97
        # 3) sombra proyectada: una forma de actor grande, más adelante y hacia la luz, me tapa
        c = LUZ["cast_px"] * z
        tl = _shift(ids, ly * c, lx * c); tla = _shift(act.astype(np.uint8), ly * c, lx * c) > 0
        cast = tla & (tl > ids) & (area[tl] > 0.25 * A) & (area[tl] > 4000) & (_shift(key, ly * c, lx * c, -1) != key) & ~nl
        cast = cv2.GaussianBlur(cast.astype(np.float32), (0, 0), 2.0 * z) > 0.5
        f[cast] *= LUZ["cast_k"]
        f[cast & _DOTS] *= 0.85
    # 4) sombras de contacto (suaves, bajo los pies)
    cs = np.asarray(dr.cs)
    if cs.any():
        k = cv2.GaussianBlur(cs.astype(np.float32) / 255.0, (0, 0), 10 * dr.cam.z)
        f *= (1 - LUZ["contacto"] * k)[..., None]
    # 5) tinta con grosor variable: más gruesa del lado de la sombra en los personajes
    ed = cv2.dilate(e, np.ones((ink_w, ink_w), np.uint8)) > 0
    if hasattr(dr, "fino"):
        fi = np.asarray(dr.fino) > 0
        if fi.any():
            ed = np.where(fi, cv2.dilate(e, np.ones((3, 3), np.uint8)) > 0, ed)
    if act is not None:
        lx, ly = LUZ["dir"]; o = max(1.0, ink_w * 0.45)
        heavy = _shift(ed.astype(np.uint8), ly * o, lx * o) > 0
        hv = heavy & (act | _shift(act.astype(np.uint8), ly * o, lx * o).astype(bool))
        if hasattr(dr, "fino"): hv &= ~(np.asarray(dr.fino) > 0)
        ed = ed | hv
    f[ed] = INK
    # 6) profundidad de campo: en primeros planos el fondo (lo dibujado antes del primer personaje) se desenfoca
    if act is not None and LUZ["dof"] and dr.first_act and dr.cam.z >= 1.25:
        sig = LUZ["dof"] * min(2.0, dr.cam.z - 0.9)
        near = cv2.dilate(act.astype(np.uint8), np.ones((ink_w * 2 + 3, ink_w * 2 + 3), np.uint8)) > 0
        bg = (ids < dr.first_act) & ~near
        if bg.any():
            bl = cv2.GaussianBlur(f, (0, 0), sig)
            f[bg] = bl[bg]
    return f

def acabado(f, T, grain=3.0):
    if LUZ["on"] and LUZ["bloom"] > 0:   # brillo suave en las luces fuertes
        sm = cv2.resize(f, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        lum = sm.mean(axis=2, keepdims=True)
        br = sm * np.clip((lum - 170) / 85, 0, 1)
        br = cv2.GaussianBlur(br, (0, 0), 6)
        f = f + cv2.resize(br, (W, H), interpolation=cv2.INTER_LINEAR) * LUZ["bloom"]
        f = f * (1 + _PAP * 0.035)
        f = f * _AMB
    f = f * _VIG
    g = _GR[int(T * 24) % 4]
    g = np.repeat(np.repeat(g, 2, 0), 2, 1)
    f = f + g[..., None] * grain
    return Image.fromarray(np.clip(f, 0, 255).astype(np.uint8))

def add_glow(f, x, y, r, col, a=0.6):
    x0, x1 = int(max(0, x - r * 2.2)), int(min(W, x + r * 2.2)); y0, y1 = int(max(0, y - r * 2.2)), int(min(H, y + r * 2.2))
    if x1 <= x0 or y1 <= y0: return
    g = np.exp(-((_XX[y0:y1, x0:x1] - x) ** 2 + (_YY[y0:y1, x0:x1] - y) ** 2) / (2 * (r / 1.5) ** 2)) * a
    f[y0:y1, x0:x1] += g[..., None] * np.array(col, np.float32)

def add_cono(f, x, y_top, y_bot, w_top, w_bot, col, a=0.35):
    """Cono de luz de reflector (aditivo, bordes suaves)."""
    y0, y1 = int(max(0, y_top)), int(min(H, y_bot))
    if y1 <= y0: return
    yy = _YY[y0:y1]; xx = _XX[y0:y1]
    u = (yy - y_top) / max(1, (y_bot - y_top))
    half = w_top / 2 + (w_bot - w_top) / 2 * u
    k = np.clip(1 - np.abs(xx - x) / half, 0, 1) ** 0.6 * (0.55 + 0.45 * u)
    f[y0:y1] += (k * a)[..., None] * np.array(col, np.float32)

# ------------------------------------------------------------ NICO
def nico(dr, x, y, s, t, traje="sudadera", **kw):
    """Nico (diseño v2, 2026-12-02): ojos con iris y párpado, cejas con forma, nariz, boca con dientes, manos de
    guante con pulgar, zapatillas con suela, pelo con mechones y brillo. Se dibuja como ACTOR (luz y sombras)."""
    if hasattr(dr, "sombra"): dr.sombra(x, y - s * 6, s * 150, s * 26)
    if hasattr(dr, "fino") and dr.cam.s(s * 190) < 130:   # Nico chiquito → contorno más fino para que se lea la cara
        X0, Y0 = dr.cam.p(x - s * 330, y - s * 1150); X1, Y1 = dr.cam.p(x + s * 330, y + s * 40)
        dr.dfi.rectangle([X0, Y0, X1, Y1], fill=255)
    if not hasattr(dr, "capa"): return _nico(dr, x, y, s, t, traje, **kw)
    prev = dr.capa; dr.capa = 1
    try: return _nico(dr, x, y, s, t, traje, **kw)
    finally: dr.capa = prev

# Anatomía de Nico (se puede cambiar por episodio): HS = tamaño de cabeza, LEG = largo extra de piernas,
# ancho = ancho del torso/hombros, pierna = grosor de piernas, panza = cuánto se ensancha abajo
CUERPOS = {
    "chibi":      dict(HS=0.90, LEG=34,  ancho=1.00, pierna=1.00, panza=0),
    "aventurero": dict(HS=0.74, LEG=150, ancho=0.90, pierna=0.82, panza=0),
    "redondito":  dict(HS=0.86, LEG=0,   ancho=1.18, pierna=1.15, panza=34),
}
CUERPO = dict(CUERPOS["chibi"])

def _nico(dr, x, y, s, t, traje="sudadera", arms=(15, 15), elbows=(0, 0), mouth=0.0, expr="happy", look=(0, 0),
         blink=None, squash=1.0, lean=0.0, sick=False, sweat=False):
    """(x, y) = pies. Altura ≈ 870*s. arms = ángulo de cada brazo en grados (0 = abajo, 90 = horizontal afuera,
    180 = arriba); elbows = flexión."""
    sq = squash; st = 1 / math.sqrt(sq)
    S = lambda v: v * s
    def X(dx): return x + S(dx) * st + lean * S(-dx * 0 + 0)
    bob = S(6) * math.sin(t * 2.6)
    C = CUERPO; LEG = C["LEG"]; AN = C["ancho"]; PI_ = C["pierna"]   # anatomía elegida
    def Y(dy): return y - S(dy + LEG * clamp(dy / 200)) * sq + (bob if dy > 230 else 0)
    def limb(p0, p1, w0, w1, col, nl=False):   # extremidad que se afina (polígono + puntas redondas)
        dx_, dy_ = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(dx_, dy_) + 1e-6
        nx, ny = -dy_ / L, dx_ / L
        dr.poly([(p0[0] + nx * w0 / 2, p0[1] + ny * w0 / 2), (p1[0] + nx * w1 / 2, p1[1] + ny * w1 / 2),
                 (p1[0] - nx * w1 / 2, p1[1] - ny * w1 / 2), (p0[0] - nx * w0 / 2, p0[1] - ny * w0 / 2)], col, nolin=nl)
        dr.ell(p0[0], p0[1], w0 / 2, w0 / 2, col, nolin=nl); dr.ell(p1[0], p1[1], w1 / 2, w1 / 2, col, nolin=nl)
    TOR = [(0, 482), (46, 480), (90, 471), (114, 452), (122, 424), (118, 384), (106, 334), (100, 296), (104, 258), (112, 222), (108, 200), (86, 188), (0, 184)]
    def torso(col, ext=0, shade=True):   # torso con forma (hombros redondos, cintura, cadera) en vez de un rectángulo
        right = [(dx * AN + (C["panza"] * math.sin(math.pi * (dy - 184) / 300) if 184 < dy < 440 else 0), dy - (ext * (260 - dy) / 76 if dy < 260 else 0)) for dx, dy in TOR]
        pts = [(LX(dx, dy), Y(dy)) for dx, dy in right] + [(LX(-dx, dy), Y(dy)) for dx, dy in reversed(right)]
        dr.poly(pts, col, shade=shade)
    def LX(dx, dy): return x + S(dx) * st + lean * S(dy) * 0.25
    pants = {"sudadera": (40, 52, 92), "pirata": (60, 44, 36), "heladero": (44, 46, 60), "vikingo": (96, 70, 48), "vikingo_coach": (96, 70, 48), "vikingo_real": (96, 70, 48), "astronauta": (226, 228, 236), "piloto": (70, 64, 60), "marinero": (246, 246, 250), "explorador": (150, 122, 80), "vaquero": (58, 84, 140), "maquinista": (58, 92, 150), "azteca": SKIN, "pieles": (128, 88, 58), "obrero": (92, 74, 56), "samurai": (62, 62, 84), "corredor": (206, 40, 46), "barbero": (110, 70, 44), "griego": SKIN, "gamer": (52, 44, 96), "egipcio": SKIN, "naufrago": (96, 130, 170), "romano": SKIN, "cavernicola": SKIN, "mesopotamico": SKIN, "polar": (44, 56, 96), "botones": (34, 38, 66)}.get(traje, (40, 52, 92))
    shoe = {"sudadera": (30, 30, 40), "pirata": (24, 20, 20), "astronauta": (120, 126, 140), "explorador": (92, 60, 36), "vaquero": (120, 70, 36), "maquinista": (60, 40, 30), "azteca": (150, 96, 50), "pieles": (236, 230, 220), "obrero": (110, 70, 40), "samurai": (196, 160, 110), "barbero": (90, 56, 36), "griego": (150, 100, 56), "gamer": (200, 60, 60), "egipcio": (196, 150, 80), "naufrago": (150, 100, 56), "romano": (150, 100, 56), "cavernicola": (150, 104, 62), "mesopotamico": (150, 100, 56), "polar": (120, 78, 44)}.get(traje, (30, 30, 40))
    # piernas
    for sx in (-1, 1):   # piernas que se afinan (muslo → rodilla → tobillo) y zapatillas grandes
        hip, knee, ank = (LX(sx * 52 * AN, 230), Y(230)), (LX(sx * 50 * AN, 118), Y(118)), (LX(sx * 48 * AN, 34), Y(34))
        limb(hip, knee, S(72 * PI_), S(58 * PI_), pants); limb(knee, ank, S(58 * PI_), S(48 * PI_), pants)
        dr.ell(ank[0], ank[1] + S(6), S(26), S(12), tuple(int(c * 0.8) for c in pants))   # dobladillo
        tx = LX(sx * 62, 24)
        dr.poly([(LX(sx * 22, 46), Y(46)), (LX(sx * 70, 54), Y(54)), (LX(sx * 104, 34), Y(34)), (LX(sx * 108, 10), Y(10)), (LX(sx * 18, 8), Y(8))], shoe)
        dr.ell(LX(sx * 82, 26), Y(26), S(28), S(20), (246, 244, 238) if shoe != (246, 244, 238) else (210, 210, 214))   # puntera
        dr.rrect(LX(sx * 14, 14), Y(14), LX(sx * 112, -4), Y(-4), S(9), (246, 244, 238))   # suela
        for k in range(2): dr.line([(LX(sx * 40, 40 + k * 0), Y(36 - k * 10)), (LX(sx * 62, 44), Y(42 - k * 10))], (230, 230, 236), S(5), nolin=True)
    if traje.startswith("vikingo"):   # vendas de cuero cruzadas en las piernas
        for sx in (-1, 1):
            for k in range(3): dr.line([(LX(sx * 35 - 18, 60 + k * 50), Y(60 + k * 50)), (LX(sx * 35 + 18, 85 + k * 50), Y(85 + k * 50))], (150, 110, 70), S(7))
    if traje == "pirata":
        for sx in (-1, 1): dr.rrect(LX(sx * 35 - 22, 95), Y(95), LX(sx * 35 + 22, 20), Y(20), S(10), (36, 28, 24))
    # torso
    tx0, tx1, ty0, ty1 = LX(-110, 470), LX(110, 200), Y(470), Y(200)
    if traje == "sudadera":
        dr.ell(LX(0, 478), Y(478), S(150) * st, S(56), TURQ_D)   # capucha detrás del cuello
        torso(TURQ)
        dr.rrect(LX(-104, 232), Y(232), LX(104, 200), Y(200), S(14), TURQ_D)   # resorte de abajo
        dr.poly([(LX(-70, 340), Y(340)), (LX(70, 340), Y(340)), (LX(86, 262), Y(262)), (LX(-86, 262), Y(262))], TURQ_D)   # bolsillo canguro
        dr.line([(LX(-60, 338), Y(338)), (LX(60, 338), Y(338))], (24, 120, 140), S(5), nolin=True)
        for sx in (-22, 22):
            dr.line([(LX(sx, 452), Y(452)), (LX(sx * 1.1, 384), Y(384))], (250, 250, 250), S(8))
            dr.rrect(LX(sx * 1.1 - 6, 388), Y(388), LX(sx * 1.1 + 6, 364), Y(364), S(3), (190, 196, 206))
        armc = TURQ
    elif traje == "heladero":   # chaqueta blanca de heladero, delantal y moño turquesa
        torso((250, 250, 246))
        dr.rrect(LX(-96, 340), Y(340), LX(96, 196), Y(196), S(30), TURQ)
        for k in range(4): dr.rrect(LX(-96 + k * 52, 340), Y(340), LX(-76 + k * 52, 196), Y(196), S(4), (250, 250, 246))
        for sx in (-1, 1):
            for k in range(2): dr.ell(LX(sx * 40, 420 - k * 50), Y(420 - k * 50), S(9), S(9), (200, 200, 210))
        dr.poly([(LX(0, 455), Y(455)), (LX(-50, 480), Y(480)), (LX(-50, 430), Y(430))], TURQ_D)
        dr.poly([(LX(0, 455), Y(455)), (LX(50, 480), Y(480)), (LX(50, 430), Y(430))], TURQ_D)
        dr.ell(LX(0, 455), Y(455), S(12), S(12), TURQ)
        armc = (250, 250, 246)
    elif traje == "ingeniero":   # camisa celeste + chaleco naranja con franjas reflectivas turquesa
        shirt = (170, 204, 236)
        torso(shirt)
        for sx in (-1, 1):
            dr.poly([(LX(sx * 22, 462), Y(462)), (LX(sx * 108, 440), Y(440)), (LX(sx * 112, 205), Y(205)), (LX(sx * 22, 200), Y(200))], (250, 128, 30))
            for yy in (390, 300):
                dr.poly([(LX(sx * 24, yy), Y(yy)), (LX(sx * 110, yy), Y(yy)), (LX(sx * 110, yy - 26), Y(yy - 26)), (LX(sx * 24, yy - 26), Y(yy - 26))], TURQ)
        dr.rrect(LX(30, 430), Y(430), LX(80, 395), Y(395), S(4), (250, 250, 250))
        armc = shirt
    elif traje.startswith("vikingo"):   # túnica roja, chaleco de piel, cinturón turquesa y silbato turquesa
        tun = (176, 52, 44)
        torso(tun, 30)
        for sx in (-1, 1):
            dr.poly([(LX(sx * 30, 468), Y(468)), (LX(sx * 112, 446), Y(446)), (LX(sx * 116, 215), Y(215)), (LX(sx * 40, 215), Y(215))], (150, 112, 74))
            for k in range(5): dr.ell(LX(sx * 76, 430 - k * 48), Y(430 - k * 48), S(16), S(10), (186, 150, 104))
        dr.rrect(LX(-116, 250), Y(250), LX(116, 210), Y(210), S(8), TURQ)
        dr.rrect(LX(-22, 256), Y(256), LX(22, 204), Y(204), S(6), (230, 190, 60))
        if traje == "vikingo_coach":
            dr.line([(LX(-40, 462), Y(462)), (LX(0, 360), Y(360)), (LX(40, 462), Y(462))], TURQ_D, S(6))
            dr.rrect(LX(-20, 372), Y(372), LX(24, 340), Y(340), S(10), TURQ)
        armc = tun
    elif traje == "astronauta":   # traje espacial blanco: panel de control, cinturón y hombreras turquesa
        suit = (236, 238, 246)
        torso(suit, 20)
        dr.rrect(LX(-62, 420), Y(420), LX(62, 320), Y(320), S(14), (90, 100, 120))
        for k, c in enumerate(((230, 60, 60), (250, 200, 50), (60, 200, 110))): dr.ell(LX(-34 + k * 34, 395), Y(395), S(11), S(11), c)
        dr.rrect(LX(-40, 360), Y(360), LX(40, 338), Y(338), S(4), (120, 220, 240))
        dr.rrect(LX(-116, 250), Y(250), LX(116, 212), Y(212), S(8), TURQ)
        dr.rrect(LX(-122, 500), Y(500), LX(122, 462), Y(462), S(16), TURQ)
        dr.ell(LX(80, 300), Y(300), S(22), S(22), (240, 120, 50))
        armc = suit
    elif traje == "piloto":   # chaqueta de aviador marrón, cuello de borrego, bufanda turquesa
        jac = (150, 92, 52)
        torso(jac, 10)
        dr.line([(LX(0, 440), Y(440)), (LX(0, 205), Y(205))], (110, 64, 36), S(8))
        for sx in (-1, 1):
            dr.rrect(LX(sx * 40 - 30, 330), Y(330), LX(sx * 40 + 30, 285), Y(285), S(6), (126, 74, 40))
            dr.poly([(LX(sx * 10, 470), Y(470)), (LX(sx * 112, 470), Y(470)), (LX(sx * 96, 400), Y(400)), (LX(sx * 20, 420), Y(420))], (238, 226, 200))
        dr.rrect(LX(-80, 482), Y(482), LX(80, 444), Y(444), S(16), TURQ)
        dr.poly([(LX(30, 455), Y(455)), (LX(90, 455), Y(455)), (LX(120, 330), Y(330)), (LX(70, 340), Y(340))], TURQ)
        dr.poly([(LX(70, 340), Y(340)), (LX(120, 330), Y(330)), (LX(116, 300), Y(300)), (LX(66, 312), Y(312))], TURQ_D)
        dr.rrect(LX(-90, 400), Y(400), LX(-40, 380), Y(380), S(4), (240, 200, 70))
        armc = jac
    elif traje == "marinero":   # capitán de barco: chaqueta azul marino, botones dorados, pañuelo turquesa
        nav = (36, 52, 104)
        torso(nav, 10)
        dr.poly([(LX(-40, 470), Y(470)), (LX(40, 470), Y(470)), (LX(0, 380), Y(380))], (250, 250, 250))
        dr.poly([(LX(-46, 468), Y(468)), (LX(46, 468), Y(468)), (LX(0, 420), Y(420))], TURQ)
        dr.poly([(LX(-6, 425), Y(425)), (LX(-34, 360), Y(360)), (LX(0, 372), Y(372))], TURQ_D)
        dr.poly([(LX(6, 425), Y(425)), (LX(34, 360), Y(360)), (LX(0, 372), Y(372))], TURQ_D)
        for sx in (-1, 1):
            for k in range(3): dr.ell(LX(sx * 46, 350 - k * 52), Y(350 - k * 52), S(11), S(11), (246, 200, 60))
            dr.rrect(LX(sx * 92 - 22, 466), Y(466), LX(sx * 92 + 22, 446), Y(446), S(4), (246, 200, 60))
        dr.rrect(LX(-112, 236), Y(236), LX(112, 206), Y(206), S(6), TURQ)
        armc = nav
    elif traje == "explorador":   # explorador de safari: camisa caqui con bolsillos, pañuelo turquesa, cinturón con cantimplora
        kh = (214, 186, 128)
        torso(kh, 10)
        dr.line([(LX(0, 450), Y(450)), (LX(0, 205), Y(205))], (180, 152, 98), S(6))
        for sx in (-1, 1):
            dr.rrect(LX(sx * 52 - 32, 400), Y(400), LX(sx * 52 + 32, 340), Y(340), S(6), (196, 166, 110))
            dr.rrect(LX(sx * 52 - 34, 404), Y(404), LX(sx * 52 + 34, 386), Y(386), S(4), (180, 150, 96))
            dr.ell(LX(sx * 22, 330), Y(330), S(7), S(7), (120, 90, 50))
        dr.poly([(LX(-58, 472), Y(472)), (LX(58, 472), Y(472)), (LX(0, 400), Y(400))], TURQ)
        dr.poly([(LX(-8, 410), Y(410)), (LX(-30, 350), Y(350)), (LX(8, 360), Y(360))], TURQ_D)
        dr.rrect(LX(-114, 240), Y(240), LX(114, 206), Y(206), S(6), (110, 76, 44))
        dr.rrect(LX(-20, 244), Y(244), LX(20, 202), Y(202), S(4), TURQ)
        dr.ell(LX(95, 210), Y(210), S(30), S(38), (90, 120, 80))
        armc = kh
    elif traje == "vaquero":   # vaquero: camisa roja a cuadros, chaleco de cuero, pañuelo turquesa, hebilla turquesa
        sh = (196, 60, 52)
        torso(sh, 10)
        for k in range(4):
            dr.line([(LX(-104, 440 - k * 60), Y(440 - k * 60)), (LX(104, 440 - k * 60), Y(440 - k * 60))], (160, 40, 40), S(6), nolin=True)
        for sx in (-1, 1):
            dr.poly([(LX(sx * 26, 466), Y(466)), (LX(sx * 110, 446), Y(446)), (LX(sx * 114, 215), Y(215)), (LX(sx * 30, 230), Y(230))], (140, 86, 46))
            dr.ell(LX(sx * 70, 330), Y(330), S(8), S(8), (230, 190, 60))
        dr.poly([(LX(-62, 474), Y(474)), (LX(62, 474), Y(474)), (LX(0, 396), Y(396))], TURQ)
        dr.poly([(LX(-8, 410), Y(410)), (LX(-34, 352), Y(352)), (LX(8, 362), Y(362))], TURQ_D)
        dr.rrect(LX(-114, 240), Y(240), LX(114, 206), Y(206), S(6), (90, 56, 30))
        dr.rrect(LX(-30, 248), Y(248), LX(30, 198), Y(198), S(8), TURQ)
        armc = sh
    elif traje == "maquinista":   # maquinista de tren: camisa gris, overol de mezclilla con tirantes, pañuelo turquesa, reloj de bolsillo
        shirt = (214, 210, 200); den = (58, 92, 150)
        torso(shirt, 10)
        dr.rrect(LX(-80, 380), Y(380), LX(80, 196), Y(196), S(16), den)
        for k in range(5): dr.line([(LX(-64 + k * 32, 372), Y(372)), (LX(-64 + k * 32, 204), Y(204))], (80, 116, 172), S(4), nolin=True)
        for sx in (-1, 1):
            dr.line([(LX(sx * 64, 380), Y(380)), (LX(sx * 84, 468), Y(468))], den, S(18))
            dr.ell(LX(sx * 62, 372), Y(372), S(10), S(10), (230, 190, 70))
        dr.rrect(LX(-40, 330), Y(330), LX(40, 280), Y(280), S(8), (48, 80, 136))
        dr.line([(LX(-30, 320), Y(320)), (LX(30, 300), Y(300))], (230, 190, 70), S(5))
        dr.ell(LX(30, 300), Y(300), S(12), S(12), (230, 190, 70))
        dr.poly([(LX(-62, 476), Y(476)), (LX(62, 476), Y(476)), (LX(0, 404), Y(404))], TURQ)
        dr.poly([(LX(-8, 414), Y(414)), (LX(-36, 356), Y(356)), (LX(8, 366), Y(366))], TURQ_D)
        dr.poly([(LX(8, 414), Y(414)), (LX(34, 360), Y(360)), (LX(-6, 368), Y(368))], TURQ_D)
        armc = shirt
    elif traje == "obrero":   # obrero de represa (años 30): camisa caqui arremangada, tirantes, cinturón de herramientas turquesa con martillo
        shirt = (204, 178, 124)
        torso(shirt, 10)
        dr.poly([(LX(-34, 470), Y(470)), (LX(34, 470), Y(470)), (LX(0, 420), Y(420))], (236, 220, 180))
        for k in range(3): dr.ell(LX(0, 400 - k * 50), Y(400 - k * 50), S(8), S(8), (120, 96, 60))
        for sx in (-1, 1): dr.line([(LX(sx * 58, 210), Y(210)), (LX(sx * 70, 466), Y(466))], (110, 70, 40), S(16))
        dr.rrect(LX(-112, 250), Y(250), LX(112, 206), Y(206), S(10), TURQ)
        dr.rrect(LX(-20, 252), Y(252), LX(20, 204), Y(204), S(6), (230, 190, 70))
        dr.rrect(LX(60, 236), Y(236), LX(98, 160), Y(160), S(6), TURQ_D)
        dr.line([(LX(-80, 230), Y(230)), (LX(-92, 150), Y(150))], (122, 82, 50), S(12))
        dr.rrect(LX(-118, 160), Y(160), LX(-66, 136), Y(136), S(4), (150, 156, 170))
        armc = shirt
    elif traje == "azteca":   # azteca: túnica blanca de algodón (xicolli) con greca roja, faja turquesa y broche de turquesa en la capa
        wt = (248, 244, 230); red = (196, 52, 44)
        torso(wt, 30)
        for k in range(6):
            xx = -100 + k * 40
            dr.poly([(LX(xx, 200), Y(200)), (LX(xx + 20, 226), Y(226)), (LX(xx + 40, 200), Y(200))], red)
        dr.rrect(LX(-112, 186), Y(186), LX(112, 172), Y(172), S(4), red)
        dr.rrect(LX(-114, 262), Y(262), LX(114, 228), Y(228), S(8), TURQ)
        dr.poly([(LX(-20, 262), Y(262)), (LX(20, 262), Y(262)), (LX(10, 150), Y(150)), (LX(-12, 150), Y(150))], TURQ_D)
        dr.poly([(LX(-112, 470), Y(470)), (LX(-40, 470), Y(470)), (LX(-118, 300), Y(300))], (230, 120, 60))
        dr.ell(LX(-70, 446), Y(446), S(26), S(26), TURQ); dr.ell(LX(-70, 446), Y(446), S(11), S(11), (180, 250, 255), nolin=True)
        armc = wt
    elif traje == "samurai":   # samurái: kimono índigo con cuello blanco cruzado, obi turquesa, hakama gris ancho (abajo)
        ind = (44, 62, 120); ind_d = (32, 46, 92); wt = (246, 244, 236)
        dr.poly([(LX(-70, 230), Y(230)), (LX(-130, 60), Y(60)), (LX(-10, 60), Y(60)), (LX(0, 200), Y(200)), (LX(10, 60), Y(60)), (LX(130, 60), Y(60)), (LX(70, 230), Y(230))], (62, 62, 84))
        for k in range(4): dr.line([(LX(-100 + k * 30, 210), Y(210)), (LX(-120 + k * 30, 70), Y(70))], (48, 48, 66), S(5), nolin=True)
        for k in range(4): dr.line([(LX(10 + k * 30, 210), Y(210)), (LX(20 + k * 32, 70), Y(70))], (48, 48, 66), S(5), nolin=True)
        torso(ind, 10)
        dr.poly([(LX(-60, 470), Y(470)), (LX(-30, 470), Y(470)), (LX(40, 280), Y(280)), (LX(10, 280), Y(280))], wt)
        dr.poly([(LX(60, 470), Y(470)), (LX(30, 470), Y(470)), (LX(-4, 370), Y(370)), (LX(14, 340), Y(340))], wt)
        dr.poly([(LX(-30, 470), Y(470)), (LX(30, 470), Y(470)), (LX(25, 330), Y(330)), (LX(-25, 330), Y(330))], ind_d, nolin=True)
        dr.rrect(LX(-116, 268), Y(268), LX(116, 222), Y(222), S(8), TURQ)
        dr.rrect(LX(-116, 250), Y(250), LX(116, 240), Y(240), S(3), TURQ_D, nolin=True)
        dr.ell(LX(-60, 400), Y(400), S(16), S(16), wt, nolin=True)
        armc = ind
    elif traje == "pieles":   # Edad de Hielo: abrigo de piel con manchas, cuello y bordes de piel blanca, cinturón de cuerda turquesa con colmillo
        fur = (176, 128, 84); fur_d = (140, 98, 62); wfur = (244, 240, 232)
        torso(fur, 40)
        for (dx, dy, r) in ((-60, 400, 22), (50, 330, 18), (-30, 280, 16), (70, 420, 14), (-80, 300, 12)):
            dr.ell(LX(dx, dy), Y(dy), S(r), S(r * 0.75), fur_d, nolin=True)
        for k in range(9):   # borde inferior de piel blanca (flecos)
            xx = -112 + k * 28
            dr.ell(LX(xx, 168), Y(168), S(20), S(22), wfur)
        for k in range(7):   # cuello de piel blanca
            a = math.pi + k * math.pi / 6
            dr.ell(LX(math.cos(a) * 95, 462 + math.sin(a) * -10), Y(462 + math.sin(a) * -10), S(34), S(28), wfur)
        dr.rrect(LX(-118, 252), Y(252), LX(118, 226), Y(226), S(10), TURQ)
        dr.line([(LX(10, 240), Y(240)), (LX(26, 196), Y(196))], TURQ_D, S(7))
        dr.poly([(LX(14, 200), Y(200)), (LX(40, 200), Y(200)), (LX(28, 150), Y(150))], (250, 246, 230))
        armc = fur
    elif traje == "corredor":   # piloto de carreras: overol rojo, franja central turquesa, cuello blanco, parche "N"
        red = (206, 40, 46)
        torso(red, 10)
        dr.rrect(LX(-26, 455), Y(455), LX(26, 205), Y(205), S(6), TURQ)
        dr.rrect(LX(-70, 478), Y(478), LX(70, 448), Y(448), S(12), (250, 250, 250))
        dr.rrect(LX(40, 420), Y(420), LX(100, 370), Y(370), S(8), (250, 250, 250))
        dr.text(LX(70, 395), Y(395), "N", S(40), (206, 40, 46))
        dr.rrect(LX(-100, 400), Y(400), LX(-44, 376), Y(376), S(4), (246, 200, 60))
        dr.rrect(LX(-116, 250), Y(250), LX(116, 220), Y(220), S(8), (30, 30, 40))
        armc = red
    elif traje == "barbero":   # barbero medieval: túnica verde bosque, delantal blanco con cintas turquesa, tijeras y peine en el bolsillo
        grn = (52, 110, 70); wt = (248, 246, 238)
        torso(grn, 20)
        dr.rrect(LX(-60, 474), Y(474), LX(60, 446), Y(446), S(12), (40, 86, 54))   # cuello redondo
        dr.poly([(LX(-84, 400), Y(400)), (LX(84, 400), Y(400)), (LX(100, 170), Y(170)), (LX(-100, 170), Y(170))], wt)   # delantal
        dr.rrect(LX(-118, 262), Y(262), LX(118, 236), Y(236), S(8), TURQ)   # cinta turquesa del delantal
        dr.poly([(LX(100, 250), Y(250)), (LX(150, 210), Y(210)), (LX(130, 196), Y(196)), (LX(96, 240), Y(240))], TURQ_D)
        dr.rrect(LX(-60, 360), Y(360), LX(0, 300), Y(300), S(6), (230, 228, 220))   # bolsillo
        dr.line([(LX(-44, 372), Y(372)), (LX(-30, 330), Y(330))], (170, 176, 190), S(7))   # tijeras
        dr.line([(LX(-20, 372), Y(372)), (LX(-34, 330), Y(330))], (170, 176, 190), S(7))
        dr.ell(LX(-46, 378), Y(378), S(9), S(9), TURQ); dr.ell(LX(-18, 378), Y(378), S(9), S(9), TURQ)
        dr.rrect(LX(10, 380), Y(380), LX(22, 320), Y(320), S(4), (60, 40, 30))   # peine
        armc = grn
    elif traje == "cavernicola":   # Edad de Piedra (dentista): túnica de piel de leopardo a un hombro, borde en zigzag, collar turquesa con muela
        leo = (232, 168, 70); spot = (120, 74, 36)
        torso(SKIN, 0)
        pts = [(LX(-60, 476), Y(476)), (LX(-10, 478), Y(478)), (LX(118, 330), Y(330)), (LX(120, 190), Y(190))]
        for k in range(8):
            xx = 120 - k * 32
            pts.append((LX(xx - 16, 158 if k % 2 == 0 else 190), Y(158 if k % 2 == 0 else 190)))
        pts += [(LX(-122, 180), Y(180)), (LX(-120, 400), Y(400))]
        dr.poly(pts, leo, shade=True)
        for (dx, dy, r) in ((-70, 380, 16), (40, 300, 18), (-30, 240, 14), (80, 220, 12), (-80, 260, 12), (10, 380, 13), (60, 360, 10)):
            dr.ell(LX(dx, dy), Y(dy), S(r), S(r * 0.8), spot, nolin=True)
        dr.line([(LX(-60, 470), Y(470)), (LX(110, 300), Y(300))], (200, 130, 50), S(6), nolin=True)
        for k in range(5):   # collar de cuentas turquesa con una muela blanca
            a = math.pi * (0.15 + 0.7 * k / 4)
            dr.ell(LX(math.cos(a) * 70, 470 - math.sin(a) * 40), Y(470 - math.sin(a) * 40), S(13), S(13), TURQ)
        dr.rrect(LX(-14, 432), Y(432), LX(14, 404), Y(404), S(6), (252, 250, 244))
        dr.rrect(LX(-118, 262), Y(262), LX(118, 238), Y(238), S(8), TURQ)   # cinturón turquesa
        armc = SKIN
    elif traje == "mesopotamico":   # Mesopotamia (operador de call center): túnica crema, chal ocre con flecos en diagonal, faldón de mechones, cinturón turquesa con roseta
        cr = (248, 238, 212); oc = (222, 142, 52); ocd = (176, 104, 34)
        torso(cr, 46)
        for r in range(2):   # mechones de lana (kaunakes)
            for k in range(7):
                xx = -112 + k * 32 + r * 8; yy = 226 - r * 38
                dr.poly([(LX(xx, yy), Y(yy)), (LX(xx + 30, yy), Y(yy)), (LX(xx + 15, yy - 48), Y(yy - 48))], cr if (k + r) % 2 else (228, 212, 178))
        dr.poly([(LX(-112, 470), Y(470)), (LX(-30, 478), Y(478)), (LX(114, 320), Y(320)), (LX(112, 262), Y(262)), (LX(-118, 400), Y(400))], oc)
        for k in range(7):   # flecos del chal
            u = k / 6; fx, fy = lerp(-112, 108, u), lerp(400, 266, u)
            dr.line([(LX(fx, fy), Y(fy)), (LX(fx - 6, fy - 30), Y(fy - 30))], ocd, S(9))
        dr.rrect(LX(-116, 262), Y(262), LX(116, 226), Y(226), S(8), TURQ)
        for k in range(8):
            a = k * math.pi / 4; dr.ell(LX(math.cos(a) * 20, 244 + math.sin(a) * 20), Y(244 + math.sin(a) * 20), S(10), S(10), (240, 196, 60))
        dr.ell(LX(0, 244), Y(244), S(13), S(13), (196, 52, 44))
        armc = SKIN
    elif traje == "griego":   # Antigua Grecia: quitón blanco con pliegues y greca azul, cinturón turquesa, manto ocre sobre un hombro
        wt = (250, 248, 240); fold = (222, 218, 206); ocre = (214, 150, 60)
        torso(wt, 36)
        for k in range(5):   # pliegues verticales
            xx = -80 + k * 40
            dr.line([(LX(xx, 420), Y(420)), (LX(xx * 1.15, 176), Y(176))], fold, S(6), nolin=True)
        for k in range(7):   # greca en el borde
            xx = -112 + k * 32
            dr.rrect(LX(xx, 190), Y(190), LX(xx + 22, 168), Y(168), S(2), (50, 80, 150))
        dr.rrect(LX(-116, 286), Y(286), LX(116, 256), Y(256), S(8), TURQ)   # cinturón turquesa
        dr.poly([(LX(-112, 476), Y(476)), (LX(-50, 478), Y(478)), (LX(110, 270), Y(270)), (LX(118, 200), Y(200)), (LX(60, 220), Y(220)), (LX(-118, 420), Y(420))], ocre)   # manto
        dr.line([(LX(-60, 440), Y(440)), (LX(80, 260), Y(260))], (180, 120, 40), S(6), nolin=True)
        dr.ell(LX(-80, 450), Y(450), S(20), S(20), TURQ); dr.ell(LX(-80, 450), Y(450), S(8), S(8), (180, 250, 255), nolin=True)   # broche
        armc = SKIN
    elif traje == "romano":   # repartidor en la Antigua Roma: túnica roja corta, cinturón turquesa con hebilla, bolsa de cuero cruzada
        rd = (196, 52, 44); rdd = (150, 36, 32)
        torso(rd, 40)
        for k in range(4): dr.line([(LX(-60 + k * 40, 250), Y(250)), (LX(-76 + k * 50, 170), Y(170))], rdd, S(6), nolin=True)
        dr.rrect(LX(-112, 176), Y(176), LX(112, 166), Y(166), S(3), (236, 186, 60), nolin=True)   # borde dorado
        dr.chord(LX(0, 480), Y(480), S(58), S(40), 0, 180, SKIN)   # escote
        dr.line([(LX(-96, 450), Y(450)), (LX(96, 240), Y(240))], (120, 80, 46), S(16))   # correa de la bolsa
        dr.rrect(LX(-118, 290), Y(290), LX(118, 256), Y(256), S(8), TURQ)   # cinturón turquesa
        dr.rrect(LX(-20, 296), Y(296), LX(20, 250), Y(250), S(6), (236, 186, 60))
        dr.rrect(LX(70, 260), Y(260), LX(150, 180), Y(180), S(10), (150, 100, 56))   # bolsa
        dr.rrect(LX(70, 260), Y(260), LX(150, 226), Y(226), S(8), (120, 80, 46))
        armc = SKIN
    elif traje == "egipcio":   # Antiguo Egipto: pecho descubierto, collar ancho (usekh) turquesa y oro, faldón blanco (shendyt) con cinturón dorado
        torso(SKIN, 30)
        wt = (250, 248, 238); fold = (222, 216, 200); oro = (236, 186, 60)
        dr.poly([(LX(-120, 300), Y(300)), (LX(120, 300), Y(300)), (LX(140, 170), Y(170)), (LX(-140, 170), Y(170))], wt)   # faldón
        for k in range(6): dr.line([(LX(-60 + k * 26, 290), Y(290)), (LX(-90 + k * 40, 176), Y(176))], fold, S(5), nolin=True)
        dr.poly([(LX(-20, 296), Y(296)), (LX(30, 296), Y(296)), (LX(10, 176), Y(176)), (LX(-30, 180), Y(180))], oro)   # delantal frontal dorado
        dr.rrect(LX(-122, 312), Y(312), LX(122, 284), Y(284), S(8), oro)   # cinturón
        for k, col in enumerate((oro, TURQ, (40, 70, 150), TURQ)):   # collar usekh en bandas
            r = 150 - k * 26
            dr.chord(LX(0, 480), Y(480), S(r), S(r * 1.0), 0, 180, col)
        dr.chord(LX(0, 480), Y(480), S(60), S(60), 0, 180, SKIN)
        armc = SKIN
    elif traje == "gamer":   # héroe de videojuego: túnica naranja con hombreras, cinturón turquesa con hebilla de estrella, audífonos turquesa
        org = (238, 118, 40); org_d = (196, 86, 28)
        torso(org, 14)
        dr.rrect(LX(-62, 476), Y(476), LX(62, 446), Y(446), S(12), org_d)   # cuello
        for sx in (-1, 1): dr.ell(LX(sx * 96, 430), Y(430), S(46), S(34), (120, 126, 150))   # hombreras metálicas
        dr.poly([(LX(-24, 420), Y(420)), (LX(24, 420), Y(420)), (LX(36, 380), Y(380)), (LX(0, 350), Y(350)), (LX(-36, 380), Y(380))], (255, 214, 40))   # emblema
        dr.rrect(LX(-118, 290), Y(290), LX(118, 254), Y(254), S(8), TURQ)   # cinturón turquesa
        dr.rrect(LX(-22, 296), Y(296), LX(22, 248), Y(248), S(6), (255, 214, 40))   # hebilla
        for k in range(4):   # faldón con picos
            xx = -110 + k * 55
            dr.poly([(LX(xx, 254), Y(254)), (LX(xx + 55, 254), Y(254)), (LX(xx + 27, 196), Y(196))], org_d)
        armc = org
    elif traje == "polar":   # explorador polar: parka roja acolchada con borde de piel blanca, cierre y bufanda turquesa
        red = (214, 54, 50); red_d = (170, 38, 38); wfur = (246, 244, 238)
        torso(red, 34)
        for k in range(3): dr.line([(LX(-112, 400 - k * 70), Y(400 - k * 70)), (LX(112, 400 - k * 70), Y(400 - k * 70))], red_d, S(6), nolin=True)   # acolchado
        dr.rrect(LX(-6, 440), Y(440), LX(6, 186), Y(186), S(3), TURQ_D)   # cierre turquesa
        for k in range(9):   # borde inferior de piel blanca
            dr.ell(LX(-112 + k * 28, 176), Y(176), S(20), S(18), wfur)
        dr.rrect(LX(-92, 486), Y(486), LX(92, 436), Y(436), S(24), TURQ)   # bufanda turquesa
        for k in range(4): dr.line([(LX(-70 + k * 46, 484), Y(484)), (LX(-70 + k * 46, 438), Y(438))], TURQ_D, S(5), nolin=True)
        dr.poly([(LX(40, 446), Y(446)), (LX(80, 446), Y(446)), (LX(96, 310), Y(310)), (LX(56, 316), Y(316))], TURQ)   # punta de la bufanda
        dr.rrect(LX(60, 330), Y(330), LX(100, 310), Y(310), S(3), TURQ_D, nolin=True)
        armc = red
    elif traje == "botones":   # botones de barco de lujo (1912): chaqueta roja corta, dos filas de botones dorados, cuello y fajín turquesa
        red = (204, 38, 46); gold = (246, 200, 60)
        torso(red)
        dr.rrect(LX(-64, 484), Y(484), LX(64, 450), Y(450), S(12), TURQ)   # cuello alto turquesa
        for sx in (-1, 1):
            dr.line([(LX(sx * 44, 436), Y(436)), (LX(sx * 26, 262), Y(262))], gold, S(6), nolin=True)
            for k in range(4): dr.ell(LX(sx * (58 - k * 5), 420 - k * 46), Y(420 - k * 46), S(12), S(12), gold)
            dr.rrect(LX(sx * 100 - 26, 468), Y(468), LX(sx * 100 + 26, 446), Y(446), S(6), gold)   # charreteras
        dr.rrect(LX(-114, 250), Y(250), LX(114, 208), Y(208), S(8), TURQ)   # fajín turquesa
        dr.rrect(LX(-18, 254), Y(254), LX(18, 204), Y(204), S(5), gold)
        armc = red
    elif traje == "naufrago":   # náufrago: camiseta blanca rota y sin mangas, parches, cinturón de cuerda turquesa
        wt = (246, 242, 228); sucia = (214, 204, 176)
        torso(wt, 10)
        for k in range(8):   # borde de abajo rasgado en picos
            xx = -112 + k * 28
            dr.poly([(LX(xx, 214), Y(214)), (LX(xx + 28, 214), Y(214)), (LX(xx + 14, 176 + (k % 3) * 8), Y(176 + (k % 3) * 8))], wt)
        for (dx, dy, r) in ((-56, 380, 22), (60, 300, 18), (-20, 250, 14)):   # manchas de arena
            dr.ell(LX(dx, dy), Y(dy), S(r), S(r * 0.7), sucia, nolin=True)
        dr.poly([(LX(30, 420), Y(420)), (LX(60, 410), Y(410)), (LX(44, 380), Y(380))], (200, 150, 120))   # roto (se ve la piel)
        dr.rrect(LX(-118, 262), Y(262), LX(118, 238), Y(238), S(10), TURQ)   # cinturón de cuerda turquesa
        for k in range(8): dr.line([(LX(-110 + k * 30, 262), Y(262)), (LX(-96 + k * 30, 238), Y(238))], TURQ_D, S(4), nolin=True)
        dr.ell(LX(40, 250), Y(250), S(20), S(16), TURQ_D)   # nudo
        dr.line([(LX(46, 244), Y(244)), (LX(60, 186), Y(186))], TURQ, S(9)); dr.line([(LX(36, 244), Y(244)), (LX(30, 190), Y(190))], TURQ, S(9))
        armc = SKIN
    else:
        torso((250, 246, 236))
        for k in range(5):
            yy = 440 - k * 48
            dr.rrect(LX(-104, yy), Y(yy), LX(104, yy - 20), Y(yy - 20), S(4), (40, 60, 120))
        dr.rrect(LX(-114, 285), Y(285), LX(114, 240), Y(240), S(10), TURQ)
        dr.poly([(LX(70, 270), Y(270)), (LX(120, 270), Y(270)), (LX(105, 200), Y(200)), (LX(80, 210), Y(210))], TURQ_D)
        armc = (250, 246, 236)
    # brazos (hombro redondo → codo → mano de 4 dedos)
    hands = []
    for sx, a, eb in ((-1, arms[0], elbows[0]), (1, arms[1], elbows[1])):
        shx, shy = LX(sx * 96 * AN, 428), Y(428)
        a1 = math.radians(a); a2 = math.radians(a + eb)
        ex, ey = shx + sx * math.sin(a1) * S(100), shy + math.cos(a1) * S(100) * sq
        hx, hy = ex + sx * math.sin(a2) * S(92), ey + math.cos(a2) * S(92) * sq
        limb((shx, shy), (ex, ey), S(54), S(44), armc); limb((ex, ey), (hx, hy), S(44), S(38), armc)
        ux, uy = math.sin(a2) * sx, math.cos(a2)   # dirección del antebrazo
        nx, ny = -uy, ux
        cuff = TURQ_D if traje == "sudadera" else tuple(int(c * 0.82) for c in armc)
        dr.ell(hx - ux * S(4), hy - uy * S(4), S(23), S(23), cuff)
        px_, py_ = hx + ux * S(22), hy + uy * S(22)
        dr.ell(px_, py_, S(25), S(25), SKIN)   # palma
        for k, off in enumerate((-15, 0, 15)):   # tres dedos gorditos
            f0 = (px_ + nx * S(off), py_ + ny * S(off))
            ln = S(30 if k == 1 else 26)
            limb(f0, (f0[0] + ux * ln + nx * S(off) * 0.25, f0[1] + uy * ln + ny * S(off) * 0.25), S(15), S(13), SKIN)
        th = sx   # pulgar hacia adentro
        limb((px_ - nx * S(18) * th, py_ - ny * S(18) * th), (px_ - nx * S(34) * th - ux * S(4), py_ - ny * S(34) * th - uy * S(4)), S(15), S(13), SKIN)
        hands.append((hx, hy))
    # cabeza (v3: un poco más chica → proporción de ~2,6 cabezas)
    HS = C["HS"]; SH = lambda v: v * s * HS
    hx, hy, R = LX(0, 470 + 168 * HS), Y(470 + 168 * HS), SH(190)
    face = (196, 222, 150) if sick else SKIN
    if traje == "astronauta": dr.ell(hx, hy - SH(10), R * 1.32 * st, R * 1.32 * sq, (176, 218, 240))   # vidrio del casco (atrás)
    FD = tuple(int(c * 0.86) for c in face)
    dr.rrect(hx - SH(42), hy + SH(120), hx + SH(42), hy + SH(215), SH(20), FD)   # cuello
    dr.ell(hx, hy - SH(40) * sq, R * 1.08 * st, R * 0.95 * sq, (44, 26, 20))   # pelo de atrás (más oscuro): da volumen
    for sx in (-1, 1):
        dr.ell(hx + sx * R, hy + SH(25), SH(36), SH(48), face)
        dr.ell(hx + sx * R * 1.02, hy + SH(28), SH(18), SH(26), FD, nolin=True)   # oreja (interior)
    dr.ell(hx, hy, R * st, R * sq, face, shade=True)
    dr.ell(hx, hy + R * 0.2 * sq, R * 1.04 * st, R * 0.82 * sq, face)   # cachetes llenos / mandíbula suave
    HL = (104, 66, 46)
    for k in range(9):   # mechones de pelo (casco con volumen)
        a = math.pi * 0.97 + k * math.pi * 1.06 / 8
        px, py = hx + math.cos(a) * R * 0.84, hy + math.sin(a) * R * 0.88 * sq - SH(16)
        dr.ell(px, py, SH(60), SH(54), HAIR)
    dr.ell(hx, hy - SH(148) * sq, SH(140), SH(64), HAIR)
    for dx in (-84, 0, 84):   # flequillo: tres rizos sobre la frente
        dr.ell(hx + SH(dx), hy - SH(126) * sq, SH(56), SH(38), HAIR)
    dr.poly([(hx - SH(110), hy - SH(190)), (hx - SH(40), hy - SH(212)), (hx - SH(60), hy - SH(196)), (hx - SH(120), hy - SH(176))], HL, nolin=True)   # brillo del pelo
    dr.ell(hx + SH(40), hy - SH(203), SH(34), SH(9), HL, nolin=True)
    if blink is None: blink = (t % 3.3) < 0.12
    hx0 = hx; hx = hx + look[0] * SH(16)   # la cara gira un poco hacia donde mira (sensación de 3/4)
    for k, ex in enumerate((-64, 64)):
        cx, cy = hx + SH(ex), hy + SH(24)
        if expr == "happy_eyes" or (blink and expr != "shock"):
            dr.chord(cx, cy + SH(10), SH(36), SH(26), 180, 360, (24, 18, 26)) if expr == "happy_eyes" else dr.rrect(cx - SH(34), cy - SH(4), cx + SH(34), cy + SH(6), SH(4), (24, 18, 26))
            if expr == "happy_eyes": dr.chord(cx, cy + SH(16), SH(30), SH(20), 180, 360, face)
            continue
        big = 1.18 if expr == "shock" else 1.0
        if hasattr(dr, "cam") and dr.cam.s(R) < 85:   # muy lejos: ojos de punto
            dr.ell(cx + look[0] * SH(8), cy + look[1] * SH(8), SH(26) * big, SH(32) * big, (24, 18, 26))
            dr.ell(cx - SH(8), cy - SH(10), SH(10), SH(10), (255, 255, 255), nolin=True)
            continue
        dr.ell(cx, cy, SH(40) * big, SH(50) * big, (255, 255, 255))
        ir = SH(24) if expr == "shock" else SH(31)
        px, py = cx + look[0] * SH(13), cy + look[1] * SH(14) + SH(4)
        lod = dr.cam.s(R) >= 200 if hasattr(dr, "cam") else True   # nivel de detalle: ojos completos solo si la cara se ve grande
        if not lod:   # versión simple (legible de lejos): blanco + pupila grande + brillo
            dr.ell(px, py, ir * 0.85, ir * 0.97, (110, 66, 36))
            dr.ell(px, py, ir * 0.5, ir * 0.58, (24, 18, 26), nolin=True)
            dr.ell(px - ir * 0.32, py - ir * 0.38, ir * 0.3, ir * 0.3, (255, 255, 255), nolin=True)
            if expr == "smug": dr.chord(cx, cy, SH(42), SH(52), 180, 360, face)
        else:
            dr.ell(px, py, ir, ir * 1.12, (150, 94, 50))                    # iris café
            dr.ell(px, py + ir * 0.35, ir * 0.8, ir * 0.55, (196, 132, 70), nolin=True)   # luz baja del iris
            dr.ell(px, py, ir * 0.5, ir * 0.56, (20, 14, 18))                # pupila
            dr.ell(px - ir * 0.38, py - ir * 0.45, ir * 0.32, ir * 0.32, (255, 255, 255), nolin=True)
            dr.ell(px + ir * 0.35, py + ir * 0.38, ir * 0.14, ir * 0.14, (255, 255, 255), nolin=True)
            # párpado superior grueso (línea de pestañas) con colita hacia afuera
            out = -1 if ex < 0 else 1
            lid = SH({"smug": 22}.get(expr, 0))
            rx_, ry_ = SH(40) * big, SH(50) * big
            inner = [(cx + rx_ * math.cos(math.radians(u)), cy + ry_ * math.sin(math.radians(u)) + lid * 0.5) for u in range(210, 331, 15)]
            outer = [(cx + (rx_ + SH(6)) * math.cos(math.radians(u)), cy + (ry_ + SH(8)) * math.sin(math.radians(u)) + lid * 0.5) for u in range(330, 209, -15)]
            if out > 0: inner.append((cx + rx_ + SH(20), cy - SH(30) * big))
            else: inner.insert(0, (cx - rx_ - SH(20), cy - SH(30) * big))
            dr.poly(inner + outer, (30, 20, 24))
            if lid > 0:
                ly_ = cy - SH(14) + lid
                top = [(cx + (rx_ + SH(12)) * math.cos(math.radians(u)), min(ly_, cy + (ry_ + SH(12)) * math.sin(math.radians(u)))) for u in range(180, 361, 12)]
                dr.poly(top, face, nolin=True)
                dr.line([(cx - SH(48), cy - SH(14) + lid), (cx + SH(48), cy - SH(14) + lid)], (30, 20, 24), SH(9))
        # cejas con forma (gruesas en el centro)
        by = cy - SH(70) * big + (SH(12) if expr == "angry" else 0)
        tilt = {"angry": 22, "nervous": -18, "worried": -20, "shock": -6, "smug": 10}.get(expr, -6) * (1 if ex < 0 else -1)
        lift = SH(14) if expr == "shock" else 0
        x0, x1 = cx - SH(40), cx + SH(40)
        y0, y1 = by + SH(tilt) * 0.5 - lift, by - SH(tilt) * 0.5 - lift
        dr.poly([(x0, y0 + SH(6)), ((x0 + x1) / 2, (y0 + y1) / 2 - SH(14)), (x1, y1 + SH(6)), ((x0 + x1) / 2, (y0 + y1) / 2 + SH(8))], HAIR)
    for ex in (-96, 96): dr.ell(hx + SH(ex), hy + SH(84), SH(28), SH(16), (246, 150, 140) if not sick else (170, 200, 130), nolin=True)
    if not hasattr(dr, "cam") or dr.cam.s(R) >= 85: dr.ell(hx + SH(4), hy + SH(60), SH(20), SH(15), FD)   # nariz
    dr.ell(hx - SH(3), hy + SH(55), SH(7), SH(5), (255, 230, 205), nolin=True)
    # boca
    mo = clamp(mouth)
    if mo > 0.06 or expr == "shock":
        mo = max(mo, 0.6 if expr == "shock" else 0)
        mw, mh = SH(50 - 12 * (expr == "shock")), SH(14 + 36 * mo)
        dr.ell(hx, hy + SH(110), mw, mh, (100, 24, 36))
        if mh > SH(18): dr.chord(hx, hy + SH(110) - mh + SH(6), mw * 0.82, SH(14), 0, 180, (252, 250, 244))   # dientes de arriba
        dr.ell(hx, hy + SH(110) + mh * 0.55, mw * 0.55, mh * 0.35 + SH(3), (234, 104, 118), nolin=True)
    elif expr in ("nervous", "worried"):
        pts = [(hx + SH(-50 + k * 20), hy + SH(110 + (8 if k % 2 else -4))) for k in range(6)]
        dr.line(pts, (120, 30, 40), SH(9))
    elif expr == "smug":
        dr.line([(hx - SH(40), hy + SH(112)), (hx + SH(10), hy + SH(115)), (hx + SH(48), hy + SH(98))], (120, 30, 40), SH(10))
    elif expr == "angry":   # dientes apretados
        dr.rrect(hx - SH(52), hy + SH(92), hx + SH(52), hy + SH(132), SH(14), (252, 250, 244))
        dr.line([(hx - SH(46), hy + SH(112)), (hx + SH(46), hy + SH(112))], (100, 24, 36), SH(5))
        for dx in (-18, 18): dr.line([(hx + SH(dx), hy + SH(96)), (hx + SH(dx), hy + SH(128))], (100, 24, 36), SH(4))
    else:
        dr.chord(hx, hy + SH(86), SH(50), SH(46), 0, 180, (100, 24, 36))
        dr.chord(hx, hy + SH(86), SH(40), SH(13), 0, 180, (252, 250, 244))   # dientes
        dr.ell(hx, hy + SH(118), SH(26), SH(10), (234, 104, 118), nolin=True)   # lengua
        for sx in (-1, 1): dr.line([(hx + sx * SH(48), hy + SH(84)), (hx + sx * SH(58), hy + SH(76))], (100, 24, 36), SH(6))
    hx = hx0
    if sweat:
        k = (t * 1.2) % 1
        dr.ell(hx + SH(170), hy - SH(40) + SH(60) * k, SH(14), SH(20), (140, 210, 255))
    # sombrero pirata
    if traje == "pirata":
        dr.poly([(hx - SH(270), hy - SH(105)), (hx, hy - SH(330)), (hx + SH(270), hy - SH(105)), (hx, hy - SH(165))], (30, 26, 30))
        dr.ell(hx, hy - SH(232), SH(28), SH(28), TURQ)
        dr.ell(hx, hy - SH(232), SH(12), SH(12), (255, 255, 255))
    if traje == "heladero":   # gorro de papel blanco con franja turquesa
        dr.poly([(hx - SH(175), hy - SH(140)), (hx + SH(175), hy - SH(140)), (hx + SH(135), hy - SH(275)), (hx - SH(135), hy - SH(275))], (252, 252, 248))
        dr.rrect(hx - SH(166), hy - SH(195), hx + SH(166), hy - SH(165), SH(4), TURQ)
    if traje == "ingeniero":   # casco de obra amarillo con franja turquesa
        dr.chord(hx, hy - SH(95), SH(185), SH(165), 180, 360, (250, 200, 40))
        dr.rrect(hx - SH(235), hy - SH(105), hx + SH(235), hy - SH(80), SH(10), (232, 176, 30))
        dr.rrect(hx - SH(24), hy - SH(258), hx + SH(24), hy - SH(100), SH(10), TURQ)
    if traje == "vikingo":   # casco con cuernos (el mito) y franja turquesa
        for sx in (-1, 1):
            dr.poly([(hx + sx * SH(140), hy - SH(150)), (hx + sx * SH(250), hy - SH(250)), (hx + sx * SH(270), hy - SH(380)), (hx + sx * SH(220), hy - SH(260)), (hx + sx * SH(120), hy - SH(205))], (246, 236, 210), shade=sx > 0)
        dr.chord(hx, hy - SH(95), SH(182), SH(170), 180, 360, (150, 156, 170))
        dr.rrect(hx - SH(190), hy - SH(110), hx + SH(190), hy - SH(82), SH(8), TURQ)
        dr.rrect(hx - SH(14), hy - SH(262), hx + SH(14), hy - SH(100), SH(6), (120, 126, 140))
    if traje == "vikingo_real":   # casco redondo SIN cuernos (como los reales), franja turquesa y protector de nariz
        dr.chord(hx, hy - SH(95), SH(184), SH(172), 180, 360, (150, 156, 170))
        dr.rrect(hx - SH(192), hy - SH(110), hx + SH(192), hy - SH(80), SH(8), TURQ)
        dr.rrect(hx - SH(14), hy - SH(262), hx + SH(14), hy - SH(100), SH(6), (120, 126, 140))
        dr.rrect(hx - SH(13), hy - SH(96), hx + SH(13), hy + SH(10), SH(6), (120, 126, 140))
    if traje == "vikingo_coach":   # cinta deportiva turquesa
        dr.rrect(hx - SH(186), hy - SH(150), hx + SH(186), hy - SH(110), SH(14), TURQ)
        dr.poly([(hx + SH(170), hy - SH(140)), (hx + SH(250), hy - SH(170)), (hx + SH(240), hy - SH(100))], TURQ_D)
    if traje == "piloto":   # gorro de cuero de aviador con orejeras, gafas en la frente con correa turquesa
        cap = (176, 116, 64)
        for sx in (-1, 1): dr.rrect(hx + sx * SH(200) - SH(26), hy - SH(110), hx + sx * SH(200) + SH(26), hy + SH(40), SH(22), cap)
        dr.chord(hx, hy - SH(82), SH(200), SH(180), 180, 360, cap)
        dr.rrect(hx - SH(206), hy - SH(132), hx + SH(206), hy - SH(100), SH(10), TURQ)
        for sx in (-1, 1):
            dr.ell(hx + sx * SH(70), hy - SH(150), SH(60), SH(46), (70, 66, 72))
            dr.ell(hx + sx * SH(70), hy - SH(150), SH(44), SH(32), (170, 220, 240))
            dr.ell(hx + sx * SH(56), hy - SH(160), SH(12), SH(9), (255, 255, 255), nolin=True)
    if traje == "marinero":   # gorra blanca de capitán, visera negra, banda turquesa y ancla dorada
        dr.ell(hx, hy - SH(205), SH(225), SH(80), (252, 252, 250), shade=True)
        dr.rrect(hx - SH(175), hy - SH(205), hx + SH(175), hy - SH(120), SH(20), (252, 252, 250))
        dr.rrect(hx - SH(178), hy - SH(160), hx + SH(178), hy - SH(120), SH(8), TURQ)
        dr.chord(hx, hy - SH(118), SH(190), SH(55), 0, 180, (24, 24, 34))
        ax, ay = hx, hy - SH(190)
        dr.line([(ax, ay - SH(30)), (ax, ay + SH(26))], (246, 200, 60), SH(9))
        dr.line([(ax - SH(26), ay + SH(8)), (ax, ay + SH(30)), (ax + SH(26), ay + SH(8))], (246, 200, 60), SH(8))
        dr.line([(ax - SH(18), ay - SH(14)), (ax + SH(18), ay - SH(14))], (246, 200, 60), SH(7))
    if traje == "botones":   # gorrito redondo de botones rojo con banda turquesa, botón dorado y barbijo
        ox = hx + SH(26)
        dr.poly([(ox - SH(128), hy - SH(168)), (ox + SH(128), hy - SH(168)), (ox + SH(112), hy - SH(290)), (ox - SH(112), hy - SH(290))], (204, 38, 46))
        dr.ell(ox, hy - SH(290), SH(112), SH(26), (230, 70, 74))
        dr.rrect(ox - SH(132), hy - SH(198), ox + SH(132), hy - SH(158), SH(10), TURQ)
        dr.ell(ox, hy - SH(240), SH(20), SH(20), (246, 200, 60))
        dr.ell(ox, hy - SH(294), SH(16), SH(11), (246, 200, 60))
    if traje == "explorador":   # salacot (casco de safari) beige con banda turquesa
        dr.ell(hx, hy - SH(128), SH(250), SH(52), (226, 204, 150), shade=True)
        dr.chord(hx, hy - SH(128), SH(178), SH(170), 180, 360, (236, 216, 164))
        dr.rrect(hx - SH(180), hy - SH(178), hx + SH(180), hy - SH(140), SH(8), TURQ)
        dr.ell(hx, hy - SH(298), SH(20), SH(12), (200, 176, 120))
    if traje == "obrero":   # casco blanco abombado de ala completa (como los de la represa Hoover) con banda turquesa
        dr.ell(hx, hy - SH(105), SH(250), SH(46), (236, 236, 228), shade=True)
        dr.chord(hx, hy - SH(105), SH(182), SH(175), 180, 360, (246, 246, 240))
        dr.rrect(hx - SH(180), hy - SH(150), hx + SH(180), hy - SH(112), SH(8), TURQ)
        dr.line([(hx, hy - SH(276)), (hx, hy - SH(155))], (220, 220, 212), SH(14))
    if traje == "maquinista":   # gorra de maquinista de rayas azul/blanco con visera y botón turquesa
        dr.chord(hx, hy - SH(110), SH(196), SH(150), 180, 360, (236, 238, 244))
        for k in range(-3, 4):
            xx = k * 52
            dr.line([(hx + SH(xx), hy - SH(114)), (hx + SH(xx), hy - SH(110) - SH(150) * math.sqrt(max(0.0, 1 - (xx / 196) ** 2)) + SH(10))], (70, 100, 160), SH(14), nolin=True)
        dr.rrect(hx - SH(200), hy - SH(132), hx + SH(200), hy - SH(96), SH(10), (60, 86, 140))
        dr.chord(hx, hy - SH(98), SH(210), SH(54), 0, 180, (40, 52, 84))
        dr.ell(hx, hy - SH(262), SH(24), SH(18), TURQ)
    if traje == "vaquero":   # sombrero vaquero marrón con banda turquesa
        dr.poly([(hx - SH(300), hy - SH(150)), (hx - SH(250), hy - SH(105)), (hx, hy - SH(95)), (hx + SH(250), hy - SH(105)), (hx + SH(300), hy - SH(150)), (hx + SH(200), hy - SH(135)), (hx - SH(200), hy - SH(135))], (150, 96, 50), shade=True)
        dr.poly([(hx - SH(160), hy - SH(130)), (hx - SH(140), hy - SH(300)), (hx - SH(50), hy - SH(330)), (hx, hy - SH(295)), (hx + SH(50), hy - SH(330)), (hx + SH(140), hy - SH(300)), (hx + SH(160), hy - SH(130))], (172, 112, 60))
        dr.rrect(hx - SH(160), hy - SH(185), hx + SH(160), hy - SH(145), SH(8), TURQ)
    if traje == "azteca":   # cinta de tela roja con placa de turquesa y penacho de plumas verdes (quetzal)
        for k, ang in enumerate((-40, -22, -8, 8, 22, 40)):
            a = math.radians(ang - 90); L = SH(250 if abs(ang) < 15 else 210)
            bx, by = hx + math.cos(a) * SH(60), hy - SH(150)
            col = (40, 160, 90) if k % 2 == 0 else (60, 190, 120)
            dr.poly([(bx - SH(22), by), (bx + math.cos(a) * L - SH(10), by + math.sin(a) * L), (bx + math.cos(a) * L * 1.05, by + math.sin(a) * L * 1.05), (bx + SH(22), by)], col)
            dr.ell(bx + math.cos(a) * L * 0.9, by + math.sin(a) * L * 0.9, SH(16), SH(16), TURQ, nolin=True)
        dr.rrect(hx - SH(192), hy - SH(158), hx + SH(192), hy - SH(116), SH(12), (196, 52, 44))
        dr.rrect(hx - SH(40), hy - SH(176), hx + SH(40), hy - SH(100), SH(12), TURQ)
        dr.ell(hx, hy - SH(138), SH(16), SH(16), (180, 250, 255), nolin=True)
    if traje == "samurai":   # moño chonmage + hachimaki (cinta) turquesa con nudo y puntas
        dr.rrect(hx - SH(34), hy - SH(250), hx + SH(34), hy - SH(170), SH(20), HAIR)
        dr.rrect(hx - SH(60), hy - SH(262), hx + SH(60), hy - SH(228), SH(16), HAIR)
        dr.rrect(hx - SH(196), hy - SH(132), hx + SH(196), hy - SH(92), SH(14), TURQ)
        dr.ell(hx - SH(150), hy - SH(112), SH(26), SH(24), TURQ_D)
        fl = math.sin(t * 6) * SH(14)
        dr.poly([(hx - SH(160), hy - SH(118)), (hx - SH(290), hy - SH(80) + fl), (hx - SH(280), hy - SH(50) + fl), (hx - SH(150), hy - SH(100))], TURQ)
        dr.poly([(hx - SH(160), hy - SH(108)), (hx - SH(260), hy - SH(20) - fl), (hx - SH(236), hy - SH(4) - fl), (hx - SH(146), hy - SH(96))], TURQ)
    if traje == "naufrago":   # pañuelo turquesa amarrado en la frente (bandana de náufrago) con puntas al viento
        dr.chord(hx, hy - SH(70), SH(200), SH(150), 180, 360, TURQ)
        for k in range(5): dr.ell(hx - SH(120) + k * SH(60), hy - SH(150) + abs(k - 2) * SH(18), SH(10), SH(10), (250, 250, 250), nolin=True)
        dr.ell(hx + SH(190), hy - SH(90), SH(28), SH(26), TURQ_D)
        fl = math.sin(t * 6) * SH(16)
        dr.poly([(hx + SH(196), hy - SH(96)), (hx + SH(320), hy - SH(60) + fl), (hx + SH(306), hy - SH(30) + fl), (hx + SH(190), hy - SH(80))], TURQ)
        dr.poly([(hx + SH(196), hy - SH(86)), (hx + SH(290), hy + SH(10) - fl), (hx + SH(262), hy + SH(24) - fl), (hx + SH(182), hy - SH(76))], TURQ)
    if traje == "polar":   # gorro de lana turquesa con rayas blancas, borde doblado y pompón
        dr.chord(hx, hy - SH(80), SH(200), SH(200), 180, 360, TURQ)
        dr.rrect(hx - SH(160), hy - SH(232), hx + SH(160), hy - SH(206), SH(8), (250, 250, 250), nolin=True)
        dr.rrect(hx - SH(212), hy - SH(130), hx + SH(212), hy - SH(66), SH(30), TURQ_D)
        dr.ell(hx, hy - SH(292), SH(52), SH(48), (250, 250, 250))
    if traje == "pieles":   # gorro de piel con orejeras, borde de piel blanca y cuenta turquesa
        fur = (176, 128, 84)
        for sx in (-1, 1): dr.rrect(hx + sx * SH(196) - SH(30), hy - SH(100), hx + sx * SH(196) + SH(30), hy + SH(50), SH(26), fur)
        dr.chord(hx, hy - SH(90), SH(196), SH(185), 180, 360, fur)
        dr.ell(hx - SH(60), hy - SH(200), SH(26), SH(18), (140, 98, 62), nolin=True)
        for k in range(9):
            xx = -200 + k * 50
            dr.ell(hx + SH(xx), hy - SH(105), SH(34), SH(30), (244, 240, 232))
        dr.ell(hx, hy - SH(282), SH(44), SH(40), (244, 240, 232))
        dr.ell(hx + SH(80), hy - SH(150), SH(18), SH(18), TURQ)
    if traje == "corredor":   # casco abierto rojo con franja turquesa y visera oscura levantada, orejeras
        hel = (214, 44, 50)
        for sx in (-1, 1): dr.rrect(hx + sx * SH(198) - SH(30), hy - SH(120), hx + sx * SH(198) + SH(30), hy + SH(70), SH(26), hel)
        dr.chord(hx, hy - SH(70), SH(214), SH(205), 180, 360, hel)
        dr.rrect(hx - SH(30), hy - SH(272), hx + SH(30), hy - SH(80), SH(10), TURQ)
        dr.rrect(hx - SH(200), hy - SH(150), hx + SH(200), hy - SH(96), SH(22), (40, 46, 70))
        dr.line([(hx - SH(150), hy - SH(136)), (hx - SH(60), hy - SH(136))], (150, 170, 220), SH(8), nolin=True)
    if traje == "barbero":   # bonete medieval rojo vino (gorro plano y blando) con pluma turquesa
        wine = (150, 40, 56)
        dr.ell(hx + SH(20), hy - SH(170), SH(220), SH(70), wine, shade=True)
        dr.rrect(hx - SH(180), hy - SH(170), hx + SH(180), hy - SH(118), SH(20), (120, 30, 44))
        fl = math.sin(t * 4) * SH(10)
        dr.poly([(hx + SH(120), hy - SH(190)), (hx + SH(300), hy - SH(330) + fl), (hx + SH(320), hy - SH(300) + fl), (hx + SH(150), hy - SH(170))], TURQ)
        dr.line([(hx + SH(130), hy - SH(182)), (hx + SH(300), hy - SH(316) + fl)], TURQ_D, SH(5), nolin=True)
    if traje == "mesopotamico":   # cinta dorada con roseta + diadema de operador turquesa con micrófono (anacronismo a propósito)
        dr.rrect(hx - SH(192), hy - SH(140), hx + SH(192), hy - SH(104), SH(12), (236, 186, 60))
        for k in range(8):
            a = k * math.pi / 4; dr.ell(hx + SH(70) + math.cos(a) * SH(24), hy - SH(122) + math.sin(a) * SH(24), SH(12), SH(12), (250, 246, 230))
        dr.ell(hx + SH(70), hy - SH(122), SH(15), SH(15), (196, 52, 44))
        pts = [(hx + math.cos(math.radians(a)) * SH(212), hy + math.sin(math.radians(a)) * SH(226)) for a in range(186, 355, 8)]
        dr.line(pts, TURQ_D, SH(24))
        for sx in (-1, 1):
            dr.ell(hx + sx * SH(200), hy + SH(16), SH(44), SH(64), TURQ)
            dr.ell(hx + sx * SH(206), hy + SH(16), SH(20), SH(34), (40, 44, 60), nolin=True)
        dr.line([(hx - SH(196), hy + SH(66)), (hx - SH(146), hy + SH(152)), (hx - SH(80), hy + SH(168))], (40, 44, 60), SH(11))
        dr.ell(hx - SH(74), hy + SH(168), SH(22), SH(17), TURQ)
    if traje == "gamer":   # audífonos de gamer turquesa con micrófono
        dr.chord(hx, hy - SH(20), SH(212), SH(212), 190, 350, (40, 44, 60))
        dr.chord(hx, hy - SH(20), SH(200), SH(200), 192, 348, TURQ_D)
        for sx in (-1, 1):
            dr.ell(hx + sx * SH(196), hy + SH(10), SH(52), SH(74), TURQ)
            dr.ell(hx + sx * SH(204), hy + SH(10), SH(24), SH(40), (40, 44, 60), nolin=True)
        dr.line([(hx - SH(196), hy + SH(60)), (hx - SH(140), hy + SH(150)), (hx - SH(70), hy + SH(165))], (40, 44, 60), SH(12))
        dr.ell(hx - SH(66), hy + SH(165), SH(20), SH(16), (255, 214, 40))
    if traje == "egipcio":   # cinta dorada con escarabajo turquesa en la frente
        pts = [(hx + math.cos(math.radians(a)) * SH(192), hy - SH(40) + math.sin(math.radians(a)) * SH(110)) for a in range(195, 346, 10)]
        dr.line(pts, (236, 186, 60), SH(30))
        dr.ell(hx, hy - SH(150), SH(36), SH(28), TURQ); dr.ell(hx, hy - SH(150), SH(13), SH(10), (180, 250, 255), nolin=True)
    if traje == "romano":   # gorra de repartidor turquesa con visera y una "N" (anacronismo a propósito)
        dr.chord(hx, hy - SH(60), SH(200), SH(170), 180, 360, TURQ)
        dr.rrect(hx - SH(196), hy - SH(78), hx + SH(196), hy - SH(50), SH(12), TURQ_D)
        dr.ell(hx + SH(150), hy - SH(56), SH(130), SH(30), TURQ_D)
        dr.text(hx, hy - SH(150), "N", SH(90), (255, 255, 255), f=F_BLACK)
    if traje == "cavernicola":   # espejo frontal de dentista: cinta turquesa con reflector redondo plateado
        dr.rrect(hx - SH(198), hy - SH(150), hx + SH(198), hy - SH(112), SH(14), TURQ)
        dr.ell(hx + SH(70), hy - SH(150), SH(70), SH(70), (214, 222, 232))
        dr.ell(hx + SH(70), hy - SH(150), SH(50), SH(50), (240, 248, 255), nolin=True)
        dr.ell(hx + SH(70), hy - SH(150), SH(14), SH(14), (60, 70, 90), nolin=True)
        dr.ell(hx + SH(52), hy - SH(170), SH(10), SH(10), (255, 255, 255), nolin=True)
    if traje == "griego":   # corona de laurel dorada-verde con cinta turquesa atrás
        for sx in (-1, 1):
            for k in range(6):
                a = math.radians(200 + k * 14) if sx < 0 else math.radians(340 - k * 14)
                lx_, ly_ = hx + math.cos(a) * SH(190), hy - SH(60) + math.sin(a) * SH(120)
                dr.ell(lx_, ly_, SH(30), SH(15), (110, 170, 70) if k % 2 else (200, 180, 60))
        fl = math.sin(t * 5) * SH(10)
        dr.poly([(hx - SH(190), hy - SH(40)), (hx - SH(260), hy + SH(80) + fl), (hx - SH(230), hy + SH(90) + fl), (hx - SH(176), hy - SH(20))], TURQ)
        dr.ell(hx - SH(186), hy - SH(36), SH(18), SH(18), TURQ_D)
    if traje == "astronauta":   # aro del casco + brillo del vidrio
        X, Y0 = dr.cam.p(hx, hy - SH(10)); rx, ry = dr.cam.s(R * 1.32 * st), dr.cam.s(R * 1.32 * sq)
        ww = max(3, int(dr.cam.s(SH(22))))
        dr.d.ellipse([X - rx, Y0 - ry, X + rx, Y0 + ry], outline=(236, 238, 246), width=ww)
        dr.d.arc([X - rx * 0.82, Y0 - ry * 0.82, X + rx * 0.82, Y0 + ry * 0.82], 200, 250, fill=(255, 255, 255), width=max(2, ww // 2))
        dr.dn.arc([X - rx * 0.82, Y0 - ry * 0.82, X + rx * 0.82, Y0 + ry * 0.82], 200, 250, fill=255, width=max(2, ww // 2) + 4)
    return dict(hands=hands, head=(hx, hy), top=(hx, hy - R))

# ------------------------------------------------------------ CAPITÁN BARBAGRIS
@personaje
def capitan(dr, x, y, s, t, mouth=0.0, expr="angry", arm_r=20, arm_l=20, blink=None, look=(0, 0)):
    S = lambda v: v * s
    bob = S(5) * math.sin(t * 2.1)
    # pata de palo + bota
    dr.rrect(x - S(70), y - S(240), x - S(20), y - S(10), S(12), (130, 86, 52))
    dr.rrect(x + S(20), y - S(240), x + S(80), y - S(10), S(14), (40, 30, 30))
    dr.ell(x + S(60), y - S(10), S(50), S(22), (24, 18, 20))
    # abrigo rojo y panza
    dr.poly([(x - S(170), y - S(200)), (x - S(130), y - S(560) + bob), (x + S(130), y - S(560) + bob), (x + S(170), y - S(200))], (170, 34, 38), shade=False)
    dr.ell(x, y - S(360) + bob, S(150), S(160), (236, 226, 200), shade=True)
    dr.rrect(x - S(150), y - S(300) + bob, x + S(150), y - S(260) + bob, S(10), (40, 30, 30))
    dr.rrect(x - S(25), y - S(305) + bob, x + S(25), y - S(255) + bob, S(6), (230, 190, 60))
    for k in range(4): dr.ell(x - S(110), y - S(520) + bob + k * S(70), S(13), S(13), (230, 190, 60))
    # brazos: derecho garfio, izquierdo mano
    for sx, ang in ((-1, arm_l), (1, arm_r)):
        shx, shy = x + sx * S(140), y - S(520) + bob
        a = math.radians(ang)
        hx, hy = shx + sx * math.sin(a) * S(200), shy + math.cos(a) * S(200)
        dr.line([(shx, shy), (hx, hy)], (170, 34, 38), S(70))
        if sx > 0:
            dr.rrect(hx - S(26), hy - S(16), hx + S(26), hy + S(30), S(8), (90, 60, 40))
            dr.line([(hx, hy + S(20)), (hx, hy + S(70)), (hx + S(30), hy + S(95)), (hx + S(55), hy + S(70))], (200, 205, 215), S(14))
        else:
            dr.ell(hx, hy + S(10), S(34), S(34), (232, 180, 140))
    # cabeza
    hx, hy = x, y - S(700) + bob
    dr.ell(hx, hy, S(170), S(165), (232, 180, 140), shade=True)
    # barba gris larga
    dr.poly([(hx - S(170), hy + S(10)), (hx - S(120), hy + S(250)), (hx - S(40), hy + S(330)), (hx, hy + S(280)), (hx + S(40), hy + S(340)), (hx + S(120), hy + S(250)), (hx + S(170), hy + S(10)), (hx + S(90), hy + S(80)), (hx - S(90), hy + S(80))], (170, 174, 184))
    # boca
    mo = clamp(mouth)
    dr.ell(hx, hy + S(115), S(55), S(10 + 40 * mo), (90, 20, 30))
    if mo > 0.3: dr.rrect(hx - S(40), hy + S(105 - 30 * mo), hx + S(40), hy + S(105 - 18 * mo), S(4), (250, 240, 200))
    # bigote
    for sx in (-1, 1): dr.ell(hx + sx * S(60), hy + S(80), S(70), S(28), (190, 194, 204))
    dr.ell(hx, hy + S(30), S(42), S(46), (222, 150, 120))   # nariz
    # ojo + parche
    if blink is None: blink = (t % 3.8) < 0.12
    ex, ey = hx + S(65), hy - S(40)
    if blink: dr.rrect(ex - S(30), ey - S(4), ex + S(30), ey + S(6), S(3), INK)
    else:
        dr.ell(ex, ey, S(34), S(38), (255, 255, 255))
        dr.ell(ex + look[0] * S(10), ey + look[1] * S(10), S(16), S(19), INK)
    dr.line([(hx - S(160), hy - S(130)), (hx + S(160), hy - S(10))], INK, S(10))
    dr.ell(hx - S(65), hy - S(40), S(42), S(40), INK)
    tilt = {"angry": 22, "smug": -6, "laugh": -10}.get(expr, 10)
    dr.line([(ex - S(45), ey - S(60) - S(tilt)), (ex + S(45), ey - S(60) + S(tilt) * 0.3)], (120, 124, 134), S(22))
    # sombrero con calavera
    dr.poly([(hx - S(300), hy - S(110)), (hx - S(200), hy - S(330)), (hx, hy - S(400)), (hx + S(200), hy - S(330)), (hx + S(300), hy - S(110)), (hx, hy - S(170))], (28, 24, 28))
    dr.rrect(hx - S(250), hy - S(170), hx + S(250), hy - S(135), S(10), (230, 190, 60))
    dr.ell(hx, hy - S(270), S(46), S(42), (250, 250, 245))
    for sx in (-1, 1): dr.ell(hx + sx * S(17), hy - S(275), S(11), S(13), INK)
    dr.rrect(hx - S(22), hy - S(245), hx + S(22), hy - S(225), S(4), (250, 250, 245))
    return dict(head=(hx, hy), shoulder=(x - S(140), y - S(560) + bob))

# ------------------------------------------------------------ LORO
@personaje(suelo=False)
def loro(dr, x, y, s, t, mouth=0.0, flap=0.0, look=(0, 0), face=1):
    """(x, y) = patas. face = 1 mira a la derecha."""
    S = lambda v: v * s; f = face
    dr.poly([(x - f * S(30), y - S(60)), (x - f * S(120), y + S(120)), (x - f * S(70), y + S(130)), (x - f * S(5), y - S(30))], (40, 90, 200))     # cola azul
    dr.poly([(x - f * S(10), y - S(50)), (x - f * S(80), y + S(140)), (x - f * S(40), y + S(150)), (x + f * S(15), y - S(20))], (230, 50, 40))
    dr.ell(x, y - S(110), S(70), S(100), (60, 180, 70), shade=True)
    wa = math.sin(t * 30) * flap
    dr.poly([(x - f * S(10), y - S(150)), (x - f * S(110), y - S(120) - S(140) * wa), (x - f * S(60), y - S(40))], (40, 140, 60))
    hx, hy = x + f * S(15), y - S(220)
    dr.ell(hx, hy, S(62), S(58), (230, 50, 40), shade=True)
    dr.ell(hx + f * S(18), hy - S(10), S(22), S(22), (255, 255, 255))
    dr.ell(hx + f * S(22) + look[0] * S(6), hy - S(10) + look[1] * S(6), S(10), S(10), INK)
    mo = clamp(mouth)
    bx, by = hx + f * S(50), hy + S(5)
    dr.poly([(bx, by - S(30)), (bx + f * S(70), by - S(5) - S(10) * mo), (bx + f * S(30), by + S(5))], (250, 200, 60))
    dr.poly([(bx, by + S(5) + S(20) * mo), (bx + f * S(45), by + S(15) + S(30) * mo), (bx + f * S(5), by + S(30) + S(20) * mo)], (220, 160, 40))
    for k in (-1, 1): dr.line([(x + k * S(15), y - S(15)), (x + k * S(20), y + S(5))], (200, 150, 60), S(8))
    return (hx, hy)

# ------------------------------------------------------------ TIBURÓN
def aleta(dr, x, y, s, col=(120, 130, 150)):
    S = lambda v: v * s
    dr.poly([(x - S(70), y), (x + S(10), y - S(140)), (x + S(60), y)], col, shade=True)

@personaje(suelo=False)
def tiburon(dr, x, y, s, t, jaw=0.6, face=1):
    S = lambda v: v * s; f = face
    dr.poly([(x - f * S(260), y), (x - f * S(330), y - S(90)), (x - f * S(300), y), (x - f * S(330), y + S(80))], (110, 120, 140))
    dr.ell(x, y, S(260), S(120), (130, 140, 160), shade=True)
    dr.ell(x + f * S(20), y + S(50), S(200), S(60), (230, 232, 236))
    dr.poly([(x - f * S(20), y - S(100)), (x + f * S(40), y - S(230)), (x + f * S(90), y - S(100))], (110, 120, 140))
    jx = x + f * S(210)
    dr.poly([(jx, y - S(10)), (jx + f * S(110), y - S(70) - S(60) * jaw), (jx + f * S(110), y + S(70) + S(60) * jaw)], (90, 20, 30))
    for k in range(4):
        u = k / 3
        dr.poly([(jx + f * S(20 + 80 * u), y - S(20) - S(50 + 40 * jaw) * u), (jx + f * S(35 + 80 * u), y - S(40) - S(50 + 40 * jaw) * u + S(40)), (jx + f * S(50 + 80 * u), y - S(20) - S(50 + 40 * jaw) * u)], (255, 255, 255))
    dr.ell(x + f * S(140), y - S(40), S(16), S(16), INK)
