

from images_core.core.detection.image_format_enum import ImageFormat
from images_core.core.interface.base_encoding_detector import BaseEncodingDetector
from images_core.exception.image_exception import InvalidImageFormatError
from images_core.plugins.png.validation.png_validator import png_validator
from images_core.plugins.png.layout.png_layout import PngChunkLayout, PngOffset
from images_core.plugins.png.png_Enum.pngBitDepth import PngBitDepth
from images_core.plugins.png.png_Enum.pngChunkType import PngChunkType
from images_core.plugins.png.png_Enum.pngColorType import PngColorType
from images_core.plugins.png.png_encoding_enum import PngEncoding
from images_core.registry.decorators import register_encoding_detector


def _extract_chunk_types(data: bytes) -> set[bytes]:
    """Parse les chunks PNG et retourne leurs types"""

    chunks = set()
    offset = PngOffset.IHDR_START  # skip PNG signature

    while offset + PngChunkLayout.HEADER_SIZE <= len(data):
        try:

            length = int.from_bytes( data[offset : offset + PngChunkLayout.LENGTH_SIZE],     "big" )
            chunk_type = data[ offset + PngChunkLayout.LENGTH_SIZE : offset + PngChunkLayout.HEADER_SIZE]

            chunks.add(chunk_type)

            offset += (PngChunkLayout.HEADER_SIZE +length +PngChunkLayout.CRC_SIZE)
            if offset > len(data):
                break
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

        png_validator.verify_file(data)

        # =========================================================
        # 3. Lecture IHDR
        # =========================================================
        raw_bit_depth = data[PngOffset.IHDR_BIT_DEPTH]
        raw_color_type = data[PngOffset.IHDR_COLOR_TYPE]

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

