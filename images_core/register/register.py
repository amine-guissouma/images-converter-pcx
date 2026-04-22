from typing import Dict, Type
from images_core.detector_image.image_format_enum import ImageFormat


REGISTRY: Dict[ImageFormat, Dict[object, Type]] = {}

IMAGE_ENCODING_REGISTRY: Dict[ImageFormat, Type] = {}
