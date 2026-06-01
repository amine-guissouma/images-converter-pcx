import struct
from typing import Tuple

from images_core.exception.image_exception import InvalidImageFormatError
from images_core.plugins.png.png_Enum.png_bit_depth import BitDepth
from images_core.plugins.png.decoder.png_encoding_resolver import PngEncodingResolver
from images_core.plugins.png.parsing.chunk_parser import PngChunkParser
from images_core.plugins.png.png_Enum.png_encoding_enum import PngEncoding
from images_core.plugins.png.png_Enum.png_color_type import PngColorType
from images_core.plugins.png.png_Enum.png_chunk_type import PngChunkType
from images_core.plugins.png.layout.png_layout import PngOffset
from images_core.plugins.png.validation.pngvalidator import PngValidator


class PngHeaderParser:

    # =========================================================
    # PUBLIC API
    # =========================================================
    @staticmethod
    def parse(data: bytes, expected_encoding: PngEncoding) -> Tuple[int, int]:
        PngValidator.verify_file(data)

        ihdr = PngHeaderParser._read_ihdr(data)

        width, height, bit_depth, color_type = PngHeaderParser._decode_ihdr(ihdr)

        PngHeaderParser._validate_encoding(
            data,
            bit_depth,
            color_type,
            expected_encoding
        )

        return width, height

    # =========================================================
    # NEW: INTERLACE ACCESSOR
    # =========================================================
    @staticmethod
    def get_interlace(data: bytes) -> int:
        """
        Returns:
            0 -> no interlace
            1 -> Adam7
        """
        ihdr = PngHeaderParser._read_ihdr(data)
        *_, interlace = PngHeaderParser._decode_ihdr_full(ihdr)
        return interlace

    # =========================================================
    # IHDR
    # =========================================================
    @staticmethod
    def _read_ihdr(data: bytes) -> bytes:
        length = struct.unpack(
            ">I",
            data[PngOffset.SIGNATURE_SIZE:PngOffset.SIGNATURE_SIZE + 4]
        )[0]

        start = PngOffset.SIGNATURE_SIZE + 8
        return data[start:start + length]

    @staticmethod
    def _decode_ihdr(ihdr: bytes) -> Tuple[int, int, int, int]:
        width, height, bit_depth, color_type, *_ = struct.unpack(
            ">IIBBBBB",
            ihdr
        )
        return width, height, bit_depth, color_type

    @staticmethod
    def _decode_ihdr_full(ihdr: bytes) -> Tuple[int, int, int, int, int]:
        """
        Full IHDR decode including interlace.
        """

        if len(ihdr) != 13:
            raise InvalidImageFormatError(f"IHDR must be 13 bytes, got {len(ihdr)}")

        width, height, bit_depth, color_type, compression, filter_, interlace = struct.unpack(
            ">IIBBBBB",
            ihdr
        )

        return width, height, bit_depth, color_type, interlace

    # =========================================================
    # ENCODING VALIDATION
    # =========================================================
    @staticmethod
    def _validate_encoding(data: bytes,bit_depth: int,color_type: int,expected_encoding: PngEncoding) -> None:

        has_plte = None
        has_trns = None

        if expected_encoding in (PngEncoding.INDEXED_8, PngEncoding.INDEXED_TRNS_8):
            chunks = PngChunkParser.extract_types(data)
            has_plte = PngChunkType.PLTE.value in chunks
            has_trns = PngChunkType.tRNS.value in chunks

        encoding = PngEncodingResolver.find(
            bit_depth=BitDepth(bit_depth),
            color_type=PngColorType(color_type),
            has_plte=has_plte,
            has_trns=has_trns
        )

        if encoding == PngEncoding.UNKNOWN:
            raise InvalidImageFormatError(
                f"Unsupported PNG encoding: bit_depth={bit_depth}, color_type={color_type}"
            )

        if encoding != expected_encoding:
            raise InvalidImageFormatError(
                f"Expected {expected_encoding.value}, got {encoding.value}"
            )