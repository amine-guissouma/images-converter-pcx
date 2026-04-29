from enum import Enum


class PngInterlaceMethod(Enum):
    NONE = 0   # Non-interlaced (lecture ligne par ligne)
    ADAM7 = 1  # Interlaced Adam7 (7 passes de reconstruction)

