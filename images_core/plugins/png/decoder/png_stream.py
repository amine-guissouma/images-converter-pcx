from array import array
from typing import Callable, Generator, Union, Optional

from images_core.exception.image_exception import InvalidImageFormatError
from images_core.plugins.png.decoder.png_format import PngFormat, BitDepth
from images_core.plugins.png.png_Enum.pngInterlaceMethod import PngInterlaceMethod
from images_core.plugins.png.png_filter_applier import PngFilter
from images_core.plugins.png.png_scanline import PngScanline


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
    def get_pixel_keys(width: int,height: int,raw: bytes,interlace: int
        ,read_pixel: Callable,png_format: PngFormat,trns: Optional[bytes]=None) -> list[int]:

        if interlace == PngInterlaceMethod.NONE:
            return  list(PngPixelStream._scanlines(raw=raw,width=width,height=height, read_pixel=read_pixel,png_format=png_format,trns=trns))

        if interlace == PngInterlaceMethod.ADAM7:
            return list(PngPixelStream._adam7(raw=raw,width=width,height=height, read_pixel=read_pixel,png_format=png_format,trns=trns))

        raise InvalidImageFormatError(f"Unknown interlace mode: {interlace}")



    @staticmethod
    def _scanlines(  raw: bytes,  width: int,  height: int,  read_pixel: Callable,  png_format: PngFormat,trns: Optional[bytes]) -> Generator[int, None, None]:

        scanline_bytes = PngScanline.calculate(width=width,channels=png_format.channels.value,bit_depth=png_format.bit_depth.value)

        mv = memoryview(raw)

        prev = bytearray(scanline_bytes)
        i = 0
        for _ in range(height):
            filter_type = mv[i]
            i += 1

            row = mv[i:i + scanline_bytes]
            i += scanline_bytes

            out = PngFilter.apply(filter_type=filter_type, prev= prev, row= row, width= width,BytesPerPixel= png_format.bytes_per_pixel)
            prev = out

            # -----------------------------------------
            # PACKED PIXELS (1/2/4 bits)
            # -----------------------------------------
            if png_format.bit_depth == BitDepth.BIT_1 or png_format.bit_depth == BitDepth.BIT_2 or png_format.bit_depth == BitDepth.BIT_4 :
                pixel_index = 0
                for byte in out:
                    for value in PngPixelStream.read_pixel_low_bite(byte, png_format.bit_depth):
                        if pixel_index >= width:
                            break
                        yield value
                        pixel_index += 1

            # -----------------------------------------
            # NORMAL PIXELS (8/16 bits)
            # -----------------------------------------
            else:
                for p in range(0, scanline_bytes, png_format.bytes_per_pixel):
                    if trns:
                        value = read_pixel(out, p, trns)
                    else:
                        value = read_pixel(out, p)
                    yield value


    @staticmethod
    def read_pixel_low_bite(byte: int, mode: BitDepth) -> Generator[int, None, None]:
        if mode ==  BitDepth.BIT_1:
            return ((byte >> b) & 1 for b in range(7, -1, -1))

        if mode ==  BitDepth.BIT_2:
            return ((byte >> s) & 0b11 for s in (6, 4, 2, 0))

        if mode ==  BitDepth.BIT_4:
            return ((byte >> s) & 0x0F for s in (4, 0))

        raise InvalidImageFormatError(f"Unknown bit mode: {mode}")


    @staticmethod
    def _adam7( raw: bytes, width: int, height: int, read_pixel: Callable, png_format: PngFormat,trns: Optional[bytes]) -> Generator[int, None, None]:

        final = PngPixelStream._get_final(png_format,  width * height)
        mv = memoryview(raw)
        i = 0
        total_len = len(raw)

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
                if i >= total_len:
                    raise InvalidImageFormatError("Corrupted Adam7 data")

                filter_type = mv[i]
                i += 1
                if i + scanline_bytes > total_len:
                    raise InvalidImageFormatError("Corrupted Adam7 data")

                scan = mv[i:i + scanline_bytes]
                i += scanline_bytes

                out = PngFilter.apply(filter_type=filter_type, prev=prev, row=scan, width=pass_width,BytesPerPixel=png_format.bytes_per_pixel)

                prev = out

                p = 0
                # ---------------------------------------------
                # PACKED PIXELS (1/2/4 bits)
                # ---------------------------------------------
                if png_format.bit_depth == BitDepth.BIT_1 or png_format.bit_depth == BitDepth.BIT_2 or png_format.bit_depth == BitDepth.BIT_4:
                    col = 0
                    for byte in out:
                        for value in PngPixelStream.read_pixel_low_bite( byte,png_format.bit_depth):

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


