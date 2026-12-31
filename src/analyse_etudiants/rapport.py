"""Génération des rapports texte."""

import os

from .analyse import est_valide, notes_evaluees, resume_cours, resume_etudiants
from .chargement import charger_cours, charger_etudiants, charger_notes
from .analyse import est_valide, notes_evaluees, resume_cours, resume_etudiants, resume_global

def formater_rapport_global(resume):
    texte = "RAPPORT GLOBAL\n==============\n"
    texte += "Étudiants           : " + str(resume["nb_etudiants"]) + "\n"
    texte += "Cours               : " + str(resume["nb_cours"]) + "\n"
    texte += "Notes enregistrées  : " + str(resume["nb_notes"]) + "\n"
    texte += "Notes évaluées      : " + str(resume["nb_evalues"]) + "\n"
    texte += "Moyenne générale    : " + format(resume["moyenne"], ".2f") + "\n"
    texte += "Taux de réussite    : " + format(resume["taux_reussite"], ".2f") + " %\n"
    return texte

def formater_rapport_cours(ligne):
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

def formater_rapport_etudiant(ligne):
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

def ecrire_texte(chemin, texte):
    dossier = os.path.dirname(chemin)
    if dossier:
        os.makedirs(dossier, exist_ok=True)
    fichier = open(chemin, "w", encoding="utf-8")
    fichier.write(texte)
    fichier.close()

def generer_rapports(etudiants, cours, notes, dossier_sortie):
    # rapport global
    resume = resume_global(notes, etudiants, cours)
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


def executer(dossier_donnees, dossier_sortie):
    etudiants = charger_etudiants(dossier_donnees)
    cours = charger_cours(dossier_donnees)
    notes = charger_notes(dossier_donnees)
    nombres = generer_rapports(etudiants, cours, notes, dossier_sortie)
    print("Rapports écrits dans", dossier_sortie, ":", nombres)
