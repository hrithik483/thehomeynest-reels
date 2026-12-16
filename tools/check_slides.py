#!/usr/bin/env python3
"""Refuse posts with repeated pictures.

    python3 tools/check_slides.py slide-1.jpg slide-2.jpg ...          # within one post
    python3 tools/check_slides.py --recent 21 slide-1.jpg ...          # also against photos/ from the last N days

Two images count as the same when both their 16x16 difference hash is close
(<= 12 of 256 bits) and their small greyscale versions differ by less than 10
on average. The Aipan frame and the end card are masked out, so only the
picture inside the arch or card is compared. Exit 1 if any pair matches.
"""
import argparse, datetime, glob, os, re, sys
from PIL import Image
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def core(path):
    im = Image.open(path).convert('L').resize((1080, 1350))
    return im.crop((150, 170, 930, 1010))  # inside the border, above the title


def sig(path):
    c = core(path)
    d = np.asarray(c.resize((17, 16), Image.LANCZOS), dtype=np.int16)
    bits = (d[:, 1:] > d[:, :-1]).flatten()
    small = np.asarray(c.resize((64, 64), Image.LANCZOS), dtype=np.int16)
    return bits, small


def same(a, b):
    ham = int((a[0] != b[0]).sum()); mad = float(np.abs(a[1] - b[1]).mean())
    return ham <= 12 and mad < 10, ham, mad


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('files', nargs='+'); ap.add_argument('--recent', type=int, default=0)
    x = ap.parse_args()
    sigs = {f: sig(f) for f in x.files}
    bad = []
    fs = list(sigs)
    for i in range(len(fs)):
        for j in range(i + 1, len(fs)):
            s, ham, mad = same(sigs[fs[i]], sigs[fs[j]])
            if s:
                bad.append((fs[i], fs[j], ham, mad))
    if x.recent:
        cut = datetime.date.today() - datetime.timedelta(days=x.recent)
        mine = {os.path.abspath(f) for f in x.files}
        for p in glob.glob(os.path.join(ROOT, 'photos', '*.jpg')):
            m = re.match(r'(\d{4}-\d{2}-\d{2})', os.path.basename(p))
            if not m or os.path.abspath(p) in mine or datetime.date.fromisoformat(m.group(1)) < cut:
                continue
            sp = sig(p)
            for f in fs:
                s, ham, mad = same(sigs[f], sp)
                if s:
                    bad.append((f, os.path.relpath(p, ROOT), ham, mad))
    for a, b, ham, mad in bad:
        print('SAME PICTURE: %s  ==  %s  (hash diff %d, pixel diff %.1f)' % (a, b, ham, mad))
    if bad:
        sys.exit(1)
    print('OK: %d slides, no repeats' % len(fs))


if __name__ == '__main__':
    main()
