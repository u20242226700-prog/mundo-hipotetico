#!/usr/bin/env python3
"""Banner de YouTube v2 (2026-11-30, pedido de Daniel: "está muy enfocado en Nico… también hacemos historias distintas").
Concepto: "muchos mundos" — muro de viñetas de cómic con mundos de los Shorts (cartoon) y de las historias largas
(novela gráfica). En la zona segura (1546×423 al centro): título + qué hay en el canal (Shorts / Historias largas).
Salida: marca/banner_youtube_v2.png (2560×1440) y marca/banner_v2_movil.png (vista del recorte del celular)."""
import os, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, "banner_mundos")
W, H = 2560, 1440
SX0, SY0, SX1, SY1 = 507, 508, 2053, 931          # zona segura (todos los dispositivos)
INK = (14, 10, 22); TURQ = (40, 186, 204); YEL = (255, 214, 10); RED = (200, 40, 50)
BLK = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
BOLD = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
def F(p, s): return ImageFont.truetype(p, int(s))
def im(n): return Image.open(os.path.join(A, n + ".jpg")).convert("RGB")

def cover(img, w, h, fx=0.5, fy=0.5):
    k = max(w / img.width, h / img.height)
    img = img.resize((int(img.width * k + 1), int(img.height * k + 1)), Image.LANCZOS)
    x = int((img.width - w) * fx); y = int((img.height - h) * fy)
    return img.crop((x, y, x + w, y + h))

def panel(img, w, h, ang=0.0, border=10, col=INK, fx=0.5, fy=0.5, shadow=True):
    """Viñeta con borde de tinta, rotada, con sombra. Devuelve RGBA."""
    p = cover(img, w, h, fx, fy).convert("RGBA")
    b = Image.new("RGBA", (w + border * 2, h + border * 2), col + (255,)); b.paste(p, (border, border))
    if shadow:
        pad = 40; s = Image.new("RGBA", (b.width + pad * 2, b.height + pad * 2), (0, 0, 0, 0))
        ImageDraw.Draw(s).rectangle([pad + 14, pad + 18, pad + b.width + 14, pad + b.height + 18], fill=(0, 0, 0, 150))
        s = s.filter(ImageFilter.GaussianBlur(14)); s.alpha_composite(b, (pad, pad)); b = s
    return b.rotate(ang, resample=Image.BICUBIC, expand=True)

def paste_c(base, lay, cx, cy): base.alpha_composite(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)))

# ---------------------------------------------------------------- fondo: muro de viñetas
bg = Image.new("RGBA", (W, H), (22, 14, 44, 255))
cols = [("carmine", 0.5, 0.4), ("kraken", 0.5, 0.45), ("calle", 0.5, 0.5), ("vesubio", 0.5, 0.35), ("trex", 0.5, 0.5),
        ("muelle", 0.5, 0.5), ("zombis", 0.6, 0.3), ("aztecas", 0.5, 0.3), ("lago", 0.5, 0.5), ("fuego", 0.5, 0.6)]
# 5 columnas inclinadas de alto completo × 2 filas
cw = 600; k = 0
for c in range(6):
    for r in range(2):
        n, fx, fy = cols[k % len(cols)]; k += 1
        x = -180 + c * 520 + (r * 60); y = -120 + r * 840
        p = cover(im(n), cw, 820, fx, fy)
        p = ImageEnhance.Brightness(p).enhance(0.62)
        lay = Image.new("RGBA", (cw + 20, 840), INK + (255,)); lay.paste(p, (10, 10))
        lay = lay.rotate(-7, resample=Image.BICUBIC, expand=True)
        bg.alpha_composite(lay, (x, y))
# tinte morado y viñeta para que el centro respire
arr = np.asarray(bg).astype(np.float32)
tint = np.array([60, 30, 110], np.float32)
yy, xx = np.mgrid[0:H, 0:W]
d = np.sqrt(((xx - W / 2) / (W * 0.42)) ** 2 + ((yy - H / 2) / (H * 0.30)) ** 2)
band = np.clip(1 - np.abs(yy - (SY0 + SY1) / 2) / 330, 0, 1) ** 1.3          # banda oscura detrás de la zona segura
mix = np.clip(0.32 + 0.6 * band, 0, 0.92)[..., None]
arr[..., :3] = arr[..., :3] * (1 - mix) + (tint * 0.35) * mix
arr[..., :3] *= (1 - 0.35 * np.clip(d - 0.9, 0, 1))[..., None]
img = Image.fromarray(arr.clip(0, 255).astype(np.uint8), "RGBA")
dr = ImageDraw.Draw(img)
# ---------------------------------------------------------------- bloque de título (izquierda de la zona segura)
tx = SX0 + 40
dr.rounded_rectangle([tx, SY0 + 26, tx + 400, SY0 + 84], radius=29, fill=TURQ, outline=INK, width=6)
dr.text((tx + 200, SY0 + 55), "¿QUÉ PASARÍA SI…?", font=F(BLK, 33), fill=INK, anchor="mm")
dr.text((tx - 4, SY0 + 104), "Mundo", font=F(BLK, 124), fill=(255, 255, 255), stroke_width=12, stroke_fill=INK)
dr.text((tx - 4, SY0 + 214), "Hipotético", font=F(BLK, 124), fill=YEL, stroke_width=12, stroke_fill=INK)
dr.text((tx + 4, SY0 + 388), "Historias animadas de otras épocas y otros mundos", font=F(BOLD, 29), fill=(235, 230, 255),
        anchor="ls", stroke_width=5, stroke_fill=INK)

# ---------------------------------------------------------------- tarjetas: SHORTS y HISTORIAS LARGAS
# Shorts: dos viñetas verticales en abanico
vx = 1452
paste_c(img, panel(im("kraken"), 142, 252, ang=7, fy=0.42), vx - 58, SY0 + 168)
paste_c(img, panel(im("trex"), 142, 252, ang=-5, fy=0.55), vx + 54, SY0 + 176)
# Historias largas: viñeta ancha de cine con perforaciones
lx, ly, lw, lh = 1658, SY0 + 64, 360, 203
film = Image.new("RGBA", (lw + 24, lh + 76), (20, 16, 18, 255)); fd = ImageDraw.Draw(film)
for i in range(12):
    x = 14 + i * 32
    fd.rounded_rectangle([x, 9, x + 16, 25], radius=3, fill=(230, 220, 200)); fd.rounded_rectangle([x, lh + 51, x + 16, lh + 67], radius=3, fill=(230, 220, 200))
film.paste(cover(im("carmine"), lw, lh, 0.62, 0.35), (12, 38))
f2 = Image.new("RGBA", (film.width + 80, film.height + 80), (0, 0, 0, 0))
ImageDraw.Draw(f2).rectangle([52, 58, 52 + film.width, 58 + film.height], fill=(0, 0, 0, 150))
f2 = f2.filter(ImageFilter.GaussianBlur(14)); f2.alpha_composite(film, (40, 40)); f2 = f2.rotate(-3, resample=Image.BICUBIC, expand=True)
paste_c(img, f2, lx + lw / 2, ly + lh / 2 + 10)
dr = ImageDraw.Draw(img)

def tag(cx, cy, l1, l2, fill, txt=(255, 255, 255)):
    f1, f2_ = F(BLK, 30), F(BOLD, 23)
    w = max(f1.getlength(l1), f2_.getlength(l2)) + 50
    w = min(w, 2 * (SX1 - 12 - cx), 2 * (cx - 1262))
    dr.rounded_rectangle([cx - w / 2, cy - 38, cx + w / 2, cy + 38], radius=18, fill=fill, outline=INK, width=5)
    dr.text((cx, cy - 13), l1, font=f1, fill=txt, anchor="mm")
    dr.text((cx, cy + 19), l2, font=f2_, fill=txt, anchor="mm")
tag(vx, SY1 - 56, "SHORTS", "a diario · 8 a. m. y 6 p. m.", RED)
tag(lx + lw / 2 + 4, SY1 - 56, "HISTORIAS LARGAS", "cada domingo · 10 min", (28, 22, 20), txt=(255, 226, 170))

# grano suave
g = np.random.default_rng(3).normal(0, 4, (H, W, 1)).astype(np.float32)
out = np.clip(np.asarray(img.convert("RGB")).astype(np.float32) + g, 0, 255).astype(np.uint8)
res = Image.fromarray(out)
res.save(os.path.join(HERE, "banner_youtube_v2.png"), optimize=True)
res.save(os.path.join(HERE, "banner_youtube_v2.jpg"), quality=92)   # para subir (YouTube: máx. 6 MB)
# vista previa del recorte del celular + guía de zona segura
res.crop((SX0, SY0, SX1, SY1)).save(os.path.join(HERE, "banner_v2_movil.png"))
print("ok", os.path.getsize(os.path.join(HERE, "banner_youtube_v2.png")) // 1024, "KB")
