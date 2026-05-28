from typing import Dict, List
from images_core.exception.image_exception import TooManyColorsError, InvalidImageFormatError
from images_core.plugins.png.png_Enum.png_encoding_enum import PngEncoding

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

        length = len(palette_map)
        return palette_map


    @staticmethod
    def build_with_plte(plte: bytes) -> Dict[int, int]:

        if len(plte) % 3 != 0:
            raise InvalidImageFormatError("Invalid PLTE chunk")

        # 1. construire une liste de clés (RGB packé en int)
        pixel_keys = [
            (plte[i] << 16) | (plte[i + 1] << 8) | plte[i + 2]
            for i in range(0, len(plte), 3)
        ]

        # 2. transformer en palette_map indexée
        palette_map = {key: idx for idx, key in enumerate(pixel_keys)}
        return palette_map
