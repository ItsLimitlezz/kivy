# distutils: language = c++

'''
ImageIO OSX framework
=====================

Image loader implementation based on CoreGraphics OSX framework.

.. todo::

    clean all unused definitions
    handle all errors cases
    add documentation

'''

__all__ = ('ImageLoaderImageIO', )

from kivy.logger import Logger
from kivy.core.image import ImageLoaderBase, ImageData, ImageLoader

from libcpp cimport bool
from libc.stdlib cimport free
from libc.string cimport memset

ctypedef unsigned long size_t
ctypedef signed long CFIndex

cdef unsigned int kCFStringEncodingUTF8 = 0x08000100

cdef extern from "stdlib.h" nogil:
    void* calloc(size_t, size_t)

cdef extern from "CoreGraphics/CGDataProvider.h" nogil:
    ctypedef void *CFDataRef
    unsigned char *CFDataGetBytePtr(CFDataRef)

    ctypedef void *CGDataProviderRef
    CGDataProviderRef CGDataProviderCreateWithData(
            void *info, const void *data, size_t size, void *releaseData)
    void CGDataProviderRelease(CGDataProviderRef provider)

cdef extern from "CoreFoundation/CFBase.h" nogil:
    ctypedef void *CFAllocatorRef
    ctypedef void *CFStringRef
    ctypedef void *CFTypeRef
    CFStringRef CFStringCreateWithCString(CFAllocatorRef alloc, char *cStr,
            int encoding)

    void CFRelease(CFTypeRef cf)

cdef extern from "CoreFoundation/CFURL.h" nogil:
    ctypedef void *CFURLRef
    ctypedef int CFURLPathStyle
    int kCFURLPOSIXPathStyle
    CFURLRef CFURLCreateFromFileSystemRepresentation(
            CFAllocatorRef, unsigned char *, CFIndex, bool)
    CFURLRef CFURLCreateWithFileSystemPath(CFAllocatorRef allocator,
            CFStringRef filePath, CFURLPathStyle pathStyle, int isDirectory)

cdef extern from "CoreFoundation/CFDictionary.h":
    ctypedef void *CFDictionaryRef

cdef extern from "CoreFoundation/CoreFoundation.h" nogil:
    CFDataRef CFDataCreateWithBytesNoCopy(
                CFAllocatorRef, const unsigned char *, int length,
                CFAllocatorRef)

cdef extern from "CoreGraphics/CGColorSpace.h" nogil:
    ctypedef void *CGColorSpaceRef
    CGColorSpaceRef CGColorSpaceCreateDeviceRGB()
    void CGColorSpaceRelease(CGColorSpaceRef cs)
    ctypedef enum CGColorRenderingIntent:
        kCGRenderingIntentDefault

cdef extern from "CoreGraphics/CGImage.h" nogil:
    ctypedef void *CGImageRef
    void CGImageRelease(CGImageRef image)
    size_t CGImageGetWidth(CGImageRef)
    size_t CGImageGetHeight(CGImageRef)
    int kCGImageAlphaNone
    int kCGImageAlphaNoneSkipLast
    int kCGImageAlphaLast
    CGImageRef CGImageCreate(
            size_t width, size_t height, size_t bitsPerComponent,
            size_t bitsPerPixel, size_t bytesPerRow, CGColorSpaceRef space,
            unsigned int bitmapInfo, CGDataProviderRef provider,
            const double *decode, bool shouldInterpolate,
            CGColorRenderingIntent intent)

cdef extern from "ImageIO/CGImageSource.h" nogil:
    ctypedef void *CGImageSourceRef
    CGImageSourceRef CGImageSourceCreateWithURL(
            CFURLRef, CFDictionaryRef)
    CGImageRef CGImageSourceCreateImageAtIndex(
            CGImageSourceRef, size_t, CFDictionaryRef)
    CGImageRef CGImageSourceCreateWithData(
            CFDataRef data, CFDictionaryRef options)

cdef extern from "ImageIO/CGImageDestination.h" nogil:
    ctypedef void *CGImageDestinationRef
    CGImageDestinationRef CGImageDestinationCreateWithURL(
        CFURLRef, CFStringRef, size_t, CFDictionaryRef)
    void CGImageDestinationAddImage(CGImageDestinationRef idst,
        CGImageRef image, CFDictionaryRef properties)
    int CGImageDestinationFinalize(CGImageDestinationRef idst)

cdef extern from "Accelerate/Accelerate.h" nogil:
    ctypedef struct vImage_Buffer:
        void *data
        int width
        int height
        size_t rowBytes

    ctypedef struct vImage_CGImageFormat:
        unsigned int bitsPerComponent
        unsigned int bitsPerPixel
        CGColorSpaceRef colorSpace
        unsigned int bitmapInfo

    int kvImageNoError
    int kvImageNoAllocate
    long vImageBuffer_InitWithCGImage(
            vImage_Buffer *buf, vImage_CGImageFormat *format,
            const double *backgroundColor, CGImageRef image, int flags)


cdef extern from "img_imageio_implem.mm":
    cppclass KivyImageIOProviderSupportedExtensionList:
        int count()
        char* get(int index)

    cppclass KivyImageIOProvider:
        KivyImageIOProvider()
        KivyImageIOProviderSupportedExtensionList* supported_source_image_extensions


def load_image_data(bytes _url, bytes _data=None):
    cdef size_t width, height
    cdef char *r_data = NULL
    cdef size_t datalen = 0
    cdef char *c_url = NULL
    cdef char *c_data = NULL
    if _url:
        c_url = _url
        datalen = len(_url)
    if _data:
        c_data = _data
        datalen = len(_data)
    c_load_image_data(c_url, c_data, datalen, &width, &height, &r_data)
    if r_data == NULL:
        raise ValueError("No image to load at {}".format(_url))
    py_data = r_data[:width * height * 4]
    free(r_data)
    return (width, height, 'rgba', py_data)


cdef void c_load_image_data(char *_url, char *_data, size_t datalen, size_t *width, size_t
        *height, char **r_data) nogil:
    # load an image from the _url with CoreGraphics, and output an RGBA string.
    cdef CFURLRef url = NULL
    cdef CGImageSourceRef myImageSourceRef
    cdef CFDataRef dataref = NULL

    width[0] = height[0] = 0
    r_data[0] = NULL

    if _data != NULL:
        dataref = CFDataCreateWithBytesNoCopy(
            NULL, <const unsigned char*>_data, datalen, NULL)
        myImageSourceRef = CGImageSourceCreateWithData(dataref, NULL)
        if not myImageSourceRef:
            CFRelease(dataref)
            return
    else:
        url = CFURLCreateFromFileSystemRepresentation(NULL, <unsigned char *>_url, datalen, 0)
        myImageSourceRef = CGImageSourceCreateWithURL(url, NULL)
        if not myImageSourceRef:
            CFRelease(url)
            return
    cdef CGImageRef myImageRef = CGImageSourceCreateImageAtIndex(myImageSourceRef, 0, NULL)
    width[0] = CGImageGetWidth(myImageRef)
    height[0] = CGImageGetHeight(myImageRef)
    if myImageRef == NULL:
        CFRelease(myImageSourceRef)
        return
    cdef CGColorSpaceRef space = CGColorSpaceCreateDeviceRGB()
    cdef vImage_Buffer dest
    dest.height = height[0]
    dest.width = width[0]
    dest.rowBytes = width[0] * 4
    dest.data = r_data[0] = <char *>calloc(width[0] * 4, height[0])

    # RGBA, with colors that aren't multiplied by alpha
    cdef vImage_CGImageFormat format
    memset(&format, 0, sizeof(format))
    format.bitsPerComponent = 8
    format.bitsPerPixel = 32
    format.colorSpace = space
    format.bitmapInfo = kCGImageAlphaLast
    if vImageBuffer_InitWithCGImage(
            &dest, &format, NULL, myImageRef,
            kvImageNoAllocate) != kvImageNoError:
        free(dest.data)
        r_data[0] = NULL

    # release everything
    CGImageRelease(<CGImageRef>myImageSourceRef)
    CFRelease(myImageRef)
    CGColorSpaceRelease(space)

def save_image_rgba(filename, width, height, data, flipped):
    # compatibility, could be removed i guess
    save_image(filename, width, height, 'rgba', data, flipped)


def save_image(filenm, width, height, fmt, data, flipped):
    # save a RGB or RGBA string into filename using CoreGraphics

    # FIXME only png output are accepted.
    # the day we want to support another output format, we need to adapt the
    # ctype variable: "public.png" is not a name, but a domain that represent
    # the type of the output file. So we need to map the extension of the
    # filename into a CoreGraphics image domain type.

    cdef bytes fileformat = b'public.png'
    cdef bytes filename = <bytes>filenm.encode('utf-8')
    if filename.endswith(b'.png'):
        fileformat = b'public.png'
    if filename.endswith(b'.jpg') or filename.endswith(b'.jpeg'):
        fileformat = b'public.jpeg'

    cdef int pixel_length = 4 if fmt == 'rgba' else 3
    cdef int row_length = width * pixel_length
    cdef bytes pixels = bytes(data)
    if flipped:
        rows = [pixels[i:i + row_length]
                for i in range(0, len(pixels), row_length)]
        pixels = b''.join(reversed(rows))

    cdef unsigned int alpha = kCGImageAlphaNone
    if fmt == 'rgba':
        # jpeg files can't store the alpha channel
        alpha = (kCGImageAlphaLast if fileformat == b'public.png'
                 else kCGImageAlphaNoneSkipLast)

    cdef CGColorSpaceRef colorSpace = CGColorSpaceCreateDeviceRGB()
    cdef CGDataProviderRef provider = CGDataProviderCreateWithData(
        NULL, <char *>pixels, len(pixels), NULL)
    cdef CGImageRef cgImage = CGImageCreate(
        width, height,
        8, # bitsPerComponent
        8 * pixel_length, # bitsPerPixel
        row_length, # bytesPerRow
        colorSpace, alpha, provider, NULL, False, kCGRenderingIntentDefault)

    cdef char *cfilename = <char *>filename

    cdef CFStringRef sfilename = CFStringCreateWithCString(NULL,
            cfilename, kCFStringEncodingUTF8)
    cdef CFURLRef url = CFURLCreateWithFileSystemPath(NULL,
            sfilename, kCFURLPOSIXPathStyle, 0)
    cdef CFStringRef ctype = CFStringCreateWithCString(NULL,
            fileformat, kCFStringEncodingUTF8)

    cdef CGImageDestinationRef dest = CGImageDestinationCreateWithURL(url,
            ctype, 1, NULL)

    CGImageDestinationAddImage(dest, cgImage, NULL)
    CGImageDestinationFinalize(dest)

    # Release everything
    CFRelease(cgImage)
    CGDataProviderRelease(provider)
    CFRelease(colorSpace)



cdef class _ImageIOInterface:
    cdef KivyImageIOProvider* _provider

    def __cinit__(self):
        self._provider = new KivyImageIOProvider()

    def __dealloc__(self):
        del self._provider

    cdef list get_supported_source_extensions(self):
        cdef list ret = []
        for i in range(self._provider.supported_source_image_extensions.count()):
            ret.append(self._provider.supported_source_image_extensions.get(i).decode('utf-8'))
        return ret

# A list of the supported source extensions is served by the static method
# extensions() of the ImageLoaderImageIO class.
# To avoid the creation of a new _ImageIOInterface object each time we need to
# get the list of supported extensions, we create a single use object and get
# the list of supported extensions at the module level.
cdef list _supported_source_extensions = _ImageIOInterface().get_supported_source_extensions()

class ImageLoaderImageIO(ImageLoaderBase):
    '''Image loader based on ImageIO OS X Framework
    '''
    _provider_name = 'imageio'

    @staticmethod
    def extensions():
        return _supported_source_extensions

    def load(self, filename):
        # FIXME: if the filename is unicode, the loader is failing.
        if self._inline:
            data = filename.read()
            ret = load_image_data(None, data)
        else:
            ret = load_image_data(filename.encode('utf-8'))
        if ret is None:
            Logger.warning('Image: Unable to load image <%s>' % filename)
            raise Exception('Unable to load image')
        w, h, imgtype, data = ret
        return [ImageData(w, h, imgtype, data, source=filename)]

    @staticmethod
    def can_save(fmt, is_bytesio_like):
        if is_bytesio_like:
            return False
        return fmt in ImageLoaderImageIO.extensions()

    @staticmethod
    def can_load_memory():
        return True

    @staticmethod
    def save(filename, width, height, pixelfmt, pixels, flipped=False,
             imagefmt=None):
        save_image(filename, width, height, pixelfmt, pixels, flipped)
        return True

# register
ImageLoader.register(ImageLoaderImageIO)
