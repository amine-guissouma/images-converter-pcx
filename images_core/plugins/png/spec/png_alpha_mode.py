from enum import Enum


class AlphaMode(Enum):
    """
    Mode alpha PNG.

    - NONE : pas d'alpha
    - TRNS : transparence palette / grayscale (tRNS chunk)
    - FULL : alpha channel complet (RGBA / GA)
    """
    NONE = 0
    TRNS = 1
    FULL = 2