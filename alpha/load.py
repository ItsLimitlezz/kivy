# load.py LABEL: every picture through the loader, the data goes to out/LABEL; then the speed
import os
import sys
import time

os.environ['KIVY_LOG_MODE'] = 'PYTHON'
from kivy.core.image import ImageLoader
import kivy.core.image.img_imageio as m

label = sys.argv[1]
os.makedirs('out/' + label, exist_ok=True)
for name in sorted(os.listdir('pics')):
    for how in ('file', 'mem'):
        with open('pics/' + name, 'rb') as f:
            data = f.read()
        try:
            w, h, fmt, px = (m.load_image_data(('pics/' + name).encode()) if how == 'file'
                             else m.load_image_data(None, data))
        except Exception as e:
            print('LOAD', label, how, name, repr(e)); continue
        if how == 'file':
            keep = (w, h, px)
            with open('out/%s/%s' % (label, name), 'wb') as f:
                f.write(b'%d %d\n' % (w, h) + px)
        elif keep != (w, h, px):
            print('LOAD', label, name, 'memory and file differ')
for name in ('big-rgba.png', 'big-rgb.png', 'big-rgb.jpg', 'icon.png'):
    best = 9e9
    for _ in range(7 if 'big' in name else 300):
        t = time.perf_counter(); m.load_image_data(name.encode())
        best = min(best, time.perf_counter() - t)
    print('SPEED %-6s %-13s %8.3f ms' % (label, name, best * 1000))
