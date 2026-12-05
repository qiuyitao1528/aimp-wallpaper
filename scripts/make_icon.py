"""生成应用图标：assets/icon.png（托盘用）+ assets/icon.ico（exe / 安装包 / 快捷方式）。

设计：橙→品红→紫渐变圆角方块，中间白色唱片，唱片中心露出渐变并叠一个白色音符。
4× 超采样绘制后再缩放，保证小尺寸边缘干净。用法：uv run python scripts/make_icon.py
"""
from __future__ import annotations

import os

from PIL import Image, ImageDraw

SS = 4  # 超采样倍数
SIZE = 256
STOPS = [(255, 122, 61), (240, 50, 154), (91, 43, 224)]  # 左上 → 右下


def _gradient(size: int) -> Image.Image:
    # 3×3 取样后双三次放大，得到平滑的对角渐变
    g = Image.new("RGB", (3, 3))
    px = g.load()
    for y in range(3):
        for x in range(3):
            t = (x + y) / 4
            a, b = (STOPS[0], STOPS[1]) if t < 0.5 else (STOPS[1], STOPS[2])
            k = t * 2 if t < 0.5 else (t - 0.5) * 2
            px[x, y] = tuple(round(c0 + (c1 - c0) * k) for c0, c1 in zip(a, b))
    return g.resize((size, size), Image.BICUBIC)


def _note(size: int) -> Image.Image:
    """八分音符，画在 size×size 透明层上。"""
    h = size
    s = Image.new("L", (size * 2, size * 2), 0)
    d = ImageDraw.Draw(s)
    o = size // 2  # 留边，防旋转/弧线出界
    w = round(h * 0.105)
    stem_x = o + round(h * 0.40)
    top = o + round(h * 0.04)
    d.rectangle([stem_x, top, stem_x + w, o + round(h * 0.76)], fill=255)
    d.arc([stem_x - round(h * 0.02), top - round(h * 0.02),
           stem_x + round(h * 0.50), top + round(h * 0.56)],
          start=-80, end=40, fill=255, width=w)
    head = Image.new("L", (h, h), 0)
    hd = ImageDraw.Draw(head)
    hw, hh = round(h * 0.46), round(h * 0.32)
    hd.ellipse([0, 0, hw - 1, hh - 1], fill=255)
    head = head.crop(head.getbbox()).rotate(22, expand=True, resample=Image.BICUBIC)
    s.paste(head, (stem_x + w // 2 - head.width + round(w * 0.6),
                   o + round(h * 0.76) - head.height // 2), head)
    return s.crop(s.getbbox())


def _render(px: int) -> Image.Image:
    s = px * SS
    img = _gradient(s).convert("RGBA")
    r = round(s * 0.235)
    mask = Image.new("L", (s, s), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, s - 1, s - 1], radius=r, fill=255)

    # 唱片：白色实心圆，中心镂空露出渐变
    c = s / 2
    R, r_hole = s * 0.295, s * 0.125
    disc = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    dm = Image.new("L", (s, s), 0)
    dd = ImageDraw.Draw(dm)
    dd.ellipse([c - R, c - R, c + R, c + R], fill=255)
    dd.ellipse([c - r_hole, c - r_hole, c + r_hole, c + r_hole], fill=0)
    for gr in (0.185, 0.215, 0.245, 0.275):  # 刻纹：低调的同心环
        dd.ellipse([c - s * gr, c - s * gr, c + s * gr, c + s * gr],
                   outline=235, width=round(s * 0.004))
    disc.paste((255, 255, 255, 255), mask=dm)
    img.alpha_composite(disc)

    n = _note(round(s * 0.17))
    n = Image.merge("RGBA", (Image.new("L", n.size, 255),) * 3 + (n,))
    img.alpha_composite(n, (round(c - n.width / 2), round(c - n.height / 2)))

    img.putalpha(mask)
    return img.resize((px, px), Image.LANCZOS)


def main() -> None:
    assets = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
    master = _render(1024)
    master.resize((SIZE, SIZE), Image.LANCZOS).save(os.path.join(assets, "icon.png"))
    master.save(os.path.join(assets, "icon.ico"),
                sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    print("icon.png / icon.ico 已生成")


if __name__ == "__main__":
    main()
