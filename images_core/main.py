from images_core.bootstrap.auto_register import auto_register
from images_core.pipeline.image_pipeline import PiplineImageToPcx256
from images_core.infrastructure.file_utils import save_pcx

auto_register("images_core.plugins")


path_src = "16_colors.pcx"

binary_pcx_256 = PiplineImageToPcx256.process(path_src)

path = "rebuild_256_colors.pcx"

save_pcx(path, binary_pcx_256)



