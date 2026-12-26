import numpy as np
from PIL import Image
r = np.random.default_rng(1)
y, x = np.mgrid[0:2000, 0:2000]
a = np.dstack([x % 256, y % 256, (x + y) % 256, (x * 255 // 1999)]).astype(np.uint8)
a[::3, ::3, :3] = r.integers(0, 256, a[::3, ::3, :3].shape)
Image.fromarray(a, 'RGBA').save('big-rgba.png', compress_level=3)
Image.fromarray(a[:, :, :3]).save('big-rgb.png', compress_level=3)
Image.fromarray(a[:, :, :3]).save('big-rgb.jpg', quality=90)
Image.fromarray(a[500:564, 900:964], 'RGBA').save('icon.png')
