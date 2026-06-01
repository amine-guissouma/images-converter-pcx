

from typing import  Dict, List

class PixelBuilder:
    @staticmethod
    def build( pixel_keys: List[int], palette_map: Dict[int, int], force: bool ) -> List[int]:

        max_colors: int = 256

        fallback_index = max_colors - 1

        pixels: List[int] = []
        get = palette_map.get
        append = pixels.append

        for key in pixel_keys:

            idx = get(key)

            if idx is None:
                if not force:

                    raise KeyError(f"Unknown pixel key: {key}")

                # fallback stable (important)
                idx = fallback_index

            append(idx)

        return pixels