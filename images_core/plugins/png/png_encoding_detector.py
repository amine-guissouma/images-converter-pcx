from enum import Enum

from images_core.core.detection.image_format_enum import ImageFormat
from images_core.core.interface.base_encoding_detector import BaseEncodingDetector
from images_core.exception.image_exception import InvalidImageFormatError
from images_core.plugins.png.png_encoding_enum import PngEncoding
from images_core.registry.decorators import register_encoding_detector


class PngBitDepth(Enum):
    BIT_1 = 1
    BIT_2 = 2
    BIT_4 = 4
    BIT_8 = 8
    BIT_16 = 16


class PngColorType(Enum):
    GRAYSCALE = 0
    TRUECOLOR = 2
    INDEXED = 3
    GRAYSCALE_ALPHA = 4
    TRUECOLOR_ALPHA = 6


class PngChunkType(Enum):
    IHDR = b"IHDR"
    IDAT = b"IDAT"
    PLTE = b"PLTE"
    IEND = b"IEND"
    tRNS = b"tRNS"



def _extract_chunk_types(data: bytes) -> set[bytes]:
    """Parse les chunks PNG et retourne leurs types"""
    chunks = set()
    offset = 8  # skip PNG signature

    while offset + 8 <= len(data):
        try:
            length = int.from_bytes(data[offset:offset + 4], "big")
            chunk_type = data[offset + 4:offset + 8]

            chunks.add(chunk_type)

            offset += 8 + length + 4  # length + type + CRC

        except Exception:
            break

    return chunks

ENCODING_MAP = {
    # LOW BIT DEPTH
    (PngBitDepth.BIT_1, PngColorType.GRAYSCALE): PngEncoding.GRAYSCALE_1,
    (PngBitDepth.BIT_2, PngColorType.GRAYSCALE): PngEncoding.GRAYSCALE_2,
    (PngBitDepth.BIT_4, PngColorType.GRAYSCALE): PngEncoding.GRAYSCALE_4,

    # 8 BIT
    (PngBitDepth.BIT_8, PngColorType.GRAYSCALE): PngEncoding.GRAYSCALE,
    (PngBitDepth.BIT_8, PngColorType.TRUECOLOR): PngEncoding.RGB,
    (PngBitDepth.BIT_8, PngColorType.GRAYSCALE_ALPHA): PngEncoding.GRAYSCALE_ALPHA,
    (PngBitDepth.BIT_8, PngColorType.TRUECOLOR_ALPHA): PngEncoding.RGBA,
    (PngBitDepth.BIT_8, PngColorType.INDEXED): PngEncoding.INDEXED,

    # 16 BIT
    (PngBitDepth.BIT_16, PngColorType.GRAYSCALE): PngEncoding.GRAYSCALE_16,
    (PngBitDepth.BIT_16, PngColorType.TRUECOLOR): PngEncoding.RGB_16,
    (PngBitDepth.BIT_16, PngColorType.TRUECOLOR_ALPHA): PngEncoding.RGBA_16,
}


@register_encoding_detector(ImageFormat.PNG)
class PngConverter(BaseEncodingDetector):

    @staticmethod
    def detect(data: bytes) -> PngEncoding:
        """Détecte le type PNG à partir du binaire"""

        # =========================================================
        # 1. Signature PNG
        # =========================================================
        if not data.startswith(b"\x89PNG\r\n\x1a\n"):
            raise InvalidImageFormatError("Not a PNG file")

        # =========================================================
        # 2. Vérification IHDR
        # =========================================================
        if len(data) < 33:
            return PngEncoding.UNKNOWN

        if data[12:16] != PngChunkType.IHDR.value:
            raise InvalidImageFormatError("Missing IHDR chunk")

        # =========================================================
        # 3. Lecture IHDR
        # =========================================================
        raw_bit_depth = data[24]
        raw_color_type = data[25]

        try:
            bit_depth = PngBitDepth(raw_bit_depth)
            color_type = PngColorType(raw_color_type)
        except ValueError:
            return PngEncoding.UNKNOWN

        # =========================================================
        # 4. Analyse des chunks
        # =========================================================
        chunk_types = _extract_chunk_types(data)

        has_trns = PngChunkType.tRNS.value in chunk_types
        has_plte = PngChunkType.PLTE.value in chunk_types

        encoding = ENCODING_MAP.get((bit_depth, color_type))

        if encoding is None:
            return PngEncoding.UNKNOWN

        if encoding == PngEncoding.INDEXED:
            if not has_plte:
                raise InvalidImageFormatError("Indexed PNG without PLTE")

            return PngEncoding.INDEXED_ALPHA if has_trns else PngEncoding.INDEXED

        return encoding
