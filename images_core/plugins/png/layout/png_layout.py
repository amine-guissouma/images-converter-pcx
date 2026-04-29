class PngOffset:
    """Offsets structurels dans un fichier PNG"""

    SIGNATURE = 0
    SIGNATURE_SIZE = 8

    IHDR_START = 8
    FIRST_CHUNK_TYPE = 12
    FIRST_CHUNK_TYPE_END = 16

    IHDR_BIT_DEPTH = 24
    IHDR_COLOR_TYPE = 25


class PngChunkLayout:
    """Structure d’un chunk PNG"""

    LENGTH_SIZE = 4
    TYPE_SIZE = 4
    CRC_SIZE = 4

    HEADER_SIZE = LENGTH_SIZE + TYPE_SIZE


