import enum
from pathlib import Path

from images_core.interface.base_encoding_detector import BaseEncodingDetector
from images_core.utils.file_utils import load_binary_file
from images_core.detector_image.image_format_detector import ImageFormatDetector
from images_core.detector_image.select_encoding_detector import EncodingDetector

from images_core.Encoder.pcx_256_Encoder import Pcx256Encoder
from images_core.detector_encoding.select_decoder import DecoderFactory
from images_core.interface.base_Image_decoder import BaseImageDecoder
from images_core.detector_image.image_format_enum import ImageFormat
from images_core.domain_image.pcx_Image_data import PCXImage


class PiplineImageToPcx256:
    @staticmethod
    def process(path:str) -> bytes:

        data: bytes = load_binary_file(Path(path))

        image_format_enum: ImageFormat = ImageFormatDetector.detect(data)

        image_detector: BaseEncodingDetector = EncodingDetector.get(image_format_enum)

        encoding_enum: enum = image_detector.detect(data)

        decoder: BaseImageDecoder = DecoderFactory.get(image_format_enum, encoding_enum)

        image: PCXImage = decoder.to_image(data)

        binary_pcx_256: bytes = Pcx256Encoder.image_to_pcx256(image)
        return binary_pcx_256
