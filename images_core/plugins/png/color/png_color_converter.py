from enum import IntEnum

from images_core.domain.image import Color


class ColorShift(IntEnum):
    """Décalages des composantes dans un entier 0xAARRGGBB."""
    BLUE = 0
    GREEN = 8
    RED = 16
    ALPHA = 24


class ColorMask(IntEnum):
    """Masques binaires."""
    BYTE = 0xFF


class GrayScaleMax(IntEnum):
    """Valeurs maximales selon la profondeur."""

    BIT_1 = 1
    BIT_2 = 3
    BIT_4 = 15
    BIT_8 = 255


class PngColorConverters:
    """Algorithmes de conversion PNG -> Color."""

    # Low bit depth grayscale
    # =========================================================

    @staticmethod
    def grayscale1(data: int) -> Color:
        gray = data * GrayScaleMax.BIT_8 // GrayScaleMax.BIT_1

        return Color(r=gray, g=gray, b=gray)

    @staticmethod
    def grayscale2(data: int) -> Color:
        gray = data * GrayScaleMax.BIT_8 // GrayScaleMax.BIT_2

        return Color(r=gray, g=gray, b=gray)

    @staticmethod
    def grayscale4(data: int) -> Color:
        gray = data * GrayScaleMax.BIT_8 // GrayScaleMax.BIT_4

        return Color(r=gray, g=gray, b=gray)

    # 8-bit
    # =========================================================

    @staticmethod
    def grayscale8(data: int) -> Color:
        return Color(r=data, g=data, b=data)

    @staticmethod
    def grayscale_alpha8(data: int) -> Color:
        gray = (
            data >> ColorShift.GREEN
        ) & ColorMask.BYTE

        return Color(r=gray, g=gray, b=gray)

    @staticmethod
    def rgb8(data: int) -> Color:
        return Color(
            r=(data >> ColorShift.RED) & ColorMask.BYTE,
            g=(data >> ColorShift.GREEN) & ColorMask.BYTE,
            b=(data >> ColorShift.BLUE) & ColorMask.BYTE,
        )

    @staticmethod
    def rgba8(data: int) -> Color:
        return Color(
            r=(data >> ColorShift.RED) & ColorMask.BYTE,
            g=(data >> ColorShift.GREEN) & ColorMask.BYTE,
            b=(data >> ColorShift.BLUE) & ColorMask.BYTE,
        )

    @staticmethod
    def indexed(data: int) -> Color:
        idx = (
            data >> ColorShift.GREEN
        ) & ColorMask.BYTE

        return Color(r=idx, g=idx, b=idx)

    @staticmethod
    def indexed_alpha(data: int) -> Color:
        idx = (
            data >> ColorShift.GREEN
        ) & ColorMask.BYTE

        return Color(r=idx, g=idx, b=idx)

    # 16-bit
    # =========================================================

    @staticmethod
    def grayscale16(data: int) -> Color:
        gray = (
            data >> ColorShift.GREEN
        ) & ColorMask.BYTE

        return Color(r=gray, g=gray, b=gray)

    @staticmethod
    def rgb16(data: int) -> Color:
        return Color(
            r=(data >> ColorShift.RED) & ColorMask.BYTE,
            g=(data >> ColorShift.GREEN) & ColorMask.BYTE,
            b=(data >> ColorShift.BLUE) & ColorMask.BYTE,
        )

    @staticmethod
    def rgba16(data: int) -> Color:
        return Color(
            r=(data >> ColorShift.RED) & ColorMask.BYTE,
            g=(data >> ColorShift.GREEN) & ColorMask.BYTE,
            b=(data >> ColorShift.BLUE) & ColorMask.BYTE,
        )