from setuptools import setup, Extension
from Cython.Build import cythonize
F = ['Foundation', 'ImageIO', 'CoreGraphics', 'CoreServices', 'UniformTypeIdentifiers', 'Accelerate', 'ApplicationServices']
setup(name='x', ext_modules=cythonize([Extension(
    'img_imageio', ['img_imageio.pyx'], extra_compile_args=['-ObjC++'],
    extra_link_args=[a for f in F for a in ('-framework', f)])], language_level=3))
