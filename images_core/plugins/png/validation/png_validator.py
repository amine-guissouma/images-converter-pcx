from images_core.exception.image_exception import InvalidImageFormatError
from images_core.plugins.png.layout.png_layout import PngOffset
from images_core.plugins.png.png_Enum.pngChunkType import PngChunkType



class png_validator:

    PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
    @staticmethod
    def verify_file(data: bytes) -> None:
        """Vérifie que le fichier est un PNG valide (structure minimale)."""

        # =========================================================
        # 1. Signature PNG
        # =========================================================
        if data[PngOffset.SIGNATURE:PngOffset.SIGNATURE_SIZE] != png_validator.PNG_SIGNATURE:
            raise InvalidImageFormatError("Not a PNG file")

        # =========================================================
        # 2. Vérification IHDR
        # =========================================================
        if data[
            PngOffset.FIRST_CHUNK_TYPE:
            PngOffset.FIRST_CHUNK_TYPE_END
        ] != PngChunkType.IHDR.value:
            raise InvalidImageFormatError("Missing IHDR chunk")