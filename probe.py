# which loader takes an animated picture, and how many of its three frames does it read?
import os, io, sys, platform
os.environ['KIVY_NO_ARGS'] = '1'; os.environ['KIVY_NO_CONSOLELOG'] = '1'
import kivy
from PIL import Image as P, __version__ as pv
from kivy.core.image import ImageLoader, Image as CI
print('RESULT', platform.platform(), platform.machine(), 'python', platform.python_version(), 'kivy', kivy.__version__, 'pillow', pv)
print('RESULT loaders', [x.__name__ for x in ImageLoader.loaders])
for x in ImageLoader.loaders:
    if 'ImageIO' in x.__name__: print('RESULT ImageIO takes', sorted(x.extensions()))
C = [(255, 0, 0, 255), (0, 255, 0, 255), (0, 0, 255, 255)]
F = [P.new('RGBA', (8, 8), c) for c in C]
for ext, kw in (('gif', {}), ('png', {}), ('webp', {'lossless': True}), ('tiff', {})):
    n = 'anim.' + ext
    F[0].save(n, save_all=True, append_images=F[1:], **({'duration': 100} if ext != 'tiff' else {}), **kw)
    try:
        im = ImageLoader.load(n, keep_data=True)
        im = getattr(im, 'image', im)
        print('RESULT', f'{ext:5} file   {type(im).__name__:20} frames {len(im._data)}')
    except Exception as e: print('RESULT', ext, 'file', type(e).__name__, e)
    try:
        im = CI(io.BytesIO(open(n, 'rb').read()), ext=ext, keep_data=True).image
        print('RESULT', f'{ext:5} memory {type(im).__name__:20} frames {len(im._data)}')
    except Exception as e: print('RESULT', ext, 'memory', type(e).__name__, e)
