from collections import defaultdict

from images_core.exception.image_exception import InvalidImageFormatError
from images_core.plugins.png.layout.png_layout import PngOffset
from images_core.plugins.png.spec.png_chunk_type import PngChunkType


class PngChunkParser:

    @staticmethod
    def iter_chunks(data: bytes):
        """Itère sur tous les chunks PNG."""

        offset = PngOffset.IHDR_START

        while offset < len(data):

            length = int.from_bytes(
                data[offset:offset + 4],
                "big"
            )

            chunk_type = data[
                offset + 4:
                offset + 8
            ]

            start = offset + 8
            end = start + length
            crc_end = end + 4

            if crc_end > len(data):
                raise InvalidImageFormatError(
                    "Corrupted PNG"
                )

            yield chunk_type, data[start:end]

            if chunk_type == PngChunkType.IEND.value:
                break

            offset = crc_end

    @staticmethod
    def parse(data: bytes) -> dict[PngChunkType, list[bytes]]:
        """
        Parse tous les chunks du PNG.

        Exemple :
        {
            PngChunkType.IHDR: [b"..."],
            PngChunkType.PLTE: [b"..."],
            PngChunkType.IDAT: [b"...", b"..."],
            PngChunkType.tEXt: [b"...", b"..."],
        }
        """

        chunks = defaultdict(list)

        for chunk_type_raw, chunk_data in PngChunkParser.iter_chunks(data):

            try:
                chunk_type = PngChunkType(chunk_type_raw)

            except ValueError:
                chunk_type = PngChunkType.UNKNOWN

            chunks[chunk_type].append(chunk_data)

        return dict(chunks)

    @staticmethod
    def get(
            chunks: dict[PngChunkType, list[bytes]],
            chunk_type: PngChunkType,
    ) -> bytes | None:
        """
        Retourne la première occurrence d'un chunk.
        """

        values = chunks.get(chunk_type)

        if not values:
            return None

        return values[0]

    @staticmethod
    def get_all(
        chunks: dict[PngChunkType, list[bytes]],
        chunk_type: PngChunkType,
    ) -> list[bytes]:
        """
        Retourne toutes les occurrences d'un chunk.
        """

        return chunks.get(chunk_type, [])

    @staticmethod
    @staticmethod
    def join(
            chunks: dict[PngChunkType, list[bytes]],
            chunk_type: PngChunkType,
    ) -> bytes:

        return b"".join(
            chunks.get(chunk_type, [])
        )