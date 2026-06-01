from enum import Enum



class PngColorType(Enum):
    """
    Type PNG définissant le modèle de couleur (color_type PNG spec).
    Correspond directement au champ IHDR du format PNG.
    """

    GRAYSCALE = 0
    TRUECOLOR = 2
    INDEXED = 3
    GRAYSCALE_ALPHA = 4
    TRUECOLOR_ALPHA = 6

    UNKNOWN = -1            # fallback

