from images_core.detector_image.image_format_enum import ImageFormat


class ImageFormatDetector:

    @staticmethod
    def detect(data: bytes) -> ImageFormat:
        """
        Détecte le format d'une image à partir de ses bytes.
        Lecture rapide (signature binaire uniquement).
        """

        # PNG signature
        if data.startswith(b"\x89PNG\r\n\x1a\n"):
            return ImageFormat.PNG

        # GIF signatures
        if data.startswith(b"GIF87a") or data.startswith(b"GIF89a"):
            return ImageFormat.GIF

        # PCX (0x0A en premier byte)
        if len(data) > 0 and data[0] == 0x0A:
            return ImageFormat.PCX

        # BMP signature
        if data.startswith(b"BM"):
            return ImageFormat.BMP

        # JPG signature
        if data.startswith(b"\xFF\xD8\xFF"):
            return ImageFormat.JPG

        return ImageFormat.UNKNOWN
