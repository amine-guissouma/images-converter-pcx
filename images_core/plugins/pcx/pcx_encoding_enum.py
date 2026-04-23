from enum import Enum


class PcxEncoding(Enum):
    """
    Représente les types de codage PCX
    """
    MONOCHROME_1BIT =                   "PCX Encoding 1-bit (monochrome)"                # bits_per_pixel == 1 and n_planes == 1
    COLORS_16 =                         "PCX Encoding 4-bit (16 colors)"                 # bits_per_pixel == 1 and n_planes == 4
    COLORS_16_PACKED =                  "PCX Encoding 4-bit packed (16 colors)"          # bits_per_pixel == 4 and n_planes == 1
    COLORS_256 =                        "PCX Encoding 8-bit (256 colors with palette)"   # bits_per_pixel == 8 and n_planes == 1
    COLORS_256_NO_PALETTE =             "PCX Encoding 8-bit (no palette)"                # bits_per_pixel == 8 and n_planes == 1
    TRUECOLOR_24BIT =                   "PCX Encoding 24-bit (true color)"               # bits_per_pixel == 8 and n_planes == 3
    UNKNOWN =                           "PCX Encoding type UNKNOWN"
