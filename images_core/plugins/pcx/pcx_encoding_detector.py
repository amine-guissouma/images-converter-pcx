from images_core.plugins.pcx.pcx_encoding_enum import PcxEncoding
from images_core.core.detection.image_format_enum import ImageFormat
from images_core.exception.image_exception import (
    InvalidImageFormatError,
    CorruptedImageError
)

from images_core.core.interface.base_encoding_detector import BaseEncodingDetector
from images_core.registry.decorators import register_encoding_detector


@register_encoding_detector(ImageFormat.PCX)
class PcxEncodingDetector(BaseEncodingDetector):

    @staticmethod
    def detect(data: bytes) -> PcxEncoding:
        """ Détecte le type PCX à partir du binaire """

        if not data or data[0] != 0x0A:
            raise InvalidImageFormatError("Not a PCX file")

        if len(data) < 128:
            raise CorruptedImageError("Invalid PCX: header too small")

        header = data[:128]
        bits = header[3]
        planes = header[65]

        has_palette = len(data) >= 769 and data[-769] == 0x0C

        if bits == 1 and planes == 1:
            return PcxEncoding.MONOCHROME_1BIT

        if bits == 1 and planes == 4:
            return PcxEncoding.COLORS_16

        if bits == 4 and planes == 1:
            return PcxEncoding.COLORS_16_PACKED

        if bits == 8 and planes == 1 and has_palette:
            return PcxEncoding.COLORS_256

        if bits == 8 and planes == 1:
            return PcxEncoding.COLORS_256_NO_PALETTE

        if bits == 8 and planes == 3:
            return PcxEncoding.TRUECOLOR_24BIT

        return PcxEncoding.UNKNOWN