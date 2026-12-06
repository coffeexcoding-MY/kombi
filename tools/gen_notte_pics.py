#!/usr/bin/env python3
"""gen_notte_pics.py - writes apps/cluster_themes/hud/pics/notte_rpm.json: Notte's "1/min x1000" label, curved along the
gap between the rev counter's hub and its scale band (text layers can't follow a curve, so it ships as a picture, drawn
by an icon widget with "icon": "picture"). The pod's picture (notte_pod.json) came from the approved mockup's script.

    uv run --no-project --with pillow python tools/gen_notte_pics.py .
"""
import base64, json, math, os, sys, zlib
from PIL import Image, ImageDraw, ImageFont

W, H, R, CYO = 150, 46, 172.5, 14          # the picture; the text's radius; the arc's top this far down the picture
S = 4


def main(root):
    font = ImageFont.truetype(os.path.join(root, 'tools/fonts-src/Barlow-Medium.ttf'), 16 * S)
    text, track = '1/min x1000', 0.6 * S
    adv = [font.getlength(c) + track for c in text]
    total = sum(adv) - track
    out = Image.new('L', (W * S, H * S), 0)
    cx, cy = W * S / 2.0, (CYO + R) * S          # the circle's centre, below the picture
    x = -total / 2.0
    for c, a in zip(text, adv):
        mid = x + (a - track) / 2.0
        ang = mid / (R * S)                        # radians from 12 o'clock
        g = Image.new('L', (int(a) + 8 * S, 28 * S), 0)
        ImageDraw.Draw(g).text((g.width / 2.0, g.height / 2.0), c, font=font, fill=255, anchor='mm')
        g = g.rotate(-math.degrees(ang), resample=Image.BICUBIC, expand=True)
        px, py = cx + R * S * math.sin(ang), cy - R * S * math.cos(ang)
        tile = Image.new('L', out.size, 0)
        tile.paste(g, (int(round(px - g.width / 2.0)), int(round(py - g.height / 2.0))))
        out = _lighter(out, tile)
        x += a
    a = out.resize((W, H), Image.LANCZOS)
    im = Image.merge('RGBA', [Image.new('L', a.size, v) for v in (244, 246, 250)] + [a])
    dst = os.path.join(root, 'apps/cluster_themes/hud/pics/notte_rpm.json')
    json.dump({'w': W, 'h': H, 'z': base64.b64encode(zlib.compress(im.tobytes(), 9)).decode()}, open(dst, 'w'), separators=(',', ':'))
    print('wrote ' + dst)


def _lighter(a, b):
    from PIL import ImageChops
    return ImageChops.lighter(a, b)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.')
