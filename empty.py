# what happens with an empty picture? usage: empty.py <file|memory>
import io, sys
from kivy.core.image import ImageLoader, Image as CI
if sys.argv[1] == 'file':
    open('empty.png', 'wb').close(); x = ImageLoader.load('empty.png')
else: x = CI(io.BytesIO(b''), ext='png')
print('EMPTY', sys.argv[1], '->', x)
