# save.py KIND LABEL: what the loader writes for a picture with transparency
import os
import sys

os.environ['KIVY_LOG_MODE'] = 'PYTHON'
import numpy as np
from PIL import Image
from kivy.core.image.img_imageio import ImageLoaderImageIO as L

kind = sys.argv[1]
src = np.asarray(Image.open('pics/t-rgba.png'))
if kind == 'odd':
    src = src[60:77, 100:133]
h, w = src.shape[:2]
ext = {'jpg': 'jpg', 'bmp': 'bmp', 'webp': 'webp', 'tiff': 'tiff'}.get(kind, 'png')
rgb = kind == 'rgb'
data = src[..., :3] if rgb else src
for flipped in (False, True):
    name = 'saved-%s-%s-%d.%s' % (sys.argv[2], kind, flipped, ext)
    L.save(name, w, h, 'rgb' if rgb else 'rgba', data.tobytes(), flipped, ext)
    im = Image.open(name)
    got = np.asarray(im.convert('RGBA')).astype(int)
    if flipped:
        got = got[::-1]
    want = src.astype(int).copy()
    if rgb:
        want[..., 3] = 255
    d = abs(got - want)
    print('SAVE', sys.argv[2], kind, 'flipped', flipped, open(name, 'rb').read(4), im.format, im.mode,
          'alpha off by', d[..., 3].max(), 'colours off by', d[..., :3].max())
