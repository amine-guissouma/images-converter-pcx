from enum import Enum


class PngEncoding(Enum):
    """
    Représente les types de codage PNG
    """
    # Standard 8-bit types
    # =========================================================
    GRAYSCALE_8 =       "PNG Encoding  8-BIT GRAYSCALE "               # 256 niveaux de gris (1 canal → 2^8)               # ok a tester
    GRAYSCALE_TRNS_8 =  "GRAYSCALE_TRNS"
    GRAYSCALE_ALPHA_8 = "PNG Encoding  8-BIT GRAYSCALE ALPHA"          # 256 gris + alpha (65K combinaisons)               # ok a tester

    RGB_8 =             "PNG Encoding  8-BIT RGB"                      # ~16.7M couleurs (256^3)                           # ok
    RGB_TRNS_8 =        "RGB_TRNS"
    RGB_ALPHA_8 =       "PNG Encoding  8-BIT RGB ALPHA"                # ~16.7M couleurs + alpha (~4.29B combinaisons)     # ok


    INDEXED_1 =         "PNG Encoding  1-BIT INDEXED"
    INDEXED_TRNS_1 =    "PNG Encoding  1-BIT INDEXED TRNS"
    INDEXED_2 =         "PNG Encoding  2-BIT INDEXED"
    INDEXED_TRNS_2 =    "PNG Encoding  2-BIT INDEXED TRNS"
    INDEXED_4 =         "PNG Encoding  4-BIT INDEXED"
    INDEXED_TRNS_4 =    "PNG Encoding  4-BIT INDEXED TRNS"

    INDEXED_8 =         "PNG Encoding  8-BIT INDEXED"                  # ≤ 256 couleurs (palette)                          # ok
    INDEXED_TRNS_8 = "PNG Encoding  8-BIT INDEXED TRNS"             # ≤ 256 couleurs + transparence (tRNS)              # ok

    # 16-bit variants
    # =========================================================
    GRAYSCALE_16 =       "PNG Encoding 16-BIT GRAYSCALE "              # 65 536 niveaux de gris (2^16)                     #
    GRAYSCALE_TRNS_16 =  "PNG Encoding 16-BIT GRAYSCALE TRNS "         # 16-bit gray + alpha
    GRAYSCALE_ALPHA_16 = "PNG Encoding 16-BIT GRAYSCALE ALPHA "        # 16-bit gray + alpha

    RGB_16 =             "PNG Encoding 16-BIT RGB"                     # ~281 trillions couleurs (65536^3)                 #
    RGB_TRNS_16 =        "PNG Encoding 16-BIT RGB TRNS"                # ~281 trillions couleurs (65536^3)                 #
    RGB_ALPHA_16 =       "PNG Encoding 16-BIT RGB ALPHA "              # ~281T couleurs + alpha (~1.8e19 combinaisons)           #

    # Low bit depth grayscale
    # =========================================================
    GRAYSCALE_1 =         "PNG Encoding 1-BIT GRAYSCALE"                # 2 couleurs
    GRAYSCALE_TRNS_1 =    "PNG Encoding 1-BIT GRAYSCALE TRNS"           # 2 couleurs

    GRAYSCALE_2 =         "PNG Encoding 2-BIT GRAYSCALE"                # 4 couleurs
    GRAYSCALE_TRNS_2 =    "PNG Encoding 2-BIT GRAYSCALE TRNS"           # 4 couleurs

    GRAYSCALE_4 =         "PNG Encoding 4-BIT GRAYSCALE"                # 16 couleurs
    GRAYSCALE_TRNS_4 =    "PNG Encoding 4-BIT GRAYSCALE TRNS"           # 16 couleurs

    # fallback
    UNKNOWN             = "PNG Encoding UNKNOWN"

class PngEncoding_TYPE(Enum):
    GRAYSCALE_8 =           "PNG Encoding  8-BIT GRAYSCALE "            # 256 niveaux de gris (1 canal → 2^8)               # ok a tester
    GRAYSCALE_ALPHA_8 =     "PNG Encoding  8-BIT GRAYSCALE ALPHA"       # 256 gris + alpha (65K combinaisons)               # ok a tester

    RGB_8 =                 "PNG Encoding  8-BIT RGB"                   # ~16.7M couleurs (256^3)                           # ok
    RGB_ALPHA_8 =           "PNG Encoding  8-BIT RGB ALPHA"             # ~16.7M couleurs + alpha (~4.29B combinaisons)     # ok


    INDEXED_1 =             "PNG Encoding  1-BIT INDEXED"               # ≤ 256 couleurs (palette)                          # ok
    INDEXED_2 =             "PNG Encoding  2-BIT INDEXED"               # ≤ 256 couleurs (palette)                          # ok
    INDEXED_4 =             "PNG Encoding  4-BIT INDEXED"               # ≤ 256 couleurs (palette)                          # ok
    INDEXED_8 =             "PNG Encoding  8-BIT INDEXED"               # ≤ 256 couleurs (palette)                          # ok

    # 16-bit variants
    # =========================================================
    GRAYSCALE_16 =          "PNG Encoding 16-BIT GRAYSCALE "            # 65 536 niveaux de gris (2^16)                     #
    GRAYSCALE_ALPHA_16 =    "PNG Encoding 16-BIT GRAYSCALE ALPHA "      # 16-bit gray + alpha

    RGB_16 =                "PNG Encoding 16-BIT RGB"                   # ~281 trillions couleurs (65536^3)                 #
    RGB_ALPHA_16 =          "PNG Encoding 16-BIT RGB ALPHA "            # ~281T couleurs + alpha (~1.8e19 combinaisons)           #

    # Low bit depth grayscale
    # =========================================================
    GRAYSCALE_1 =           "PNG Encoding 1-BIT GRAYSCALE"                        # 2 couleurs
    GRAYSCALE_2 =           "PNG Encoding 2-BIT GRAYSCALE"                        # 4 couleurs
    GRAYSCALE_4 = "         PNG Encoding 4-BIT GRAYSCALE"                        # 16 couleurs

    # todo a redeifir a une autre place
    APNG = "            PNG type ANIMATED PNG (APNG)"
    # multiple frames → couleurs dépend de chaque frame
