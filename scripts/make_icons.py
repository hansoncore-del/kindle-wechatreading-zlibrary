#!/usr/bin/env python3
"""重新生成两个底栏图标（需 Pillow；普通用户无需运行，assets/ 里已有成品）。

- zlibrary.png：纯几何粗黑大 Z
- weread.png：从 Apple App Store 微信读书 1024×1024 官方图标中抠出对话气泡，反色为黑气泡 + 两个白点
"""

import io
import json
import urllib.request
from collections import deque
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ITUNES = "https://itunes.apple.com/search?term=%E5%BE%AE%E4%BF%A1%E8%AF%BB%E4%B9%A6&country=cn&entity=software&limit=5"


def make_z():
    im = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(42, 38), (214, 38), (214, 66), (100, 196),
               (214, 196), (214, 224), (42, 224), (42, 196),
               (156, 66), (42, 66)], fill=(0, 0, 0, 255))
    im.resize((128, 128), Image.LANCZOS).save(ASSETS / "zlibrary.png")
    print("[OK] assets/zlibrary.png")


def make_weread():
    data = json.load(urllib.request.urlopen(ITUNES, timeout=20))
    app = next(r for r in data["results"] if r.get("trackName") == "微信读书")
    url = app["artworkUrl512"].replace("512x512bb", "1024x1024bb")
    raw = urllib.request.urlopen(url, timeout=30).read()
    src = Image.open(io.BytesIO(raw)).convert("RGB")
    # 裁出右下角气泡所在区域
    crop = src.crop((int(src.width * 0.56), int(src.height * 0.40),
                     int(src.width * 0.94), int(src.height * 0.77)))
    w0, h0 = crop.size
    px = crop.load()

    def is_blue(r, g, b):
        return b > 170 and g > 100 and r < 170

    # 从四边泛洪，把与外界相通的蓝色背景标出来；气泡里的两个蓝眼睛不与外界相通
    bg = [[False] * w0 for _ in range(h0)]
    q = deque()
    for x in range(w0):
        for y in (0, h0 - 1):
            if is_blue(*px[x, y]) and not bg[y][x]:
                bg[y][x] = True; q.append((x, y))
    for y in range(h0):
        for x in (0, w0 - 1):
            if is_blue(*px[x, y]) and not bg[y][x]:
                bg[y][x] = True; q.append((x, y))
    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w0 and 0 <= ny < h0 and not bg[ny][nx] and is_blue(*px[nx, ny]):
                bg[ny][nx] = True; q.append((nx, ny))

    out = Image.new("RGBA", (w0, h0), (0, 0, 0, 0))
    op = out.load()
    for y in range(h0):
        for x in range(w0):
            if bg[y][x]:
                continue
            r, g, b = px[x, y]
            t = max(0.0, min(1.0, (r - 110) / 130.0))  # 白气泡 -> 黑，蓝眼睛 -> 白
            v = int(round(255 * (1 - t)))
            op[x, y] = (v, v, v, 255)

    bbox = out.getbbox()
    pad = 20
    trim = out.crop((bbox[0] - pad, bbox[1] - pad, bbox[2] + pad, bbox[3] + pad))
    side = max(trim.size)
    sq = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    sq.paste(trim, ((side - trim.width) // 2, (side - trim.height) // 2))
    sq.resize((128, 128), Image.LANCZOS).save(ASSETS / "weread.png")
    print("[OK] assets/weread.png")


if __name__ == "__main__":
    ASSETS.mkdir(parents=True, exist_ok=True)
    make_z()
    make_weread()
