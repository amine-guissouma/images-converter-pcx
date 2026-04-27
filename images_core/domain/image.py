from dataclasses import dataclass
from typing import List, Tuple

@dataclass
class PCXImage:
    width: int
    height: int
    pixels: List[int]
    palette: Palette

@dataclass(frozen=True)
class Color:
    """ Représente un pixel RGB."""
    r: int
    g: int
    b: int


@dataclass
class Palette:
    """ Représente une palette de couleurs. Chaque entrée correspond à un Color. """
    colors: List[Color]
