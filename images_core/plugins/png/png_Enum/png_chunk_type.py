from enum import Enum


class PngChunkType(Enum):
    """
    PNG standard chunks
    (ISO/IEC 15948 / RFC 2083 + APNG extensions)
    """

    # =========================================================
    # CORE CRITICAL CHUNKS
    # =========================================================

    IHDR = b"IHDR"   # Image Header                 # Image header: dimensions, bit depth, color type
    PLTE = b"PLTE"   # Palette                      # Palette (indexed images)
    IDAT = b"IDAT"   # Image Data                   # Compressed image data stream (zlib)
    IEND = b"IEND"   # Image End                    # End of PNG file

    # =========================================================
    # TRANSPARENCY / COLOR
    # =========================================================

    tRNS = b"tRNS"   # Transparency                 # Transparency information for palette entries
    gAMA = b"gAMA"   # Gamma
    cHRM = b"cHRM"   # Chromaticities
    sRGB = b"sRGB"   # Standard RGB color space
    iCCP = b"iCCP"   # ICC Color Profile
    sBIT = b"sBIT"   # Significant Bits

    # =========================================================
    # TEXT / METADATA
    # =========================================================

    tEXt = b"tEXt"   # Uncompressed text
    zTXt = b"zTXt"   # Compressed text
    iTXt = b"iTXt"   # UTF-8 international text

    # =========================================================
    # PHYSICAL / GEOMETRY
    # =========================================================

    pHYs = b"pHYs"   # Physical pixel dimensions
    sCAL = b"sCAL"   # Physical scale
    oFFs = b"oFFs"   # Image offset
    pCAL = b"pCAL"   # Calibration

    # =========================================================
    # DISPLAY / RENDERING
    # =========================================================

    bKGD = b"bKGD"   # Suggested background color
    hIST = b"hIST"   # Palette histogram
    sPLT = b"sPLT"   # Suggested palette

    # =========================================================
    # TIME / CAMERA / EXIF
    # =========================================================

    tIME = b"tIME"   # Modification time
    eXIf = b"eXIf"   # EXIF metadata

    # =========================================================
    # APNG EXTENSIONS
    # =========================================================

    acTL = b"acTL"   # Animation Control
    fcTL = b"fcTL"   # Frame Control
    fdAT = b"fdAT"   # Frame Data

    # =========================================================
    # RARE / EXTENSIONS
    # =========================================================

    sTER = b"sTER"   # stereo image (official but rare)
    dSIG = b"dSIG"   # digital signature (rare)

    # =========================================================
    # RARE / HISTORICAL / NON STANDARD
    # =========================================================

    gIFg = b"gIFg"   # GIF extension block (historical)   # legacy / not ISO PNG

    # =========================================================
    # UNKNOWN / CUSTOM
    # =========================================================

    UNKNOWN = b"UNKN"

    # =========================================================
    # HELPERS
    # =========================================================

    @property
    def chunk_name(self) -> str:
        return self.value.decode("ascii")

    @property
    def is_apng(self) -> bool:
        return self in (
            PngChunkType.acTL,
            PngChunkType.fcTL,
            PngChunkType.fdAT,
        )

    @property
    def is_text(self) -> bool:
        return self in (
            PngChunkType.tEXt,
            PngChunkType.zTXt,
            PngChunkType.iTXt,
        )

    @property
    def is_color_related(self) -> bool:
        return self in (
            PngChunkType.PLTE,
            PngChunkType.tRNS,
            PngChunkType.gAMA,
            PngChunkType.cHRM,
            PngChunkType.sRGB,
            PngChunkType.iCCP,
            PngChunkType.sBIT,
            PngChunkType.bKGD,
            PngChunkType.hIST,
            PngChunkType.sPLT,
        )

    # =========================================================
    # DEBUG
    # =========================================================

    def __str__(self):
        return (
            f"{self.name}("
            f"value={self.chunk_name}, "
            f"critical={self.is_critical}"
            f")"
        )

    def __repr__(self):
        return self.__str__()