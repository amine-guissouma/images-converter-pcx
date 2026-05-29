from enum import Enum


class BytesPerSample(Enum):
    """
    Nombre d'octets utilisés pour stocker un sample (canal).
    """
    ONE = 1
    TWO = 2
    UNKNOWN = -1
