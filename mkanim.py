# animated pictures with partial frames, transparency and every way to clear a frame; and pictures with one frame
import os, sys
from PIL import Image as P, ImageDraw as D, features
os.makedirs('pics', exist_ok=True); os.chdir('pics')
W = 64
def bg():
    im = P.new('RGBA', (W, W)); px = im.load()
    for y in range(W):
        for x in range(W): px[x, y] = (x * 4 // 32 * 32, y * 4 // 32 * 32, 96, 255)
    return im
def moving(base, alpha=255, n=8):
    out = []
    for i in range(n):
        im = base.copy(); D.Draw(im).rectangle((4 + i * 6, 10 + i * 3, 16 + i * 6, 24 + i * 3), (255, 32 * i, 0, alpha)); out.append(im)
    return out
opaque = moving(bg()); clear = moving(P.new('RGBA', (W, W), (0, 0, 0, 0))); semi = moving(P.new('RGBA', (W, W), (0, 0, 0, 0)), 128)
def save(name, f, **k): f[0].save(name, save_all=True, append_images=f[1:], duration=100, **k)
save('opaque.gif', opaque)
for d in (1, 2, 3): save(f'clear-d{d}.gif', clear, disposal=d)
save('opaque.png', opaque); save('clear.png', clear); save('semi.png', semi)
save('clear-d1b1.png', clear, disposal=1, blend=1); save('clear-d2b1.png', clear, disposal=2, blend=1); save('clear-d0b1.png', clear, disposal=0, blend=1)
save('opaque.webp', opaque, lossless=True); save('clear.webp', clear, lossless=True); save('semi.webp', semi, lossless=True)
save('small.webp', opaque, lossless=True, minimize_size=True)
if features.check('avif'): save('opaque.avif', opaque, quality=100)
save('pages.tiff', opaque)
a = opaque[3]
a.save('s-rgba.png'); a.convert('RGB').save('s.jpg', quality=95); a.convert('RGB').save('s-rgb.png'); a.convert('L').save('s-l.png'); a.convert('P').save('s.gif'); a.save('s.webp', lossless=True); semi[3].save('s-semi.png'); semi[3].save('s-semi.webp', lossless=True); a.save('s.tiff'); a.convert('RGB').save('s.bmp')
a.save('s.ico', sizes=[(16, 16), (32, 32), (48, 48)]); a.resize((512, 512)).save('s.icns')
f = moving(bg().resize((500, 500)), n=60); save('big.gif', f)
print('made', sorted(os.listdir('.')))
