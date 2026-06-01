from images_core.core.detection.image_format_enum import ImageFormat
from images_core.core.interface.base_Image_decoder import BaseImageDecoder
from images_core.domain.image import PCXImage

from images_core.plugins.png.png_Enum.png_format import PngFormat
from images_core.plugins.png.decoder.png_decoder import PngDecoder

from images_core.registry.decorators import register_decoder

FORMAT = PngFormat.GRAYSCALE_ALPHA_8
@register_decoder(ImageFormat.PNG,FORMAT.png_encoding)
class PngType_GRAYSCALE_ALPHA(BaseImageDecoder):

    @staticmethod
    def to_image(data: bytes, force: bool = False) -> PCXImage:
        w, h, px, pal = PngDecoder.decode(data=data, force=force, png_format=FORMAT)
        return PCXImage(width=w, height=h, pixels=px, palette=pal)