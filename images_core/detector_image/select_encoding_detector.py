from images_core.interface.base_encoding_detector import BaseEncodingDetector
from images_core.detector_image.image_format_enum import ImageFormat
from images_core.image_exception.image_exception import InvalidImageFormatError
from images_core.register.register import IMAGE_ENCODING_REGISTRY


class EncodingDetector:
    @staticmethod
    def get(image_format:ImageFormat)-> BaseEncodingDetector:
        registry = IMAGE_ENCODING_REGISTRY

        decoder = registry.get(image_format)

        if decoder is None:
            raise InvalidImageFormatError(
                format_name=image_format.value,
                message=f"Unsupported { image_format.value } type"
            )
        return decoder

