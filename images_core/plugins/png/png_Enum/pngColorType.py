from enum import Enum


class PngColorType(Enum):
    # todo lien direct avce PngChannels
    # PngColorType          # PngChannels

    GRAYSCALE = 0           # GRAYSCALE = 1
    TRUECOLOR = 2           # TRUECOLOR = 3
    INDEXED = 3             # INDEXED = 1
    GRAYSCALE_ALPHA = 4     # GRAYSCALE_ALPHA = 2
    TRUECOLOR_ALPHA = 6     # TRUECOLOR_ALPHA = 4
