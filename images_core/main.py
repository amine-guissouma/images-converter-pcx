from typing import Dict

from images_core.bootstrap.auto_register import auto_register
from images_core.pipeline.image_pipeline import PiplineImageToPcx256
from images_core.infrastructure.file_utils import save_pcx, delete_directory

auto_register("images_core.plugins")
folder_src = f"../_files_test/src/"
folder_out = f"../_files_test/out/"

# image input test
folder = str
image = str

FOLDER_IMAGE :Dict[ image,folder]= {
     "pcx16_packed.pcx" : "pcx",
}

# clean
delete_directory(folder_out)

for  file_name , folder in FOLDER_IMAGE.items():
    # prépare param
    file_src = f"{folder_src}/{folder}/{file_name}"

    file_name_list = file_name.split(".")

    file_out = f"{folder_out}/{folder}/{file_name_list[1]}_rebuild.{file_name_list[0]}.pcx"

    # process
    binary_pcx_256 = PiplineImageToPcx256.process(file_src)

    # create image pcx 256
    save_pcx(file_out, binary_pcx_256)
    print("--------------------------------------------------")


