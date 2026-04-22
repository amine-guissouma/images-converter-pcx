import sys
from pathlib import Path
from typing import List

from images_core.image_exception.image_exception import ForbiddenPath



# --------------------------------------------------
#  PATH SECURITY CONFIG
# --------------------------------------------------

def get_blocked_paths() -> List[Path]:
    """
    Retourne les dossiers système bloqués selon l'OS.
    Utilise pathlib pour uniformité cross-platform.
    """

    if sys.platform.startswith("win"):
        return [
            Path("C:/Windows").resolve(),
            Path("C:/Program Files").resolve(),
            Path("C:/Program Files (x86)").resolve(),
        ]

    elif sys.platform.startswith("darwin"):
        return [
            Path("/Applications").resolve(),
            Path("/System").resolve(),
            Path("/Library").resolve(),
            Path("/bin").resolve(),
            Path("/sbin").resolve(),
            Path("/private").resolve(),
        ]

    else:
        return [
            Path("/etc").resolve(),
            Path("/bin").resolve(),
            Path("/usr").resolve(),
            Path("/boot").resolve(),
        ]


BLOCKED_PATHS: List[Path] = get_blocked_paths()


# --------------------------------------------------
#  VALIDATION LOGIC
# --------------------------------------------------

def validate_path(path: str | Path) -> Path:
    """
    Valide un chemin fichier et bloque les accès systèmes sensibles.

    Args:
        path: chemin brut (string ou Path)

    Returns:
        Path résolu et sécurisé

    Raises:
        ForbiddenPath: si accès interdit
    """

    p = Path(path).resolve()

    for blocked in BLOCKED_PATHS:
        try:
            if str(p).startswith(str(blocked)):
                raise ForbiddenPath(
                    message="Accès interdit au dossier système",
                    details={
                        "blocked_path": str(blocked),
                        "input_path": str(p),
                        "reason": "system_directory_protection"
                    }
                )
        except Exception:
            continue

    return p