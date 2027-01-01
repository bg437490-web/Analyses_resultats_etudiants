"""Chargement des fichiers CSV."""

import os

import pandas as pd

COLONNES_ETUDIANTS = ["id_etudiant", "matricule", "prenom", "nom", "genre", "cohorte", "email"]
COLONNES_COURS = ["id_cours", "code_cours", "nom_cours", "credits", "semestre"]
COLONNES_NOTES = [
    "id_note", "id_etudiant", "id_cours", "controle_continu",
    "note_examen", "note_finale", "statut",
]


def _charger_table(dossier_donnees: str, nom_fichier: str, colonnes: list[str]) -> pd.DataFrame:
    """Lit un fichier CSV et vérifie ses colonnes.

    Args:
        dossier_donnees: dossier qui contient le fichier.
        nom_fichier: nom du fichier CSV.
        colonnes: colonnes obligatoires.

    Returns:
        La table lue.

    Raises:
        FileNotFoundError: si le fichier est absent.
        ValueError: si une colonne manque.
    """
    chemin = os.path.join(dossier_donnees, nom_fichier)
    if not os.path.isfile(chemin):
        raise FileNotFoundError(f"Fichier introuvable : {chemin!r}.")
    table = pd.read_csv(chemin)
    manquantes = [colonne for colonne in colonnes if colonne not in table.columns]
    if manquantes:
        raise ValueError(f"Colonnes manquantes dans {nom_fichier} : {', '.join(manquantes)}.")
    return table


def charger_etudiants(dossier_donnees: str) -> pd.DataFrame:
    """Charge etudiants.csv.

    Args:
        dossier_donnees: dossier des données.

    Returns:
        La table des étudiants.

    Raises:
        FileNotFoundError: si le fichier est absent.
        ValueError: si une colonne manque.
    """
    return _charger_table(dossier_donnees, "etudiants.csv", COLONNES_ETUDIANTS)


def charger_cours(dossier_donnees: str) -> pd.DataFrame:
    """Charge cours.csv.

    Args:
        dossier_donnees: dossier des données.

    Returns:
        La table des cours.

    Raises:
        FileNotFoundError: si le fichier est absent.
        ValueError: si une colonne manque.
    """
    return _charger_table(dossier_donnees, "cours.csv", COLONNES_COURS)


def charger_notes(dossier_donnees: str) -> pd.DataFrame:
    """Charge notes.csv.

    Args:
        dossier_donnees: dossier des données.

    Returns:
        La table des notes.

    Raises:
        FileNotFoundError: si le fichier est absent.
        ValueError: si une colonne manque.
    """
    return _charger_table(dossier_donnees, "notes.csv", COLONNES_NOTES)