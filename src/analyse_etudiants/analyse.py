"""Calculs sur les notes."""

import pandas as pd

SEUIL_VALIDATION = 10.0


def _verifier_note(note: float) -> None:
    """Vérifie qu'une note est un nombre entre 0 et 20.

    Args:
        note: la note à vérifier.

    Raises:
        TypeError: si la note n'est pas un nombre.
        ValueError: si la note n'est pas comprise entre 0 et 20.
    """
    if not isinstance(note, (int, float)):
        raise TypeError(f"La note doit être un nombre, pas {type(note).__name__}.")
    if not 0 <= note <= 20:
        raise ValueError(f"Note invalide : {note!r} (entre 0 et 20 attendu).")


def calculer_note_finale(controle_continu: float, examen: float) -> float:
    """Calcule la note finale : 40 % contrôle continu et 60 % examen.

    Args:
        controle_continu: note de contrôle continu, entre 0 et 20.
        examen: note d'examen, entre 0 et 20.

    Returns:
        La note finale arrondie à deux décimales.

    Raises:
        TypeError: si une note n'est pas un nombre.
        ValueError: si une note n'est pas comprise entre 0 et 20.
    """
    _verifier_note(controle_continu)
    _verifier_note(examen)
    return round(0.4 * controle_continu + 0.6 * examen, 2)


def est_valide(note: float) -> bool:
    """Indique si une note finale valide le cours.

    Args:
        note: la note finale.

    Returns:
        True si le cours est validé, False sinon.
    """
    return note > SEUIL_VALIDATION


def taux_reussite(notes_finales: pd.Series) -> float:
    """Calcule le pourcentage de notes qui valident le cours.

    Args:
        notes_finales: les notes finales, sans les absents.

    Returns:
        Le taux de réussite, entre 0 et 100.

    Raises:
        ValueError: si la série est vide.
    """
    if len(notes_finales) == 0:
        raise ValueError("Taux de réussite impossible : la série de notes est vide.")
    valides = sum(est_valide(note) for note in notes_finales)
    return 100 * valides / len(notes_finales)


def notes_evaluees(notes: pd.DataFrame) -> pd.DataFrame:
    """Retire les absents, qui n'ont pas de note finale.

    Args:
        notes: la table des notes.

    Returns:
        La table des notes qui ont une note finale.
    """
    # dropna enlève les lignes dont la note finale est vide (les absents)
    return notes.dropna(subset=["note_finale"])


def resume_cours(notes: pd.DataFrame, cours: pd.DataFrame) -> pd.DataFrame:
    """Calcule les statistiques de chaque cours.

    Args:
        notes: la table des notes.
        cours: la table des cours.

    Returns:
        Une table avec une ligne par cours (nan si le cours n'a pas de note).
    """
    resultats = []
    evaluees = notes_evaluees(notes)
    # itertuples parcourt la table cours ligne par ligne
    for un_cours in cours.itertuples():
        # on garde les notes finales des lignes dont id_cours est celui du cours
        notes_finales = evaluees.loc[evaluees["id_cours"] == un_cours.id_cours, "note_finale"]
        # un cours sans note (OPT201) n'a ni moyenne ni meilleure note : on met nan (« pas un nombre »)
        a_des_notes = len(notes_finales) > 0
        resultats.append({
            "id_cours": un_cours.id_cours,
            "code_cours": un_cours.code_cours,
            "nom_cours": un_cours.nom_cours,
            "nb_evalues": len(notes_finales),
            "moyenne": notes_finales.mean() if a_des_notes else float("nan"),
            "taux_reussite": taux_reussite(notes_finales) if a_des_notes else float("nan"),
            "meilleure": notes_finales.max() if a_des_notes else float("nan"),
            "pire": notes_finales.min() if a_des_notes else float("nan"),
        })
    return pd.DataFrame(resultats)


def resume_etudiants(
    notes: pd.DataFrame, etudiants: pd.DataFrame, cours: pd.DataFrame
) -> pd.DataFrame:
    """Calcule les résultats de chaque étudiant.

    Args:
        notes: la table des notes.
        etudiants: la table des étudiants.
        cours: la table des cours.

    Returns:
        Une table avec une ligne par étudiant (moyenne nan s'il n'a pas de note).
    """
    evaluees = notes_evaluees(notes)
    resultats = []
    for un_etudiant in etudiants.itertuples():
        # les lignes de notes de cet étudiant seulement
        siennes = evaluees[evaluees["id_etudiant"] == un_etudiant.id_etudiant]
        resultats.append({
            "id_etudiant": un_etudiant.id_etudiant,
            "matricule": un_etudiant.matricule,
            "nom_complet": f"{un_etudiant.prenom} {un_etudiant.nom}",
            "cohorte": un_etudiant.cohorte,
            "nb_cours": len(siennes),
            "nb_valides": int(sum(est_valide(s) for s in siennes["note_finale"])),
            "moyenne": siennes["note_finale"].mean() if len(siennes) else float("nan"),
        })
    return pd.DataFrame(resultats)


def resume_global(
    notes: pd.DataFrame, etudiants: pd.DataFrame, cours: pd.DataFrame
) -> dict:
    """Calcule les indicateurs globaux.

    Args:
        notes: la table des notes.
        etudiants: la table des étudiants.
        cours: la table des cours.

    Returns:
        Un dictionnaire des effectifs, de la moyenne et du taux de réussite.

    Raises:
        ValueError: si aucune note n'est évaluée.
    """
    evaluees = notes_evaluees(notes)
    return {
        "nb_etudiants": len(etudiants),
        "nb_cours": len(cours),
        "nb_notes": len(notes),
        "nb_evalues": len(evaluees),
        "moyenne": evaluees["note_finale"].mean(),
        "taux_reussite": taux_reussite(evaluees["note_finale"]),
    }