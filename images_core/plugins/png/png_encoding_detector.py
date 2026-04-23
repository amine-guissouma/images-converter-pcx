from images_core.core.detection.image_format_enum import ImageFormat
from images_core.core.interface.base_encoding_detector import BaseEncodingDetector
from images_core.exception.image_exception import InvalidImageFormatError
from images_core.plugins.png.png_encoding_enum import PngEncoding
from images_core.registry.decorators import register_encoding_detector


@register_encoding_detector(ImageFormat.PNG)
class PngConverter(BaseEncodingDetector):

    @staticmethod
    def detect(data: bytes) -> PngEncoding:
        """ Détecte le type PNG à partir du binaire """

        # 1. Signature PNG
        if not data.startswith(b"\x89PNG\r\n\x1a\n"):
            raise InvalidImageFormatError(message="Not a PNG file")

        # 2. Vérification IHDR
        if len(data) < 29 or data[12:16] != b"IHDR":
            return PngEncoding.UNKNOWN

        # 3. Lecture IHDR
        bit_depth = data[24]
        color_type = data[25]
        interlace = data[28]

        # 4. APNG detection (prioritaire)
        if b"acTL" in data:
            return PngEncoding.APNG

        # 5. INTERLACED detection
        if interlace == 1:
            return PngEncoding.INTERLACED

        # 6. LOW BIT DEPTH (précis)
        if color_type == 0:  # GRAYSCALE uniquement

            if bit_depth == 1:
                return PngEncoding.GRAYSCALE_1

            if bit_depth == 2:
                return PngEncoding.GRAYSCALE_2

            if bit_depth == 4:
                return PngEncoding.GRAYSCALE_4

        # 7. 16-bit variants
        if bit_depth == 16:

            if color_type == 0:
                return PngEncoding.GRAYSCALE_16

            if color_type == 2:
                return PngEncoding.RGB_16

            if color_type == 6:
                return PngEncoding.RGBA_16

            return PngEncoding.UNKNOWN

        # 8. Standard 8-bit types
        if color_type == 0:
            return PngEncoding.GRAYSCALE

        if color_type == 2:
            return PngEncoding.RGB

        if color_type == 3:
            # Indexed + alpha (tRNS chunk)
            if b"tRNS" in data:
                return PngEncoding.INDEXED_ALPHA
            return PngEncoding.INDEXED

        if color_type == 4:
            return PngEncoding.GRAYSCALE_ALPHA

        if color_type == 6:
            return PngEncoding.RGBA

        # 9. fallback
        return PngEncoding.UNKNOWN





