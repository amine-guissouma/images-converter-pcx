from pathlib import Path


from images_core.image_exception.image_exception import ErrorPathNotFound
from images_core.utils.security.path_validator import validate_path


def load_binary_file(path: Path) -> bytes:
    """
    Lit un fichier binaire de manière sécurisée.

    Raises:
        BadRequest:
            - fichier inexistant
            - fichier vide
    """

    p: Path = validate_path(path)

    if not p.exists():
        raise ErrorPathNotFound(f"File not found: {p}")

    if p.stat().st_size == 0:
        raise ErrorPathNotFound("Empty file")

    return p.read_bytes()



def save_pcx(path: str, data: bytes):

    # SAVE PCX FILE POUR DEBUG
    # --------------------------------------------------
    path: Path = validate_path(path)
    with open(path, "wb") as f:
        f.write(data)
    print(f"image save {Path(path)}")
