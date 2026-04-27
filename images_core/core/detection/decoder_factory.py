import enum

from images_core.core.detection.image_format_enum import ImageFormat
from images_core.core.interface.base_Image_decoder import BaseImageDecoder
from images_core.infrastructure.debug_print import format_error
from images_core.exception.image_exception import InvalidImageFormatError
from images_core.registry.register import REGISTRY


class DecoderFactory:
    @staticmethod
    def get(image_format:ImageFormat, format_encoding: enum)-> BaseImageDecoder:
        decoder = REGISTRY.get(image_format).get(format_encoding)


        if decoder is None:
            raise InvalidImageFormatError(
                format_name= format_encoding.value,
                message=   format_error("DECODER FACTORY","Decoder not exist for ")
            )
        return decoder