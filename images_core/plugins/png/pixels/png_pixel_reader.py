from typing import Callable,  List



class PngPixelReaders:
    """Pixel extraction algorithms."""

    # =====================================================
    # LOW BIT DEPTH
    # =====================================================

    @staticmethod
    def grayscale1(byte: int) -> List[int]:
        return [(byte >> b) & 1 for b in range(7, -1, -1)]

    @staticmethod
    def grayscale2(byte: int) -> List[int]:
        return [(byte >> s) & 0b11 for s in (6, 4, 2, 0)]

    @staticmethod
    def grayscale4(byte: int) -> List[int]:
        return [(byte >> s) & 0x0F for s in (4, 0)]

    # =====================================================
    # 8 BIT
    # =====================================================

    @staticmethod
    def grayscale8(out: bytearray, p: int) -> int:
        return out[p]

    @staticmethod
    def grayscale_alpha8(out: bytearray, p: int) -> int:
        gray = out[p]
        alpha = out[p + 1]

        return gray << 8 | alpha

    @staticmethod
    def rgb8(out: bytearray, p: int) -> int:
        r = out[p]
        g = out[p + 1]
        b = out[p + 2]

        return r << 16 | g << 8 | b

    @staticmethod
    def rgba8(out: bytearray, p: int) -> int:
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
    def indexed(out: bytearray, p: int) -> int:
        return out[p]

    @staticmethod
    def indexed_alpha(out: bytearray, p: int, trns: bytes) -> int:
        idx = out[p]

        alpha = trns[idx] if trns and idx < len(trns) else 255

        return 255 if alpha == 0 else idx

    # =====================================================
    # 16 BIT
    # =====================================================

    @staticmethod
    def grayscale16(out: bytearray, p: int) -> int:
        return (out[p] << 8) | out[p + 1]

    @staticmethod
    def rgb16(out: bytearray, p: int) -> int:
        r = (out[p] << 8) | out[p + 1]
        g = (out[p + 2] << 8) | out[p + 3]
        b = (out[p + 4] << 8) | out[p + 5]

        return ((r >> 8) << 16) | ((g >> 8) << 8) | (b >> 8)

    @staticmethod
    def rgba16(out: bytearray, p: int) -> int:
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

