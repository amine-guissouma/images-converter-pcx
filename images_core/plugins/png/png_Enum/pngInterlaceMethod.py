from enum import  IntEnum


class PngInterlaceMethod(IntEnum):
    NONE = 0   # Non-interlaced (lecture ligne par ligne)
    ADAM7 = 1  # Interlaced Adam7 (7 passes de reconstruction)

