# more questions about the Mac loader; usage: more.py <old|new> <what>
import io, os, sys, time
os.environ.update(KIVY_NO_ARGS='1', KIVY_LOG_MODE='PYTHON', KIVY_GL_BACKEND='mock')
from kivy.core.image.img_imageio import ImageLoaderImageIO as Mac
from kivy.core.image.img_pil import ImageLoaderPIL as Pil
which, what = sys.argv[1:3]
def say(*a): print('MORE', which, *a, flush=True)
if what.startswith('bad'):
    data = {'bad-empty': b'', 'bad-text': b'not a picture', 'bad-cut': open('pics/s-rgba.png', 'rb').read()[:60], 'bad-cutgif': open('pics/opaque.gif', 'rb').read()[:900]}[what]
    try: x = Mac('m', ext='png', inline=True, rawdata=io.BytesIO(data), keep_data=True); say(what, 'loaded', len(x._data))
    except Exception as e: say(what, type(e).__name__, e)
elif what == 'speed':
    exec(compile(open('mkanim.py').read().replace("os.makedirs('pics', exist_ok=True); os.chdir('pics')", '').split("save('opaque.gif'")[0].split('import os, sys\n')[1], 'mk', 'exec'))
    import random
    for size in (64, 500):
        for n in (15, 30, 60, 120):
            f = [P.new('RGB', (size, size), (30, 60, 90)) for _ in range(n)]
            for i, im in enumerate(f): D.Draw(im).rectangle((i, i // 2, i + 20, i // 2 + 20), (255, i, 0))
            f[0].save('p.gif', save_all=True, append_images=f[1:], duration=50)
            f[0].save('p.webp', save_all=True, append_images=f[1:], duration=50, lossless=True); f[0].save('p.png', save_all=True, append_images=f[1:], duration=50)
            for fn in ('p.gif', 'p.webp', 'p.png'):
                r = []
                for cls in (Mac, Pil):
                    b = []
                    for _ in range(3):
                        t = time.perf_counter(); k = len(cls(fn, keep_data=True)._data); b.append(time.perf_counter() - t)
                    r.append(f'{cls.__name__[11:]} {k} frames {min(b) * 1000:.0f} ms')
                say(f'{size}x{size}', n, fn, *r)
elif what == 'drawn':
    s = open('mkanim.py').read(); exec(compile(s, 'mk', 'exec'))
    for f in ('clear-d2b1.png', 'clear-d1b1.png', 'clear-d0b1.png', 'clear.png', 'clear-d1.gif', 'clear-d2.gif', 'clear-d3.gif', 'clear.webp'):
        for cls in (Mac, Pil):
            r = []
            for d, o in zip(cls(f, keep_data=True)._data, clear):
                a, b = bytes(d.data), o.tobytes(); r.append(sum(a[i:i + 4] != b[i:i + 4] and bool(a[i + 3] or b[i + 3]) for i in range(0, len(b), 4)))
            say(f, cls.__name__[11:], 'pixels that differ from the drawn frames', r)
