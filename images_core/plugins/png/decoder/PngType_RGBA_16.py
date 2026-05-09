import zlib
from typing import Generator
from array import array

from images_core.core.detection.image_format_enum import ImageFormat
from images_core.core.interface.base_Image_decoder import BaseImageDecoder
from images_core.domain.image import PCXImage, Color
from images_core.exception.image_exception import InvalidImageFormatError
from images_core.plugins.png.decoder.png_format import PngFormat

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
from images_core.plugins.png.png_scanline import PngScanline
from images_core.registry.decorators import register_decoder

FORMAT = PngFormat.RGBA_16
@register_decoder(ImageFormat.PNG,FORMAT.png_encoding)
class PngType_RGBA16(BaseImageDecoder):

    # =========================================================
    # PUBLIC API
    # =========================================================
    @staticmethod
    def to_image(data: bytes, force: bool = False) -> PCXImage:
        w, h, px, pal = PngType_RGBA16._decode(data, force)
        return PCXImage(width=w, height=h, pixels=px, palette=pal)

    # =========================================================
    # PIPELINE
    # =========================================================
    @staticmethod
    def _decode(data: bytes, force: bool):

        encoding = FORMAT.png_encoding

        width, height = PngHeaderParser.parse( data=data, expected_encoding=encoding)

        interlace = PngHeaderParser.get_interlace(data)
        idat = PngChunkParser.extract_idat(data=data)
        raw = zlib.decompress(idat)

        pixel_keys = PngType_RGBA16._get_pixel_keys(
            channels=FORMAT.channels.value,width=width, height=height, raw=raw, interlace=interlace)

        palette_map = PaletteMapBuilder.build(pixel_keys=pixel_keys,encoding=encoding,force=force)

        pixels = PixelBuilder.build(pixel_keys=pixel_keys, palette_map=palette_map, force=force)
        palette =  PaletteBuilder.build(palette_map=palette_map, to_color=PngType_RGBA16.to_color)
        return width, height, pixels, palette
    # =========================================================
    # PIXEL KEYS
    # =========================================================
    @staticmethod
    def _get_pixel_keys(width: int,height: int,raw: bytes,interlace: int
        ,channels: int,) -> list[int]:

        if interlace == PngInterlaceMethod.NONE:
            return list( PngType_RGBA16._scanlines_generator(
                raw=raw, width=width, height=height, channels=channels))

        if interlace == PngInterlaceMethod.ADAM7:
            return list( PngType_RGBA16._decode_adam7_generator(
                raw=raw,width=width,height=height, channels=channels))

        raise InvalidImageFormatError(f"Unknown interlace mode: {interlace}")

    # =========================================================
    # SCANLINES  NON INTERLACED (GENERATOR)
    # =========================================================
    @staticmethod
    def _scanlines_generator(raw: bytes, width: int, height: int, channels: int) -> Generator[int, None, None]:

        scanline_bytes = PngScanline.calculate(width=width,channels=channels,bit_depth=FORMAT.bit_depth.value)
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

            out = PngFilter.apply(filter_type, prev, row, width,FORMAT.bytes_per_pixel)
            prev = out

            for p in range(0, scanline_bytes,FORMAT.bytes_per_pixel):

                r = (out[p] << 8) | out[p + 1]
                g = (out[p + 2] << 8) | out[p + 3]
                b = (out[p + 4] << 8) | out[p + 5]
                a = (out[p + 6] << 8) | out[p + 7]
                # normalize 16-bit alpha to 8-bit blend
                a8 = a >> 8
                inv_a = 255 - a8

                fr = ((r >> 8) * a8 + 255 * inv_a) // 255
                fg = ((g >> 8) * a8 + 255 * inv_a) // 255
                fb = ((b >> 8) * a8 + 255 * inv_a) // 255

                value =  (fr << 16) | (fg << 8) | fb
                yield value
    # =========================================================
    # ADAM7 INTERLACED GENERATOR
    # =========================================================
    @staticmethod
    def _decode_adam7_generator( raw: bytes, width: int, height: int ,channels: int) -> Generator[int, None, None]:

        final = array('I', [0]) * (width * height)

        mv = memoryview(raw)
        i = 0
        total_len = len(raw)

        # -----------------------------------------------------
        # PASSES ADAM7 RECONSTRUCTION
        # -----------------------------------------------------
        for start_x, start_y, step_x, step_y in ADAM7:

            pass_width = (width - start_x + step_x - 1) // step_x
            pass_height = (height - start_y + step_y - 1) // step_y

            if pass_width <= 0 or pass_height <= 0:
                continue
            scanline_bytes = PngScanline.calculate(width=pass_width, channels=channels, bit_depth=FORMAT.bit_depth.value)

            prev = bytearray(scanline_bytes)

            # -------------------------------------------------
            # ROWS
            # -------------------------------------------------
            for row in range(pass_height):

                if i >= total_len:
                    raise InvalidImageFormatError("Corrupted Adam7 data")

                filter_type = mv[i]
                i += 1

                if i + scanline_bytes > total_len:
                    raise InvalidImageFormatError("Corrupted Adam7 data")

                scan = mv[i:i + scanline_bytes]
                i += scanline_bytes

                out = PngFilter.apply(filter_type,prev,scan,pass_width,FORMAT.bytes_per_pixel)

                prev = out

                p = 0
                # ---------------------------------------------
                # PIXELS
                # ---------------------------------------------
                for col in range(pass_width):
                    x = start_x + col * step_x
                    y = start_y + row * step_y
                    if x < width and y < height:
                        # normalize 16-bit alpha to 8-bit blend
                        r = (out[p] << 8) | out[p + 1]
                        g = (out[p + 2] << 8) | out[p + 3]
                        b = (out[p + 4] << 8) | out[p + 5]
                        a = (out[p + 6] << 8) | out[p + 7]

                        a8 = a >> 8
                        inv_a = 255 - a8
                        fr = ((r >> 8) * a8 + 255 * inv_a) // 255
                        fg = ((g >> 8) * a8 + 255 * inv_a) // 255
                        fb = ((b >> 8) * a8 + 255 * inv_a) // 255
                        value = (fr << 16) | (fg << 8) | fb

                        final[y * width + x] = value
                    p += FORMAT.bytes_per_pixel

        # -----------------------------------------------------
        # YIELD FINAL ORDER
        # -----------------------------------------------------
        for px in final:
            yield px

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