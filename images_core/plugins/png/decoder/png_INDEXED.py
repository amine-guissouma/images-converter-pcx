import zlib
from typing import List

from images_core.core.detection.image_format_enum import ImageFormat
from images_core.core.interface.base_Image_decoder import BaseImageDecoder
from images_core.domain.image import PCXImage, Color, Palette
from images_core.exception.image_exception import InvalidImageFormatError
from images_core.plugins.png.parsing.chunk_parser import PngChunkParser
from images_core.plugins.png.parsing.pngHeaderParser import PngHeaderParser
from images_core.plugins.png.png_encoding_enum import PngEncoding
from images_core.plugins.png.png_palette_builder import PaletteBuilder
from images_core.plugins.png.png_palette_map_builder import PaletteMapBuilder
from images_core.registry.decorators import register_decoder


@register_decoder(ImageFormat.PNG, PngEncoding.INDEXED)
class PngType_INDEXED(BaseImageDecoder):

    # =========================================================
    # PUBLIC API
    # =========================================================
    @staticmethod
    def to_image(data: bytes, force: bool = False) -> PCXImage:
        w, h, px, pal = PngType_INDEXED._decode(data, force)
        return PCXImage(width=w, height=h, pixels=px, palette=pal)

    # =========================================================
    # PIPELINE
    # =========================================================
    @staticmethod
    def _decode(data: bytes, force: bool):

        encoding = PngEncoding.INDEXED
        width, height = PngHeaderParser.parse(data=data, expected_encoding=encoding)

        idat = PngChunkParser.extract_idat(data=data)
        raw = zlib.decompress(idat)

        pixels = PngType_INDEXED._get_pixel_keys(height, raw, width)

        plte = PngChunkParser.extract_plte(data=data)

        palette_map = PaletteMapBuilder.build_with_plte(plte=plte)

        palette =  PaletteBuilder.build(palette_map=palette_map, to_color=PngType_INDEXED._to_color_palette)

        return width, height, pixels, palette

    @staticmethod
    def _get_pixel_keys(height: int, raw: bytes, width: int) -> list[int]:
        return PngType_INDEXED._decode_scanlines(raw=raw, width=width, height=height)

    # =========================================================
    # SCANLINES
    # =========================================================
    @staticmethod
    def _decode_scanlines(raw: bytes, width: int, height: int) -> List[int]:

        mv = memoryview(raw)
        pixels: List[int] = []

        i = 0
        append = pixels.append

        for _ in range(height):

            filter_type = mv[i]
            i += 1

            if filter_type != 0:
                raise InvalidImageFormatError(
                    f"Unsupported PNG filter {filter_type} for INDEXED"
                )

            row = mv[i:i + width]
            i += width

            append_row = append
            append_row_extend = pixels.extend

            # conversion directe
            append_row_extend(row)

        return pixels

    @staticmethod
    def _to_color_palette(data: int) -> Color:
        idx = (data >> 8) & 0xFF
        return Color(r=idx, g=idx, b=idx)