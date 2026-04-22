
from images_core.image_pipline.image_pipeline import PiplineImageToPcx256
from images_core.utils.file_utils import load_binary_file, save_pcx


path_src = "16_colors.pcx"

binary_pcx_256 = PiplineImageToPcx256.process(path_src)

path = "rebuild_256_colors.pcx"

save_pcx(path, binary_pcx_256)

