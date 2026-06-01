from enum import Enum


class PngFilterType(Enum):

    NONE = 0   # Aucun filtre (raw)
    SUB = 1    # left pixel
    UP = 2     # pixel au-dessus
    AVG = 3    # moyenne left + up
    PAETH = 4  # prédicteur Paeth