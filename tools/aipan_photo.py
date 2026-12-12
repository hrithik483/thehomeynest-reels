"""Aipan Luxe photo post / carousel builder for The Homey Nest.

Usage (from the repo root):
    python3 tools/aipan_photo.py spec.json out_prefix
Writes out_prefix-1.jpg, out_prefix-2.jpg ... (1080x1350, 4:5).

spec.json example:
{
  "slides": [
    {"photo": "assets/photos/twinwide.jpg", "title": "The twin room", "caption": "two single beds, its own bathroom"},
    {"photo": "assets/photos/kainchi.jpg", "title": "Kainchi Dham", "caption": "about 1 h 30 min by car", "credit": "Photo: used with permission"}
  ],
  "end": {"headline": "One calm base", "line": "Kaladhungi  ·  on the way to Jim Corbett"}
}

Same look as the reels: rice-white ground, geru dotted border with rosette
corners, turmeric dots around a temple arch, Rozha One / Hind / Kalam.
Key content stays inside the centred 3:4 zone (Instagram grid crop).
Images are saved without EXIF (no location data).
"""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(ROOT, 'assets', 'fonts') + '/'
W, H, S = 1080, 1350, 2
RICE = (251, 244, 233); GERU = (163, 57, 42); INK = (43, 29, 22)
TUR = (214, 160, 60); FOREST = (30, 58, 47); MUTED = (107, 82, 68)
AX0, AX1, AY0, AY1 = 190, 890, 190, 1010
R = (AX1 - AX0) // 2


def font(n, s): return ImageFont.truetype(F + n, s * S)


def centred(d, t, f, y, fill):
    tw = d.textlength(t, font=f); d.text(((W * S - tw) / 2, y * S), t, font=f, fill=fill)


def frame(with_arch=True):
    img = Image.new('RGB', (W * S, H * S), RICE); d = ImageDraw.Draw(img)
    ins, step = 44, 22
    x0, y0, x1, y1 = ins, ins, W - ins, H - ins
    for (ax, ay), (bx, by) in [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]:
        n = int(math.hypot(bx - ax, by - ay) // step)
        for i in range(n):
            x, y = ax + (bx - ax) * i / n, ay + (by - ay) * i / n; r = 4 * S
            d.ellipse([x * S - r, y * S - r, x * S + r, y * S + r], fill=GERU)
    for cx, cy in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]:
        cx, cy = cx * S, cy * S
        for i in range(8):
            a = i * math.pi / 4; x, y = cx + math.cos(a) * 14 * S, cy + math.sin(a) * 14 * S; r = 5 * S
            d.ellipse([x - r, y - r, x + r, y + r], fill=GERU)
        d.ellipse([cx - 6 * S, cy - 6 * S, cx + 6 * S, cy + 6 * S], fill=TUR)
    centred(d, 'The Homey Nest', font('RozhaOne-Regular.ttf', 34), 92, GERU)
    if with_arch:
        cx = (AX0 + AX1) / 2; cy = AY0 + R; r = R + 18
        for i in range(61):
            a = math.pi + i * math.pi / 60; x, y = cx + math.cos(a) * r, cy + math.sin(a) * r
            d.ellipse([(x - 2.4) * S, (y - 2.4) * S, (x + 2.4) * S, (y + 2.4) * S], fill=TUR)
        yy = cy
        while yy <= AY1 + 18:
            for x in (AX0 - 18, AX1 + 18):
                d.ellipse([(x - 2.4) * S, (yy - 2.4) * S, (x + 2.4) * S, (yy + 2.4) * S], fill=TUR)
            yy += 15.5
    return img, d


def slide(sp):
    img, d = frame()
    ph = Image.open(os.path.join(ROOT, sp['photo'])).convert('RGB')
    ph = ImageOps.fit(ph, ((AX1 - AX0) * S, (AY1 - AY0) * S), Image.LANCZOS)
    m = Image.new('L', ph.size, 0); dm = ImageDraw.Draw(m)
    dm.pieslice([0, 0, ph.size[0] - 1, ph.size[0] - 1], 180, 360, fill=255)
    dm.rectangle([0, R * S, ph.size[0] - 1, ph.size[1] - 1], fill=255)
    img.paste(ph, (AX0 * S, AY0 * S), m)
    centred(d, sp['title'], font('RozhaOne-Regular.ttf', 56), 1056, GERU)
    if sp.get('caption'):
        centred(d, sp['caption'], font('Kalam-Regular.ttf', 38), 1136, INK)
    if sp.get('credit'):
        centred(d, sp['credit'], font('Hind-Regular.ttf', 20), 1218, MUTED)
    return img


def end_slide(e):
    img, d = frame(with_arch=False)
    logo = Image.open(os.path.join(ROOT, 'assets', 'logo.png')).convert('RGBA')
    ls = 260 * S; logo = logo.resize((ls, int(logo.height * ls / logo.width)), Image.LANCZOS)
    img.paste(logo, ((W * S - ls) // 2, 330 * S), logo)
    centred(d, e['headline'], font('RozhaOne-Regular.ttf', 64), 680, GERU)
    centred(d, e['line'], font('Hind-Regular.ttf', 30), 780, INK)
    f3 = font('Hind-SemiBold.ttf', 32); t = 'BOOK  ·  LINK IN BIO'; tw = d.textlength(t, font=f3)
    px, py = 42 * S, 20 * S; bx0 = (W * S - tw) / 2 - px; by0 = 870 * S
    d.rounded_rectangle([bx0, by0, bx0 + tw + 2 * px, by0 + 32 * S + 2 * py], radius=38 * S, fill=FOREST)
    d.text((bx0 + px, by0 + py - 4 * S), t, font=f3, fill=RICE)
    return img


def main(spec_path, prefix):
    spec = json.load(open(spec_path))
    imgs = [slide(s) for s in spec['slides']]
    if spec.get('end'):
        imgs.append(end_slide(spec['end']))
    for i, im in enumerate(imgs, 1):
        out = '%s-%d.jpg' % (prefix, i)
        im.resize((W, H), Image.LANCZOS).save(out, quality=90)  # no EXIF written
        print(out)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
