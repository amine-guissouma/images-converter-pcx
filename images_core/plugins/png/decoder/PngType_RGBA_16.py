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

FORMAT = PngFormat.RGBA_16
@register_decoder(ImageFormat.PNG,FORMAT.png_encoding)
class PngType_RGBA16(BaseImageDecoder):

    # =========================================================
    # PUBLIC API
    # =========================================================
    @staticmethod
    def to_image(data: bytes, force: bool = False) -> PCXImage:
        w, h, px, pal = PngType_RGBA16._decode(data, force)
        return PCXImage(width=w, height=h, pixels=px, palette=pal)

    # =========================================================
    # PIPELINE
    # =========================================================
    @staticmethod
    def _decode(data: bytes, force: bool):

        encoding = FORMAT.png_encoding

        width, height = PngHeaderParser.parse( data=data, expected_encoding=encoding)

        interlace = PngHeaderParser.get_interlace(data)
        idat = PngChunkParser.extract_idat(data=data)
        raw = zlib.decompress(idat)

        pixel_keys = PngPixelStream.get_pixel_keys(
            width=width, height=height, raw=raw, interlace=interlace,png_format=FORMAT,
            read_pixel=PngType_RGBA16.read_pixel)

        palette_map = PaletteMapBuilder.build(pixel_keys=pixel_keys,encoding=encoding,force=force)

        pixels = PixelBuilder.build(pixel_keys=pixel_keys, palette_map=palette_map, force=force)
        palette =  PaletteBuilder.build(palette_map=palette_map, to_color=PngType_RGBA16.to_color)
        return width, height, pixels, palette
    @staticmethod
    def read_pixel(out: bytearray, p: int) -> int:
        r = (out[p] << 8) | out[p + 1]
        g = (out[p + 2] << 8) | out[p + 3]
        b = (out[p + 4] << 8) | out[p + 5]
        a = (out[p + 6] << 8) | out[p + 7]
        # normalize 16-bit alpha to 8-bit blend
        a8 = a >> 8
        inv_a = 255 - a8

        fr = ((r >> 8) * a8 + 255 * inv_a) // 255
        fg = ((g >> 8) * a8 + 255 * inv_a) // 255
        fb = ((b >> 8) * a8 + 255 * inv_a) // 255

        value = (fr << 16) | (fg << 8) | fb
        return value

    @staticmethod
    def to_color(data: int) -> Color:
        return Color(
            r=(data >> 16) & 0xFF,
            g=(data >> 8) & 0xFF,
            b=data & 0xFF,
        )