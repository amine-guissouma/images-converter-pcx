from typing import Callable

from images_core.domain.image import Color
from images_core.plugins.png.spec.png_format import PngFormat


ColorConverter = Callable[[int], Color]


from images_core.domain.image import Color


class PngColorConverters:
    """Algorithmes de conversion PNG -> Color"""

    # Low bit depth grayscale
    # =========================================================

    @staticmethod
    def grayscale1(data: int) -> Color:
        gray = data * 255
        return Color(r=gray, g=gray, b=gray)

    @staticmethod
    def grayscale2(data: int) -> Color:
        gray = data * 255 // 3
        return Color(r=gray, g=gray, b=gray)

    @staticmethod
    def grayscale4(data: int) -> Color:
        gray = data * 255 // 15
        return Color(r=gray, g=gray, b=gray)

    # 8-bit
    # =========================================================

    @staticmethod
    def grayscale8(data: int) -> Color:
        return Color(r=data, g=data, b=data)

    @staticmethod
    def grayscale_alpha8(data: int) -> Color:
        gray = (data >> 8) & 255
        return Color(r=gray, g=gray, b=gray)

    @staticmethod
    def rgb8(data: int) -> Color:
        return Color(
            r=(data >> 16) & 255,
            g=(data >> 8) & 255,
            b=data & 255
        )

    @staticmethod
    def rgba8(data: int) -> Color:
        return Color(
            r=(data >> 16) & 255,
            g=(data >> 8) & 255,
            b=data & 255
        )

    @staticmethod
    def indexed(data: int) -> Color:
        idx = (data >> 8) & 255
        return Color(r=idx, g=idx, b=idx)

    @staticmethod
    def indexed_alpha(data: int) -> Color:
        idx = (data >> 8) & 255
        return Color(r=idx, g=idx, b=idx)

    # 16-bit
    # =========================================================

    @staticmethod
    def grayscale16(data: int) -> Color:
        gray = (data >> 8) & 255
        return Color(r=gray, g=gray, b=gray)

    @staticmethod
    def rgb16(data: int) -> Color:
        return Color(
            r=(data >> 16) & 255,
            g=(data >> 8) & 255,
            b=data & 255
        )

    @staticmethod
    def rgba16(data: int) -> Color:
        return Color(
            r=(data >> 16) & 255,
            g=(data >> 8) & 255,
            b=data & 255
        )


class PngColorConverterFactory:
    """Résout le convertisseur adapté à un format PNG."""

    _CONVERTERS: dict[PngFormat, ColorConverter] = {

        # Low bit depth grayscale
        PngFormat.GRAYSCALE_1: PngColorConverters.grayscale1,
        PngFormat.GRAYSCALE_2: PngColorConverters.grayscale2,
        PngFormat.GRAYSCALE_4: PngColorConverters.grayscale4,

        # 8-bit
        PngFormat.GRAYSCALE_8: PngColorConverters.grayscale8,
        PngFormat.GRAYSCALE_ALPHA_8: PngColorConverters.grayscale_alpha8,
        PngFormat.RGB_8: PngColorConverters.rgb8,
        PngFormat.RGBA_8: PngColorConverters.rgba8,
        PngFormat.INDEXED_8: PngColorConverters.indexed,
        PngFormat.INDEXED_8_ALPHA: PngColorConverters.indexed_alpha,

        # 16-bit
        PngFormat.GRAYSCALE_16: PngColorConverters.grayscale16,
        PngFormat.RGB_16: PngColorConverters.rgb16,
        PngFormat.RGBA_16: PngColorConverters.rgba16,
    }

    @classmethod
    def get_converter(cls, png_format: PngFormat) -> ColorConverter:
        try:
            return cls._CONVERTERS[png_format]

        except KeyError:
            raise ValueError(
                f"No color converter registered for {png_format.name}"
            )