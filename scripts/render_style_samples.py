# -*- coding: utf-8 -*-
"""封面样式样张：四种风格各渲一张，供目视检查。"""
import io
import os
import sys
import tempfile

sys.path.insert(0, ".")
from PIL import Image, ImageDraw  # noqa: E402

from aimp_wallpaper import config, wallpaper  # noqa: E402

TMP = tempfile.mkdtemp(prefix="aimpwp_style_")


class FakeDW:
    def SetWallpaper(self, mid, path):
        return None

    def GetPosition(self):
        return 4


wallpaper._get_wallpaper_com = lambda: FakeDW()

# 合成彩色封面（渐变+圆环+文字）
art = Image.new("RGB", (1200, 1200))
d = ImageDraw.Draw(art)
for y in range(1200):
    d.line([(0, y), (1200, y)], fill=(int(40 + y / 1200 * 180), 60 + (y * 7) % 160, 190 - int(y / 1200 * 120)))
d.ellipse((300, 300, 900, 900), outline=(255, 230, 120), width=26)
buf = io.BytesIO()
art.save(buf, "PNG")
cover = buf.getvalue()

meta = {"title": "样式样张", "artist": "测试歌手", "album": "测试专辑", "filename": "a.flac",
        "duration_ms": 200000, "samplerate": 48000, "file_size": 30000000, "bit_rate": 1000}

outs = []
for style in ("rect", "circle", "vinyl", "tilt"):
    cfg = dict(config.DEFAULTS)
    cfg.update({"output_dir": os.path.join(TMP, style), "fade_native": False,
                "cover_style": style, "cover_stroke_w": 0, "cover_shadow_alpha": 110})
    os.makedirs(cfg["output_dir"], exist_ok=True)
    monitors = [{"id": "MONO", "w": 1280, "h": 720, "left": 0, "top": 0}]
    paths = wallpaper.render_and_apply(cover, meta, cfg, monitors)
    outs.append((style, paths[0]))
    print(style, "->", paths[0])

# 拼一张对比图
imgs = [Image.open(p).resize((640, 360)) for _s, p in outs]
grid = Image.new("RGB", (1280, 720))
for i, im in enumerate(imgs):
    grid.paste(im, ((i % 2) * 640, (i // 2) * 360))
grid_path = os.path.join(TMP, "grid.png")
grid.save(grid_path)
print("grid:", grid_path)
