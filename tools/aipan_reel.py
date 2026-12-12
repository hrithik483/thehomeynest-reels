"""Aipan Luxe reel builder for The Homey Nest.

Usage (from the repo root):
    python3 tools/aipan_reel.py spec.json out.mp4

spec.json example:
{
  "title": ["The little", "things"],
  "subtitle": "we kept ready for you",
  "shots": [
    {"clip": "assets/clips/IMG_2614.mp4", "start": 0.6, "caption": "A book by the bed"},
    {"photo": "assets/photos/kainchi.jpg", "caption": "Kainchi Dham", "credit": "Photo used with permission"}
  ],
  "end": {"headline": "Small things, done right.",
          "line": "2 rooms  ·  2 bathrooms  ·  parking for 2 cars"},
  "clink_at_shot": 5
}

Look (do not change without Hritik): rice-white ground, geru dotted border that
paints itself on dot by dot, rosette corners, fine turmeric dots around a temple
arch, Rozha One / Hind / Kalam, slow footage (1.25x slower), soft bell sound.
Output is encoded for the Instagram API (H.264 High, <=4 Mbps, closed GOP,
AAC 128k, faststart) with no location metadata.
"""
import glob, json, math, os, subprocess, sys, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(ROOT, 'assets', 'fonts') + '/'
W, H, S = 1080, 1920, 2
RICE = (251, 244, 233); GERU = (163, 57, 42); INK = (43, 29, 22)
TUR = (214, 160, 60); FOREST = (30, 58, 47); MUTED = (107, 82, 68)
AX0, AX1, AY0, AY1 = 150, 930, 330, 1450
AW, AH = AX1 - AX0, AY1 - AY0
R = AW // 2
SHOT, INTRO, END, XF = 1.9, 2.2, 2.8, 0.35


def font(name, size):
    return ImageFont.truetype(F + name, size * S)


def centred(d, text, f, y, fill):
    tw = d.textlength(text, font=f)
    d.text(((W * S - tw) / 2, y * S), text, font=f, fill=fill)


INS, STEP = 52, 24


def dots():
    x0, y0, x1, y1 = INS, INS, W - INS, H - INS
    pts = []
    for (ax, ay), (bx, by) in [((W / 2, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)),
                               ((x0, y1), (x0, y0)), ((x0, y0), (W / 2, y0))]:
        n = int(math.hypot(bx - ax, by - ay) // STEP)
        pts += [(ax + (bx - ax) * i / n, ay + (by - ay) * i / n) for i in range(n)]
    return pts


DOTS = dots()
CORNERS = [(INS, INS), (W - INS, INS), (W - INS, H - INS), (INS, H - INS)]


def border(img, n, ros):
    d = ImageDraw.Draw(img)
    for x, y in DOTS[:n]:
        r = 4.5 * S
        d.ellipse([x * S - r, y * S - r, x * S + r, y * S + r], fill=GERU)
    if ros > 0:
        for cx, cy in CORNERS:
            cx, cy = cx * S, cy * S
            for i in range(8):
                a = i * math.pi / 4
                x, y = cx + math.cos(a) * 16 * S, cy + math.sin(a) * 16 * S
                rr = 6 * S * ros
                d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=GERU)
            rr = 7 * S * ros
            d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=TUR)


def base():
    img = Image.new('RGB', (W * S, H * S), RICE)
    d = ImageDraw.Draw(img)
    r = R + 22; cx = (AX0 + AX1) / 2; cy = AY0 + R
    for i in range(61):
        a = math.pi + i * math.pi / 60
        x, y = cx + math.cos(a) * r, cy + math.sin(a) * r
        d.ellipse([(x - 2.6) * S, (y - 2.6) * S, (x + 2.6) * S, (y + 2.6) * S], fill=TUR)
    yy = cy
    while yy <= AY1 + 22:
        for x in (AX0 - 22, AX1 + 22):
            d.ellipse([(x - 2.6) * S, (yy - 2.6) * S, (x + 2.6) * S, (yy + 2.6) * S], fill=TUR)
        yy += 16.4
    centred(d, 'The Homey Nest', font('RozhaOne-Regular.ttf', 46), 150, GERU)
    centred(d, 'KALADHUNGI  ·  ON THE WAY TO JIM CORBETT', font('Hind-Medium.ttf', 24), 222, MUTED)
    return img


def small(img):
    return img.resize((W, img.height // S), Image.LANCZOS)


def synth_audio(path, total, clink_t):
    sr = 48000; n = int(sr * total)
    rng = np.random.default_rng(7)
    out = np.zeros((n, 2))
    w = np.cumsum(rng.standard_normal(n)); w -= np.convolve(w, np.ones(4800) / 4800, 'same'); w /= np.abs(w).max()
    out += (w * 0.018)[:, None]

    def bell(t0, amp, f0):
        i0 = int(t0 * sr); L = int(5 * sr); tt = np.arange(L) / sr
        s = sum(a * np.sin(2 * np.pi * f0 * r * tt + r) * np.exp(-tt / d)
                for r, a, d in [(1, 1, 1.6), (2.0, .55, 1.1), (2.76, .4, .8), (5.4, .25, .45), (8.9, .12, .25)])
        s *= np.minimum(1, tt / 0.003) * amp
        e = min(n, i0 + L); out[i0:e, 0] += s[:e - i0] * 0.95; out[i0:e, 1] += s[:e - i0]

    def clink(t0, amp):
        i0 = int(t0 * sr); L = int(0.6 * sr); tt = np.arange(L) / sr
        s = sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt / d) for f, d in [(3150, .12), (4720, .08), (6900, .05)]) * amp
        e = min(n, i0 + L); out[i0:e] += s[:e - i0, None]

    bell(0.25, 0.32, 528)
    if clink_t is not None:
        clink(clink_t, 0.10)
    bell(total - END + 0.1, 0.2, 396)
    k = int(0.8 * sr); out[-k:] *= np.linspace(1, 0, k)[:, None]
    out /= max(1, np.abs(out).max() / 0.7)
    with wave.open(path, 'wb') as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(sr)
        f.writeframes((out * 32767).astype('<i2').tobytes())


def run(cmd):
    subprocess.run(cmd, check=True, stdin=subprocess.DEVNULL)


def main(spec_path, out):
    spec = json.load(open(spec_path))
    tmp = tempfile.mkdtemp(prefix='aipan_')
    os.makedirs(tmp + '/border')
    bg = base(); b_full = bg.copy(); border(b_full, len(DOTS), 1)
    small(b_full).save(tmp + '/bg.png')
    for k in range(50):
        im = bg.copy()
        border(im, min(len(DOTS), int(len(DOTS) * min(1, (k + 1) / 42))), 0 if k < 36 else min(1, (k - 35) / 6))
        small(im).save(tmp + '/border/%03d.png' % k)
    m = Image.new('L', (AW * S, AH * S), 0); dm = ImageDraw.Draw(m)
    dm.pieslice([0, 0, AW * S - 1, AW * S - 1], 180, 360, fill=255); dm.rectangle([0, R * S, AW * S - 1, AH * S - 1], fill=255)
    m.resize((AW, AH), Image.LANCZOS).save(tmp + '/mask.png')
    t = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    for i, line in enumerate(spec['title']):
        centred(d, line, font('RozhaOne-Regular.ttf', 92), 760 + i * 120, GERU)
    if spec.get('subtitle'):
        centred(d, spec['subtitle'], font('Kalam-Regular.ttf', 44), 760 + len(spec['title']) * 120 + 30, INK)
    small(t).save(tmp + '/intro.png')
    e = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(e)
    logo = Image.open(os.path.join(ROOT, 'assets', 'logo.png')).convert('RGBA')
    ls = 300 * S; logo = logo.resize((ls, int(logo.height * ls / logo.width)), Image.LANCZOS)
    e.paste(logo, ((W * S - ls) // 2, 560 * S), logo)
    centred(d, spec['end']['headline'], font('RozhaOne-Regular.ttf', 70), 960, GERU)
    centred(d, spec['end']['line'], font('Hind-Regular.ttf', 32), 1075, INK)
    f3 = font('Hind-SemiBold.ttf', 34); txt = 'BOOK  ·  LINK IN BIO'; tw = d.textlength(txt, font=f3)
    px, py = 44 * S, 22 * S; bx0 = (W * S - tw) / 2 - px; by0 = 1170 * S
    d.rounded_rectangle([bx0, by0, bx0 + tw + 2 * px, by0 + 34 * S + 2 * py], radius=40 * S, fill=FOREST)
    d.text((bx0 + px, by0 + py - 4 * S), txt, font=f3, fill=RICE)
    small(e).save(tmp + '/end.png')

    E = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', '-r', '30', '-an']
    segs = [tmp + '/s0.mp4']
    run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', tmp + '/border/%03d.png', '-loop', '1', '-i', tmp + '/intro.png',
         '-filter_complex', '[0:v]tpad=stop_mode=clone:stop_duration=1[b];[1:v]format=rgba,fade=in:st=0.5:d=0.6:alpha=1[t];[b][t]overlay=0:0,format=yuv420p',
         '-t', str(INTRO)] + E + [segs[0]])
    for i, sh in enumerate(spec['shots']):
        c = Image.new('RGBA', (W * S, 300 * S), (0, 0, 0, 0))
        centred(ImageDraw.Draw(c), sh['caption'], font('Kalam-Regular.ttf', 58), 20, INK)
        if sh.get('credit'):  # e.g. "Photo used with permission" for licensed place photos
            centred(ImageDraw.Draw(c), sh['credit'], font('Hind-Regular.ttf', 24), 122, MUTED)
        c.resize((W, 300), Image.LANCZOS).save(tmp + '/cap%d.png' % i)
        seg = tmp + '/s%d.mp4' % (i + 1); segs.append(seg)
        if 'clip' in sh:
            src = ['-ss', str(sh.get('start', 0)), '-i', os.path.join(ROOT, sh['clip'])]
            vf = '[1:v]fps=30,setpts=1.25*PTS,scale=780:-2,crop=780:1120,format=rgba[c]'
        else:
            src = ['-loop', '1', '-framerate', '30', '-i', os.path.join(ROOT, sh['photo'])]
            vf = ("[1:v]scale=-2:1300,crop=900:1300,zoompan=z='1+0.0009*on':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=780x1120:fps=30,format=rgba[c]")
        run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', tmp + '/bg.png'] + src +
            ['-loop', '1', '-i', tmp + '/mask.png', '-loop', '1', '-i', tmp + '/cap%d.png' % i, '-filter_complex',
             vf + ';[2:v]format=gray[m];[c][m]alphamerge[cm];[0:v][cm]overlay=150:330[a];'
             '[3:v]format=rgba,fade=in:st=0.2:d=0.35:alpha=1[t];[a][t]overlay=0:1475,format=yuv420p', '-t', str(SHOT)] + E + [seg])
    seg = tmp + '/s%d.mp4' % (len(segs)); segs.append(seg)
    run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', tmp + '/bg.png', '-loop', '1', '-i', tmp + '/end.png', '-filter_complex',
         '[1:v]format=rgba,fade=in:st=0.1:d=0.5:alpha=1[t];[0:v][t]overlay=0:0,format=yuv420p', '-t', str(END)] + E + [seg])

    total = INTRO + SHOT * len(spec['shots']) + END - XF * (len(segs) - 1)
    k = spec.get('clink_at_shot')
    synth_audio(tmp + '/amb.wav', total, None if k is None else INTRO - XF + (k - 1) * (SHOT - XF) + 0.15)
    fc, prev, off = '', '[0:v]', INTRO - XF
    for j in range(1, len(segs)):
        fc += '%s[%d:v]xfade=transition=fade:duration=%s:offset=%.2f[v%d];' % (prev, j, XF, off, j)
        prev = '[v%d]' % j; off += SHOT - XF
    cmd = ['ffmpeg', '-v', 'error', '-y']
    for s in segs: cmd += ['-i', s]
    cmd += ['-i', tmp + '/amb.wav', '-filter_complex', fc.rstrip(';'), '-map', prev, '-map', '%d:a' % len(segs),
            '-map_metadata', '-1', '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'veryfast', '-b:v', '3500k', '-maxrate', '4000k',
            '-bufsize', '8000k', '-g', '60', '-keyint_min', '60', '-sc_threshold', '0', '-flags', '+cgop', '-pix_fmt', 'yuv420p', '-r', '30',
            '-c:a', 'aac', '-b:a', '128k', '-ac', '2', '-ar', '48000', '-movflags', '+faststart', '-shortest', out]
    run(cmd)
    print(out, round(total, 2), 's')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
