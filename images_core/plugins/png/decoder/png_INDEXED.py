import zlib
from typing import List

from images_core.core.detection.image_format_enum import ImageFormat
from images_core.core.interface.base_Image_decoder import BaseImageDecoder
from images_core.domain.image import PCXImage, Color, Palette
from images_core.exception.image_exception import InvalidImageFormatError
from images_core.plugins.png.parsing.chunk_parser import PngChunkParser
from images_core.plugins.png.parsing.pngHeaderParser import PngHeaderParser
from images_core.plugins.png.png_encoding_enum import PngEncoding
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
        width, height = PngHeaderParser.parse(
            data,
            expected_encoding=PngEncoding.INDEXED
        )

        idat = PngChunkParser.extract_idat(data)
        raw = zlib.decompress(idat)

        pixels = PngType_INDEXED._decode_scanlines(raw, width, height)

        plte = PngChunkParser.extract_plte(data)
        palette = PngType_INDEXED._build_palette(plte)

        return width, height, pixels, palette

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

    # =========================================================
    # PALETTE
    # =========================================================
    @staticmethod
    def _build_palette(data: bytes) -> Palette:

        if len(data) % 3 != 0:
            raise InvalidImageFormatError("Invalid PLTE chunk")

        colors = PngType_INDEXED._build_colors(data)
        return Palette(colors=colors)

    # =========================================================
    # COLORS
    # =========================================================
    @staticmethod
    def _build_colors(data: bytes) -> List[Color]:

        colors: List[Color] = []

        for i in range(0, len(data), 3):
            colors.append(PngType_INDEXED._to_color(data, i))

        while len(colors) < 256:
            colors.append(Color(0, 0, 0))

        return colors

    @staticmethod
    def _to_color(data: bytes, i: int) -> Color:
        return Color(
            r=data[i],
            g=data[i + 1],
            b=data[i + 2]
        )