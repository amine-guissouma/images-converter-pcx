from enum import Enum


class Channels(Enum):
    """
    Nombre de canaux par pixel.

    nb canaux par format :
        Grayscale 1-bit        → 1 canal
        Grayscale 2-bit        → 1 canal
        Grayscale 4-bit        → 1 canal
        Grayscale 8-bit        → 1 canal
        Grayscale 16-bit       → 1 canal

        Indexed 1-bit          → 1 canal
        Indexed 2-bit          → 1 canal
        Indexed 4-bit          → 1 canal
        Indexed 8-bit          → 1 canal

        Grayscale+Alpha 8-bit  → 2 canaux
        Grayscale+Alpha 16-bit → 2 canaux

        RGB 8-bit              → 3 canaux
        RGB 16-bit             → 3 canaux

        RGBA 8-bit             → 4 canaux
        RGBA 16-bit            → 4 canaux
    """

    ONE = 1
    TWO = 2
    THREE = 3
    FOUR = 4

    UNKNOWN = -1