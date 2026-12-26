from kivy.core.image import ImageLoader
from kivy.resources import resource_find

gif = resource_find('data/images/image-loading.gif')
image = ImageLoader.load(gif, keep_data=True)
print(type(image).__name__, 'loaded', len(image._data), 'frame(s)')
