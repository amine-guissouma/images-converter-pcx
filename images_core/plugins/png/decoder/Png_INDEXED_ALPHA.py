from typing import Generator
from array import array
import zlib

from images_core.core.detection.image_format_enum import ImageFormat
from images_core.core.interface.base_Image_decoder import BaseImageDecoder

from images_core.domain.image import PCXImage, Color

from images_core.exception.image_exception import (
    InvalidImageFormatError
)

from images_core.plugins.png.parsing.chunk_parser import PngChunkParser
from images_core.plugins.png.parsing.pngHeaderParser import PngHeaderParser
from images_core.plugins.png.png_Enum.pngInterlaceMethod import PngInterlaceMethod
from images_core.plugins.png.png_adam7 import ADAM7

from images_core.plugins.png.png_encoding_enum import PngEncoding
from images_core.plugins.png.png_filter_applier import PngFilter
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

        width, height = PngHeaderParser.parse(data, expected_encoding=encoding)

        interlace = PngHeaderParser.get_interlace(data)

        idat = PngChunkParser.extract_idat(data=data)

        plte = PngChunkParser.extract_plte(data=data)

        trns = PngChunkParser.extract_trns(data=data)

        raw = zlib.decompress(idat)

        pixels = PngType_INDEXED_ALPHA._get_pixel_keys(
            width=width,height=height,raw=raw,trns=trns,interlace=interlace)

        palette_map = PaletteMapBuilder.build_with_plte( plte=plte)

        palette = PaletteBuilder.build(palette_map=palette_map,to_color=PngType_INDEXED_ALPHA._to_color_palette)

        return width, height, pixels, palette

    # =========================================================
    # PIXEL KEYS
    # =========================================================
    @staticmethod
    def _get_pixel_keys(width: int,height: int,raw: bytes,trns: bytes,interlace: int
            ) -> list[int]:

        if interlace == PngInterlaceMethod.NONE:
            return list(PngType_INDEXED_ALPHA._scanlines_generator(raw=raw,width=width,height=height,trns=trns))

        if  interlace == PngInterlaceMethod.ADAM7:
            return list(PngType_INDEXED_ALPHA._decode_adam7_generator(raw=raw,width=width,height=height,trns=trns) )

        raise InvalidImageFormatError(f"Unknown interlace mode: {interlace}")

    # =========================================================
    # NON INTERLACED
    # =========================================================
    @staticmethod
    def _scanlines_generator(
        raw: bytes,
        width: int,
        height: int,
        trns: bytes
    ) -> Generator[int, None, None]:

        scanline_bytes = width

        if len(raw) < height * (1 + scanline_bytes):
            raise InvalidImageFormatError(
                "Corrupted scanline data"
            )

        mv = memoryview(raw)

        prev = bytearray(scanline_bytes)

        i = 0

        for _ in range(height):

            filter_type = mv[i]
            i += 1

            row = mv[i:i + scanline_bytes]
            i += scanline_bytes

            out = PngFilter.apply(
                filter_type,
                prev,
                row,
                width,
                1
            )

            prev = out

            for idx in out:

                alpha = (
                    trns[idx]
                    if trns and idx < len(trns)
                    else 255
                )

                # transparent fallback
                yield 255 if alpha == 0 else idx

    # =========================================================
    # ADAM7 INTERLACED
    # =========================================================
    @staticmethod
    def _decode_adam7_generator(
        raw: bytes,
        width: int,
        height: int,
        trns: bytes
    ) -> Generator[int, None, None]:

        final = array('B', [0]) * (width * height)

        mv = memoryview(raw)

        i = 0
        total_len = len(raw)

        # -----------------------------------------------------
        # PASSES ADAM7
        # -----------------------------------------------------
        for start_x, start_y, step_x, step_y in ADAM7:

            pass_width = (
                (width - start_x + step_x - 1)
                // step_x
            )

            pass_height = (
                (height - start_y + step_y - 1)
                // step_y
            )

            if pass_width <= 0 or pass_height <= 0:
                continue

            scanline_bytes = pass_width

            prev = bytearray(scanline_bytes)

            # -------------------------------------------------
            # ROWS
            # -------------------------------------------------
            for row in range(pass_height):

                if i >= total_len:
                    raise InvalidImageFormatError(
                        "Corrupted Adam7 data"
                    )

                filter_type = mv[i]
                i += 1

                if i + scanline_bytes > total_len:
                    raise InvalidImageFormatError(
                        "Corrupted Adam7 data"
                    )

                scan = mv[i:i + scanline_bytes]
                i += scanline_bytes

                out = PngFilter.apply(
                    filter_type,
                    prev,
                    scan,
                    pass_width,
                    1
                )

                prev = out

                p = 0

                # ---------------------------------------------
                # PIXELS
                # ---------------------------------------------
                for col in range(pass_width):

                    x = start_x + col * step_x
                    y = start_y + row * step_y

                    idx = out[p]

                    alpha = (
                        trns[idx]
                        if trns and idx < len(trns)
                        else 255
                    )

                    if x < width and y < height:

                        final[y * width + x] = (
                            255 if alpha == 0 else idx
                        )

                    p += 1

        # -----------------------------------------------------
        # FINAL ORDER
        # -----------------------------------------------------
        for px in final:
            yield px

    # =========================================================
    # COLOR CONVERSION
    # =========================================================
    @staticmethod
    def _to_color_palette(data: int) -> Color:

        idx = (data >> 8) & 0xFF

        return Color(
            r=idx,
            g=idx,
            b=idx
        )