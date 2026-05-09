import zlib

from images_core.core.detection.image_format_enum import ImageFormat
from images_core.core.interface.base_Image_decoder import BaseImageDecoder
from images_core.domain.image import PCXImage, Color

from images_core.plugins.png.decoder.png_format import PngFormat
from images_core.plugins.png.parsing.chunk_parser import PngChunkParser
from images_core.plugins.png.parsing.pngHeaderParser import PngHeaderParser

from images_core.plugins.png.png_palette_builder import PaletteBuilder
from images_core.plugins.png.png_palette_map_builder import PaletteMapBuilder
from images_core.plugins.png.png_pixel_builder import PixelBuilder
from images_core.plugins.png.decoder.png_stream import PngPixelStream

from images_core.registry.decorators import register_decoder

FORMAT = PngFormat.RGBA_8
@register_decoder(ImageFormat.PNG,FORMAT.png_encoding)
class PngType_RGBA(BaseImageDecoder):

    # =========================================================
    # PUBLIC API
    # =========================================================
    @staticmethod
    def to_image(data: bytes, force: bool = False) -> PCXImage:
        w, h, px, pal = PngType_RGBA._decode(data, force)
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

        pixel_keys = PngPixelStream.get_pixel_keys(
            width=width, height=height, raw=raw, interlace=interlace,png_format=FORMAT,
            read_pixel=PngType_RGBA.read_pixel)

        palette_map = PaletteMapBuilder.build(pixel_keys=pixel_keys,encoding=encoding,force=force)

        pixels = PixelBuilder.build(pixel_keys=pixel_keys, palette_map=palette_map, force=force)
        palette =  PaletteBuilder.build(palette_map=palette_map, to_color=PngType_RGBA.to_color)
        return width, height, pixels, palette

    @staticmethod
    def read_pixel(out: bytearray, p: int) -> int:
        r = out[p]
        g = out[p + 1]
        b = out[p + 2]
        a = out[p + 3]

        inv_a = 255 - a
        fr = (r * a + 255 * inv_a) // 255
        fg = (g * a + 255 * inv_a) // 255
        fb = (b * a + 255 * inv_a) // 255

        value = (fr << 16) | (fg << 8) | fb
        return value

    @staticmethod
    def to_color(data: int) -> Color:
        return Color(
            r=(data >> 16) & 0xFF,
            g=(data >> 8) & 0xFF,
            b=data & 0xFF,
        )