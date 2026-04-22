from dataclasses import dataclass
from typing import List, Tuple

@dataclass
class PCXImage:
    width: int
    height: int
    pixels: List[int]
    palette: List[Tuple[int, int, int]]
