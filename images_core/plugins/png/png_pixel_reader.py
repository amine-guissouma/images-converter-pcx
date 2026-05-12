from typing import Callable

from images_core.plugins.png.decoder.png_format import PngFormat

PixelReader = Callable[..., int]
LowBitReader  = Callable[[int], list[int]]

class PngPixelReader:
    """PngPixelReader  -> extrait valeur brute"""

    @staticmethod
    def get_low_bit_reader(png_format: PngFormat) -> LowBitReader:
        # Low bit depth grayscale
        # =========================================================
        print(png_format.name)
        if png_format == PngFormat.GRAYSCALE_1:
            return PngPixelReader._grayscale1

        if png_format ==  PngFormat.GRAYSCALE_2:
            return PngPixelReader._grayscale2

        if png_format ==  PngFormat.GRAYSCALE_4:
            return PngPixelReader._grayscale4

        raise ValueError(f"low_bit_reader Unsupported format: {png_format}")


    @staticmethod
    def get_reader(png_format: PngFormat) -> PixelReader:
        # 8-bit types
        # ========================================================
        if png_format == PngFormat.INDEXED_8:
            return PngPixelReader._indexed

        if png_format == PngFormat.INDEXED_8_ALPHA:
            return PngPixelReader._indexed_alpha

        if png_format == PngFormat.GRAYSCALE_8:
            return PngPixelReader._grayscale8


        if png_format == PngFormat.GRAYSCALE_ALPHA_8:
            return PngPixelReader._grayscale_alpha8

        if png_format == PngFormat.RGB_8:
            return PngPixelReader._rgb8

        if png_format == PngFormat.RGBA_8:
            return PngPixelReader._rgba8

        # 16-bit
        # ========================================================

        if png_format == PngFormat.GRAYSCALE_16:
            return PngPixelReader._grayscale16

        if png_format == PngFormat.RGB_16:
            return PngPixelReader._rgb16

        if png_format == PngFormat.RGBA_16:
            return PngPixelReader._rgba16


        raise ValueError(f"reader 8bit 16 bit Unsupported format: {png_format}")


    # Low bit depth grayscale
    @staticmethod
    def _grayscale1(byte: int) -> list[int]:
        return [(byte >> b) & 1 for b in range(7, -1, -1)]

    @staticmethod
    def _grayscale2(byte: int) -> list[int]:
        return [(byte >> s) & 0b11 for s in (6, 4, 2, 0)]

    @staticmethod
    def _grayscale4(byte: int) -> list[int]:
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

    # 16-bit
    # ========================================================
    @staticmethod
    def _grayscale16(out: bytearray, p: int) -> int:
        return out[p] << 8 | out[p + 1]

    @staticmethod
    def _rgb16(out: bytearray, p: int) -> int:
        r = out[p] << 8 | out[p + 1]
        g = out[p + 2] << 8 | out[p + 3]
        b = out[p + 4] << 8 | out[p + 5]

        return ((r >> 8) & 255) << 16 | ((g >> 8) & 255) << 8 | ((b >> 8) & 255)

    @staticmethod
    def _rgba16(out: bytearray, p: int) -> int:
        r = out[p] << 8 | out[p + 1]
        g = out[p + 2] << 8 | out[p + 3]
        b = out[p + 4] << 8 | out[p + 5]
        a = out[p + 6] << 8 | out[p + 7]

        a8 = a >> 8
        inv_a = 255 - a8

        fr = ((r >> 8) * a8 + 255 * inv_a) // 255
        fg = ((g >> 8) * a8 + 255 * inv_a) // 255
        fb = ((b >> 8) * a8 + 255 * inv_a) // 255

        return fr << 16 | fg << 8 | fb

