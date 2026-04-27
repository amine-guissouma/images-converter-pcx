from typing import Dict

from images_core.bootstrap.auto_register import auto_register
from images_core.exception.image_exception import TooManyColorsError
from images_core.infrastructure.debug_print import print_result_erreur
from images_core.infrastructure.logging.perf_logger import measure
from images_core.pipeline.image_pipeline import PiplineImageToPcx256
from images_core.infrastructure.file_utils import save_pcx, delete_directory

auto_register("images_core.plugins")

folder_src = "../_files_test/src/"
folder_out = "../_files_test/out/"

FOLDER_IMAGE: Dict[str, str] = {
    # traitement  ok
    "pcx16_packed.pcx": "pcx",
    "png_indexed_alpha.png": "png",
    "png_Rgb.png": "png",
    "PngINDEXED.png": "png",


}

# clean output
delete_directory(folder_out)


def run_pipeline():
    measure("TOTAL PIPELINE","START", lambda: None)

    for file_name, folder in FOLDER_IMAGE.items():
        file_src = f"{folder_src}/{folder}/{file_name}"
        name, ext = file_name.split(".")

        file_out = f"{folder_out}/{folder}/{name}_rebuild.pcx"
        force =False

        print(f"\n🚀--------------- start process - {file_name} ----------------------🚀")

        if not force:
            try:
                binary_pcx_256 = measure(f"{file_name}","PIPELINE" ,lambda:PiplineImageToPcx256.process(file_src,force=force)
        )
            except TooManyColorsError as e_too_many_colors:
                force =True
                print_result_erreur("[ erreur | sans ->  force ] ", e_too_many_colors)

            except Exception as e :
                print_result_erreur("[ erreur inatendue | sans ->  force ] ", e)


        if  force :
            try:
                print(f"\n🚀 reprise du process with force - {file_name}")

                binary_pcx_256 = measure(f"{file_name}", "PIPELINE",
                    lambda: PiplineImageToPcx256.process(file_src, force=force)
                )
            except TooManyColorsError as e_too_many_colors:
                print_result_erreur("[ erreur | avec ->  force ] ", e_too_many_colors)

            except Exception as e:
                print_result_erreur("[ erreur inatendue | avec ->  force ] ", e)

            finally:
                force = False

        # save step (optionally included or not)
        measure(f"{file_name}","SAVE", lambda: save_pcx(file_out, binary_pcx_256) )
        print(f"----------------- end  process - {file_name} -----------------------\n")

    measure("TOTAL PIPELINE ","END", lambda: None)


if __name__ == "__main__":
    run_pipeline()

print("\nfin de process")

# perf_logs_2026-04-23_12-12-30.log