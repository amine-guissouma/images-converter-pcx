from enum import Enum


class PngBytesPerPixel(Enum):

    GRAY_8 = 1
    GRAY_ALPHA_8 = 2

    RGB_8 = 3
    RGBA_8 = 4

    GRAY_16 = 2
    RGB_16 = 6
    RGBA_16 = 8
