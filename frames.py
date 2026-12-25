# every frame of every picture: this loader against Kivy's own Pillow loader
import glob, io, json, os, sys, time, resource
os.environ.update(KIVY_NO_ARGS='1', KIVY_LOG_MODE='PYTHON', KIVY_GL_BACKEND='mock')
import kivy
from kivy.core.image.img_imageio import ImageLoaderImageIO as Mac
from kivy.core.image.img_pil import ImageLoaderPIL as Pil
which = sys.argv[1]
def get(cls, fn, how):
    try:
        l = cls(fn, keep_data=True) if how == 'file' else cls('m', ext=fn.split('.')[-1], inline=True, rawdata=io.BytesIO(open(fn, 'rb').read()), keep_data=True)
        out = []
        for d in l._data:
            b = bytes(d.data); n = len(b) // (d.width * d.height)
            if n == 3: b = b''.join(b[i:i + 3] + b'\xff' for i in range(0, len(b), 3))
            out.append((d.width, d.height, b))
        return out
    except Exception as e: return f'{type(e).__name__}: {e}'
def diff(a, b):
    if a[:2] != b[:2]: return f'size {a[:2]} / {b[:2]}'
    alpha = sum(x != y for x, y in zip(a[2][3::4], b[2][3::4]))
    m = c = 0
    for i in range(0, len(a[2]), 4):
        if a[2][i + 3] and b[2][i + 3]:
            d = max(abs(a[2][i + k] - b[2][i + k]) for k in range(3))
            if d: c += 1; m = max(m, d)
    return f'alpha {alpha} colour {c} (max {m})' if alpha or c else ''
keep = {}
for fn in sorted(glob.glob('pics/*')) + ['kivy-image-loading.gif', 'kivy-simple_cv_joint_animated.gif']:
    for how in ('file', 'memory'):
        a = get(Mac, fn, how); keep[f'{fn} {how}'] = a if isinstance(a, str) else [(w, h, b.hex()) for w, h, b in a]
        if fn.endswith('big.gif'): print('FRAMES', which, fn, how, a if isinstance(a, str) else len(a)); continue
        p = get(Pil, fn, how)
        if isinstance(a, str) or isinstance(p, str): print('FRAMES', which, f'{fn:36} {how:7}', 'mac:', a if isinstance(a, str) else len(a), '| pil:', p if isinstance(p, str) else len(p)); continue
        bad = [(i, d) for i, (x, y) in enumerate(zip(a, p)) if (d := diff(x, y))]
        print('FRAMES', which, f'{fn:36} {how:7} mac {len(a)} pil {len(p)}', 'same pixels' if not bad else f'{len(bad)} frames differ, first {bad[0]}')
json.dump(keep, open(which + '.json', 'w'))
for cls in (Mac, Pil):
    t = time.perf_counter()
    for _ in range(3): cls('pics/big.gif', keep_data=True)
    print('FRAMES', which, cls.__name__, 'big.gif', round((time.perf_counter() - t) / 3 * 1000), 'ms')
data = open('pics/opaque.png', 'rb').read()
def rss(): return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6
for how in ('file', 'memory'):
    for _ in range(300): get(Mac, 'pics/s.jpg', how)
    r = rss()
    for _ in range(6000): get(Mac, 'pics/s.jpg', how)
    print('FRAMES', which, 'memory growth after 6000 loads,', how, round(rss() - r, 1), 'MB')
for bad in (b'', b'not a picture', data[:60]):
    try: x = Mac('m', ext='png', inline=True, rawdata=io.BytesIO(bad), keep_data=True); print('FRAMES', which, 'bad data', len(bad), 'loaded', len(x._data))
    except Exception as e: print('FRAMES', which, 'bad data', len(bad), type(e).__name__, e, flush=True)
try: Mac('missing.png')
except Exception as e: print('FRAMES', which, 'missing file', type(e).__name__, e, flush=True)
