import zlib
from array import array
from typing import Generator, Union

from images_core.exception.image_exception import InvalidImageFormatError
from images_core.plugins.png.parsing.chunk_parser import PngChunkParser
from images_core.plugins.png.spec.png_chunk_type import PngChunkType
from images_core.plugins.png.spec.png_format import PngFormat, BitDepth
from images_core.plugins.png.spec.png_interlace_method import PngInterlaceMethod
from images_core.plugins.png.filters.png_filter_applier import PngFilter
from images_core.plugins.png.pixels.png_pixel_reader_factory import PngPixelReaderFactory
from images_core.plugins.png.pixels.png_scanline import PngScanline


class PngPixelStream:

    _ADAM7 = [
        (0, 0, 8, 8),
        (4, 0, 8, 8),
        (0, 4, 4, 8),
        (2, 0, 4, 4),
        (0, 2, 2, 4),
        (1, 0, 2, 2),
        (0, 1, 1, 2),
    ]

    @staticmethod
    def get_pixel_keys(chunks: dict[PngChunkType, list[bytes]],width: int,height: int,interlace: int
        ,png_format: PngFormat) -> list[int]:

        if interlace == PngInterlaceMethod.NONE:
            return  list(PngPixelStream._scanlines(chunks=chunks,width=width,height=height,png_format=png_format))

        if interlace == PngInterlaceMethod.ADAM7:
            return list(PngPixelStream._adam7(chunks=chunks,width=width,height=height,png_format=png_format))

        raise InvalidImageFormatError(f"Unknown interlace mode: {interlace}")



    @staticmethod
    def _scanlines(chunks: dict[PngChunkType, list[bytes]], width: int, height: int, png_format: PngFormat) -> Generator[int, None, None]:

        idat = PngChunkParser.join(chunks, PngChunkType.IDAT)
        raw = zlib.decompress(idat)

        scanline_bytes = PngScanline.calculate(width=width,channels=png_format.channels.value,bit_depth=png_format.bit_depth.value)

        mv = memoryview(raw)
        total_len = len(raw)

        prev = bytearray(scanline_bytes)
        i = 0
        # FIX TYPO
        is_low_bit = BitDepth.is_low_bit(bit_depth=png_format.bit_depth)

        if is_low_bit :
            read_pixel = PngPixelReaderFactory.get_low_bit_reader(png_format=png_format)
        else :
            read_pixel =PngPixelReaderFactory.get_reader(png_format=png_format)

        # -------------------------------------------------
        # ROWS
        # -------------------------------------------------
        for row_index in range(height):

            # ---------------------------------------------
            # FILTER BYTE CHECK
            # ---------------------------------------------
            if i >= total_len:
                raise InvalidImageFormatError(  f"Corrupted PNG scanline at row {row_index}: "  f"missing filter byte")

            filter_type = mv[i]
            i += 1

            # ---------------------------------------------
            #  BOUNDS CHECK
            # ---------------------------------------------
            if i + scanline_bytes > total_len:
                raise InvalidImageFormatError(  f"Corrupted PNG scanline at row {row_index}: "  f"incomplete scanline data")

            row = mv[i:i + scanline_bytes]
            i += scanline_bytes

            out = PngFilter.apply(filter_type=filter_type, prev= prev, row= row, width= width,BytesPerPixel= png_format.bytes_per_pixel)
            prev = out
            # -----------------------------------------
            # PACKED PIXELS (1/2/4 bits)
            # -----------------------------------------
            if is_low_bit :
                pixel_index = 0
                for byte in out:

                    for value in read_pixel(byte):
                        if pixel_index >= width:
                            break
                        yield value
                        pixel_index += 1

            # -----------------------------------------
            # NORMAL PIXELS (8/16 bits)
            # -----------------------------------------
            else:
                for p in range(0, scanline_bytes, png_format.bytes_per_pixel):
                    trns = PngChunkParser.get(chunks, PngChunkType.tRNS)

                    if trns:
                        value = read_pixel(out, p, trns)
                    else:
                        value = read_pixel(out, p)
                    yield value

    @staticmethod
    def _adam7( chunks: dict[PngChunkType, list[bytes]], width: int, height: int, png_format: PngFormat) -> Generator[int, None, None]:

        idat = PngChunkParser.join(chunks,PngChunkType.IDAT)
        raw = zlib.decompress(idat)

        final = PngPixelStream._get_final(png_format,  width * height)
        mv = memoryview(raw)
        i = 0
        total_len = len(raw)

        is_low_byte = BitDepth.is_low_bit(bit_depth=png_format.bit_depth)

        if is_low_byte :
            read_pixel = PngPixelReaderFactory.get_low_bit_reader(png_format=png_format)
        else :
            read_pixel = PngPixelReaderFactory.get_reader(png_format=png_format)

        # -----------------------------------------------------
        # PASSES ADAM7 RECONSTRUCTION
        # -----------------------------------------------------
        for start_x, start_y, step_x, step_y in PngPixelStream._ADAM7:

            pass_width = (width - start_x + step_x - 1) // step_x
            pass_height = (height - start_y + step_y - 1) // step_y

            if pass_width <= 0 or pass_height <= 0:
                continue
            scanline_bytes = PngScanline.calculate(width=pass_width,channels=png_format.channels.value,bit_depth=png_format.bit_depth.value)

            prev = bytearray(scanline_bytes)
            # -------------------------------------------------
            # ROWS
            # -------------------------------------------------
            for row in range(pass_height):
                # ---------------------------------------------
                # FILTER BYTE CHECK
                # ---------------------------------------------
                if i >= total_len:
                    raise InvalidImageFormatError(f"Corrupted Adam7 data at row {row}: "  f"incomplete scanline data")

                filter_type = mv[i]
                i += 1
                # ---------------------------------------------
                #  BOUNDS CHECK
                # ---------------------------------------------
                if i + scanline_bytes > total_len:
                    raise InvalidImageFormatError(f"Corrupted Adam7 data at row {row}: "  f"incomplete scanline data")

                scan = mv[i:i + scanline_bytes]
                i += scanline_bytes

                out = PngFilter.apply(filter_type=filter_type, prev=prev, row=scan, width=pass_width,BytesPerPixel=png_format.bytes_per_pixel)

                prev = out

                p = 0

                # ---------------------------------------------
                # PACKED PIXELS (1/2/4 bits)
                # ---------------------------------------------
                if is_low_byte:
                    col = 0
                    for byte in out:

                        for value in read_pixel(byte):

                            if col >= pass_width:
                                break

                            x = start_x + col * step_x
                            y = start_y + row * step_y

                            if x < width and y < height:
                                final[y * width + x] = value
                            col += 1

                # ---------------------------------------------
                # NORMAL PIXELS (8/16 bits)
                # ---------------------------------------------
                else:
                    trns = PngChunkParser.get(chunks, PngChunkType.tRNS)
                    for col in range(pass_width):

                        x = start_x + col * step_x
                        y = start_y + row * step_y

                        if x < width and y < height:
                            if trns :
                                value  = read_pixel(out, p, trns)
                            else:
                                value  = read_pixel(out, p)
                            final[y * width + x] = value

                        p += png_format.bytes_per_pixel

        for px in final:
            yield px

    @staticmethod
    def _get_final(png_format: PngFormat,size: int) -> Union[array, list[int]]:

        # -------------------------------------------------
        # 8 bits max
        # -------------------------------------------------
        if png_format in (
                PngFormat.GRAYSCALE_1,
                PngFormat.GRAYSCALE_2,
                PngFormat.GRAYSCALE_4,
                PngFormat.GRAYSCALE_8,
                PngFormat.INDEXED_8,
                PngFormat.INDEXED_8_ALPHA,
        ):
            return array('B', [0]) * size

        # -------------------------------------------------
        # 16 bits max
        # -------------------------------------------------
        if png_format in (
                PngFormat.GRAYSCALE_16,
        ):
            return array('H', [0]) * size

        # -------------------------------------------------
        # 24/32 bits
        # -------------------------------------------------
        if png_format in (
                PngFormat.GRAYSCALE_ALPHA_8,
                PngFormat.RGB_8,
                PngFormat.RGBA_8,
        ):
            return array('I', [0]) * size

        # -------------------------------------------------
        # >32 bits
        # -------------------------------------------------
        return [0] * size


