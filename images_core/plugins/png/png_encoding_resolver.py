from typing import Optional

from images_core.exception.image_exception import InvalidImageFormatError
from images_core.plugins.png.png_Enum.pngBitDepth import PngBitDepth
from images_core.plugins.png.png_Enum.pngColorType import PngColorType
from images_core.plugins.png.png_Enum.png_encoding_enum import PngEncoding

ENCODING_MAP = {
    # LOW BIT DEPTH
    (PngBitDepth.BIT_1, PngColorType.GRAYSCALE): PngEncoding.GRAYSCALE_1,
    (PngBitDepth.BIT_2, PngColorType.GRAYSCALE): PngEncoding.GRAYSCALE_2,
    (PngBitDepth.BIT_4, PngColorType.GRAYSCALE): PngEncoding.GRAYSCALE_4,

    # 8 BIT
    (PngBitDepth.BIT_8, PngColorType.GRAYSCALE): PngEncoding.GRAYSCALE_8,
    (PngBitDepth.BIT_8, PngColorType.TRUECOLOR): PngEncoding.RGB_8,
    (PngBitDepth.BIT_8, PngColorType.GRAYSCALE_ALPHA): PngEncoding.GRAYSCALE_ALPHA_8,
    (PngBitDepth.BIT_8, PngColorType.TRUECOLOR_ALPHA): PngEncoding.RGB_ALPHA_8,
    (PngBitDepth.BIT_8, PngColorType.INDEXED): PngEncoding.INDEXED_8,

    # 16 BIT
    (PngBitDepth.BIT_16, PngColorType.GRAYSCALE): PngEncoding.GRAYSCALE_16,
    (PngBitDepth.BIT_16, PngColorType.TRUECOLOR): PngEncoding.RGB_16,
    (PngBitDepth.BIT_16, PngColorType.TRUECOLOR_ALPHA): PngEncoding.RGB_ALPHA_16,
}




class PngEncodingResolver:
    """Résout le type d'encodage PNG à partir des informations IHDR."""
    @staticmethod
    def find(bit_depth: PngBitDepth,color_type: PngColorType,has_plte: Optional[bool] = None,has_trns: Optional[bool] = None) -> PngEncoding:

        encoding:PngEncoding = ENCODING_MAP.get((bit_depth, color_type))

        if encoding is None:
            return PngEncoding.UNKNOWN

        if encoding is not PngEncoding.INDEXED_8:
            return encoding

        # =========================================================
        # INDEXED special rules
        # =========================================================
        if has_plte is False:
            raise InvalidImageFormatError("Indexed PNG without PLTE")

        return PngEncoding.INDEXED_TRNS_8 if has_trns else PngEncoding.INDEXED_8