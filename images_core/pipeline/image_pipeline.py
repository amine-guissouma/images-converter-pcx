import enum
from pathlib import Path

from images_core.core.interface.base_encoding_detector import BaseEncodingDetector
from images_core.infrastructure.file_utils import load_binary_file
from images_core.core.detection.image_format_detector import ImageFormatDetector
from images_core.core.detection.encoding_detector import EncodingDetector

from images_core.encoder.pcx_256_Encoder import Pcx256Encoder
from images_core.core.detection.decoder_factory import DecoderFactory
from images_core.core.interface.base_Image_decoder import BaseImageDecoder
from images_core.core.detection.image_format_enum import ImageFormat
from images_core.domain.image import PCXImage


from pathlib import Path
import enum

from images_core.core.detection.image_format_enum import ImageFormat
from images_core.core.interface.base_Image_decoder import BaseImageDecoder
from images_core.core.interface.base_encoding_detector import BaseEncodingDetector
from images_core.domain.image import PCXImage
from images_core.encoder.pcx_256_Encoder import Pcx256Encoder
from images_core.infrastructure.file_utils import load_binary_file
from images_core.core.detection.image_format_detector import ImageFormatDetector
from images_core.core.detection.encoding_detector import EncodingDetector
from images_core.core.detection.decoder_factory import DecoderFactory

from images_core.infrastructure.logging.perf_logger import measure_perf


class PiplineImageToPcx256:

    # =========================================================
    # PUBLIC
    # =========================================================
    @staticmethod
    @measure_perf("PIPELINE", "process")
    def process(path: str) -> bytes:

        data = PiplineImageToPcx256._load(path)

        image_format = PiplineImageToPcx256._detect_format(data)

        encoding = PiplineImageToPcx256._detect_encoding(data, image_format)

        decoder = PiplineImageToPcx256._get_decoder(image_format, encoding)

        image = PiplineImageToPcx256._decode(decoder, data)

        return PiplineImageToPcx256._encode(image)

    # =========================================================
    # STEPS
    # =========================================================

    @staticmethod
    @measure_perf("PIPELINE", "load file")
    def _load(path: str) -> bytes:
        return load_binary_file(Path(path))

    @staticmethod
    @measure_perf("PIPELINE", "detect format")
    def _detect_format(data: bytes) -> ImageFormat:
        return ImageFormatDetector.detect(data)

    @staticmethod
    @measure_perf("PIPELINE", "detect encoding")
    def _detect_encoding(data: bytes, image_format: ImageFormat) -> enum:
        detector: BaseEncodingDetector = EncodingDetector.get(image_format)
        return detector.detect(data)

    @staticmethod
    @measure_perf("PIPELINE", "get decoder")
    def _get_decoder(image_format: ImageFormat, encoding: enum) -> BaseImageDecoder:
        return DecoderFactory.get(image_format, encoding)

    @staticmethod
    @measure_perf("PIPELINE", "decode image")
    def _decode(decoder: BaseImageDecoder, data: bytes) -> PCXImage:
        return decoder.to_image(data)

    @staticmethod
    @measure_perf("PIPELINE", "encode pcx256")
    def _encode(image: PCXImage) -> bytes:
        return Pcx256Encoder.image_to_pcx256(image)