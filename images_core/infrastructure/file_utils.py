import shutil
from pathlib import Path

from colorama import Fore

from images_core.exception.image_exception import ErrorPathNotFound
from images_core.infrastructure.debug_print import print_result, print_result_erreur, print_result_ok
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



def save_pcx(path: str, data: bytes, error : bool = False ):

    # SAVE PCX FILE POUR DEBUG
    # --------------------------------------------------
    path: Path = validate_path(path)
    if error :

        print_result_erreur(message=f"pas de save" , value=path.resolve())
    else :
        # créer les dossiers parents si ils n'existent pas
        path.parent.mkdir(parents=True, exist_ok=True)

        # sauveagarde
        with open(path, "wb") as f:
            f.write(data)
        print_result_ok(message=f"save pcx file",  value= path.resolve(), submessage=path.name)





def delete_directory(path: Path|str):
    dossier = Path(path)

    if dossier.exists() and dossier.is_dir():
        shutil.rmtree(dossier)
        print_result("Dossier supprimé",dossier.resolve())
    else:
        print_result("Dossier inexistant",dossier.resolve())


def create_directory(path: Path|str):
    dossier = Path(path)
    dossier.mkdir(parents=True)
    print_result("Dossier Créé", dossier.resolve(),Fore.LIGHTGREEN_EX)


def re_create_directory(path: Path|str):
    delete_directory(path)
    create_directory(path)