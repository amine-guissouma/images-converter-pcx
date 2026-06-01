from typing import Callable

from images_core.domain.image import Color
from images_core.plugins.png.png_Enum.png_format import PngFormat


class PngColorConverter:
    """Transforme les valeurs pixel en Color"""

    @staticmethod
    def get_convert(png_format: PngFormat) -> Callable[[int], Color]:

        # Low bit depth grayscale
        # =========================================================
        if png_format == PngFormat.GRAYSCALE_1:
            return PngColorConverter._grayscale1

        if png_format == PngFormat.GRAYSCALE_2:
            return PngColorConverter._grayscale2

        if png_format == PngFormat.GRAYSCALE_4:
            return PngColorConverter._grayscale4

        #  8-bit
        # ========================================================
        if png_format == PngFormat.GRAYSCALE_8:
            return PngColorConverter._grayscale8

        if png_format == PngFormat.GRAYSCALE_ALPHA_8:
            return PngColorConverter._grayscale_alpha8

        if png_format == PngFormat.RGB_8:
            return PngColorConverter._rgb8

        if png_format == PngFormat.RGBA_8:
            return PngColorConverter._rgba8

        if png_format == PngFormat.INDEXED_8:
            return PngColorConverter._indexed

        if png_format == PngFormat.INDEXED_8_ALPHA:
            return PngColorConverter._indexed_alpha

        # 16-bit
        # =========================================================
        if png_format == PngFormat.GRAYSCALE_16:
            return PngColorConverter._grayscale16

        if png_format == PngFormat.RGB_16:
            return PngColorConverter._rgb16

        if png_format == PngFormat.RGBA_16:
            return PngColorConverter._rgba16

        raise ValueError(f"No color converter for format : {png_format.name}")
    # Low bit depth grayscale
    # =========================================================
    @staticmethod
    def _grayscale1(data: int) -> Color:
        gray = data * 255
        return Color(r=gray, g=gray, b=gray)

    @staticmethod
    def _grayscale2(data: int) -> Color:
        gray = data * 255 // 3
        return Color(r=gray, g=gray, b=gray)

    @staticmethod
    def _grayscale4(data: int) -> Color:
        gray = data * 255 // 15
        return Color(r=gray, g=gray, b=gray)

    #  8-bit
    # ========================================================
    @staticmethod
    def _grayscale8(data: int) -> Color:
        return Color(r=data, g=data, b=data)

    @staticmethod
    def _grayscale_alpha8(data: int) -> Color:
        gray = (data >> 8) & 255
        return Color(r=gray, g=gray, b=gray)

    @staticmethod
    def _rgb8(data: int) -> Color:
        return Color(
            r=(data >> 16) & 255,
            g=(data >> 8) & 255,
            b=data & 255
        )

    @staticmethod
    def _rgba8(data: int) -> Color:
        return Color(
            r=(data >> 16) & 255,
            g=(data >> 8) & 255,
            b=data & 255
        )
    @staticmethod
    def _indexed(data: int) -> Color:
        idx = (data >> 8) & 255
        return Color(r=idx, g=idx, b=idx)

    @staticmethod
    def _indexed_alpha(data: int) -> Color:
        idx = (data >> 8) & 255
        return Color(r=idx, g=idx, b=idx)

    # 16-bit
    # =========================================================
    @staticmethod
    def _grayscale16(data: int) -> Color:
        gray = (data >> 8) & 255
        return Color(r=gray, g=gray, b=gray)

    @staticmethod
    def _rgb16(data: int) -> Color:
        return Color(
            r=(data >> 16) & 255,
            g=(data >> 8) & 255,
            b=data & 255
        )

    @staticmethod
    def _rgba16(data: int) -> Color:
        return Color(
            r=(data >> 16) & 255,
            g=(data >> 8) & 255,
            b=data & 255
        )
