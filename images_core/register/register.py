from images_core.converter.pcx.pcx_encoding_detector import PcxEncodingDetector
from images_core.detector_image.image_format_enum import ImageFormat
from images_core.converter.pcx.pcx_register import PCX_REGISTRY

REGISTRY = {
    ImageFormat.PCX : PCX_REGISTRY

}

IMAGE_ENCODING_REGISTRY = {
    ImageFormat.PCX : PcxEncodingDetector
}

