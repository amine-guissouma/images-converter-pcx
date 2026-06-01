
from PIL.Image import Palette



from typing import  TypeVar

MAX_COLOR_PCX = 256

T = TypeVar("T")


from typing import Callable, Dict, List, TypeVar
from images_core.domain.image import Palette, Color



class PaletteBuilder:
    """
    Construit une palette fixe (256 couleurs).
    """
    @staticmethod

    def build( palette_map: Dict[int, int],  to_color: Callable[[int], Color]) -> Palette:

        colors: List[Color] = [Color(0, 0, 0)] * MAX_COLOR_PCX

        for key, index in palette_map.items():
            colors[index] = to_color(key)
        return Palette(colors=colors)
