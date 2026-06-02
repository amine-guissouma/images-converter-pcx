from typing import Dict, List

from images_core.exception.image_exception import TooManyColorsError
from images_core.plugins.png.spec.png_encoding_enum import PngEncoding

MAX_COLORS = 256


class PaletteMapBuilder:

    @staticmethod
    def build(
        pixel_keys: List[int],
        encoding: PngEncoding,
        force: bool,
    ) -> Dict[int, int]:

        palette_map: Dict[int, int] = {}
        idx = 0

        for key in pixel_keys:

            if key not in palette_map:
                if idx >= MAX_COLORS:
                    palette_map[key] = 255
                else:
                    palette_map[key] = idx
                    idx += 1

        if idx >= MAX_COLORS:
            if not force:
                raise TooManyColorsError(idx, encoding.value)

        return palette_map
