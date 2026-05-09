import zlib

from images_core.core.detection.image_format_enum import ImageFormat
from images_core.core.interface.base_Image_decoder import BaseImageDecoder
from images_core.domain.image import PCXImage

from images_core.plugins.png.decoder.png_format import PngFormat
from images_core.plugins.png.parsing.chunk_parser import PngChunkParser
from images_core.plugins.png.parsing.pngHeaderParser import PngHeaderParser
from images_core.plugins.png.png_color_converter import PngColorConverter

from images_core.plugins.png.png_palette_builder import PaletteBuilder
from images_core.plugins.png.png_palette_map_builder import PaletteMapBuilder
from images_core.plugins.png.png_pixel_builder import PixelBuilder
from images_core.plugins.png.decoder.png_stream import PngPixelStream
from images_core.plugins.png.png_pixel_reader import PngPixelReader

from images_core.registry.decorators import register_decoder

FORMAT = PngFormat.GRAYSCALE_ALPHA_8
@register_decoder(ImageFormat.PNG,FORMAT.png_encoding)
class PngType_GRAYSCALE_ALPHA(BaseImageDecoder):

    # =========================================================
    # PUBLIC API
    # =========================================================
    @staticmethod
    def to_image(data: bytes, force: bool = False) -> PCXImage:
        w, h, px, pal = PngType_GRAYSCALE_ALPHA._decode(data, force)
        return PCXImage(width=w, height=h, pixels=px, palette=pal)

    # =========================================================
    # PIPELINE
    # =========================================================
    @staticmethod
    def _decode(data: bytes, force: bool):

        encoding = FORMAT.png_encoding

        width, height = PngHeaderParser.parse(data, expected_encoding=encoding)

        interlace = PngHeaderParser.get_interlace(data)
        idat = PngChunkParser.extract_idat(data=data)
        raw = zlib.decompress(idat)

        read_pixel = PngPixelReader.get_reader(png_format=FORMAT)
        pixel_keys = PngPixelStream.get_pixel_keys(
            width=width, height=height, raw=raw, interlace=interlace,png_format=FORMAT,read_pixel=read_pixel)

        palette_map = PaletteMapBuilder.build(pixel_keys=pixel_keys,encoding=encoding,force=force)

        pixels = PixelBuilder.build(pixel_keys=pixel_keys, palette_map=palette_map, force=force)

        convert = PngColorConverter.get_convert(png_format=FORMAT)
        palette = PaletteBuilder.build(palette_map=palette_map, to_color=convert)
        return width, height, pixels, palette