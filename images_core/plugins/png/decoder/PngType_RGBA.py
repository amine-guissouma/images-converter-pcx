from typing import Tuple, List, Dict, Generator
import zlib

from images_core.core.detection.image_format_enum import ImageFormat
from images_core.core.interface.base_Image_decoder import BaseImageDecoder
from images_core.domain.image import PCXImage, Palette, Color
from images_core.exception.image_exception import (
    InvalidImageFormatError,
    TooManyColorsError,
)
from images_core.plugins.png.parsing.chunk_parser import PngChunkParser
from images_core.plugins.png.parsing.pngHeaderParser import PngHeaderParser
from images_core.plugins.png.png_Enum.pngChannels import PngChannels
from images_core.plugins.png.png_encoding_enum import PngEncoding
from images_core.plugins.png.png_filter_applier import PngFilter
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

        width, height = PngHeaderParser.parse(
            data,
            expected_encoding=PngEncoding.RGBA
        )

        idat = PngChunkParser.extract_idat(data)
        raw = zlib.decompress(idat)

        pixel_keys = list(
            PngType_RGBA._scanlines_generator(raw, width, height)
        )

        palette_map = PngType_RGBA._build_palette_map(pixel_keys, 256, force)

        pixels = PngType_RGBA._build_pixels(pixel_keys, palette_map, force)

        palette = PngType_RGBA._build_palette(palette_map)

        return width, height, pixels, palette

    # =========================================================
    # SCANLINES (GENERATOR)
    # =========================================================
    @staticmethod
    def _scanlines_generator(
        raw: bytes,
        width: int,
        height: int
    ) -> Generator[int, None, None]:

        channels = PngChannels.TRUECOLOR_ALPHA.value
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

            out = PngFilter.apply(
                filter_type,
                prev,
                row,
                width,
                PngChannels.TRUECOLOR_ALPHA
            )

            prev = out

            for p in range(0, stride, 4):

                r = out[p]
                g = out[p + 1]
                b = out[p + 2]
                a = out[p + 3]

                # alpha blending (fond blanc)
                inv_a = 255 - a

                fr = (r * a + 255 * inv_a) // 255
                fg = (g * a + 255 * inv_a) // 255
                fb = (b * a + 255 * inv_a) // 255

                yield (fr << 16) | (fg << 8) | fb

    # =========================================================
    # PALETTE MAP
    # =========================================================
    @staticmethod
    def _build_palette_map(
        pixel_keys: List[int],
        max_colors: int,
        force: bool
    ) -> Dict[int, int]:

        palette_map: Dict[int, int] = {}
        idx = 0

        for key in pixel_keys:

            if key not in palette_map:

                if idx >= max_colors:
                    if not force:
                        raise TooManyColorsError(idx, "RGBA")
                    break

                palette_map[key] = idx
                idx += 1

        return palette_map

    # =========================================================
    # PIXELS
    # =========================================================
    @staticmethod
    def _build_pixels(
        pixel_keys: List[int],
        palette_map: Dict[int, int],
        force: bool
    ) -> List[int]:

        pixels: List[int] = []
        get = palette_map.get
        append = pixels.append

        for key in pixel_keys:

            idx = get(key)

            if idx is None:
                if not force:
                    raise KeyError(f"Unknown pixel key: {key}")
                idx = 255

            append(idx)

        return pixels

    # =========================================================
    # PALETTE
    # =========================================================
    @staticmethod
    def _build_palette(palette_map: Dict[int, int]) -> Palette:

        colors: List[Color] = [Color(0, 0, 0)] * len(palette_map)

        for key, index in palette_map.items():
            colors[index] = PngType_RGBA.get_color(key)

        return Palette(colors=colors)

    # =========================================================
    # COLOR
    # =========================================================
    @staticmethod
    def get_color(data: int) -> Color:
        return Color(
            r=(data >> 16) & 0xFF,
            g=(data >> 8) & 0xFF,
            b=data & 0xFF,
        )