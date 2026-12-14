#!/usr/bin/env python3
"""Make WebP copies of every JPEG in site/img and the favicon PNGs from logo.jpg."""
import glob, os
from PIL import Image
OUT = os.environ.get("ECU_OUT", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for f in glob.glob(f"{OUT}/img/*.jpg"):
    w = f[:-4] + ".webp"
    if not os.path.exists(w) or os.path.getmtime(w) < os.path.getmtime(f):
        Image.open(f).save(w, "WEBP", quality=74, method=6)
logo = Image.open(f"{OUT}/logo.jpg").convert("RGB")
logo.resize((32, 32), Image.LANCZOS).save(f"{OUT}/favicon-32.png")
logo.resize((180, 180), Image.LANCZOS).save(f"{OUT}/apple-touch-icon.png")
print("images ok")
