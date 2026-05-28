from typing import Callable, Dict, List

from images_core.plugins.png.png_Enum.png_format import PngFormat

PixelReader = Callable[..., int]
LowBitReader = Callable[[int], List[int]]

class PngPixelReader:
    """Extract pixel values from PNG buffers."""

    # =====================================================
    # DISPATCH TABLES (READABLE + FAST)
    # =====================================================

    _LOW_BIT_READERS: Dict[PngFormat, LowBitReader] = {}
    _READERS: Dict[PngFormat, PixelReader] = {}

    # -----------------------------------------------------
    # PUBLIC API
    # -----------------------------------------------------
    @staticmethod
    def get_low_bit_reader(png_format: PngFormat) -> LowBitReader:
        try:
            return PngPixelReader._LOW_BIT_READERS[png_format]
        except KeyError:
            raise ValueError(f"Unsupported format: {png_format},no reader low bit ")

    @staticmethod
    def get_reader(png_format: PngFormat) -> PixelReader:
        try:
            return PngPixelReader._READERS[png_format]
        except KeyError:
            raise ValueError(f"Unsupported format: {png_format},no reader 8bit or 16bit ")

    # Low bit depth grayscale
    # ========================================================
    @staticmethod
    def _grayscale1(byte: int) -> List[int]:
        return [(byte >> b) & 1 for b in range(7, -1, -1)]

    @staticmethod
    def _grayscale2(byte: int) -> List[int]:
        return [(byte >> s) & 0b11 for s in (6, 4, 2, 0)]

    @staticmethod
    def _grayscale4(byte: int) -> List[int]:
        return [(byte >> s) & 0x0F for s in (4, 0)]

    # 8-bit
    # ========================================================

    @staticmethod
    def _grayscale8(out: bytearray, p: int) -> int:
        return out[p]

    @staticmethod
    def _grayscale_alpha8(out: bytearray, p: int) -> int:
        gray = out[p]
        alpha = out[p + 1]
        return gray << 8 | alpha

    @staticmethod
    def _rgb8(out: bytearray, p: int) -> int:
        r = out[p]
        g = out[p + 1]
        b = out[p + 2]
        return r << 16 | g << 8 | b

    @staticmethod
    def _rgba8(out: bytearray, p: int) -> int:
        r = out[p]
        g = out[p + 1]
        b = out[p + 2]
        a = out[p + 3]

        inv_a = 255 - a

        fr = (r * a + 255 * inv_a) // 255
        fg = (g * a + 255 * inv_a) // 255
        fb = (b * a + 255 * inv_a) // 255

        return fr << 16 | fg << 8 | fb

    @staticmethod
    def _indexed(out: bytearray, p: int) -> int:
        return out[p]

    @staticmethod
    def _indexed_alpha(out: bytearray, p: int, trns: bytes) -> int:
        idx = out[p]
        alpha = trns[idx] if trns and idx < len(trns) else 255
        return 255 if alpha == 0 else idx

    # =====================================================
    # 16 BIT READERS
    # =====================================================

    @staticmethod
    def _grayscale16(out: bytearray, p: int) -> int:
        return (out[p] << 8) | out[p + 1]

    @staticmethod
    def _rgb16(out: bytearray, p: int) -> int:
        r = (out[p] << 8) | out[p + 1]
        g = (out[p + 2] << 8) | out[p + 3]
        b = (out[p + 4] << 8) | out[p + 5]

        return ((r >> 8) << 16) | ((g >> 8) << 8) | (b >> 8)

    @staticmethod
    def _rgba16(out: bytearray, p: int) -> int:
        r = (out[p] << 8) | out[p + 1]
        g = (out[p + 2] << 8) | out[p + 3]
        b = (out[p + 4] << 8) | out[p + 5]
        a = (out[p + 6] << 8) | out[p + 7]

        a8 = a >> 8
        inv = 255 - a8

        r = ((r >> 8) * a8 + 255 * inv) // 255
        g = ((g >> 8) * a8 + 255 * inv) // 255
        b = ((b >> 8) * a8 + 255 * inv) // 255

        return (r << 16) | (g << 8) | b


# =========================================================
# REGISTRATION (CLEAR + MAINTAINABLE)
# =========================================================

PngPixelReader._LOW_BIT_READERS = {
    PngFormat.GRAYSCALE_1: PngPixelReader._grayscale1,
    PngFormat.GRAYSCALE_2: PngPixelReader._grayscale2,
    PngFormat.GRAYSCALE_4: PngPixelReader._grayscale4,
}

PngPixelReader._READERS = {
    PngFormat.INDEXED_8: PngPixelReader._indexed,
    PngFormat.INDEXED_8_ALPHA: PngPixelReader._indexed_alpha,
    PngFormat.GRAYSCALE_8: PngPixelReader._grayscale8,
    PngFormat.GRAYSCALE_ALPHA_8: PngPixelReader._grayscale_alpha8,
    PngFormat.RGB_8: PngPixelReader._rgb8,
    PngFormat.RGBA_8: PngPixelReader._rgba8,

    PngFormat.GRAYSCALE_16: PngPixelReader._grayscale16,
    PngFormat.RGB_16: PngPixelReader._rgb16,
    PngFormat.RGBA_16: PngPixelReader._rgba16,
}