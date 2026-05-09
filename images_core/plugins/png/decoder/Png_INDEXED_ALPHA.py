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
from images_core.plugins.png.decoder.png_stream import PngPixelStream
from images_core.plugins.png.png_pixel_reader import PngPixelReader

from images_core.registry.decorators import register_decoder

FORMAT = PngFormat.INDEXED_8_ALPHA
@register_decoder(ImageFormat.PNG,FORMAT.png_encoding)
class PngType_INDEXED_ALPHA(BaseImageDecoder):

    # =========================================================
    # PUBLIC API
    # =========================================================
    @staticmethod
    def to_image(data: bytes, force: bool = False) -> PCXImage:
        w, h, px, pal = PngType_INDEXED_ALPHA._decode(data, force)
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
        plte = PngChunkParser.extract_plte(data=data)

        trns = PngChunkParser.extract_trns(data=data)
        raw = zlib.decompress(idat)
        read_pixel = PngPixelReader.get_reader(png_format=FORMAT)
        pixels = PngPixelStream.get_pixel_keys(
            width=width, height=height, raw=raw, interlace=interlace, png_format=FORMAT, read_pixel=read_pixel, trns=trns)

        palette_map = PaletteMapBuilder.build_with_plte( plte=plte)
        convert = PngColorConverter.get_convert(png_format=FORMAT)
        palette = PaletteBuilder.build(palette_map=palette_map, to_color=convert)
        return width, height, pixels, palette
