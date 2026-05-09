class PngScanline:
    """
    Calcule la taille en octets d'une scanline PNG
    (hors byte de filtre).

    Compatible avec tous les PNG standards :
    1/2/4/8/16-bit, RGB, RGBA, Indexed,
    Grayscale et Adam7.

    Formule PNG officielle :
        scanline_bytes = ceil(
            width * channels * bit_depth / 8
        )
    """

    @staticmethod
    def calculate(
        width: int,
        channels: int,
        bit_depth: int
    ) -> int:

        bits_per_row = width * channels * bit_depth

        return (bits_per_row + 7) // 8