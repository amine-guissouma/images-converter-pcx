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
    offset = 8  # skip signature

    while offset + 8 <= len(data):
        try:
            length = int.from_bytes(data[offset:offset + 4], "big")
            chunk_type = data[offset + 4:offset + 8]

            chunks.add(chunk_type)

            offset += 8 + length + 4  # length + type + CRC

        except Exception:
            break

    return chunks


@register_encoding_detector(ImageFormat.PNG)
class PngConverter(BaseEncodingDetector):

    @staticmethod
    def detect(data: bytes) -> PngEncoding:
        """Détecte le type PNG à partir du binaire"""

        # =========================================================
        # 1. Signature PNG
        # =========================================================
        if not data.startswith(b"\x89PNG\r\n\x1a\n"):
            raise InvalidImageFormatError(message="Not a PNG file")

        # =========================================================
        # 2. Vérification IHDR
        # =========================================================
        if len(data) < 33:
            return PngEncoding.UNKNOWN

        if data[12:16] != PngChunkType.IHDR.value:
            raise InvalidImageFormatError(message="Missing IHDR chunk")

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
        # 4. Analyse des chunks (FIABLE)
        # =========================================================
        chunk_types = _extract_chunk_types(data)

        has_trns = PngChunkType.tRNS.value in chunk_types
        has_plte = PngChunkType.PLTE.value in chunk_types

        # =========================================================
        # LOW BIT DEPTH (1 / 2 / 4)
        # =========================================================
        if color_type == PngColorType.GRAYSCALE:
            if bit_depth == PngBitDepth.BIT_1:
                return PngEncoding.GRAYSCALE_1
            if bit_depth == PngBitDepth.BIT_2:
                return PngEncoding.GRAYSCALE_2
            if bit_depth == PngBitDepth.BIT_4:
                return PngEncoding.GRAYSCALE_4

        # =========================================================
        # 8 BIT
        # =========================================================
        if bit_depth == PngBitDepth.BIT_8:

            if color_type == PngColorType.GRAYSCALE:
                return PngEncoding.GRAYSCALE

            if color_type == PngColorType.TRUECOLOR:
                return PngEncoding.RGB

            if color_type == PngColorType.INDEXED:
                # PNG spec → PLTE obligatoire
                if not has_plte:
                    raise InvalidImageFormatError("Indexed PNG without PLTE")

                if has_trns:
                    return PngEncoding.INDEXED_ALPHA
                return PngEncoding.INDEXED

            if color_type == PngColorType.GRAYSCALE_ALPHA:
                return PngEncoding.GRAYSCALE_ALPHA

            if color_type == PngColorType.TRUECOLOR_ALPHA:
                return PngEncoding.RGBA

            return PngEncoding.UNKNOWN

        # =========================================================
        # 16 BIT
        # =========================================================
        if bit_depth == PngBitDepth.BIT_16:

            if color_type == PngColorType.GRAYSCALE:
                return PngEncoding.GRAYSCALE_16

            if color_type == PngColorType.TRUECOLOR:
                return PngEncoding.RGB_16

            if color_type == PngColorType.TRUECOLOR_ALPHA:
                return PngEncoding.RGBA_16

            return PngEncoding.UNKNOWN

        # =========================================================
        # FALLBACK
        # =========================================================
        return PngEncoding.UNKNOWN