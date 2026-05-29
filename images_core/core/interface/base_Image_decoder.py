from abc import ABC
from typing import List, Tuple

from images_core.domain.image import PCXImage

class BaseImageDecoder(ABC):
    @staticmethod
    def to_image(data: bytes,force: bool = False) -> PCXImage:
        pass
