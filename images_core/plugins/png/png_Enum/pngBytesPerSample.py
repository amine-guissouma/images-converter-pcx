from enum import Enum
from images_core.plugins.png.png_encoding_enum import PngEncoding


class PngBytesPerSample(Enum):
    """
    Nombre d'octets par sample (canal) selon le PNG encoding.
    """

    GRAYSCALE = 1
    RGB = 1
    INDEXED = 1
    INDEXED_ALPHA = 1
    GRAYSCALE_ALPHA = 1
    RGBA = 1

    GRAYSCALE_16 = 2
    RGB_16 = 2
    RGBA_16 = 2
    GRAYSCALE_ALPHA_16 = 2

    GRAYSCALE_1 = 1
    GRAYSCALE_2 = 1
    GRAYSCALE_4 = 1

    @staticmethod
    def from_encoding(enc: PngEncoding) -> int:
        mapping = {
            PngEncoding.GRAYSCALE: PngBytesPerSample.GRAYSCALE.value,
            PngEncoding.RGB: PngBytesPerSample.RGB.value,
            PngEncoding.INDEXED: PngBytesPerSample.INDEXED.value,
            PngEncoding.INDEXED_ALPHA: PngBytesPerSample.INDEXED_ALPHA.value,
            PngEncoding.GRAYSCALE_ALPHA: PngBytesPerSample.GRAYSCALE_ALPHA.value,
            PngEncoding.RGBA: PngBytesPerSample.RGBA.value,

            PngEncoding.GRAYSCALE_16: PngBytesPerSample.GRAYSCALE_16.value,
            PngEncoding.RGB_16: PngBytesPerSample.RGB_16.value,
            PngEncoding.RGBA_16: PngBytesPerSample.RGBA_16.value,
            PngEncoding.GRAYSCALE_ALPHA_16: PngBytesPerSample.GRAYSCALE_ALPHA_16.value,

            PngEncoding.GRAYSCALE_1: PngBytesPerSample.GRAYSCALE_1.value,
            PngEncoding.GRAYSCALE_2: PngBytesPerSample.GRAYSCALE_2.value,
            PngEncoding.GRAYSCALE_4: PngBytesPerSample.GRAYSCALE_4.value,
        }

        return mapping[enc]