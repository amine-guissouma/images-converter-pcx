
from images_core.domain.image import PCXImage, Palette


# =========================================================
# ENCODER (IMAGE → PCX 256)
# =========================================================
class Pcx256Encoder:

    # =========================================================
    # PUBLIC API
    # =========================================================
    @staticmethod
    def image_to_pcx256(image: PCXImage) -> bytes:
        header = Pcx256Encoder._build_clean_header(image.width, image.height)

        bpl = header[66] + (header[67] << 8)

        encoded = Pcx256Encoder._rle_encode_image(
            image.pixels,
            image.width,
            image.height,
            bpl
        )

        palette = Pcx256Encoder._build_palette(image.palette)

        return bytes(header + encoded + palette)

    # =========================================================
    # HEADER BUILDER
    # =========================================================
    @staticmethod
    def _build_clean_header(width: int, height: int) -> bytearray:
        header = bytearray(128)

        header[0] = 0x0A
        header[1] = 5
        header[2] = 1
        header[3] = 8  # output 8-bit indexed

        header[4] = 0
        header[5] = 0
        header[6] = 0
        header[7] = 0
        header[8] = (width - 1) & 0xFF
        header[9] = ((width - 1) >> 8) & 0xFF
        header[10] = (height - 1) & 0xFF
        header[11] = ((height - 1) >> 8) & 0xFF

        header[65] = 1

        bpl = width if width % 2 == 0 else width + 1
        header[66] = bpl & 0xFF
        header[67] = (bpl >> 8) & 0xFF

        return header

    # =========================================================
    # RLE ENCODE IMAGE
    # =========================================================
    @staticmethod
    def _rle_encode_image(pixels, width, height, bytes_per_line):
        out = bytearray()

        for y in range(height):
            row = pixels[y * width:(y + 1) * width]

            if len(row) < bytes_per_line:
                row += [0] * (bytes_per_line - len(row))

            out.extend(Pcx256Encoder._rle_encode(row))

        return out

    # =========================================================
    # RLE ENCODE
    # =========================================================
    @staticmethod
    def _rle_encode(data):
        out = bytearray()
        i = 0

        while i < len(data):
            count = 1

            while (
                i + count < len(data)
                and data[i] == data[i + count]
                and count < 63
            ):
                count += 1

            if count > 1 or data[i] >= 0xC0:
                out.append(0xC0 | count)
                out.append(data[i])
            else:
                out.append(data[i])

            i += count

        return out

    # =========================================================
    # PALETTE BUILDER (256)
    # =========================================================
    @staticmethod
    def _build_palette(palette: Palette) -> bytearray:
        """
        Convertit Palette -> format PCX 256 couleurs.
        """
        out = bytearray([0x0C])

        colors = palette.colors

        for i in range(256):
            pixel = colors[i % len(colors)]
            out.extend([pixel.r, pixel.g, pixel.b])

        return out