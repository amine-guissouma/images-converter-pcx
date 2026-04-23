import shutil
from pathlib import Path


from images_core.exception.image_exception import ErrorPathNotFound
from images_core.infrastructure.debug_print import print_result
from images_core.infrastructure.path_validator import validate_path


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

    # créer les dossiers parents si ils n'existent pas
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)
    print_result("Dossier image save",path.resolve())




def delete_directory(path: str):
    dossier = Path(path)

    if dossier.exists() and dossier.is_dir():
        shutil.rmtree(dossier)
        print_result("Dossier inexistant",dossier.resolve())
    else:
        print_result("Dossier inexistant",dossier.resolve())





