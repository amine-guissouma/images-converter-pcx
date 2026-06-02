
from PIL.Image import Palette



from typing import  TypeVar

from images_core.exception.image_exception import InvalidImageFormatError

MAX_COLOR_PCX = 256

T = TypeVar("T")


from typing import Callable, Dict, List
from images_core.domain.image import Palette, Color

DEFAULT_COLOR = Color(0, 0, 0)


class PaletteBuilder:
    """
    Construit une palette fixe (256 couleurs).
    """
    @staticmethod

    def build( palette_map: Dict[int, int],  to_color: Callable[[int], Color]) -> Palette:

        colors: List[Color] = [DEFAULT_COLOR] * MAX_COLOR_PCX

        for key, index in palette_map.items():
            colors[index] = to_color(key)
        return Palette(colors=colors)


    @staticmethod
    def build_with_plte(plte: bytes) -> Palette:

        if len(plte) % 3 != 0:
            raise InvalidImageFormatError("Invalid PLTE chunk")


        colors: List[Color] = []

        for i in range(0, len(plte), 3):
            color=  Color(r=plte[i  + 0], g=plte[i + 1], b=plte[i + 2])
            colors.append(color)

        while len(colors) < 256:
            colors.append(DEFAULT_COLOR)


        return Palette(colors=colors)

