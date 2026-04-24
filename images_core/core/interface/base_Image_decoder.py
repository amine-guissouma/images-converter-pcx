from abc import ABC
from typing import List, Tuple

from images_core.domain.image import PCXImage

class BaseImageDecoder(ABC):
    @staticmethod
    def to_image(data: bytes,force: bool = False) -> PCXImage:
        pass

    @staticmethod
    def _get_width(data: bytes)-> int:
        pass


    @staticmethod
    def _get_height(data: bytes)-> int:
        pass


    @staticmethod
    def _get_palette(data: bytes) -> List[Tuple[int, int, int]]:
        pass

    @staticmethod
    def _get_pixels(data: bytes) -> list[int]:
        pass
