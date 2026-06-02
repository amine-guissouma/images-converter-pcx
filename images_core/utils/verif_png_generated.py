import struct
from pathlib import Path

from images_core.infrastructure.debug_print import  print_result_erreur, print_section
from images_core.plugins.png.spec.png_encoding_enum import PngEncoding

ADAM_7_TEXT = "ADAM_7_"



# --------------------------------------------------
# Lecture IHDR
# --------------------------------------------------
def read_png_info(png_bytes: bytes):
    signature = b'\x89PNG\r\n\x1a\n'
    if not png_bytes.startswith(signature):
        raise ValueError("PNG invalide")

    offset = 8

    length = struct.unpack(">I", png_bytes[offset:offset+4])[0]
    chunk_type = png_bytes[offset+4:offset+8]

    if chunk_type != b'IHDR':
        raise ValueError("IHDR manquant")

    ihdr = png_bytes[offset+8:offset+8+length]

    width, height, bit_depth, color_type, compression, filter_method, interlace = struct.unpack(
        ">IIBBBBB", ihdr
    )

    return {
        "width": width,
        "height": height,
        "bit_depth": bit_depth,
        "color_type": color_type,
        "interlace": interlace,
        "adam7": interlace == 1
    }


# --------------------------------------------------
# Mapping encoding
# --------------------------------------------------
def get_encoding(bit_depth: int, color_type: int, has_trns: bool) -> PngEncoding:

    # Low bit depth grayscale
    if bit_depth == 1 and color_type == 0:
        return PngEncoding.GRAYSCALE_1
    if bit_depth == 2 and color_type == 0:
        return PngEncoding.GRAYSCALE_2
    if bit_depth == 4 and color_type == 0:
        return PngEncoding.GRAYSCALE_4


    # Standard 8-bit types

    if bit_depth == 8 and color_type == 0:
        return PngEncoding.GRAYSCALE_8
    if  bit_depth == 8 and color_type == 4:
        return PngEncoding.GRAYSCALE_ALPHA_8

    if bit_depth == 8 and color_type == 2:
        return PngEncoding.RGB_8
    if bit_depth == 8 and color_type == 6:
        return PngEncoding.RGB_ALPHA_8

    if bit_depth == 8 and color_type == 3 and not has_trns:
        return PngEncoding.INDEXED_8
    if bit_depth == 8 and color_type == 3 and  has_trns:
        return PngEncoding.INDEXED_TRNS_8

    # 16-bit variants
    if  bit_depth == 16 and color_type == 4:
        return PngEncoding.GRAYSCALE_ALPHA_16

    if bit_depth == 16 and color_type == 0:
        return PngEncoding.GRAYSCALE_16

    if bit_depth == 16 and color_type == 2:
        return PngEncoding.RGB_16
    if bit_depth == 16 and color_type == 6:
        return PngEncoding.RGB_ALPHA_16
    return PngEncoding.UNKNOWN



def has_trns_chunk(png_bytes: bytes) -> bool:
    offset = 8  # skip signature

    while offset < len(png_bytes):
        length = struct.unpack(">I", png_bytes[offset:offset+4])[0]
        chunk_type = png_bytes[offset+4:offset+8]

        if chunk_type == b'tRNS':
            return True

        offset += 8 + length + 4  # chunk header + data + CRC

    return False
# --------------------------------------------------
# Analyse d'un PNG
# --------------------------------------------------
def analyze_png_file(filepath: str):
    try:
        with open(filepath, "rb") as f:
            data = f.read()
        has_trns = has_trns_chunk(data)

        info = read_png_info(data)
        encoding = get_encoding(
            info["bit_depth"],
            info["color_type"],
            has_trns

        )

        return {
            "file": filepath,
            "width": info["width"],
            "height": info["height"],
            "encoding": encoding.name,
            "adam7": info["adam7"]
        }

    except Exception as e:
        return {
            "file": filepath,
            "error": str(e)
        }


# --------------------------------------------------
# Parcours dossier
# --------------------------------------------------
def scan_folder_for_png(folder_path: str):
    results = []

    folder = Path(folder_path)

    # rglob = parcours récursif
    for filepath in folder.rglob("*"):
        if filepath.is_file() and filepath.suffix.lower() == ".png":
            result = analyze_png_file(filepath)
            results.append(result)

    return results


def verify(folder, info=True):

    print_section( txt = "vérification ")

    results = scan_folder_for_png(folder)
    print(results)
    for r in results:
        file_ = Path(r["file"])
        if "error" in r:
            print("Error:", r["error"])
        else:
            if info:
                is_adam_7 = r["adam7"]
                txt_is_adam = f" {'oui' if is_adam_7 else 'non'}"
                encoding_ = r["encoding"]
                # print(f"Adam7:{txt_is_adam} - Encoding:{encoding_} - File:{file_.name}")
                verify_adam7_by_name(file_, is_adam_7)
                verify_encoding_by_name(encoding_, file_)





def verify_adam7_by_name(file_: Path, is_adam_7):
    if is_adam_7:
        if not file_.name.startswith(ADAM_7_TEXT):
            print_result_erreur(message=f"{ADAM_7_TEXT} txt EXPECTED", value=file_.name)
    else:
        if  file_.name.startswith(ADAM_7_TEXT):
            print_result_erreur(message=f"not {ADAM_7_TEXT} txt EXPECTED", value=file_.name)



def verify_encoding_by_name(encoding_expected, file_: Path):
    encoding_from_name_png = file_.name.replace(ADAM_7_TEXT, "").split
    is_good_encoding = encoding_from_name_png('.')[0] == encoding_expected
    if not is_good_encoding:
        print_result_erreur(message="ENCODING EXPECTED", submessage=encoding_expected, value=file_.name)


# --------------------------------------------------
# Exemple d'utilisation
# --------------------------------------------------
if __name__ == "__main__":
    print('')
    # verify_adam7( r"C:\Users\amino\PycharmProjects\image_converter_pcx266\_files_test\src\png_tests")
