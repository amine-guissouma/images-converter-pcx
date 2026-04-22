# =========================================================
#  ENUM : Formats d'image détectables
# =========================================================
from enum import Enum


class ImageFormat(Enum):
    """
    Représente les formats d'image détectés via magic bytes.
    """
    PNG =       "PNG"           # data.startswith(b"\x89PNG\r\n\x1a\n")
    GIF =       "GIF"           # data.startswith(b"GIF87a") or data.startswith(b"GIF89a")
    PCX =       "PCX"           # len(data) > 0 and data[0] == 0x0A
    BMP =       "BMP"           # data.startswith(b"BM")
    JPG =       "JPG"           # data.startswith(b"\xFF\xD8\xFF")
    UNKNOWN =   "UNKNOWN"       # forma non gérer

