from typing import Callable

from images_core.domain.image import Color
from images_core.plugins.png.color.png_color_converter import PngColorConverters
from images_core.plugins.png.spec.png_format import PngFormat


ColorConverter = Callable[[int], Color]

class PngColorConverterFactory:
    """Résout le convertisseur adapté à un format PNG."""

    _CONVERTERS: dict[PngFormat, ColorConverter] = {

        # Low bit depth grayscale
        PngFormat.GRAYSCALE_1: PngColorConverters.grayscale1,
        PngFormat.GRAYSCALE_2: PngColorConverters.grayscale2,
        PngFormat.GRAYSCALE_4: PngColorConverters.grayscale4,

        # 8-bit
        PngFormat.GRAYSCALE_8: PngColorConverters.grayscale8,
        PngFormat.GRAYSCALE_ALPHA_8: PngColorConverters.grayscale_alpha8,
        PngFormat.RGB_8: PngColorConverters.rgb8,
        PngFormat.RGBA_8: PngColorConverters.rgba8,
        PngFormat.INDEXED_8: PngColorConverters.indexed,
        PngFormat.INDEXED_8_ALPHA: PngColorConverters.indexed_alpha,

        # 16-bit
        PngFormat.GRAYSCALE_16: PngColorConverters.grayscale16,
        PngFormat.RGB_16: PngColorConverters.rgb16,
        PngFormat.RGBA_16: PngColorConverters.rgba16,
    }

    @classmethod
    def get_converter(cls, png_format: PngFormat) -> ColorConverter:
        try:
            return cls._CONVERTERS[png_format]

        except KeyError:
            raise ValueError(
                f"No color converter registered for {png_format.name}"
            )