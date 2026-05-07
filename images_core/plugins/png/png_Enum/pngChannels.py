from enum import Enum


class PngChannels(Enum):
    """ Nombre de channels selon le type PNG (IHDR color_type)

    Correspondance PNG officielle :
    --------------------------------
    GRAYSCALE (0)           → 1 canal  (Y)
    TRUECOLOR (2)           → 3 canaux (R, G, B)
    INDEXED (3)             → 1 canal  (index palette)
    GRAYSCALE_ALPHA (4)     → 2 canaux (Y, A)
    TRUECOLOR_ALPHA (6)     → 4 canaux (R, G, B, A)
    """

    GRAYSCALE = 1          # color_type = 0
    TRUECOLOR = 3          # RGB (color_type = 2)
    INDEXED = 1            # palette index (color_type = 3)
    GRAYSCALE_ALPHA = 2    # color_type = 4
    TRUECOLOR_ALPHA = 4    # RGBA (color_type = 6)