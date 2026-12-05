"""生成应用图标：assets/icon.png（托盘用）+ assets/icon.ico（exe / 安装包 / 快捷方式）。

设计：纯色圆角方块 + 居中音符（Segoe UI Symbol 的 ♪ 字形，按字形包围盒精确居中）。
4× 超采样绘制后再缩放，保证小尺寸边缘干净。用法：uv run python scripts/make_icon.py
"""
from __future__ import annotations

import os

from PIL import Image, ImageDraw, ImageFont

SS = 4  # 超采样倍数
SIZE = 256
FONT = r"C:\Windows\Fonts\seguisym.ttf"
BG = (255, 74, 46)      # 方块底色
FG = (255, 255, 255)    # 音符颜色
NOTE_SCALE = 0.56       # 音符占方块边长的比例
NOTE = "\u266a"         # 单音符 ♪


def _note_mask(box: int) -> Image.Image:
    """返回 box×box 的音符 alpha 蒙版，字形按包围盒居中、占满 box。"""
    px = box * SS
    font = ImageFont.truetype(FONT, px)  # 先量字形的自然包围盒
    l, t, r, b = font.getbbox(NOTE)
    font = ImageFont.truetype(FONT, round(px * px / max(r - l, b - t)))
    l, t, r, b = font.getbbox(NOTE)
    img = Image.new("L", (r - l, b - t), 0)
    ImageDraw.Draw(img).text((-l, -t), NOTE, font=font, fill=255)
    return img.resize((img.width * box // px, img.height * box // px), Image.LANCZOS)


def _render(px: int) -> Image.Image:
    s = px * SS
    img = Image.new("RGBA", (s, s), BG + (255,))
    mask = Image.new("L", (s, s), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, s - 1, s - 1], radius=round(s * 0.235), fill=255)

    n = _note_mask(round(s * NOTE_SCALE))
    layer = Image.new("RGBA", n.size, FG + (0,))
    layer.putalpha(n)
    img.alpha_composite(layer, ((s - n.width) // 2, (s - n.height) // 2))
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
