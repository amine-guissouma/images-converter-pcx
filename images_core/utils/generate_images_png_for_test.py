
from pathlib import Path

import numpy as np
import png

from images_core.infrastructure.debug_print import print_result_erreur
from images_core.infrastructure.file_utils import  re_create_directory
from images_core.plugins.png.spec.png_bit_depth import BitDepth

from images_core.plugins.png.spec.png_encoding_enum import PngEncoding
from images_core.utils.verif_png_generated import verify





# =========================================================
# CONFIG
# =========================================================
WIDTH = 128
HEIGHT = 128
OUT_DIR = Path("../../_files_test/src/png_generated")

USE_ADAM7 = True


# =========================================================
# WRITER FACTORY (ONLY PYPNG)
# =========================================================
def make_writer(greyscale=False, alpha=False, bitdepth=8, use_adam7 = USE_ADAM7):

    return png.Writer(width=WIDTH,height=HEIGHT,greyscale=greyscale,alpha=alpha,bitdepth=bitdepth,interlace="adam7" if use_adam7 else False)


# =========================================================
# DATA GENERATION (PURE NUMPY WHERE POSSIBLE)
# =========================================================
def gen_rgb8(use_adam7:bool):
    writer = make_writer(use_adam7=use_adam7,)
    writer= png.Writer(width=WIDTH, height=HEIGHT, greyscale=False, alpha=False, bitdepth=BitDepth.BIT_8.value, interlace="adam7" if use_adam7 else False)
    rows = []

    for y in range(HEIGHT):
        row = []
        for x in range(WIDTH):
            r = int(x / (WIDTH - 1) * 255)
            g = int(y / (HEIGHT - 1) * 255)
            b = int((x + y) / (WIDTH + HEIGHT - 2) * 255)
            row.extend([r, g, b])
        rows.append(row)

    return writer, rows


def gen_rgba8(use_adam7:bool):
    writer = make_writer(use_adam7=use_adam7,alpha=True)
    writer= png.Writer(width=WIDTH, height=HEIGHT, greyscale=False, alpha=True, bitdepth=BitDepth.BIT_8.value, interlace="adam7" if use_adam7 else False)

    rows = []

    for y in range(HEIGHT):
        row = []
        for x in range(WIDTH):
            r = int(x / (WIDTH - 1) * 255)
            g = int(y / (HEIGHT - 1) * 255)
            b = 128
            a = int((x + y) / (WIDTH + HEIGHT - 2) * 255)
            row.extend([r, g, b, a])
        rows.append(row)

    return writer, rows


def gen_gray8(use_adam7:bool):
    writer = make_writer(use_adam7=use_adam7,greyscale=True,)
    writer= png.Writer(width=WIDTH, height=HEIGHT, greyscale=True, alpha=False, bitdepth=BitDepth.BIT_8.value, interlace="adam7" if use_adam7 else False)

    rows = []

    for y in range(HEIGHT):
        row = []
        for x in range(WIDTH):
            v = int(x / (WIDTH - 1) * 255)
            row.append(v)
        rows.append(row)

    return writer, rows

def gen_gray_trns(use_adam7: bool):
    transparent_value = 128  # valeur grise transparente

    writer = png.Writer(width=WIDTH,height=HEIGHT,greyscale=True,alpha=False,bitdepth=BitDepth.BIT_8.value,transparent=transparent_value,interlace="adam7" if use_adam7 else False)  # 👈 tRNSinterlace="adam7" if use_adam7 else False

    rows = []
    for y in range(HEIGHT):
        row = []
        for x in range(WIDTH):
            v = int(x / (WIDTH - 1) * 255)
            row.append(v)
        rows.append(row)

    return writer, rows

def gen_rgb_trns(use_adam7: bool):
    transparent_color = (255, 0, 0)  # rouge transparent

    writer = png.Writer(width=WIDTH,height=HEIGHT,greyscale=False,alpha=False,bitdepth=8,transparent=transparent_color,interlace="adam7" if use_adam7 else False)  # 👈 tRNSinterlace="adam7" if use_adam7 else False


    rows = []

    for y in range(HEIGHT):
        row = []
        for x in range(WIDTH):
            r = int(x / (WIDTH - 1) * 255)
            g = int(y / (HEIGHT - 1) * 255)
            b = int((x + y) / (WIDTH + HEIGHT - 2) * 255)
            row.extend([r, g, b])
        rows.append(row)

    return writer, rows

def gen_gray_alpha8(use_adam7:bool):
    writer = make_writer(use_adam7=use_adam7,greyscale=True, alpha=True)
    writer= png.Writer(width=WIDTH, height=HEIGHT, greyscale=True, alpha=True, bitdepth=BitDepth.BIT_8.value, interlace="adam7" if use_adam7 else False)

    rows = []

    for y in range(HEIGHT):
        row = []
        for x in range(WIDTH):
            v = int(x / (WIDTH - 1) * 255)
            a = 128
            row.extend([v, a])
        rows.append(row)

    return writer, rows

# =========================================================
# LOW BIT DEPTH
# =========================================================
def gen_gray_1(use_adam7:bool):
    writer = make_writer(use_adam7=use_adam7,greyscale=True, bitdepth=1)
    writer= png.Writer(width=WIDTH, height=HEIGHT, greyscale=True, alpha=False, bitdepth=BitDepth.BIT_1.value, interlace="adam7" if use_adam7 else False)

    rows = [[(x + y) % 2 for x in range(WIDTH)] for y in range(HEIGHT)]
    return writer, rows


def gen_gray_2(use_adam7:bool):
    writer = make_writer(use_adam7=use_adam7,greyscale=True, bitdepth=2)
    writer= png.Writer(width=WIDTH, height=HEIGHT, greyscale=True, alpha=False, bitdepth=BitDepth.BIT_2.value, interlace="adam7" if use_adam7 else False)

    rows = [[(x + y) % 4 for x in range(WIDTH)] for y in range(HEIGHT)]
    return writer, rows


def gen_gray_4(use_adam7:bool):
    writer = make_writer(use_adam7=use_adam7,greyscale=True, bitdepth=BitDepth.BIT_4.value)
    writer= png.Writer(width=WIDTH, height=HEIGHT, greyscale=True, alpha=False, bitdepth=BitDepth.BIT_4.value, interlace="adam7" if use_adam7 else False)

    rows = [[(x + y) % 16 for x in range(WIDTH)] for y in range(HEIGHT)]
    return writer, rows


# =========================================================
# 16-BIT
# =========================================================
def gen_rgb16(use_adam7:bool):
    writer = make_writer(use_adam7=use_adam7,greyscale=False, bitdepth=16)
    writer= png.Writer(width=WIDTH, height=HEIGHT, greyscale=False, alpha=False, bitdepth=BitDepth.BIT_16.value, interlace="adam7" if use_adam7 else False)

    rows = []

    for y in range(HEIGHT):
        row = []
        for x in range(WIDTH):
            r = (x * 65535) // (WIDTH - 1)
            g = (y * 65535) // (HEIGHT - 1)
            b = ((x + y) * 65535) // (WIDTH + HEIGHT - 2)
            row.extend([r, g, b])
        rows.append(row)

    return writer, rows


def gen_rgba16(use_adam7:bool):
    writer = make_writer(use_adam7=use_adam7,greyscale=False, alpha=True, bitdepth=16)
    writer= png.Writer(width=WIDTH, height=HEIGHT, greyscale=False, alpha=True, bitdepth=BitDepth.BIT_16.value, interlace="adam7" if use_adam7 else False)

    rows = []

    for y in range(HEIGHT):
        row = []
        for x in range(WIDTH):
            r = (x * 65535) // (WIDTH - 1)
            g = (y * 65535) // (HEIGHT - 1)
            b = ((x + y) * 65535) // (WIDTH + HEIGHT - 2)
            a = 65535
            row.extend([r, g, b, a])
        rows.append(row)

    return writer, rows


def gen_gray16(use_adam7:bool):
    x = np.linspace(0, 65535, WIDTH, dtype=np.uint16)
    y = np.linspace(0, 65535, HEIGHT, dtype=np.uint16)
    xx, yy = np.meshgrid(x, y)
    rows = ((xx + yy) // 2).astype(np.uint16).tolist()
    writer= png.Writer(width=WIDTH, height=HEIGHT, greyscale=True, alpha=False, bitdepth=BitDepth.BIT_16.value, interlace="adam7" if use_adam7 else False)

    writer = make_writer(use_adam7=use_adam7,greyscale=True, bitdepth=16)
    return writer, rows

def gen_gray16_alpha(use_adam7:bool):
    x = np.linspace(0, 65535, WIDTH, dtype=np.uint16)
    y = np.linspace(0, 65535, HEIGHT, dtype=np.uint16)

    xx, yy = np.meshgrid(x, y)

    gray = ((xx + yy) // 2).astype(np.uint16)

    # Alpha gradient
    alpha = xx.astype(np.uint16)

    # Interleave Gray + Alpha
    ga = np.stack((gray, alpha), axis=-1)

    # PyPNG attend:
    # [G,A,G,A,G,A,...]
    rows = ga.reshape(HEIGHT, WIDTH * 2).tolist()
    writer= png.Writer(width=WIDTH, height=HEIGHT, greyscale=True, alpha=True, bitdepth=BitDepth.BIT_16.value, interlace="adam7" if use_adam7 else False)

    return writer, rows
def gen_indexed(use_adam7: bool):
    # 1) Palette RGBA (OBLIGATOIRE pour INDEXED + alpha)
    palette = []
    for i in range(256):
        r = i
        g = 255 - i
        b = (i * 2) % 256
        palette.append((r, g, b))

    # 2) Writer PyPNG (IMPORTANT: palette=...)
    writer = png.Writer(width=WIDTH,height=HEIGHT,bitdepth=8,palette=palette,greyscale=False,alpha=False,interlace="adam7" if use_adam7 else False)   # ⚠️ important : alpha via palette, pas iciinterlace="adam7" if use_adam7 else False


    # 3) Image = indices uniquement (0..255)
    rows = []
    for y in range(HEIGHT):
        row = []
        for x in range(WIDTH):
            row.append((x + y) % 256)  # index palette
        rows.append(row)

    return writer, rows

def gen_indexed_alpha(use_adam7: bool):
    # 1) Palette RGBA (OBLIGATOIRE pour INDEXED + alpha)
    palette = []
    for i in range(256):
        r = i
        g = 255 - i
        b = (i * 2) % 256
        a = i  # alpha variable (0->opaque transparent graduel)
        palette.append((r, g, b, a))

    # 2) Writer PyPNG (IMPORTANT: palette=...)
    writer = png.Writer(width=WIDTH,height=HEIGHT,bitdepth=8,palette=palette,greyscale=False,alpha=False,interlace="adam7" if use_adam7 else False)   # ⚠️ important : alpha via palette, pas iciinterlace="adam7" if use_adam7 else False


    # 3) Image = indices uniquement (0..255)
    rows = []
    for y in range(HEIGHT):
        row = []
        for x in range(WIDTH):
            row.append((x + y) % 256)  # index palette
        rows.append(row)

    return writer, rows



def get_png_generator(enc: PngEncoding):

    try:
        return PNG_GENERATORS[enc]

    except KeyError:
        raise ValueError(
            f"no generator for encoding: {enc}"
        ) from None

PNG_GENERATORS = {
    # 8 bit
    PngEncoding.RGB_8                 : gen_rgb8,
    PngEncoding.RGB_ALPHA_8                : gen_rgba8,
    PngEncoding.RGB_TRNS_8            : gen_rgb_trns,

    PngEncoding.GRAYSCALE_8           : gen_gray8,
    PngEncoding.GRAYSCALE_ALPHA_8     : gen_gray_alpha8,
    PngEncoding.GRAYSCALE_TRNS_8      : gen_gray_trns,

    PngEncoding.INDEXED_8             : gen_indexed,
    PngEncoding.INDEXED_TRNS_8       : gen_indexed_alpha,

    # low bit
    PngEncoding.GRAYSCALE_1         : gen_gray_1,
    PngEncoding.GRAYSCALE_2         : gen_gray_2,
    PngEncoding.GRAYSCALE_4         : gen_gray_4,
    # 16 bit
    PngEncoding.RGB_16              : gen_rgb16,
    PngEncoding.RGB_ALPHA_16             : gen_rgba16,

    PngEncoding.GRAYSCALE_16        : gen_gray16,
    PngEncoding.GRAYSCALE_ALPHA_16  : gen_gray16_alpha,

}
# =========================================================
# SAVE
# =========================================================
def save(enc: PngEncoding, use_adam7 = USE_ADAM7):
    generator = get_png_generator(enc)
    writer, rows = generator(use_adam7=use_adam7)

    adam7 = "ADAM_7_"if use_adam7 else ""

    path = OUT_DIR / f"{adam7}{enc.name}.png"
    with open(path, "wb") as f:
        writer.write(f, rows)

    print(f"OK → {path.resolve()}")


# =========================================================
# RUN
# =========================================================
def run_all():
    re_create_directory(OUT_DIR)
    for enc in PngEncoding:
        if enc is not PngEncoding.UNKNOWN:
            try:
                save(enc,use_adam7=True)
                save(enc,use_adam7=False)
            except Exception as e:
                print_result_erreur(message=f"fail to gen file with encoding :",submessage=enc.name,value=f"{e}")



def print_content_dict(folder):
    folder = Path(folder)
    for filepath in folder.rglob("*"):
        if filepath.is_file() and filepath.suffix.lower() == ".png":

            print(f"# \'{filepath.name}\' : \'{folder.parent.name}\',")


if __name__ == "__main__":
    run_all()

    # verification que les fichiers généré coresponde a l'encoding souhaitére
    verify(OUT_DIR)
    #print_content_dict(OUT_DIR)
