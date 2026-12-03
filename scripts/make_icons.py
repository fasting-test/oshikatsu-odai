# -*- coding: utf-8 -*-
# ホーム画面用アイコン(ノートとペン)を作る。使い方: python3 scripts/make_icons.py
import os
from PIL import Image, ImageDraw, ImageFilter

S = 1024
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "images")


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def background():
    # アプリのボタンと同じ、くすみピンクの斜めグラデーション(#c48893 → #a4606f)
    top, bottom = (0xD4, 0x9C, 0xA6), (0xA4, 0x60, 0x6F)
    img = Image.new("RGB", (S, S))
    px = img.load()
    for y in range(S):
        for x in range(S):
            px[x, y] = lerp(top, bottom, (x + y) / (2 * S - 2))
    return img.convert("RGBA")


def notebook(scale):
    layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    c = S / 2
    w, h = 470 * scale, 590 * scale
    x0, y0 = c - w / 2 - 40 * scale, c - h / 2
    x1, y1 = x0 + w, y0 + h
    # 影
    shadow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((x0 + 14 * scale, y0 + 22 * scale, x1 + 14 * scale, y1 + 22 * scale), 44 * scale, fill=(90, 40, 50, 90))
    layer = Image.alpha_composite(layer, shadow.filter(ImageFilter.GaussianBlur(18 * scale)))
    d = ImageDraw.Draw(layer)
    # 表紙の背(左のピンクの帯)とページ
    d.rounded_rectangle((x0, y0, x1, y1), 44 * scale, fill=(255, 251, 248, 255))
    d.rounded_rectangle((x0, y0, x0 + 92 * scale, y1), 44 * scale, fill=(242, 214, 216, 255))
    d.rectangle((x0 + 60 * scale, y0, x0 + 92 * scale, y1), fill=(242, 214, 216, 255))
    # 罫線
    for i in range(6):
        y = y0 + 150 * scale + i * 72 * scale
        d.line((x0 + 140 * scale, y, x1 - 50 * scale, y), fill=(226, 195, 196, 255), width=round(10 * scale))
    # リング
    for i in range(5):
        cy = y0 + 95 * scale + i * 100 * scale
        d.rounded_rectangle((x0 - 34 * scale, cy - 13 * scale, x0 + 54 * scale, cy + 13 * scale), 13 * scale, fill=(140, 82, 95, 255))
    # 小さいハート
    hx, hy, r = x1 - 95 * scale, y0 + 78 * scale, 20 * scale
    d.ellipse((hx - 2 * r, hy - r, hx, hy + r), fill=(196, 136, 147, 255))
    d.ellipse((hx, hy - r, hx + 2 * r, hy + r), fill=(196, 136, 147, 255))
    d.polygon([(hx - 2 * r + 2 * scale, hy + 6 * scale), (hx + 2 * r - 2 * scale, hy + 6 * scale), (hx, hy + 2.4 * r)], fill=(196, 136, 147, 255))
    return layer


def pen(scale):
    # 横向きのペンを描いて、斜めに回す
    L = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    c = S / 2
    length, thick = 640 * scale, 74 * scale
    x0, y = c - length / 2, c
    body_end = x0 + length - 150 * scale
    shadow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((x0, y - thick / 2 + 18 * scale, body_end + 140 * scale, y + thick / 2 + 18 * scale), thick / 2, fill=(70, 30, 40, 80))
    L = Image.alpha_composite(L, shadow.filter(ImageFilter.GaussianBlur(14 * scale)))
    d = ImageDraw.Draw(L)
    d.rounded_rectangle((x0, y - thick / 2, body_end, y + thick / 2), thick / 2, fill=(122, 66, 80, 255))
    d.rectangle((x0 + 110 * scale, y - thick / 2, x0 + 150 * scale, y + thick / 2), fill=(222, 186, 120, 255))  # 金の帯
    d.rectangle((body_end - 40 * scale, y - thick / 2, body_end, y + thick / 2), fill=(222, 186, 120, 255))
    d.polygon([(body_end, y - thick / 2), (body_end + 120 * scale, y), (body_end, y + thick / 2)], fill=(245, 225, 200, 255))  # 削った木の部分
    d.polygon([(body_end + 80 * scale, y - thick / 6), (body_end + 120 * scale, y), (body_end + 80 * scale, y + thick / 6)], fill=(74, 63, 63, 255))  # ペン先
    d.line((x0 + 30 * scale, y - thick / 2 + 16 * scale, body_end - 60 * scale, y - thick / 2 + 16 * scale), fill=(160, 100, 113, 255), width=round(9 * scale))  # つや
    L = L.rotate(-58, resample=Image.BICUBIC, center=(c, c))
    return L.transform((S, S), Image.AFFINE, (1, 0, -150 * scale, 0, 1, -40 * scale), resample=Image.BICUBIC)


def make(scale):
    img = background()
    img = Image.alpha_composite(img, notebook(scale))
    img = Image.alpha_composite(img, pen(scale))
    return img.convert("RGB")


full = make(1.0)  # iPhone 用(角は自動で丸くなる)
safe = make(0.78)  # Android の丸や角丸で切れても見えるよう、小さめに
full.resize((180, 180), Image.LANCZOS).save(os.path.join(OUT, "apple-touch-icon.png"))
full.resize((32, 32), Image.LANCZOS).save(os.path.join(OUT, "favicon-32.png"))
safe.resize((192, 192), Image.LANCZOS).save(os.path.join(OUT, "icon-192.png"))
safe.resize((512, 512), Image.LANCZOS).save(os.path.join(OUT, "icon-512.png"))
print("ok")
