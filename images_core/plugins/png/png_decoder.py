import zlib

from images_core.plugins.png.decoder.png_format import PngFormat
from images_core.plugins.png.decoder.png_stream import PngPixelStream
from images_core.plugins.png.parsing.chunk_parser import PngChunkParser
from images_core.plugins.png.parsing.pngHeaderParser import PngHeaderParser
from images_core.plugins.png.png_color_converter import PngColorConverter
from images_core.plugins.png.png_palette_builder import PaletteBuilder
from images_core.plugins.png.png_palette_map_builder import PaletteMapBuilder
from images_core.plugins.png.png_pixel_builder import PixelBuilder
from images_core.plugins.png.png_pixel_reader import PngPixelReader


class PngDecoder:

    # =========================================================
    # PIPELINE
    # =========================================================
    @staticmethod
    def decode(data: bytes, force: bool,png_format :PngFormat):

        encoding = png_format.png_encoding
        width, height = PngHeaderParser.parse(data, expected_encoding=encoding)

        interlace = PngHeaderParser.get_interlace(data)
        idat = PngChunkParser.extract_idat(data=data)
        raw = zlib.decompress(idat)

        read_pixel = PngPixelReader.get_reader(png_format=png_format)
        pixel_keys = PngPixelStream.get_pixel_keys(
            width=width, height=height, raw=raw, interlace=interlace,png_format=png_format,read_pixel=read_pixel)

        palette_map = PaletteMapBuilder.build(pixel_keys=pixel_keys,encoding=encoding,force=force)

        pixels = PixelBuilder.build(pixel_keys=pixel_keys, palette_map=palette_map, force=force)

        convert = PngColorConverter.get_convert(png_format=png_format)
        palette =  PaletteBuilder.build(palette_map=palette_map, to_color=convert)
        return width, height, pixels, palette
    
    @staticmethod
    def decode_indexed(data: bytes,png_format :PngFormat):
        encoding = png_format.png_encoding
        width, height = PngHeaderParser.parse(data, expected_encoding=encoding)

        interlace = PngHeaderParser.get_interlace(data)
        idat = PngChunkParser.extract_idat(data=data)

        raw = zlib.decompress(idat)
        read_pixel = PngPixelReader.get_reader(png_format=png_format)
        plte = PngChunkParser.extract_plte(data=data)

        trns = PngChunkParser.extract_trns(data=data) if png_format == PngFormat.INDEXED_8_ALPHA else None

        pixels = PngPixelStream.get_pixel_keys(
            width=width, height=height, raw=raw, interlace=interlace, png_format=png_format, read_pixel=read_pixel, trns=trns)

        palette_map = PaletteMapBuilder.build_with_plte( plte=plte)
        convert = PngColorConverter.get_convert(png_format=png_format)
        palette = PaletteBuilder.build(palette_map=palette_map, to_color=convert)
        return width, height, pixels, palette
