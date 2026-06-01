import zlib

from images_core.exception.image_exception import InvalidImageFormatError
from images_core.plugins.png.layout.png_layout import PngChunkLayout, PngOffset
from images_core.plugins.png.png_Enum.png_chunk_type import PngChunkType


class PngChunkParser:
    @staticmethod
    def extract_types(data: bytes) -> set[bytes]:
        """Parse les chunks PNG et retourne leurs types"""

        chunks = set()
        offset = PngOffset.IHDR_START  # skip PNG signature

        while offset + PngChunkLayout.HEADER_SIZE <= len(data):
            try:

                length = int.from_bytes( data[offset : offset + PngChunkLayout.LENGTH_SIZE],     "big" )
                chunk_type = data[ offset + PngChunkLayout.LENGTH_SIZE : offset + PngChunkLayout.HEADER_SIZE]

                chunks.add(chunk_type)

                offset += (PngChunkLayout.HEADER_SIZE +length +PngChunkLayout.CRC_SIZE)
                if offset > len(data):
                    break
            except Exception:
                    break
        return chunks




    @staticmethod
    def iter_chunks(data: bytes):
        offset = 8

        while offset < len(data):
            length = int.from_bytes(data[offset:offset + 4], "big")
            chunk_type = data[offset + 4:offset + 8]

            start = offset + 8
            end = start + length
            crc_end = end + 4

            if crc_end > len(data):
                raise InvalidImageFormatError("Corrupted PNG")

            chunk_data = data[start:end]

            yield chunk_type, chunk_data

            if chunk_type == PngChunkType.IEND.value:
                break

            offset = crc_end

    @staticmethod
    def extract_idat(data: bytes) -> bytes:
        out = bytearray()

        for chunk_type, chunk_data in PngChunkParser.iter_chunks(data):
            if chunk_type == PngChunkType.IDAT.value:
                out.extend(chunk_data)

        if not out:
            raise InvalidImageFormatError("No IDAT found")

        return bytes(out)


    @staticmethod
    def extract_plte(data: bytes) -> bytes:
        for chunk_type, chunk_data in PngChunkParser.iter_chunks(data):
            if chunk_type ==  PngChunkType.PLTE.value:
                return chunk_data

        raise InvalidImageFormatError("Missing PLTE chunk")

    @staticmethod
    def extract_trns(data: bytes) -> bytes:
        for chunk_type, chunk_data in PngChunkParser.iter_chunks(data):
            if chunk_type ==  PngChunkType.tRNS.value:
                return chunk_data

        raise InvalidImageFormatError("Missing tRNS chunk")