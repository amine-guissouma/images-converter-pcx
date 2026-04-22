from images_core.registry.register import REGISTRY, IMAGE_ENCODING_REGISTRY
from images_core.core.detection.image_format_enum import ImageFormat


def register_decoder(image_format: ImageFormat, encoding):
    def wrapper(cls):
        if image_format not in REGISTRY:
            REGISTRY[image_format] = {}

        REGISTRY[image_format][encoding] = cls
        return cls

    return wrapper




def register_encoding_detector(image_format):
    def wrapper(cls):
        if image_format in IMAGE_ENCODING_REGISTRY:
            raise Exception(f"Encoding detector already registered for {image_format}")

        IMAGE_ENCODING_REGISTRY[image_format] = cls
        return cls

    return wrapper