import io, os, sys
os.environ["KIVY_NO_ARGS"] = "1"; os.environ["KIVY_NO_CONSOLELOG"] = "1"
from PIL import Image as P
from kivy.core.image import ImageLoader
c = [(255, 0, 0), (0, 255, 0), (0, 0, 255)]
f = [P.new("RGB", (16, 12), x) for x in c]
f[0].save("anim.webp", save_all=True, append_images=f[1:], duration=100, lossless=True)
f[0].save("static.webp", lossless=True)
print("loaders:", [x._provider_name for x in ImageLoader.loaders])
for n in ("anim.webp", "static.webp"):
    a = ImageLoader.load(n, keep_data=True)
    b = ImageLoader._load_single(n, "webp", rawdata=io.BytesIO(open(n, "rb").read()), inline=True, require_memory=True, keep_data=True)
    for w, i in (("file", a), ("memory", b)):
        print("RESULT", sys.argv[1], n, w, "->", type(i).__name__ if i else None, "frames:", len(i._data) if i else None,
              [tuple(d.data[:3]) for d in i._data] if i else "")
