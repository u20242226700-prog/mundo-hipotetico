import sys, glob
from PIL import Image
fs = sys.argv[2:]; out = sys.argv[1]
S = Image.new("RGB", (1920, 1080 * ((len(fs) + 1) // 2) // 2))
for k, f in enumerate(fs):
    im = Image.open(f).resize((960, 540))
    S.paste(im, ((k % 2) * 960, (k // 2) * 540))
S.save(out)
