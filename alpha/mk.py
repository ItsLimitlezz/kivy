# writes the comparison pictures into pics/ : with transparency (t-*) and without (o-*)
import glob
import os
import struct
import zlib

import numpy as np
from PIL import Image, ImageCms

os.makedirs('pics', exist_ok=True)
N = 256
y, x = np.mgrid[0:N, 0:N].astype(np.uint8)
rgb = np.dstack([x, 255 - x, (x.astype(int) * 7 % 256).astype(np.uint8)])
rgba = np.dstack([rgb, y])          # every alpha (rows) with every value (columns)
im = Image.fromarray(rgba, 'RGBA')
op = Image.fromarray(rgb, 'RGB')


def chunk(kind, data):
    c = kind + data
    return struct.pack('>I', len(data)) + c + struct.pack('>I', zlib.crc32(c))


def png(name, w, h, depth, ctype, rows, extra=b''):
    raw = b''.join(b'\0' + r for r in rows)
    with open('pics/' + name, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n'
                + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, depth, ctype, 0, 0, 0))
                + extra + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b''))


# --- with transparency
im.save('pics/t-rgba.png')
im.save('pics/t-rgba.webp', lossless=True, exact=True)
im.save('pics/t-rgba.tiff')
im.save('pics/t-lossy.webp', quality=90)
Image.fromarray(np.dstack([x, y]), 'LA').save('pics/t-la.png')
a16 = np.dstack([c.astype('>u2') * 257 for c in rgba.transpose(2, 0, 1)]).astype('>u2')
png('t-rgba16.png', N, N, 16, 6, [a16[i].tobytes() for i in range(N)])
png('t-gama.png', N, N, 8, 6, [rgba[i].tobytes() for i in range(N)],
    chunk(b'gAMA', struct.pack('>I', 45455)))
png('t-srgb.png', N, N, 8, 6, [rgba[i].tobytes() for i in range(N)],
    chunk(b'sRGB', b'\0'))
pal = b''.join(bytes([i, 255 - i, i * 7 % 256]) for i in range(256))
png('t-pal.png', N, N, 8, 3, [bytes([(i + j) % 256 for i in range(N)]) for j in range(N)],
    chunk(b'PLTE', pal) + chunk(b'tRNS', bytes(range(256))))
png('t-key.png', N, N, 8, 2, [rgb[i].tobytes() for i in range(N)],
    chunk(b'tRNS', struct.pack('>HHH', 10, 245, 70)))
png('t-graykey.png', N, N, 8, 0, [x[i].tobytes() for i in range(N)],
    chunk(b'tRNS', struct.pack('>H', 10)))
srgb = ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
im.save('pics/t-iccsrgb.png', icc_profile=srgb)
P = '/System/Library/ColorSync/Profiles/'
for key, name in (('p3', 'Display P3.icc'), ('adobe', 'AdobeRGB1998.icc')):
    if os.path.exists(P + name):
        icc = open(P + name, 'rb').read()
        im.save('pics/t-icc%s.png' % key, icc_profile=icc)
        op.save('pics/o-icc%s.png' % key, icc_profile=icc)
        op.save('pics/o-icc%s.jpg' % key, icc_profile=icc, quality=95)
gif = im.quantize(255)
im.convert('RGBA').save('pics/t-gif.gif')
im.resize((64, 64)).save('pics/t-ico.ico', sizes=[(64, 64)])
im.resize((128, 128)).save('pics/t-icns.icns')
Image.fromarray(np.dstack([rgb, np.full((N, N), 255, np.uint8)]), 'RGBA').save('pics/t-alpha255.png')

# --- without
op.save('pics/o-rgb.png'); op.save('pics/o-rgb.jpg', quality=95)
op.save('pics/o-rgb.bmp'); op.save('pics/o-rgb.tiff'); op.save('pics/o-rgb.webp', quality=90)
op.save('pics/o-rgbll.webp', lossless=True); op.save('pics/o-rgb.gif')
op.save('pics/o-iccsrgb.jpg', icc_profile=srgb)
op.convert('L').save('pics/o-gray.jpg', quality=95); op.convert('L').save('pics/o-gray.png')
op.convert('CMYK').save('pics/o-cmyk.jpg', quality=95)
op.convert('1').save('pics/o-1bit.png'); op.convert('P').save('pics/o-pal.png')
o16 = a16[:, :, :3]
png('o-rgb16.png', N, N, 16, 2, [o16[i].tobytes() for i in range(N)])
# odd sizes
im.crop((100, 60, 133, 77)).save('pics/t-33x17.png')
op.crop((100, 60, 133, 77)).save('pics/o-33x17.png')
im.crop((100, 100, 101, 101)).save('pics/t-1x1.png')
print(len(glob.glob('pics/*')), 'pictures', Image.__version__)
