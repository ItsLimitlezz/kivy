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
for n in ('kivy-image-loading.gif', 'kivy-simple_cv_joint_animated.gif'):
    total = P.open(n).n_frames
    for how in ('file', 'memory'):
        try:
            if how == 'file': im = ImageLoader.load(n, keep_data=True); im = getattr(im, 'image', im)
            else: im = CI(io.BytesIO(open(n, 'rb').read()), ext='gif', keep_data=True).image
            print('RESULT', f'{n:36} {how:6} {type(im).__name__:20} {len(im._data)} of {total} frames')
        except Exception as e: print('RESULT', n, how, type(e).__name__, e)
for n in ('kivy-image-loading.gif', 'kivy-simple_cv_joint_animated.gif'):
    try:
        im = ImageLoader.load(n, keep_data=True, image_provider='pil'); im = getattr(im, 'image', im)
        print('RESULT', f'{n:36} asked for pil {type(im).__name__:20} {len(im._data)} of {P.open(n).n_frames} frames')
    except Exception as e: print('RESULT', n, 'asked for pil', type(e).__name__, e)
F = [P.new('RGBA', (8, 8), c) for c in ((255, 0, 0, 255), (0, 255, 0, 255), (0, 0, 255, 255))]
F[0].save('anim.webp', save_all=True, append_images=F[1:], duration=100, lossless=True)
for how in ('file', 'memory'):
    try:
        if how == 'file': im = ImageLoader.load('anim.webp', keep_data=True); im = getattr(im, 'image', im)
        else: im = CI(io.BytesIO(open('anim.webp', 'rb').read()), ext='webp', keep_data=True).image
        print('RESULT', f'anim.webp {how:6} {type(im).__name__:20} {len(im._data)} of 3 frames')
    except Exception as e: print('RESULT', 'anim.webp', how, type(e).__name__, e)
