from kivy.app import App
from kivy.uix.image import Image


class GifApp(App):
    def build(self):
        return Image(source='data/images/image-loading.gif')

    def on_start(self):
        loader = self.root._coreimage.image
        print(type(loader).__name__, 'loaded', len(loader.textures), 'frame(s)')


GifApp().run()
