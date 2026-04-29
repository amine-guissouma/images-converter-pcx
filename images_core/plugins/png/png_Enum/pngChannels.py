from enum import Enum


class PngChannels(Enum):
    """ Nombre de channels selon le type PNG (IHDR color_type) """

    GRAYSCALE = 1          # color_type = 0
    TRUECOLOR = 3          # RGB (color_type = 2)
    INDEXED = 1            # palette index (color_type = 3)
    GRAYSCALE_ALPHA = 2    # color_type = 4
    TRUECOLOR_ALPHA = 4    # RGBA (color_type = 6)