from images_core.core.detection.image_format_enum import ImageFormat
from images_core.core.interface.base_encoding_detector import BaseEncodingDetector
from images_core.plugins.png.png_Enum.png_bit_depth import BitDepth
from images_core.plugins.png.decoder.png_encoding_resolver import PngEncodingResolver
from images_core.plugins.png.parsing.chunk_parser import  PngChunkParser
from images_core.plugins.png.validation.pngvalidator import PngValidator
from images_core.plugins.png.layout.png_layout import PngOffset
from images_core.plugins.png.png_Enum.png_chunk_type import PngChunkType
from images_core.plugins.png.png_Enum.png_color_type import PngColorType
from images_core.plugins.png.png_Enum.png_encoding_enum import PngEncoding
from images_core.registry.decorators import register_encoding_detector





@register_encoding_detector(ImageFormat.PNG)
class PngConverter(BaseEncodingDetector):

    @staticmethod
    def detect(data: bytes) -> PngEncoding:
        """Détecte le type PNG à partir du binaire"""

        PngValidator.verify_file(data)

        # =========================================================
        # 3. Lecture IHDR
        # =========================================================
        raw_bit_depth = data[PngOffset.IHDR_BIT_DEPTH]
        raw_color_type = data[PngOffset.IHDR_COLOR_TYPE]

        try:
            bit_depth = BitDepth(raw_bit_depth)
            color_type = PngColorType(raw_color_type)
        except ValueError:
            return PngEncoding.UNKNOWN

        # =========================================================
        # 4. Analyse des chunks
        # =========================================================
        chunk_types =PngChunkParser.extract_types(data)

        has_trns = PngChunkType.tRNS.value in chunk_types
        has_plte = PngChunkType.PLTE.value in chunk_types

        encoding = PngEncodingResolver.find(bit_depth, color_type, has_plte, has_trns)
        return encoding

