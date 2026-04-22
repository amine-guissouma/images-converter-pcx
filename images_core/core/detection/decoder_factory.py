from images_core.core.detection.image_format_enum import ImageFormat
from images_core.core.interface.base_Image_decoder import BaseImageDecoder
from images_core.plugins.pcx.pcx_encoding_enum import PcxEncoding
from images_core.exception.image_exception import InvalidImageFormatError
from images_core.registry.register import REGISTRY


class DecoderFactory:
    @staticmethod
    def get(image_format:ImageFormat, pcx_type: PcxEncoding)-> BaseImageDecoder:
        registry = REGISTRY

        decoder = registry.get(image_format).get(pcx_type)

        if decoder is None:
            raise InvalidImageFormatError(
                format_name= pcx_type.value,
                message=f"Unsupported { pcx_type.value } type"
            )
        return decoder