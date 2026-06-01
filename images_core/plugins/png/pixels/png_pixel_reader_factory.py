from typing import Callable, Dict, List

from images_core.plugins.png.pixels.png_pixel_reader import PngPixelReaders
from images_core.plugins.png.spec.png_format import PngFormat

PixelReader = Callable[..., int]
LowBitReader = Callable[[int], List[int]]



class PngPixelReaderFactory:
    """Extract pixel values from PNG buffers."""

    # =====================================================
    # DISPATCH TABLES (READABLE + FAST)
    # =====================================================

    _LOW_BIT_READERS: Dict[PngFormat, LowBitReader] =  {
    PngFormat.GRAYSCALE_1: PngPixelReaders.grayscale1,
    PngFormat.GRAYSCALE_2: PngPixelReaders.grayscale2,
    PngFormat.GRAYSCALE_4: PngPixelReaders.grayscale4,
}
    _READERS: Dict[PngFormat, PixelReader] =  {
    PngFormat.INDEXED_8: PngPixelReaders.indexed,
    PngFormat.INDEXED_8_ALPHA: PngPixelReaders.indexed_alpha,
    PngFormat.GRAYSCALE_8: PngPixelReaders.grayscale8,
    PngFormat.GRAYSCALE_ALPHA_8: PngPixelReaders.grayscale_alpha8,
    PngFormat.RGB_8: PngPixelReaders.rgb8,
    PngFormat.RGBA_8: PngPixelReaders.rgba8,

    PngFormat.GRAYSCALE_16: PngPixelReaders.grayscale16,
    PngFormat.RGB_16: PngPixelReaders.rgb16,
    PngFormat.RGBA_16: PngPixelReaders.rgba16,
}

    # -----------------------------------------------------
    # PUBLIC API
    # -----------------------------------------------------
    @staticmethod
    def get_low_bit_reader(png_format: PngFormat) -> LowBitReader:
        try:
            return PngPixelReaderFactory._LOW_BIT_READERS[png_format]
        except KeyError:
            raise ValueError(f"Unsupported format: {png_format},no reader low bit ")

    @staticmethod
    def get_reader(png_format: PngFormat) -> PixelReader:
        try:
            return PngPixelReaderFactory._READERS[png_format]
        except KeyError:
            raise ValueError(f"Unsupported format: {png_format},no reader 8bit or 16bit ")
