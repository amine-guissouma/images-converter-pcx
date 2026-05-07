from typing import List, Tuple
import zlib

from images_core.core.detection.image_format_enum import ImageFormat
from images_core.core.interface.base_Image_decoder import BaseImageDecoder
from images_core.domain.image import PCXImage, Palette, Color
from images_core.exception.image_exception import InvalidImageFormatError
from images_core.plugins.png.parsing.chunk_parser import PngChunkParser
from images_core.plugins.png.parsing.pngHeaderParser import PngHeaderParser
from images_core.plugins.png.png_encoding_enum import PngEncoding
from images_core.plugins.png.png_palette_builder import PaletteBuilder
from images_core.plugins.png.png_palette_map_builder import PaletteMapBuilder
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

        encoding = PngEncoding.INDEXED_ALPHA
        print(f'encoding => {encoding}')
        width, height = PngHeaderParser.parse(data=data,expected_encoding=encoding)

        idat = PngChunkParser.extract_idat(data=data)
        plte = PngChunkParser.extract_plte(data=data)
        trns = PngChunkParser.extract_trns(data=data)
        raw = zlib.decompress(idat)

        pixels = PngType_INDEXED_ALPHA._get_pixel_keys(height, raw, trns, width)

        palette_map = PaletteMapBuilder.build_with_plte(plte=plte)

        palette =  PaletteBuilder.build(palette_map=palette_map, to_color=PngType_INDEXED_ALPHA._to_color_palette)
        return width, height, pixels, palette

    @staticmethod
    def _get_pixel_keys( height: int, raw: bytes, trns: bytes, width: int) -> list[int]:
        return PngType_INDEXED_ALPHA._decode_scanlines(raw=raw, width=width, height=height, trns=trns)

    # =========================================================
    # SCANLINES
    # =========================================================
    @staticmethod
    def _decode_scanlines( raw: bytes, width: int, height: int, trns: bytes) -> List[int]:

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

    @staticmethod
    def _to_color_palette(data: int) -> Color:
        idx = (data >> 8) & 0xFF
        return Color(r=idx, g=idx, b=idx)