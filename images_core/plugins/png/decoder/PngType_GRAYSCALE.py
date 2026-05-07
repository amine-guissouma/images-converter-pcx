from typing import Generator
from array import array
import zlib

from images_core.core.detection.image_format_enum import ImageFormat
from images_core.core.interface.base_Image_decoder import BaseImageDecoder

from images_core.domain.image import PCXImage, Color

from images_core.exception.image_exception import (
    InvalidImageFormatError,
)

from images_core.plugins.png.parsing.chunk_parser import PngChunkParser
from images_core.plugins.png.parsing.pngHeaderParser import PngHeaderParser

from images_core.plugins.png.png_Enum.pngChannels import PngChannels
from images_core.plugins.png.png_Enum.pngInterlaceMethod import PngInterlaceMethod
from images_core.plugins.png.png_adam7 import ADAM7
from images_core.plugins.png.png_encoding_enum import PngEncoding
from images_core.plugins.png.png_filter_applier import PngFilter
from images_core.plugins.png.png_palette_builder import PaletteBuilder
from images_core.plugins.png.png_palette_map_builder import PaletteMapBuilder
from images_core.plugins.png.png_pixel_builder import PixelBuilder

from images_core.registry.decorators import register_decoder


@register_decoder(ImageFormat.PNG, PngEncoding.GRAYSCALE)
class PngType_GRAYSCALE(BaseImageDecoder):

    # =========================================================
    # PUBLIC API
    # =========================================================
    @staticmethod
    def to_image(data: bytes, force: bool = False) -> PCXImage:
        w, h, px, pal = PngType_GRAYSCALE._decode(data, force)
        return PCXImage(width=w, height=h, pixels=px, palette=pal)

    # =========================================================
    # PIPELINE
    # =========================================================
    @staticmethod
    def _decode(data: bytes, force: bool):

        encoding = PngEncoding.GRAYSCALE

        width, height = PngHeaderParser.parse(data, expected_encoding=encoding)

        interlace = PngHeaderParser.get_interlace(data)
        idat = PngChunkParser.extract_idat(data=data)

        raw = zlib.decompress(idat)

        pixel_keys = PngType_GRAYSCALE._get_pixel_keys(
            width=width, height=height, raw=raw, interlace=interlace)

        palette_map = PaletteMapBuilder.build(pixel_keys=pixel_keys,encoding=encoding,force=force)


        pixels = PixelBuilder.build(pixel_keys=pixel_keys, palette_map=palette_map, force=force)


        palette = PaletteBuilder.build(palette_map=palette_map,to_color=PngType_GRAYSCALE.to_color)

        return width, height, pixels, palette

    # =========================================================
    # PIXEL KEYS
    # =========================================================
    @staticmethod
    def _get_pixel_keys(width: int, height: int, raw: bytes, interlace: int
            ) -> list[int]:

        if interlace == PngInterlaceMethod.NONE:
            return list( PngType_GRAYSCALE._scanlines_generator(raw=raw,width=width,height=height))

        if  interlace == PngInterlaceMethod.ADAM7:
            return list(PngType_GRAYSCALE._decode_adam7_generator(raw=raw, width=width, height=height))

        raise InvalidImageFormatError(f"Unknown interlace mode: {interlace}")

    # =========================================================
    # NON INTERLACED
    # =========================================================
    @staticmethod
    def _scanlines_generator(
        raw: bytes,
        width: int,
        height: int
    ) -> Generator[int, None, None]:

        channels = PngChannels.GRAYSCALE.value

        stride = width * channels

        if len(raw) < height * (1 + stride):
            raise InvalidImageFormatError(
                "Corrupted scanline data"
            )

        mv = memoryview(raw)

        prev = bytearray(stride)

        i = 0

        for _ in range(height):

            filter_type = mv[i]
            i += 1

            row = mv[i:i + stride]
            i += stride

            out = PngFilter.apply(
                filter_type,
                prev,
                row,
                width,
                channels
            )

            prev = out

            for gray in out:
                yield gray

    # =========================================================
    # ADAM7 INTERLACED
    # =========================================================
    @staticmethod
    def _decode_adam7_generator(
        raw: bytes,
        width: int,
        height: int
    ) -> Generator[int, None, None]:

        channels = PngChannels.GRAYSCALE.value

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

            stride = pass_width * channels

            prev = bytearray(stride)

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

                if i + stride > total_len:
                    raise InvalidImageFormatError(
                        "Corrupted Adam7 data"
                    )

                scan = mv[i:i + stride]
                i += stride

                out = PngFilter.apply(
                    filter_type,
                    prev,
                    scan,
                    pass_width,
                    channels
                )

                prev = out

                p = 0

                # ---------------------------------------------
                # PIXELS
                # ---------------------------------------------
                for col in range(pass_width):

                    x = start_x + col * step_x
                    y = start_y + row * step_y

                    if x < width and y < height:
                        final[y * width + x] = out[p]

                    p += 1

        # -----------------------------------------------------
        # FINAL ORDER
        # -----------------------------------------------------
        for px in final:
            yield px

    # =========================================================
    # COLOR
    # =========================================================
    @staticmethod
    def to_color(data: int) -> Color:

        return Color(
            r=data,
            g=data,
            b=data
        )