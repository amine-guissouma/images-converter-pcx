from enum import Enum


class BitDepth(Enum):
    """
       Profondeur de bits par canal.

   Définit la précision de chaque sample.
   """
    BIT_1 = 1
    BIT_2 = 2
    BIT_4 = 4
    BIT_8 = 8
    BIT_16 = 16

    UNKNOWN = -1

    @staticmethod
    def is_low_bit(bit_depth:BitDepth):
       return  bit_depth in (BitDepth.BIT_1 , BitDepth.BIT_2 , BitDepth.BIT_4)