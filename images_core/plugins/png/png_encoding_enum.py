from enum import Enum

from images_core.core.detection.image_format_enum import ImageFormat
from images_core.registry.decorators import register_encoding_detector


class PngEncoding(Enum):
    """
    Représente les types de codage PNG
    """
    # Standard 8-bit types
    # =========================================================
    GRAYSCALE =         "PNG Encoding GRAYSCALE"            # 256 niveaux de gris (1 canal → 2^8)               # ok a tester
    RGB =               "PNG Encoding RGB"                  # ~16.7M couleurs (256^3)                           # ok
    INDEXED =           "PNG Encoding INDEXED"              # ≤ 256 couleurs (palette)                          # ok
    INDEXED_ALPHA =     "PNG Encoding INDEXED ALPHA"        # ≤ 256 couleurs + transparence (tRNS)              # ok
    GRAYSCALE_ALPHA =   "PNG Encoding GRAYSCALE ALPHA"      # 256 gris + alpha (65K combinaisons)               # ok a tester
    RGBA =              "PNG Encoding RGBA"                 # ~16.7M couleurs + alpha (~4.29B combinaisons)     # ok

    # 16-bit variants
    # =========================================================
    GRAYSCALE_16 =      "PNG Encoding GRAYSCALE 16 BIT"     # 65 536 niveaux de gris (2^16)                     #
    RGB_16 =            "PNG Encoding RGB 16 BIT"           # ~281 trillions couleurs (65536^3)                 #
    RGBA_16 =           "PNG Encoding RGBA 16 BIT"          # ~281T couleurs + alpha (~1.8e19 combinaisons)     #
    GRAYSCALE_ALPHA_16 = "PNG Encoding GRAYSCALE ALPHA 16 BIT"  # 16-bit gray + alpha

    # Low bit depth grayscale
    # =========================================================
    GRAYSCALE_1 =       "PNG Encoding GRAYSCALE 1 BIT"  # 2 couleurs
    GRAYSCALE_2 =       "PNG Encoding GRAYSCALE 2 BIT"  # 4 couleurs
    GRAYSCALE_4 =       "PNG Encoding GRAYSCALE 4 BIT"  # 16 couleurs

    # fallback
    UNKNOWN             = "PNG Encoding UNKNOWN"

class PngEncoding_old(Enum):

    # todo a redeifir a une autre place
    # modes d'encodage ou extensions.
    # Advanced PNG features
    INTERLACED =        "PNG type INTERLACED (Adam7)"
    # même nombre de couleurs que le type de base (RGB, RGBA, etc.),
    # mais encodage progressif (pas un type couleur)

    APNG = "            PNG type ANIMATED PNG (APNG)"
    # multiple frames → couleurs dépend de chaque frame



