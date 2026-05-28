from enum import Enum

from images_core.plugins.png.png_Enum.png_encoding_enum import PngEncoding


class ColorType(Enum):
    """
    Type PNG définissant le modèle de couleur (color_type PNG spec).
    Correspond directement au champ IHDR du format PNG.
    """
    GRAYSCALE = 0
    TRUECOLOR = 2
    INDEXED = 3
    GRAYSCALE_ALPHA = 4
    TRUECOLOR_ALPHA = 6
    UNKNOWN = -1

class Channels(Enum):
    """
    Nombre de canaux par pixel.

    Exemple :
    - GRAYSCALE → 1 canal
    - RGB → 3 canaux
    - RGBA → 4 canaux
    """
    ONE = 1
    TWO = 2
    THREE = 3
    FOUR = 4
    UNKNOWN = -1

class BitDepth(Enum):
    """
       Profondeur de bits par canal.

   Définit la précision de chaque sample.
   """
    BIT_1 = 1
    BIT_2 = 2
    BIT_4 = 4
    BIT_8 = 8
    BIT_16 = 16
    UNKNOWN = -1

    @staticmethod
    def is_low_bit(bit_depth:BitDepth):
       return  bit_depth in (BitDepth.BIT_1 , BitDepth.BIT_2 , BitDepth.BIT_4)

class BytesPerSample(Enum):
    """
    Nombre d'octets utilisés pour stocker un sample (canal).
    """
    ONE = 1
    TWO = 2
    UNKNOWN = -1

class AlphaMode(Enum):
    """
    Mode alpha PNG.

    - NONE : pas d'alpha
    - TRNS : transparence palette / grayscale (tRNS chunk)
    - FULL : alpha channel complet (RGBA / GA)
    """
    NONE = 0
    TRNS = 1
    FULL = 2


class PngFormat(Enum):
    """
    Source de vérité composable pour tous les formats PNG.

    Chaque entrée contient :
    (ColorType, Channels, BitDepth, BytesPerSample,AlphaMode,PngEncoding)
    """
    #                       |    ColorType              | Channels          | BitDepth           | BytesPerSample   | AlphaMode     |PngEncoding
    # RGB INDEXED
    # ========================================================

    INDEXED_1           =  ( ColorType.INDEXED,         Channels.ONE,       BitDepth.BIT_1,     BytesPerSample.ONE, AlphaMode.NONE, PngEncoding.INDEXED_1)
    INDEXED_2           =  ( ColorType.INDEXED,         Channels.ONE,       BitDepth.BIT_2,     BytesPerSample.ONE, AlphaMode.NONE, PngEncoding.INDEXED_2)
    INDEXED_4           =  ( ColorType.INDEXED,         Channels.ONE,       BitDepth.BIT_4,     BytesPerSample.ONE, AlphaMode.NONE, PngEncoding.INDEXED_4)

    INDEXED_8           =  ( ColorType.INDEXED,         Channels.ONE,       BitDepth.BIT_8,     BytesPerSample.ONE, AlphaMode.NONE, PngEncoding.INDEXED_8)

    INDEXED_8_ALPHA     =  ( ColorType.INDEXED,         Channels.ONE,       BitDepth.BIT_8,     BytesPerSample.ONE, AlphaMode.TRNS, PngEncoding.INDEXED_TRNS_8)


    # =========================================================
    # RGB
    # =========================================================
    RGB_8               =  ( ColorType.TRUECOLOR,       Channels.THREE,     BitDepth.BIT_8,     BytesPerSample.ONE, AlphaMode.NONE, PngEncoding.RGB_8)
    RGBA_8              =  ( ColorType.TRUECOLOR_ALPHA, Channels.FOUR,      BitDepth.BIT_8,     BytesPerSample.ONE, AlphaMode.FULL, PngEncoding.RGB_ALPHA_8)
    RGB_16              = ( ColorType.TRUECOLOR,        Channels.THREE,     BitDepth.BIT_16,    BytesPerSample.TWO, AlphaMode.NONE, PngEncoding.RGB_16)
    RGBA_16             = ( ColorType.TRUECOLOR_ALPHA,  Channels.FOUR,      BitDepth.BIT_16,    BytesPerSample.TWO, AlphaMode.FULL, PngEncoding.RGB_ALPHA_16)



    # =========================================================
    # GRAYSCALE LOW BIT DEPTH
    # =========================================================
    GRAYSCALE_1         = ( ColorType.GRAYSCALE,        Channels.ONE,       BitDepth.BIT_1,     BytesPerSample.ONE, AlphaMode.NONE, PngEncoding.GRAYSCALE_1)
    GRAYSCALE_2         = ( ColorType.GRAYSCALE,        Channels.ONE,       BitDepth.BIT_2,     BytesPerSample.ONE, AlphaMode.NONE, PngEncoding.GRAYSCALE_2)
    GRAYSCALE_4         = ( ColorType.GRAYSCALE,        Channels.ONE,       BitDepth.BIT_4,     BytesPerSample.ONE, AlphaMode.NONE, PngEncoding.GRAYSCALE_4)
    # =========================================================
    # GRAYSCALE 8bit
    # =========================================================
    GRAYSCALE_8         =  ( ColorType.GRAYSCALE,       Channels.ONE,       BitDepth.BIT_8,     BytesPerSample.ONE, AlphaMode.NONE, PngEncoding.GRAYSCALE_8)
    GRAYSCALE_ALPHA_8   =  ( ColorType.GRAYSCALE_ALPHA, Channels.TWO,       BitDepth.BIT_8,     BytesPerSample.ONE, AlphaMode.FULL, PngEncoding.GRAYSCALE_ALPHA_8)

    # =========================================================
    # GRAYSCALE 16-bit
    # =========================================================
    GRAYSCALE_16        = ( ColorType.GRAYSCALE,        Channels.ONE,       BitDepth.BIT_16,    BytesPerSample.TWO, AlphaMode.NONE, PngEncoding.GRAYSCALE_16)
    GRAYSCALE_ALPHA_16  = ( ColorType.GRAYSCALE_ALPHA,  Channels.TWO,       BitDepth.BIT_16,    BytesPerSample.TWO, AlphaMode.FULL, PngEncoding.GRAYSCALE_ALPHA_8)


    # fallback
    # =========================================================
    # todo  UNKNOWN => INVALID
    #    INVALID             = ( ColorType.UNKNOWN,          Channels.UNKNOWN,   BitDepth.UNKNOWN,   BytesPerSample.UNKNOWN)

    UNKNOWN             = ( ColorType.UNKNOWN,          Channels.UNKNOWN,   BitDepth.UNKNOWN,   BytesPerSample.UNKNOWN, AlphaMode.NONE, PngEncoding.UNKNOWN)

    # =========================================================
    # INIT (cache des valeurs dérivées)
    # =========================================================
    def __init__(self, color_type, channels, bit_depth, bytes_per_sample, alpha_mode, png_encoding):
        self._color_type = color_type
        self._channels = channels
        self._bit_depth = bit_depth
        self._bytes_per_sample = bytes_per_sample
        self._alpha_mode = alpha_mode
        self._png_encoding:PngEncoding = png_encoding

        # computed once (important perf + stabilité)
        self._bytes_per_pixel = channels.value * bytes_per_sample.value

    @property
    def color_type(self) -> ColorType:
        """Type de couleur PNG (IHDR color_type)."""
        return self._color_type

    @property
    def channels(self) -> Channels:
        """Nombre de canaux par pixel."""
        return self._channels

    @property
    def bit_depth(self) -> BitDepth:
        """Profondeur de bits par canal."""
        return self._bit_depth

    @property
    def bytes_per_sample(self) -> BytesPerSample:
        """Nombre d'octets par sample."""
        return self._bytes_per_sample

    @property
    def png_encoding(self)-> PngEncoding:
        """Nombre d'octets par sample (canal)."""
        return self._png_encoding
    @property
    def alpha_mode(self) -> AlphaMode:
        """Mode alpha du format PNG."""
        return self._alpha_mode

    @property
    def bytes_per_pixel(self):
        """Nombre total d'octets par pixel."""
        return self.channels.value * self.bytes_per_sample.value

    def __str__(self):
        return (
            f"{self.name}("
            f"color_type={self.color_type.name}, "
            f"channels={self.channels.name}, "
            f"bit_depth={self.bit_depth.name}, "
            f"bytes_per_sample={self.bytes_per_sample.name}, "
            f"alpha_mode={self.alpha_mode.name}, "
            f"bytes_per_pixel={self.bytes_per_pixel}"
            f"png_encoding={self.png_encoding}"
            f")"
        )

    def __repr__(self):
        return self.__str__()
