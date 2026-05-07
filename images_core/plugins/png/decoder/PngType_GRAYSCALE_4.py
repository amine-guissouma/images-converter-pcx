from typing import Tuple, List
import zlib

from images_core.core.detection.image_format_enum import ImageFormat
from images_core.core.interface.base_Image_decoder import BaseImageDecoder
from images_core.domain.image import PCXImage, Palette, Color
from images_core.exception.image_exception import TooManyColorsError
from images_core.plugins.png.parsing.chunk_parser import PngChunkParser
from images_core.plugins.png.parsing.pngHeaderParser import PngHeaderParser
from images_core.plugins.png.png_Enum.pngChannels import PngChannels
from images_core.plugins.png.png_encoding_enum import PngEncoding
from images_core.plugins.png.png_filter_applier import PngFilter
from images_core.plugins.png.png_palette_builder import PaletteBuilder
from images_core.plugins.png.png_palette_map_builder import PaletteMapBuilder
from images_core.plugins.png.png_pixel_builder import PixelBuilder
from images_core.registry.decorators import register_decoder


@register_decoder(ImageFormat.PNG, PngEncoding.GRAYSCALE_4)
class PngType_Grayscale4(BaseImageDecoder):

    # =========================================================
    # PUBLIC API
    # =========================================================
    @staticmethod
    def to_image(data: bytes, force: bool = False) -> PCXImage:
        w, h, px, pal = PngType_Grayscale4._decode(data, force)
        return PCXImage(width=w, height=h, pixels=px, palette=pal)

    # =========================================================
    # PIPELINE
    # =========================================================
    @staticmethod
    def _decode(data: bytes, force: bool):

        encoding = PngEncoding.GRAYSCALE_4
        width, height = PngHeaderParser.parse(data=data,expected_encoding=encoding)

        idat = PngChunkParser.extract_idat(data=data)
        raw = zlib.decompress(idat)

        pixel_keys = PngType_Grayscale4._get_pixel_keys(height, raw, width)

        palette_map = PaletteMapBuilder.build(pixel_keys=pixel_keys,encoding=encoding,force=force)

        pixels = PixelBuilder.build(pixel_keys=pixel_keys, palette_map=palette_map, force=force)

        palette =  PaletteBuilder.build(palette_map=palette_map, to_color=PngType_Grayscale4.to_color)

        return width, height, pixels, palette

    @staticmethod
    def _get_pixel_keys( height: int, raw: bytes, width: int) -> list[int]:
        return PngType_Grayscale4._decode_scanlines(raw=raw, width=width, height=height)

    # =========================================================
    # SCANLINES (extract only)
    # =========================================================
    @staticmethod
    def _decode_scanlines(raw: bytes,width: int,height: int) -> List[int]:

        channels = PngChannels.GRAYSCALE.value
        pixels_per_byte = 2

        row_bytes = (width * channels + pixels_per_byte - 1) // pixels_per_byte

        mv = memoryview(raw)

        pixel_keys: List[int] = []

        prev = bytearray(row_bytes)
        i = 0

        append = pixel_keys.append

        for _ in range(height):

            filter_type = mv[i]
            i += 1

            row = mv[i:i + row_bytes]
            i += row_bytes

            out = PngFilter.apply(filter_type,prev,row,row_bytes,channels)

            prev = out

            pixel_index = 0

            for byte in out:

                for value in ((byte >> 4) & 0x0F, byte & 0x0F):

                    if pixel_index >= width:
                        break

                    append(value)
                    pixel_index += 1

        return pixel_keys

    # =========================================================
    # COLOR CONVERSION
    # =========================================================
    @staticmethod
    def to_color(data: int) -> Color:
        gray = int((data / 15) * 255)
        return Color(
            r=gray,
            g=gray,
            b=gray,
        )