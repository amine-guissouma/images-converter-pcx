from typing import  Generator
import zlib

from images_core.plugins.png.parsing.chunk_parser import PngChunkParser
from images_core.plugins.png.parsing.pngHeaderParser import PngHeaderParser
from images_core.core.detection.image_format_enum import ImageFormat
from images_core.core.interface.base_Image_decoder import BaseImageDecoder
from images_core.domain.image import PCXImage, Color
from images_core.exception.image_exception import InvalidImageFormatError

from images_core.plugins.png.png_Enum.pngChannels import PngChannels
from images_core.plugins.png.png_encoding_enum import PngEncoding
from images_core.plugins.png.png_filter_applier import PngFilter
from images_core.plugins.png.png_palette_builder import PaletteBuilder
from images_core.plugins.png.png_palette_map_builder import PaletteMapBuilder
from images_core.plugins.png.png_pixel_builder import PixelBuilder

from images_core.registry.decorators import register_decoder


@register_decoder(ImageFormat.PNG, PngEncoding.GRAYSCALE_16)
class PngType_Grayscale16(BaseImageDecoder):

    # =========================================================
    # PUBLIC API
    # =========================================================
    @staticmethod
    def to_image(data: bytes, force: bool = False) -> PCXImage:
        w, h, px, pal = PngType_Grayscale16._decode(data, force)
        return PCXImage(width=w, height=h, pixels=px, palette=pal)

    # =========================================================
    # PIPELINE
    # =========================================================
    @staticmethod
    def _decode(data: bytes, force: bool):

        encoding = PngEncoding.GRAYSCALE_16
        width, height = PngHeaderParser.parse(data=data, expected_encoding=encoding)

        idat = PngChunkParser.extract_idat(data=data)
        raw = zlib.decompress(idat)

        pixel_keys = PngType_Grayscale16._get_pixel_keys(height, raw, width)

        palette_map = PaletteMapBuilder.build(pixel_keys=pixel_keys,encoding=encoding,force=force)

        pixels = PixelBuilder.build(pixel_keys=pixel_keys, palette_map=palette_map, force=force)

        palette =  PaletteBuilder.build(palette_map=palette_map, to_color=PngType_Grayscale16.to_color)

        return width, height, pixels, palette

    @staticmethod
    def _get_pixel_keys( height: int, raw: bytes, width: int) -> Generator[int, None, None]:
        return PngType_Grayscale16._scanlines_generator(raw=raw, width=width, height=height)

    # =========================================================
    # SCANLINES (GENERATOR)
    # =========================================================
    @staticmethod
    def _scanlines_generator( raw: bytes, width: int, height: int, )-> Generator[int, None, None]:

        channels = PngChannels.GRAYSCALE.value
        bytes_per_sample = 2
        bytes_per_pixel = channels * bytes_per_sample

        stride = width * bytes_per_pixel

        if len(raw) < height * (1 + stride):
            raise InvalidImageFormatError("Corrupted scanline data")

        mv = memoryview(raw)

        prev = bytearray(stride)
        i = 0

        for _ in range(height):
            filter_type = mv[i]
            i += 1

            row = mv[i:i + stride]
            i += stride

            out = PngFilter.apply(filter_type, prev, row, width, channels)
            prev = out

            for p in range(0, len(out), 2):
                yield (out[p] << 8) | out[p + 1]


    @staticmethod
    def to_color(data: int) -> Color:
        return Color(
            r=(data >> 8) & 0xFF,
            g=(data >> 8) & 0xFF,
            b=(data >> 8) & 0xFF,
        )

