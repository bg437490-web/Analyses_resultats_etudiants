"""Génération des rapports texte."""

import os

import pandas as pd

from .analyse import resume_cours, resume_etudiants, resume_global
from .chargement import charger_cours, charger_etudiants, charger_notes


def formater_rapport_global(resume: dict) -> str:
    """Fabrique le texte du rapport global.

    Args:
        resume: les indicateurs globaux.

    Returns:
        Le texte du rapport.
    """
    texte = "RAPPORT GLOBAL\n==============\n"
    texte += "Étudiants           : " + str(resume["nb_etudiants"]) + "\n"
    texte += "Cours               : " + str(resume["nb_cours"]) + "\n"
    texte += "Notes enregistrées  : " + str(resume["nb_notes"]) + "\n"
    texte += "Notes évaluées      : " + str(resume["nb_evalues"]) + "\n"
    texte += "Moyenne générale    : " + format(resume["moyenne"], ".2f") + "\n"
    texte += "Taux de réussite    : " + format(resume["taux_reussite"], ".2f") + " %\n"
    return texte


def formater_rapport_cours(ligne: pd.Series) -> str:
    """Fabrique le texte du rapport d'un cours.

    Args:
        ligne: une ligne du résumé des cours.

    Returns:
        Le texte du rapport, avec n/a si le cours n'a pas de note.
    """
    texte = "RAPPORT DU COURS " + ligne["code_cours"] + "\n"
    texte += "Nom                 : " + ligne["nom_cours"] + "\n"
    texte += "Étudiants évalués   : " + str(int(ligne["nb_evalues"])) + "\n"
    if ligne["nb_evalues"] == 0:
        texte += "Moyenne             : n/a\n"
        texte += "Taux de réussite    : n/a %\n"
        texte += "Meilleure note      : n/a\n"
        texte += "Moins bonne note    : n/a\n"
    else:
        texte += "Moyenne             : " + format(ligne["moyenne"], ".2f") + "\n"
        texte += "Taux de réussite    : " + format(ligne["taux_reussite"], ".2f") + " %\n"
        texte += "Meilleure note      : " + format(ligne["meilleure"], ".2f") + "\n"
        texte += "Moins bonne note    : " + format(ligne["pire"], ".2f") + "\n"
    return texte


def formater_rapport_etudiant(ligne: pd.Series) -> str:
    """Fabrique le texte du rapport d'un étudiant.

    Args:
        ligne: une ligne du résumé des étudiants.

    Returns:
        Le texte du rapport, avec n/a si l'étudiant n'a pas de note.
    """
    texte = "RAPPORT DE " + ligne["nom_complet"] + "\n"
    texte += "Matricule           : " + ligne["matricule"] + "\n"
    texte += "Cohorte             : " + ligne["cohorte"] + "\n"
    texte += "Cours évalués       : " + str(int(ligne["nb_cours"])) + "\n"
    texte += "Cours validés       : " + str(int(ligne["nb_valides"])) + "\n"
    if ligne["nb_cours"] == 0:
        texte += "Moyenne générale    : n/a\n"
    else:
        texte += "Moyenne générale    : " + format(ligne["moyenne"], ".2f") + "\n"
    return texte


def ecrire_texte(chemin: str, texte: str) -> None:
    """Écrit un texte dans un fichier, en créant les dossiers manquants.

    Args:
        chemin: chemin du fichier.
        texte: contenu à écrire.

    Raises:
        OSError: si l'écriture est impossible.
    """
    dossier = os.path.dirname(chemin)
    if dossier:
        os.makedirs(dossier, exist_ok=True)
    fichier = open(chemin, "w", encoding="utf-8")
    fichier.write(texte)
    fichier.close()


def generer_rapports(
    etudiants: pd.DataFrame, cours: pd.DataFrame, notes: pd.DataFrame, dossier_sortie: str
) -> dict[str, int]:
    """Écrit tous les rapports.

    Args:
        etudiants: la table des étudiants.
        cours: la table des cours.
        notes: la table des notes.
        dossier_sortie: dossier où écrire les rapports.

    Returns:
        Le nombre de fichiers écrits par catégorie.

    Raises:
        ValueError: si aucune note n'est évaluée.
        OSError: si l'écriture est impossible.
    """
    # indicateurs globaux
    resume = resume_global(notes, etudiants, cours)

    # rapport global
    texte = formater_rapport_global(resume)
    ecrire_texte(os.path.join(dossier_sortie, "rapport_global.txt"), texte)

    # rapports par cours
    table_cours = resume_cours(notes, cours)
    for _, ligne in table_cours.iterrows():
        texte = formater_rapport_cours(ligne)
        ecrire_texte(os.path.join(dossier_sortie, "cours", ligne["code_cours"] + ".txt"), texte)

    # rapports par étudiant
    table_etudiants = resume_etudiants(notes, etudiants, cours)
    for _, ligne in table_etudiants.iterrows():
        texte = formater_rapport_etudiant(ligne)
        ecrire_texte(os.path.join(dossier_sortie, "etudiants", ligne["matricule"] + ".txt"), texte)

    return {"global": 1, "cours": len(table_cours), "etudiants": len(table_etudiants)}


def executer(dossier_donnees: str, dossier_sortie: str) -> None:
    """Charge les données, génère les rapports et affiche un message.

    Args:
        dossier_donnees: dossier des fichiers CSV.
        dossier_sortie: dossier des rapports.

    Raises:
        FileNotFoundError: si un fichier CSV est absent.
        ValueError: si les données sont invalides.
    """
    # chargement
    etudiants = charger_etudiants(dossier_donnees)
    cours = charger_cours(dossier_donnees)
    notes = charger_notes(dossier_donnees)
    nombres = generer_rapports(etudiants, cours, notes, dossier_sortie)
    print("Rapports écrits dans", dossier_sortie, ":", nombres)