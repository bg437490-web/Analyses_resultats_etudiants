"""Point d'entrée."""

from .rapport import executer


def principal() -> None:
    """Lance la génération des rapports depuis donnees/ vers sorties/."""
    executer("donnees", "sorties")


if __name__ == "__main__":
    principal()