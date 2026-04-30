from images_core.exception.image_exception import ImageProcessNotImplementedError
from images_core.plugins.png.png_Enum.pngChannels import PngChannels
from images_core.plugins.png.png_Enum.pngFilterType import PngFilterType


class PngFilter:

    # =========================================================
    # POINT D'ENTRÉE PUBLIC
    # =========================================================
    @staticmethod
    def apply(
        filter_type: int,
        prev: bytearray,
        row: memoryview,
        width: int,
        channels: PngChannels
    ) -> bytearray:
        """Applique le filtre PNG sur une ligne de pixels."""

        filter_type = PngFilterType(filter_type)

        # =========================================================
        # Aucun filtre (copie brute)
        # =========================================================
        if filter_type == PngFilterType.NONE:
            return PngFilter._none(row)

        # =========================================================
        # SUB : pixel = pixel + gauche
        # =========================================================
        if filter_type == PngFilterType.SUB:
            return PngFilter._sub(row, width, channels.value)

        # =========================================================
        # UP : pixel = pixel + pixel ligne précédente
        # =========================================================
        if filter_type == PngFilterType.UP:
            return PngFilter._up(row, prev, width, channels.value)

        # =========================================================
        # AVG : pixel = pixel + moyenne(gauche, haut)
        # =========================================================
        if filter_type == PngFilterType.AVG:
            return PngFilter._avg(row, prev, width, channels.value)

        # =========================================================
        # PAETH : prédiction basée sur gauche / haut / haut-gauche
        # =========================================================
        if filter_type == PngFilterType.PAETH:
            return PngFilter._paeth(row, prev, width, channels.value)

        # =========================================================
        # Cas invalide
        # =========================================================
        raise ImageProcessNotImplementedError(
            f"Unsupported filter {filter_type}"
        )

    # =========================================================
    # FILTER NONE
    # =========================================================
    @staticmethod
    def _none(row: memoryview) -> bytearray:
        """
        Aucun filtre : les données sont déjà valides.
        """
        return bytearray(row)

    # =========================================================
    # FILTER SUB
    # =========================================================
    @staticmethod
    def _sub(row: memoryview, width: int, channels: int) -> bytearray:
        """
        SUB :
        pixel[x] = pixel_brut[x] + pixel_gauche[x]
        """
        out = bytearray(len(row))

        for x in range(width * channels):
            # pixel gauche dans la même ligne
            left = out[x - channels] if x >= channels else 0
            out[x] = (row[x] + left) & 0xFF

        return out

    # =========================================================
    # FILTER UP
    # =========================================================
    @staticmethod
    def _up(row: memoryview, prev: bytearray, width: int, channels: int) -> bytearray:
        """
        UP :
        pixel[x] = pixel_brut[x] + pixel_ligne_précédente[x]
        """
        out = bytearray(len(row))

        for x in range(width * channels):
            out[x] = (row[x] + prev[x]) & 0xFF

        return out

    # =========================================================
    # FILTER AVG
    # =========================================================
    @staticmethod
    def _avg(row: memoryview, prev: bytearray, width: int, channels: int) -> bytearray:
        """
        AVG :
        pixel = brut + moyenne(gauche, haut)
        """
        out = bytearray(len(row))

        for x in range(width * channels):
            left = out[x - channels] if x >= channels else 0
            up = prev[x]
            out[x] = (row[x] + ((left + up) >> 1)) & 0xFF

        return out

    # =========================================================
    # FILTER PAETH
    # =========================================================
    @staticmethod
    def _paeth(row: memoryview, prev: bytearray, width: int, channels: int) -> bytearray:
        """
        PAETH :
        utilise une prédiction basée sur :
        - gauche
        - haut
        - haut-gauche
        """
        out = bytearray(len(row))

        for x in range(width * channels):

            # pixels voisins
            left = out[x - channels] if x >= channels else 0
            up = prev[x]
            up_left = prev[x - channels] if x >= channels else 0

            # prédicteur Paeth
            p = left + up - up_left

            pa = abs(p - left)
            pb = abs(p - up)
            pc = abs(p - up_left)

            # choix du meilleur voisin
            pr = left if pa <= pb and pa <= pc else (up if pb <= pc else up_left)

            # application du filtre
            out[x] = (row[x] + pr) & 0xFF

        return out