from typing import Callable

from images_core.domain.image import Color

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
