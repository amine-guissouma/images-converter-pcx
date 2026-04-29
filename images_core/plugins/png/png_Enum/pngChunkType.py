from enum import Enum


class PngChunkType(Enum):
    IHDR = b"IHDR"  # Image header: dimensions, bit depth, color type
    IDAT = b"IDAT"  # Compressed image data stream (zlib)
    PLTE = b"PLTE"  # Palette (indexed images)
    IEND = b"IEND"  # End of PNG file
    tRNS = b"tRNS"  # Transparency information for palette entries
