from dataclasses import dataclass
from typing import List, Tuple, Any
import struct
import zlib

from images_core.core.detection.image_format_enum import ImageFormat
from images_core.core.interface.base_Image_decoder import BaseImageDecoder
from images_core.domain.image import PCXImage, Palette, Color
from images_core.exception.image_exception import InvalidImageFormatError, TooManyColorsError, ImageProcessNotImplementedError
from images_core.plugins.png.png_encoding_enum import PngEncoding
from images_core.registry.decorators import register_decoder


# =========================================================
# DECODER
# =========================================================

@register_decoder(ImageFormat.PNG, PngEncoding.RGB)
class PngType_RGB(BaseImageDecoder):

    # =========================================================
    # PUBLIC API
    # =========================================================
    @staticmethod
    def to_image(data: bytes, force: bool = False) -> PCXImage:
        """
        Convertit un PNG RGB en image interne PCXImage.
        """
        width, height, pixels, palette = PngType_RGB._decode(data, force)
        return PCXImage(width=width, height=height, pixels=pixels, palette=palette)

    # =========================================================
    # PIPELINE ENTRY
    # =========================================================
    @staticmethod
    def _decode(data: bytes, force: bool):
        """
        Pipeline principal de décodage PNG (RGB sans palette limitée).
        """
        width, height = PngType_RGB._parse_header(data)

        idat = PngType_RGB._parse_chunks(data)
        raw = PngType_RGB._decompress_idat(idat)

        pixels, palette = PngType_RGB._decode_scanlines(raw, width, height, force)

        return width, height, pixels, palette

    # =========================================================
    # 1. HEADER
    # =========================================================
    @staticmethod
    def _parse_header(data: bytes) -> Tuple[int, int]:
        """
        Lecture du header PNG (IHDR).
        """
        if not data.startswith(b"\x89PNG\r\n\x1a\n"):
            raise InvalidImageFormatError("Not a PNG file")

        offset = 8
        length = struct.unpack(">I", data[offset:offset + 4])[0]
        chunk_type = data[offset + 4:offset + 8]

        if chunk_type != b'IHDR':
            raise InvalidImageFormatError("Missing IHDR")

        ihdr_data = data[offset + 8:offset + 8 + length]
        width, height, bit_depth, color_type, _, _, _ = struct.unpack(">IIBBBBB", ihdr_data)

        if color_type != 2 or bit_depth != 8:
            raise InvalidImageFormatError("Only RGB 8-bit PNG supported")

        return width, height

    # =========================================================
    # 2. CHUNKS
    # =========================================================
    @staticmethod
    def _parse_chunks(data: bytes) -> bytes:
        """
        Extrait et concatène tous les chunks IDAT du fichier PNG.
        Returns: bytes: flux concaténé des chunks IDAT.


        """
        chunks = []
        offset = 8

        while offset < len(data):
            length = struct.unpack(">I", data[offset:offset + 4])[0]
            chunk_type = data[offset + 4:offset + 8]

            if chunk_type == b"IDAT":
                chunks.append(data[offset + 8:offset + 8 + length])

            offset += 12 + length

        if not chunks:
            raise InvalidImageFormatError("No IDAT chunks found")

        return b"".join(chunks)

    # =========================================================
    # 3. DECOMPRESSION
    # =========================================================
    @staticmethod
    def _decompress_idat(idat: bytes) -> bytes:
        """
        Décompresse les données IDAT avec zlib.

        Args:
            idat (bytes): données compressées PNG.

        Returns:
            bytes: données brutes décompressées.

        Raises:
            InvalidImageFormatError: en cas d'erreur de décompression zlib.
        """
        try:
            return zlib.decompress(idat)
        except zlib.error as e:
            raise InvalidImageFormatError(f"Zlib error: {e}")

    # =========================================================
    # 4. SCANLINES + PALETTE (DYNAMIQUE ILLIMITÉE)
    # =========================================================
    @staticmethod
    def _decode_scanlines(
        raw: bytes,
        width: int,
        height: int,
        force: bool
    ) -> Tuple[List[int], Palette]:
        """
        Convertit les scanlines RGB en indices + palette structurée.
        """
        stride = width * 3 + 1
        mv = memoryview(raw)

        palette_map : dict[int, int] = {}
        indexed_pixels: List[int] = []

        color_count = 0

        for y in range(height):
            row_start = y * stride
            filter_type = mv[row_start]

            if filter_type != 0:
                raise ImageProcessNotImplementedError(message=f"{ PngEncoding.RGB }filter {filter_type} not supported", details=PngEncoding.RGB.value)

            row = mv[row_start + 1: row_start + 1 + width * 3]

            for i in range(0, width * 3, 3):
                r = row[i] << 16
                g = row[i + 1]<< 8
                b = row[i + 2]

                key = r  | g  | b

                idx = palette_map.get(key)

                if idx is None:
                    if color_count >= 256 and  force:
                        idx = 255
                    else :
                        idx = color_count
                    palette_map[key] = idx
                    color_count += 1

                indexed_pixels.append(idx)

        if color_count >= 256:
            if not force:
                raise TooManyColorsError(color_count, PngEncoding.RGB.value)
        # =====================================================
        # BUILD PALETTE OBJECT (DYNAMIQUE)
        # =====================================================

        palette = PngType_RGB._get_palette(palette_map)

        return indexed_pixels, palette

    @staticmethod
    def _get_palette(palette_map: dict[int, int]) -> Palette:
        return Palette(colors=[PngType_RGB._get_color(data) for data, idx in palette_map.items()])

    @staticmethod
    def _get_color(data) -> Color:
        return Color(
            r =(data >> 16) & 0xFF,
            g =(data >> 8) & 0xFF,
            b = data & 0xFF,
       )
