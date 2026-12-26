# compares the data of old, a, b (and c) with each other and with Pillow
import os
import sys

import numpy as np
from PIL import Image

labels = [l for l in ('old', 'a', 'b', 'c') if os.path.isdir('out/' + l)]


def get(label, name):
    try:
        d = open('out/%s/%s' % (label, name), 'rb').read()
    except OSError:
        return None
    i = d.index(b'\n'); w, h = map(int, d[:i].split())
    return np.frombuffer(d[i + 1:], np.uint8).reshape(h, w, 4).astype(int)


def dark(p):       # what the old loader does with straight colours
    q = p.copy(); q[..., :3] = (p[..., :3] * p[..., 3:] + 127) // 255; return q


for name in sorted(os.listdir('pics')):
    d = {l: get(l, name) for l in labels}
    old = d['old']
    if old is None:
        print('%-16s not loaded' % name); continue
    im = Image.open('pics/' + name)
    if im.mode in ('I;16', 'I'):
        pil = None
    else:
        pil = np.asarray(im.convert('RGBA')).astype(int)
    line = '%-16s' % name
    if pil is not None and pil.shape == old.shape:
        v = pil[..., 3] > 0
        line += ' old-pil %3d' % (abs(old - pil)[v].max() if v.any() else 0)
        line += ' old-dark(pil) %3d' % abs(old - dark(pil))[v].max()
    for l in labels[1:]:
        n = d[l]
        if n is None:
            line += ' | %s NOT LOADED' % l; continue
        line += ' | %s same %d' % (l, (n == old).all())
        line += ' alpha %d' % abs(n - old)[..., 3].max()
        line += ' dark(new)-old %d' % abs(dark(n) - old).max()
        if pil is not None and pil.shape == n.shape:
            e = abs(n - pil)[..., :3].max(axis=2); al = pil[..., 3]
            for lo, hi in ((1, 15), (16, 63), (64, 255)):
                s = (al >= lo) & (al <= hi)
                if s.any():
                    line += ' [%d-%d] %d' % (lo, hi, e[s].max())
            z = al == 0
            if z.any():
                line += ' a0 %s' % ('kept' if (n[z] == pil[z]).all() else 'zero' if (n[z] == 0).all() else 'other')
    print(line)
