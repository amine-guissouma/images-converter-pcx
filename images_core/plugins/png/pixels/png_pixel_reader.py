from enum import IntEnum
from typing import List


class BitMask:
    BYTE = 0xFF
    NIBBLE = 0x0F
    ONE_BIT = 0b1
    TWO_BITS = 0b11


class BitShift(IntEnum):
    BYTE_0 = 0
    BYTE_1 = 8
    BYTE_2 = 16
    BYTE_3 = 24



class Gray1Shift(IntEnum):
    B7 = 7
    B6 = 6
    B5 = 5
    B4 = 4
    B3 = 3
    B2 = 2
    B1 = 1
    B0 = 0


class Gray2Shift(IntEnum):
    S6 = 6
    S4 = 4
    S2 = 2
    S0 = 0


class Gray4Shift(IntEnum):
    S4 = 4
    S0 = 0




class Rgba8Offset(IntEnum):
    R = 0
    G = 1
    B = 2
    A = 3


class Rgba16Offset(IntEnum):
    R = 0
    G = 2
    B = 4
    A = 6


class PngPixelReaders:
    """Pixel extraction algorithms."""

    # =====================================================
    # LOW BIT DEPTH
    # =====================================================

    @staticmethod
    def grayscale1(byte: int) -> List[int]:
        return [(byte >> b) & BitMask.ONE_BIT for b in Gray1Shift]

    @staticmethod
    def grayscale2(byte: int) -> List[int]:
        return [(byte >> s) & BitMask.TWO_BITS for s in Gray2Shift]

    @staticmethod
    def grayscale4(byte: int) -> List[int]:
        return [(byte >> s) & BitMask.NIBBLE for s in Gray4Shift]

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

        return (gray << BitShift.BYTE_1) | alpha

    @staticmethod
    def rgb8(out: bytearray, p: int) -> int:
        r = out[p + Rgba8Offset.R]
        g = out[p + Rgba8Offset.G]
        b = out[p + Rgba8Offset.B]

        return (r << BitShift.BYTE_2) | (g << BitShift.BYTE_1) | (b << BitShift.BYTE_0)


    @staticmethod
    def rgba8(out: bytearray, p: int) -> int:
        r = out[p + Rgba8Offset.R]
        g = out[p + Rgba8Offset.G]
        b = out[p + Rgba8Offset.B]
        a = out[p + Rgba8Offset.A]

        inv_a = BitMask.BYTE - a

        r = (r * a + BitMask.BYTE * inv_a) // BitMask.BYTE
        g = (g * a + BitMask.BYTE * inv_a) // BitMask.BYTE
        b = (b * a + BitMask.BYTE * inv_a) // BitMask.BYTE

        return (r << BitShift.BYTE_2) | (g << BitShift.BYTE_1) | (b << BitShift.BYTE_0)


    @staticmethod
    def indexed(out: bytearray, p: int) -> int:
        return out[p]

    @staticmethod
    def indexed_alpha(out: bytearray, p: int, trns: bytes) -> int:
        idx = out[p]

        alpha = trns[idx] if trns and idx < len(trns) else BitMask.BYTE

        return BitMask.BYTE if alpha == 0 else idx

    # =====================================================
    # 16 BIT
    # =====================================================

    @staticmethod
    def grayscale16(out: bytearray, p: int) -> int:
        return (out[p] << BitShift.BYTE_1) | out[p + 1]

    @staticmethod
    def rgb16(out: bytearray, p: int) -> int:
        r = (out[p + Rgba16Offset.R] << BitShift.BYTE_1) | out[p + Rgba16Offset.R + 1 ]
        g = (out[p + Rgba16Offset.G] << BitShift.BYTE_1) | out[p + Rgba16Offset.G + 1 ]
        b = (out[p + Rgba16Offset.B] << BitShift.BYTE_1) | out[p + Rgba16Offset.B + 1 ]

        r = r >> BitShift.BYTE_1
        g = g >> BitShift.BYTE_1
        b = b >> BitShift.BYTE_1

        return (r << BitShift.BYTE_2) | (g << BitShift.BYTE_1) | (b << BitShift.BYTE_0)

    @staticmethod
    def rgba16(out: bytearray, p: int) -> int:

        r = (out[p + Rgba16Offset.R] << BitShift.BYTE_1) | out[p + Rgba16Offset.R + 1 ]
        g = (out[p + Rgba16Offset.G] << BitShift.BYTE_1) | out[p + Rgba16Offset.G + 1 ]
        b = (out[p + Rgba16Offset.B] << BitShift.BYTE_1) | out[p + Rgba16Offset.B + 1 ]
        a = (out[p + Rgba16Offset.A] << BitShift.BYTE_1) | out[p + Rgba16Offset.A + 1 ]

        a8 = a >> BitShift.BYTE_1

        inv = BitMask.BYTE - a8

        r = ((r >> BitShift.BYTE_1) * a8 + BitMask.BYTE * inv) // BitMask.BYTE
        g = ((g >> BitShift.BYTE_1) * a8 + BitMask.BYTE * inv) // BitMask.BYTE
        b = ((b >> BitShift.BYTE_1) * a8 + BitMask.BYTE * inv) // BitMask.BYTE

        return (r << BitShift.BYTE_2) | (g << BitShift.BYTE_1) | (b << BitShift.BYTE_0)