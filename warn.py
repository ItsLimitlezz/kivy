# does Kivy say how to play an animated webp when only its first frame was loaded?
import io, logging, os, platform
os.environ['KIVY_NO_ARGS'] = '1'; os.environ.setdefault('KIVY_LOG_MODE', 'PYTHON')
import kivy
from kivy.logger import Logger
from PIL import Image as P
from kivy.core.image import ImageLoader, Image as CI
import kivy._version as v
print('WARN', platform.platform(), 'kivy', kivy.__version__, getattr(v, '__date__', ''), str(getattr(v, '__hash__', ''))[:60])
lines = []
class H(logging.Handler):
    def emit(self, r):
        if r.levelno >= logging.WARNING: lines.append(r.getMessage())
Logger.addHandler(H())
F = [P.new('RGBA', (8, 8), c) for c in ((255, 0, 0, 255), (0, 255, 0, 255), (0, 0, 255, 255))]
F[0].save('anim.webp', save_all=True, append_images=F[1:], duration=100, lossless=True)
F[0].save('static.webp', lossless=True)
for n in ('anim.webp', 'static.webp'):
    for p in (None, 'pil'):
        for how in ('file', 'memory'):
            lines.clear(); kw = {'image_provider': p} if p else {}
            try:
                if how == 'file': im = ImageLoader.load(n, keep_data=True, nocache=True, **kw); im = getattr(im, 'image', im)
                else: im = CI(io.BytesIO(open(n, 'rb').read()), ext='webp', keep_data=True, nocache=True, **kw).image
                print('WARN', f'{n:12} {how:7} asked for {str(p):5} -> {type(im).__name__:20} {len(im._data)} frame(s)', lines)
            except Exception as e: print('WARN', n, how, p, type(e).__name__, e)
print('WARN missing file ->', ImageLoader.load('missing.webp'))
