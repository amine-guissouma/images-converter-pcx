from typing import Generator, List, Dict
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


@register_decoder(ImageFormat.PNG, PngEncoding.RGB)
class PngType_RGB(BaseImageDecoder):

    # =========================================================
    # PUBLIC API
    # =========================================================
    @staticmethod
    def to_image(data: bytes, force: bool = False) -> PCXImage:
        w, h, px, pal = PngType_RGB._decode(data, force)
        return PCXImage(width=w, height=h, pixels=px, palette=pal)

    # =========================================================
    # PIPELINE
    # =========================================================
    @staticmethod
    def _decode(data: bytes, force: bool):

        encoding = PngEncoding.RGB

        width, height = PngHeaderParser.parse(data, expected_encoding=encoding)

        idat = PngChunkParser.extract_idat(data)
        raw = zlib.decompress(idat)
        channels = PngChannels.TRUECOLOR.value

        interlace = PngHeaderParser.get_interlace(data)
        pixel_keys = PngType_RGB._get_pixel_keys(channels, height, interlace, raw, width)

        palette_map = PaletteMapBuilder.build(pixel_keys=pixel_keys,encoding=encoding,force=force)
        pixels = PixelBuilder.build(pixel_keys=pixel_keys, palette_map=palette_map, force=force)
        palette =  PaletteBuilder.build(palette_map=palette_map, to_color=PngType_RGB.to_color)

        return width, height, pixels, palette

    @staticmethod
    def _get_pixel_keys(channels: int, height: int, interlace: int, raw: bytes, width: int) -> list[int]:
        if interlace == 0:  # NON-INTERLACED
            pixel_keys = list(PngType_RGB._scanlines_generator(raw, width, height, channels))
        else:  # ADAM7 INTERLACED
            pixel_keys = list(PngType_RGB._decode_adam7_generator(raw, width, height, channels))
        return pixel_keys

    # =========================================================
    # SCANLINES (GENERATOR)
    # =========================================================
    @staticmethod
    def _scanlines_generator(raw: bytes, width: int, height: int, channels: int) -> Generator[int, None, None]:

        stride = width * channels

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

            out = PngFilter.apply( filter_type, prev, row, width,channels )

            prev = out

            for p in range(0, stride, channels):
                r, g, b = PngType_RGB.read_pixel(out, p)
                yield (r << 16) | (g << 8) | b

    # =========================================================
    # ADAM7 GENERATOR
    # =========================================================
    ADAM7 = [
        (0, 0, 8, 8),
        (4, 0, 8, 8),
        (0, 4, 4, 8),
        (2, 0, 4, 4),
        (0, 2, 2, 4),
        (1, 0, 2, 2),
        (0, 1, 1, 2),
    ]

    @staticmethod
    def _decode_adam7_generator( raw: bytes, width: int, height: int ,channels: int) -> Generator[int, None, None]:

        final = [0] * (width * height)

        mv = memoryview(raw)
        i = 0
        total_len = len(raw)

        # -------------------------
        # RECONSTRUCTION
        # -------------------------
        for start_x, start_y, step_x, step_y in PngType_RGB.ADAM7:

            pass_width = (width - start_x + step_x - 1) // step_x
            pass_height = (height - start_y + step_y - 1) // step_y

            if pass_width <= 0 or pass_height <= 0:
                continue

            stride = pass_width * channels
            prev = bytearray(stride)

            for row in range(pass_height):

                if i >= total_len:
                    raise InvalidImageFormatError("Corrupted Adam7 data")

                filter_type = mv[i]
                i += 1

                if i + stride > total_len:
                    raise InvalidImageFormatError("Corrupted Adam7 data")

                scan = mv[i:i + stride]
                i += stride

                out = PngFilter.apply( filter_type, prev, scan, pass_width,channels )
                prev = out

                p = 0

                for col in range(pass_width):

                    x = start_x + col * step_x
                    y = start_y + row * step_y
                    r, g, b = PngType_RGB.read_pixel(out, p)
                    if x < width and y < height:
                        final[y * width + x] = (r << 16) | (g << 8) | b
                    p += channels


        # -------------------------
        # YIELD FINAL ORDER
        # -------------------------
        for px in final:
            yield px

    @staticmethod
    def read_pixel(out: bytearray, p: int) -> tuple[int, int, int]:
        r = out[p]
        g = out[p + 1]
        b = out[p + 2]
        return r ,g, b

    # =========================================================
    # COLOR CONVERTER
    # =========================================================
    @staticmethod
    def to_color(data: int) -> Color:
        return Color(
            r=(data >> 16) & 0xFF,
            g=(data >> 8) & 0xFF,
            b=data & 0xFF,
        )