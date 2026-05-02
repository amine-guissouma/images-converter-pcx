from typing import List, Tuple
import zlib

from images_core.core.detection.image_format_enum import ImageFormat
from images_core.core.interface.base_Image_decoder import BaseImageDecoder
from images_core.domain.image import PCXImage, Palette, Color
from images_core.exception.image_exception import InvalidImageFormatError
from images_core.plugins.png.parsing.chunk_parser import PngChunkParser
from images_core.plugins.png.parsing.pngHeaderParser import PngHeaderParser
from images_core.plugins.png.png_encoding_enum import PngEncoding
from images_core.registry.decorators import register_decoder


@register_decoder(ImageFormat.PNG, PngEncoding.INDEXED_ALPHA)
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
        width, height = PngHeaderParser.parse(
            data,
            expected_encoding=PngEncoding.INDEXED_ALPHA
        )

        idat = PngChunkParser.extract_idat(data)
        plte = PngChunkParser.extract_plte(data)
        trns = PngChunkParser.extract_trns(data)

        raw = zlib.decompress(idat)

        pixels = PngType_INDEXED_ALPHA._decode_scanlines(
            raw, width, height, trns
        )

        palette = PngType_INDEXED_ALPHA._build_palette(plte)

        return width, height, pixels, palette

    # =========================================================
    # SCANLINES
    # =========================================================
    @staticmethod
    def _decode_scanlines(
        raw: bytes,
        width: int,
        height: int,
        trns: bytes
    ) -> List[int]:

        mv = memoryview(raw)
        pixels: List[int] = []

        i = 0
        append = pixels.append

        for _ in range(height):

            # filtre PNG (toujours 0 en indexed)
            filter_type = mv[i]
            i += 1

            if filter_type != 0:
                raise InvalidImageFormatError(
                    f"Unsupported PNG filter {filter_type} for INDEXED"
                )

            # ligne indexée
            row = mv[i:i + width]
            i += width

            # application tRNS
            for idx in row:
                alpha = trns[idx] if trns and idx < len(trns) else 255

                # transparent → fallback
                append(255 if alpha == 0 else idx)

        return pixels

    # =========================================================
    # PALETTE BUILD
    # =========================================================
    @staticmethod
    def _build_palette(plte: bytes) -> Palette:

        if len(plte) % 3 != 0:
            raise InvalidImageFormatError("Invalid PLTE chunk")

        colors = PngType_INDEXED_ALPHA._build_colors(plte)
        return Palette(colors=colors)

    # =========================================================
    # COLORS
    # =========================================================
    @staticmethod
    def _build_colors(data: bytes) -> List[Color]:

        colors: List[Color] = []

        for i in range(0, len(data), 3):
            colors.append(PngType_INDEXED_ALPHA._to_color(data, i))

        # padding palette 256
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