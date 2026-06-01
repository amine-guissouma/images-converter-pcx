from images_core.exception.image_exception import InvalidImageFormatError
from images_core.plugins.png.layout.png_layout import PngOffset
from images_core.plugins.png.png_Enum.png_chunk_type import PngChunkType

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


class PngValidator:

    @staticmethod
    def verify_file(data: bytes) -> None:
        """Vérifie que le fichier est un PNG valide (structure minimale)."""
        PngValidator._validate_signature(data)
        PngValidator._validate_ihdr_chunk(data)

    @staticmethod
    def _validate_signature(data: bytes) -> None:
        if data[PngOffset.SIGNATURE:PngOffset.SIGNATURE_SIZE] != PNG_SIGNATURE:
            raise InvalidImageFormatError("Not a PNG file")

    @staticmethod
    def _validate_ihdr_chunk(data: bytes) -> None:
        if data[PngOffset.FIRST_CHUNK_TYPE:PngOffset.FIRST_CHUNK_TYPE_END] != PngChunkType.IHDR.value:
            raise InvalidImageFormatError("Missing IHDR chunk")
