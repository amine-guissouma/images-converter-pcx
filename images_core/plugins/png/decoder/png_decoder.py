import zlib

from images_core.plugins.png.spec.png_chunk_type import PngChunkType
from images_core.plugins.png.spec.png_format import PngFormat
from images_core.plugins.png.pixels.png_pixel_stream import PngPixelStream
from images_core.plugins.png.parsing.chunk_parser import PngChunkParser
from images_core.plugins.png.parsing.png_header_parser import PngHeaderParser
from images_core.plugins.png.color.png_color_converter_factory import PngColorConverterFactory
from images_core.plugins.png.palette.png_palette_builder import PaletteBuilder
from images_core.plugins.png.palette.png_palette_map_builder import PaletteMapBuilder
from images_core.plugins.png.pixels.png_pixel_builder import PixelBuilder


class PngDecoder:

    # =========================================================
    # PIPELINE
    # =========================================================
    @staticmethod
    def decode(data: bytes, force: bool,png_format :PngFormat):

        encoding = png_format.png_encoding
        width, height = PngHeaderParser.parse(data, expected_encoding=encoding)

        interlace = PngHeaderParser.get_interlace(data)
        chunks = PngChunkParser.parse(data)
        idat = PngChunkParser.join(chunks,PngChunkType.IDAT)
        raw = zlib.decompress(idat)

        pixel_keys = PngPixelStream.get_pixel_keys(
            width=width, height=height, raw=raw, interlace=interlace,png_format=png_format)

        palette_map = PaletteMapBuilder.build(pixel_keys=pixel_keys,encoding=encoding,force=force)

        pixels = PixelBuilder.build(pixel_keys=pixel_keys, palette_map=palette_map, force=force)

        convert = PngColorConverterFactory.get_converter(png_format=png_format)
        palette =  PaletteBuilder.build(palette_map=palette_map, to_color=convert)
        return width, height, pixels, palette
    
    @staticmethod
    def decode_indexed(data: bytes,png_format :PngFormat):
        encoding = png_format.png_encoding
        width, height = PngHeaderParser.parse(data, expected_encoding=encoding)

        interlace = PngHeaderParser.get_interlace(data)

        chunks = PngChunkParser.parse(data)
        idat = PngChunkParser.join(chunks,PngChunkType.IDAT)
        plte = PngChunkParser.get(chunks,PngChunkType.PLTE)
        trns = PngChunkParser.get(chunks,PngChunkType.tRNS)


        raw = zlib.decompress(idat)


        pixels = PngPixelStream.get_pixel_keys(
            width=width, height=height, raw=raw, interlace=interlace, png_format=png_format,  trns=trns)

        palette_map = PaletteMapBuilder.build_with_plte( plte=plte)
        convert = PngColorConverterFactory.get_converter(png_format=png_format)
        palette = PaletteBuilder.build(palette_map=palette_map, to_color=convert)
        return width, height, pixels, palette
