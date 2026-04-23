import enum

from images_core.core.detection.image_format_enum import ImageFormat
from images_core.core.interface.base_Image_decoder import BaseImageDecoder
from images_core.infrastructure.debug_print import format_error
from images_core.plugins.pcx.pcx_encoding_enum import PcxEncoding
from images_core.exception.image_exception import InvalidImageFormatError
from images_core.registry.register import REGISTRY


class DecoderFactory:
    @staticmethod
    def get(image_format:ImageFormat, value: enum)-> BaseImageDecoder:
        decoder = REGISTRY.get(image_format).get(value)


        if decoder is None:
            raise InvalidImageFormatError(
                format_name= value.value,
                message=   format_error("DECODER FACTORY","Decoder not exist for ")
            )
        return decoder