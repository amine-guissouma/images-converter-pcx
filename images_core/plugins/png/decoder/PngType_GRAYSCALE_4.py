from typing import Tuple, List
import zlib

from images_core.core.detection.image_format_enum import ImageFormat
from images_core.core.interface.base_Image_decoder import BaseImageDecoder
from images_core.domain.image import PCXImage, Palette, Color
from images_core.exception.image_exception import TooManyColorsError
from images_core.plugins.png.parsing.chunk_parser import PngChunkParser
from images_core.plugins.png.parsing.pngHeaderParser import PngHeaderParser
from images_core.plugins.png.png_Enum.pngChannels import PngChannels
from images_core.plugins.png.png_encoding_enum import PngEncoding
from images_core.plugins.png.png_filter_applier import PngFilter
from images_core.registry.decorators import register_decoder


@register_decoder(ImageFormat.PNG, PngEncoding.GRAYSCALE_4)
class PngType_Grayscale4(BaseImageDecoder):

    # =========================================================
    # PUBLIC API
    # =========================================================
    @staticmethod
    def to_image(data: bytes, force: bool = False) -> PCXImage:
        w, h, px, pal = PngType_Grayscale4._decode(data, force)
        return PCXImage(width=w, height=h, pixels=px, palette=pal)

    # =========================================================
    # PIPELINE
    # =========================================================
    @staticmethod
    def _decode(data: bytes, force: bool):
        width, height = PngHeaderParser.parse(
            data,
            expected_encoding=PngEncoding.GRAYSCALE_4
        )

        idat = PngChunkParser.extract_idat(data)
        raw = zlib.decompress(idat)

        pixel_keys = PngType_Grayscale4._decode_scanlines(
            raw, width, height
        )

        palette_map = PngType_Grayscale4._build_palette_map(
            pixel_keys, 16, force
        )

        pixels = PngType_Grayscale4._build_pixels(
            pixel_keys, palette_map, force
        )

        palette = PngType_Grayscale4._build_palette(palette_map)

        return width, height, pixels, palette

    # =========================================================
    # SCANLINES (extract only)
    # =========================================================
    @staticmethod
    def _decode_scanlines(
        raw: bytes,
        width: int,
        height: int
    ) -> List[int]:

        channels = PngChannels.GRAYSCALE.value
        pixels_per_byte = 2

        row_bytes = (width * channels + pixels_per_byte - 1) // pixels_per_byte

        mv = memoryview(raw)

        pixel_keys: List[int] = []

        prev = bytearray(row_bytes)
        i = 0

        append = pixel_keys.append

        for _ in range(height):

            filter_type = mv[i]
            i += 1

            row = mv[i:i + row_bytes]
            i += row_bytes

            out = PngFilter.apply(
                filter_type,
                prev,
                row,
                row_bytes,
                PngChannels.GRAYSCALE
            )

            prev = out

            pixel_index = 0

            for byte in out:

                for value in ((byte >> 4) & 0x0F, byte & 0x0F):

                    if pixel_index >= width:
                        break

                    append(value)
                    pixel_index += 1

        return pixel_keys

    # =========================================================
    # PALETTE MAP
    # =========================================================
    @staticmethod
    def _build_palette_map(
        pixel_keys: List[int],
        max_colors: int,
        force: bool
    ) -> dict[int, int]:

        palette_map: dict[int, int] = {}
        idx = 0

        for key in pixel_keys:

            if key not in palette_map:

                if idx >= max_colors:
                    if not force:
                        raise TooManyColorsError(idx, "GRAYSCALE4")
                    break

                palette_map[key] = idx
                idx += 1

        return palette_map

    # =========================================================
    # PIXELS (index mapping)
    # =========================================================
    @staticmethod
    def _build_pixels(
        pixel_keys: List[int],
        palette_map: dict[int, int],
        force: bool
    ) -> List[int]:

        pixels: List[int] = []

        pm_get = palette_map.get
        append = pixels.append

        for key in pixel_keys:

            idx = pm_get(key)

            if idx is None:
                idx = 15 if force else 0

            append(idx)

        return pixels

    # =========================================================
    # PALETTE
    # =========================================================
    @staticmethod
    def _build_palette(palette_map: dict[int, int]) -> Palette:

        colors: List[Color] = [None] * len(palette_map)

        for key, index in palette_map.items():
            colors[index] = PngType_Grayscale4._get_color(key)

        return Palette(colors=colors)

    # =========================================================
    # COLOR CONVERSION
    # =========================================================
    @staticmethod
    def _get_color(data: int) -> Color:

        gray = int((data / 15) * 255)

        return Color(
            r=gray,
            g=gray,
            b=gray,
        )