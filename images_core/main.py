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
    #  "pcx16_packed.pcx": "pcx",
    # png
    "png_indexed_alpha.png": "png",
    "PngINDEXED.png": "png",
    # "png_encoding_RGBA.png": "png",
    "PNG_RGBA_Adam7.png": "png",          # OK

    # png générer
# # TODO ENCODING
#
# # TODO lOW BIT
# "GRAYSCALE_1.png" : "png_generated",
# "GRAYSCALE_2.png" : "png_generated",
# "GRAYSCALE_4.png" : "png_generated",
#
# # TODO 8 BIT
# "GRAYSCALE_8.png" : "png_generated",
# "GRAYSCALE_ALPHA_8.png" : "png_generated",
# "GRAYSCALE_TRNS_8.png" : "png_generated",
#
# "INDEXED_8.png" : "png_generated",
# "INDEXED_TRNS_8.png" : "png_generated",
#
# "RGB_8.png" : "png_generated",
# "RGB_ALPHA_8.png" : "png_generated",
# "RGB_TRNS_8.png" : "png_generated",
#
# # TODO 16 BIT
# "RGB_16.png" : "png_generated",
# "RGB_ALPHA_16.png" : "png_generated",
# "GRAYSCALE_16.png" : "png_generated",
# "GRAYSCALE_ALPHA_16.png" : "png_generated",
#
#
#
# # TODO ENCODING ADAM_7
#
# # TODO lOW BIT
# "ADAM_7_GRAYSCALE_1.png" :'png_generated',
# "ADAM_7_GRAYSCALE_2.png" :'png_generated',
# "ADAM_7_GRAYSCALE_4.png" :'png_generated',
#
# # TODO 8 BIT
# "ADAM_7_GRAYSCALE_8.png" :'png_generated',
# "ADAM_7_GRAYSCALE_ALPHA_8.png" :'png_generated',
# "ADAM_7_GRAYSCALE_TRNS_8.png" :'png_generated',
#
# "ADAM_7_INDEXED_8.png" :'png_generated',
# "ADAM_7_INDEXED_TRNS_8.png" :'png_generated',
#
# "ADAM_7_RGB_8.png" :'png_generated',
# "ADAM_7_RGB_ALPHA_8.png" :'png_generated',
# "ADAM_7_RGB_TRNS_8.png" :'png_generated',
#
# # TODO 16 BIT
# "ADAM_7_RGB_16.png" :'png_generated',
# "ADAM_7_RGB_ALPHA_16.png" :'png_generated',
# "ADAM_7_GRAYSCALE_16.png" :'png_generated',
# "ADAM_7_GRAYSCALE_ALPHA_16.png" :'png_generated',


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
            process_error = False
            try:
                binary_pcx_256 = measure(f"{file_name}","PIPELINE" ,lambda:PiplineImageToPcx256.process(file_src,force=force)
        )
            except TooManyColorsError as e_too_many_colors:
                force =True
                print_result_erreur("sans ->  force", e_too_many_colors)
                process_error = True

            except Exception as e :
                print_result_erreur("inatendue  sans ->  force", e)
                process_error = True


        if  force :
            process_error = False
            try:
                print(f"\n🚀 reprise du process with force - {file_name}")

                binary_pcx_256 = measure(f"{file_name}", "PIPELINE",
                    lambda: PiplineImageToPcx256.process(file_src, force=force)
                )
            except TooManyColorsError as e_too_many_colors:
                print_result_erreur("avec ->  force", e_too_many_colors)
                process_error = True

            except Exception as e:
                print_result_erreur("inatendue  avec ->  force", e)
                process_error = True

            finally:
                force = False

        if not process_error:
            print("")
            measure(f"{file_name}","SAVE", lambda: save_pcx(path=file_out,data= binary_pcx_256,error=process_error,) )
        # print(print_result_erreur("[ erreur | process ->  pas de savec ] ", f" {folder}/{file_name}_rebuild"))
        print(f"----------------- end  process - {file_name} -----------------------\n")

    measure("TOTAL PIPELINE ","END", lambda: None)


if __name__ == "__main__":
    run_pipeline()

print("\nfin de process")

# perf_logs_2026-04-23_12-12-30.log