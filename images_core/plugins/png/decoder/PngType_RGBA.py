from typing import List, Dict, Generator
import zlib

from images_core.plugins.png.parsing.chunk_parser import PngChunkParser
from images_core.plugins.png.parsing.pngHeaderParser import PngHeaderParser
from images_core.core.detection.image_format_enum import ImageFormat
from images_core.core.interface.base_Image_decoder import BaseImageDecoder
from images_core.domain.image import PCXImage, Palette, Color
from images_core.exception.image_exception import (
    InvalidImageFormatError,
    TooManyColorsError,
)
from images_core.plugins.png.png_Enum.pngChannels import PngChannels
from images_core.plugins.png.png_Enum.pngInterlaceMethod import PngInterlaceMethod
from images_core.plugins.png.png_adam7 import ADAM7
from images_core.plugins.png.png_encoding_enum import PngEncoding
from images_core.plugins.png.png_filter_applier import PngFilter
from images_core.plugins.png.png_palette_builder import PaletteBuilder
from images_core.plugins.png.png_palette_map_builder import PaletteMapBuilder
from images_core.plugins.png.png_pixel_builder import PixelBuilder
from images_core.registry.decorators import register_decoder


@register_decoder(ImageFormat.PNG, PngEncoding.RGBA)
class PngType_RGBA(BaseImageDecoder):

    # =========================================================
    # PUBLIC API
    # =========================================================
    @staticmethod
    def to_image(data: bytes, force: bool = False) -> PCXImage:
        w, h, px, pal = PngType_RGBA._decode(data, force)
        return PCXImage(width=w, height=h, pixels=px, palette=pal)

    # =========================================================
    # PIPELINE
    # =========================================================
    @staticmethod
    def _decode(data: bytes, force: bool):

        encoding = PngEncoding.RGBA
        width, height = PngHeaderParser.parse(data, expected_encoding=encoding)

        interlace = PngHeaderParser.get_interlace(data)
        idat = PngChunkParser.extract_idat(data)
        raw = zlib.decompress(idat)
        channels = PngChannels.TRUECOLOR_ALPHA.value

        pixel_keys = PngType_RGBA._get_pixel_keys(
            channels=channels,width=width, height=height, raw=raw, interlace=interlace)

        palette_map = PaletteMapBuilder.build(pixel_keys=pixel_keys,encoding=encoding,force=force)

        pixels = PixelBuilder.build(pixel_keys=pixel_keys, palette_map=palette_map, force=force)
        palette =  PaletteBuilder.build(palette_map=palette_map, to_color=PngType_RGBA.to_color)
        return width, height, pixels, palette
    # =========================================================
    # PIXEL KEYS
    # =========================================================
    @staticmethod
    def _get_pixel_keys(width: int,height: int,raw: bytes,interlace: int
        ,channels: int,) -> list[int]:

        if interlace == PngInterlaceMethod.NONE:
            return list(PngType_RGBA._scanlines_generator(
                raw=raw,width=width,height=height, channels=channels))

        if interlace == PngInterlaceMethod.ADAM7:
            return list(PngType_RGBA._decode_adam7_generator(
                raw=raw,width=width,height=height, channels=channels))

        raise InvalidImageFormatError(f"Unknown interlace mode: {interlace}")

    # =========================================================
    #  SCANLINES (GENERATOR) NON-INTERLACED
    # =========================================================
    @staticmethod
    def _scanlines_generator(raw: bytes, width: int, height: int, channels: int) -> Generator[int, None, None]:

        # todo diff RGB
        scanline_bytes = width * channels
        if len(raw) < height * (1 + scanline_bytes):
            raise InvalidImageFormatError("Corrupted scanline data")

        mv = memoryview(raw)

        prev = bytearray(scanline_bytes)
        i = 0

        for _ in range(height):

            filter_type = mv[i]
            i += 1

            row = mv[i:i + scanline_bytes]
            i += scanline_bytes

            out = PngFilter.apply( filter_type, prev, row, width,channels )

            prev = out

            for p in range(0, scanline_bytes, channels):
                r, g, b, a = PngType_RGBA._read_pixel(out, p)
                yield PngType_RGBA._blend(r, g, b, a)


    @staticmethod
    def _decode_adam7_generator( raw: bytes, width: int, height: int ,channels: int) -> Generator[int, None, None]:

        final = [0] * (width * height)

        mv = memoryview(raw)
        i = 0
        total_len = len(raw)

        # -------------------------
        # RECONSTRUCTION
        # -------------------------
        for start_x, start_y, step_x, step_y in ADAM7:

            pass_width = (width - start_x + step_x - 1) // step_x
            pass_height = (height - start_y + step_y - 1) // step_y

            if pass_width <= 0 or pass_height <= 0:
                continue

            scanline_bytes = pass_width * channels
            prev = bytearray(scanline_bytes)

            for row in range(pass_height):

                if i >= total_len:
                    raise InvalidImageFormatError("Corrupted Adam7 data")

                filter_type = mv[i]
                i += 1

                if i + scanline_bytes > total_len:
                    raise InvalidImageFormatError("Corrupted Adam7 data")

                scan = mv[i:i + scanline_bytes]
                i += scanline_bytes

                out = PngFilter.apply( filter_type, prev, scan, pass_width,channels )

                prev = out

                p = 0

                for col in range(pass_width):

                    x = start_x + col * step_x
                    y = start_y + row * step_y
                    r, g, b, a = PngType_RGBA._read_pixel(out, p)
                    if x < width and y < height:
                        final[y * width + x] = PngType_RGBA._blend(r, g, b, a)
                    p += channels


        # -------------------------
        # YIELD FINAL ORDER
        # -------------------------
        for px in final:
            yield px

    @staticmethod
    def _read_pixel(out: bytes, p: int) -> tuple[int, int, int, int]:
        r = out[p]
        g = out[p + 1]
        b = out[p + 2]
        a = out[p + 3]
        return r, g,b, a

    # =========================================================
    # BLEND (fond blanc)
    # =========================================================
    @staticmethod
    def _blend(r: int, g: int, b: int, a: int) -> int:
        inv_a = 255 - a
        fr = (r * a + 255 * inv_a) // 255
        fg = (g * a + 255 * inv_a) // 255
        fb = (b * a + 255 * inv_a) // 255
        return (fr << 16) | (fg << 8) | fb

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