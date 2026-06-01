from enum import Enum

from images_core.plugins.png.png_Enum.png_channels import Channels
from images_core.plugins.png.png_Enum.png_color_type import PngColorType
from images_core.plugins.png.png_Enum.png_alpha_mode import AlphaMode
from images_core.plugins.png.png_Enum.png_bit_depth import BitDepth
from images_core.plugins.png.png_Enum.png_bytes_per_sample import BytesPerSample
from images_core.plugins.png.png_Enum.png_encoding_enum import PngEncoding


class PngFormat(Enum):
    """
    Source de vérité composable pour tous les formats PNG.

    Chaque entrée contient :
    (ColorType, Channels, BitDepth, BytesPerSample,AlphaMode,PngEncoding)
    """
    #                       |    ColorType              | Channels          | BitDepth           | BytesPerSample   | AlphaMode     |PngEncoding
    # RGB INDEXED
    # ========================================================

    INDEXED_1           =  (PngColorType.INDEXED, Channels.ONE, BitDepth.BIT_1, BytesPerSample.ONE, AlphaMode.NONE, PngEncoding.INDEXED_1)
    INDEXED_2           =  (PngColorType.INDEXED, Channels.ONE, BitDepth.BIT_2, BytesPerSample.ONE, AlphaMode.NONE, PngEncoding.INDEXED_2)
    INDEXED_4           =  (PngColorType.INDEXED, Channels.ONE, BitDepth.BIT_4, BytesPerSample.ONE, AlphaMode.NONE, PngEncoding.INDEXED_4)

    INDEXED_8           =  (PngColorType.INDEXED, Channels.ONE, BitDepth.BIT_8, BytesPerSample.ONE, AlphaMode.NONE, PngEncoding.INDEXED_8)

    INDEXED_8_ALPHA     =  (PngColorType.INDEXED, Channels.ONE, BitDepth.BIT_8, BytesPerSample.ONE, AlphaMode.TRNS, PngEncoding.INDEXED_TRNS_8)


    # =========================================================
    # RGB
    # =========================================================
    RGB_8               =  (PngColorType.TRUECOLOR, Channels.THREE, BitDepth.BIT_8, BytesPerSample.ONE, AlphaMode.NONE, PngEncoding.RGB_8)
    RGBA_8              =  (PngColorType.TRUECOLOR_ALPHA, Channels.FOUR, BitDepth.BIT_8, BytesPerSample.ONE, AlphaMode.FULL, PngEncoding.RGB_ALPHA_8)
    RGB_16              = (PngColorType.TRUECOLOR, Channels.THREE, BitDepth.BIT_16, BytesPerSample.TWO, AlphaMode.NONE, PngEncoding.RGB_16)
    RGBA_16             = (PngColorType.TRUECOLOR_ALPHA, Channels.FOUR, BitDepth.BIT_16, BytesPerSample.TWO, AlphaMode.FULL, PngEncoding.RGB_ALPHA_16)



    # =========================================================
    # GRAYSCALE LOW BIT DEPTH
    # =========================================================
    GRAYSCALE_1         = (PngColorType.GRAYSCALE, Channels.ONE, BitDepth.BIT_1, BytesPerSample.ONE, AlphaMode.NONE, PngEncoding.GRAYSCALE_1)
    GRAYSCALE_2         = (PngColorType.GRAYSCALE, Channels.ONE, BitDepth.BIT_2, BytesPerSample.ONE, AlphaMode.NONE, PngEncoding.GRAYSCALE_2)
    GRAYSCALE_4         = (PngColorType.GRAYSCALE, Channels.ONE, BitDepth.BIT_4, BytesPerSample.ONE, AlphaMode.NONE, PngEncoding.GRAYSCALE_4)
    # =========================================================
    # GRAYSCALE 8bit
    # =========================================================
    GRAYSCALE_8         =  (PngColorType.GRAYSCALE, Channels.ONE, BitDepth.BIT_8, BytesPerSample.ONE, AlphaMode.NONE, PngEncoding.GRAYSCALE_8)
    GRAYSCALE_ALPHA_8   =  (PngColorType.GRAYSCALE_ALPHA, Channels.TWO, BitDepth.BIT_8, BytesPerSample.ONE, AlphaMode.FULL, PngEncoding.GRAYSCALE_ALPHA_8)

    # =========================================================
    # GRAYSCALE 16-bit
    # =========================================================
    GRAYSCALE_16        = (PngColorType.GRAYSCALE, Channels.ONE, BitDepth.BIT_16, BytesPerSample.TWO, AlphaMode.NONE, PngEncoding.GRAYSCALE_16)
    GRAYSCALE_ALPHA_16  = (PngColorType.GRAYSCALE_ALPHA, Channels.TWO, BitDepth.BIT_16, BytesPerSample.TWO, AlphaMode.FULL, PngEncoding.GRAYSCALE_ALPHA_8)


    # fallback
    # =========================================================
    # todo  UNKNOWN => INVALID
    #    INVALID             = ( ColorType.UNKNOWN,          Channels.UNKNOWN,   BitDepth.UNKNOWN,   BytesPerSample.UNKNOWN)

    UNKNOWN             = (PngColorType.UNKNOWN, Channels.UNKNOWN, BitDepth.UNKNOWN, BytesPerSample.UNKNOWN, AlphaMode.NONE, PngEncoding.UNKNOWN)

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
    def color_type(self) -> PngColorType:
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
