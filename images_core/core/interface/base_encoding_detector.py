import enum
from abc import ABC


class BaseEncodingDetector(ABC):
    @staticmethod
    def detect(data: bytes) -> enum:
        pass