from enum import Enum


class PngBitDepth(Enum):
    BIT_1 = 1
    BIT_2 = 2
    BIT_4 = 4
    BIT_8 = 8
    BIT_16 = 16

    UNKNOWN = -1