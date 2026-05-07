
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


# todo methode a remetre dans les décodeur---------------------------
#  RGB → int (24 bits)
#  GRAY → int (8 bits)
#  RGBA → int (32 bits)
#  INDEXED → int direct


    class ColorConverter:
        @staticmethod
        def to_color_rgb(data: int) -> Color:
            return Color(
                r=(data >> 16) & 0xFF,
                g=(data >> 8) & 0xFF,
                b=data & 0xFF,
            )

        @staticmethod
        def to_color_gray(data: int) -> Color:
            return Color(data, data, data)

        @staticmethod
        def to_color_rgba(data: int) -> Color:
            r = (data >> 16) & 0xFF
            g = (data >> 8) & 0xFF
            b = data & 0xFF
            return Color(r, g, b)

        @staticmethod
        def to_color_gray16(data: int) -> Color:
            g = (data >> 8) & 0xFF
            return Color(g, g, g)

        @staticmethod
        def to_color_palette(data: int) -> Color:
            idx = (data >> 8) & 0xFF
            return Color(r=idx, g=idx, b=idx)