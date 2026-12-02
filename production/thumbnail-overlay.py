#!/usr/bin/env python3
"""Overlay the Que Parada thumbnail layout on a generated background."""

import argparse
from PIL import Image, ImageDraw, ImageFont

FONT_BLACK = "/System/Library/Fonts/Supplemental/Arial Black.ttf"
FONT_BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
W, H = 1920, 1080


def fit_cover(im):
    scale = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    x = (im.width - W) // 2
    y = (im.height - H) // 2
    return im.crop((x, y, x + W, y + H))


def text_size(draw, text, font, stroke=0):
    box = draw.textbbox((0, 0), text, font=font, stroke_width=stroke)
    return box[2] - box[0], box[3] - box[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bg", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--ep", required=True)
    ap.add_argument("--line", action="append", required=True)
    ap.add_argument("--ticker", default="TECH · DESIGN · FUTEBOL · NFL · ESPORTS · POP")
    args = ap.parse_args()

    im = fit_cover(Image.open(args.bg).convert("RGB"))

    grad = Image.new("L", (1, H))
    for y in range(H):
        t = max(0.0, (y - H * 0.50) / (H * 0.50))
        grad.putpixel((0, y), int(235 * (t ** 1.4)))
    grad = grad.resize((W, H))
    shade = Image.new("RGB", (W, H), (0, 0, 0))
    im = Image.composite(shade, im, grad)

    draw = ImageDraw.Draw(im)

    brand = "QUE PARADA"
    f_brand = ImageFont.truetype(FONT_BLACK, 92)
    tw, th = text_size(draw, brand, f_brand)
    pad = 28
    x0, y0 = 64, 64
    draw.rectangle([x0, y0, x0 + tw + pad * 2, y0 + th + pad * 2], fill=(255, 214, 0))
    draw.text((x0 + pad, y0 + pad - 10), brand, font=f_brand, fill=(10, 10, 10))

    f_ep = ImageFont.truetype(FONT_BLACK, 56)
    ep_txt = f"#{args.ep}"
    tw2, th2 = text_size(draw, ep_txt, f_ep)
    bx1, by0 = W - 64, 64
    draw.rectangle([bx1 - tw2 - 48, by0, bx1, by0 + th2 + 44], fill=(214, 32, 32))
    draw.text((bx1 - tw2 - 24, by0 + 12), ep_txt, font=f_ep, fill=(255, 255, 255))

    f_head = ImageFont.truetype(FONT_BLACK, 88)
    line_h = 104
    y = H - 120 - line_h * len(args.line)
    for line in args.line:
        tw3, _ = text_size(draw, line, f_head, stroke=7)
        draw.text(((W - tw3) // 2, y), line, font=f_head,
                  fill=(255, 255, 255), stroke_width=7, stroke_fill=(0, 0, 0))
        y += line_h

    f_tick = ImageFont.truetype(FONT_BOLD, 28)
    tick_h = 64
    draw.rectangle([0, H - tick_h, W, H], fill=(255, 214, 0))
    tw4, th4 = text_size(draw, args.ticker, f_tick)
    draw.text(((W - tw4) // 2, H - tick_h + (tick_h - th4) // 2 - 4),
              args.ticker, font=f_tick, fill=(10, 10, 10))

    im.save(args.out, "PNG")
    print(args.out)


if __name__ == "__main__":
    main()
