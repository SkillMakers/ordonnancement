"""Les exercices de la video, executes : chaque diagramme de Gantt et chaque moyenne est calcule par le programme.

    python demo.py
"""
import sys

from ordonnancement import (bilan, bilan_es, changements_de_contexte, fifo, fifo_es, moyennes, priorite,
                            priorite_preemptive, sjf, srtf, tourniquet)

# Le lot de l'enonce : (nom, arrivee, duree, priorite) ; priorite 1 = la plus forte.
LOT = [("P1", 0, 6, 2), ("P2", 1, 3, 3), ("P3", 2, 8, 1), ("P4", 3, 2, 4)]

# Famine : P4 (priorite 4) arrive a 0 ; un flot de processus de priorite 1 arrive toutes les 3 unites.
FLOT = [("P4", 0, 2, 4)] + [(f"Q{k}", 3 * (k - 1), 3, 1) for k in range(1, 9)]

# Entrees-sorties : (nom, arrivee, [calcul, E/S, calcul, ...]).
ES = [("P1", 0, [4, 6, 3]), ("P2", 1, [3, 2, 2]), ("P3", 2, [2])]


def fmt(x):
    return f"{x:.2f}".rstrip("0").rstrip(".").replace(".", ",")


def afficher(titre, ps, gantt, fin, lignes=None):
    print(f"\n== {titre}")
    print("   gantt : " + " | ".join(f"{n} {a}-{b}" for n, a, b in gantt))
    lignes = lignes or bilan(ps, gantt, fin)
    for nom, f, rot, att in lignes:
        print(f"   {nom} : finit {f}, rotation {rot}, attente {att}")
    rot_m, att_m = moyennes(lignes)
    print(f"   rotation moyenne : {fmt(rot_m)}   attente moyenne : {fmt(att_m)}")
    return att_m


def main():
    print(f"Python {sys.version.split()[0]}")
    print("Lot : " + ", ".join(f"{n} (arrivee {a}, duree {d}, priorite {p})" for n, a, d, p in LOT))
    resume = []
    for titre, algo in [("FIFO", fifo), ("SJF sans preemption", sjf), ("SRTF", srtf),
                        ("Priorite sans preemption", priorite), ("Priorite avec preemption", priorite_preemptive)]:
        g, f = algo(LOT)
        resume.append((titre, afficher(titre, LOT, g, f)))
    for q, nouveaux, titre in [(2, True, "Tourniquet q=2 (nouveaux d'abord)"),
                               (2, False, "Tourniquet q=2 (interrompu d'abord)"),
                               (9, True, "Tourniquet q=9")]:
        g, f = tourniquet(LOT, q, nouveaux)
        resume.append((titre, afficher(titre, LOT, g, f)))
        print(f"   changements de contexte : {changements_de_contexte(g)}")
    g, f = tourniquet(LOT, 1)
    print(f"\n== Tourniquet q=1 : changements de contexte : {changements_de_contexte(g)}")

    print("\n== Famine : premier instant ou P4 tourne")
    for k, titre in [(None, "sans vieillissement"), (2, "vieillissement : +1 niveau toutes les 2 unites")]:
        g, _ = priorite_preemptive(FLOT, k)
        debut = next(a for n, a, b in g if n == "P4")
        print(f"   {titre} : P4 tourne a {debut}")

    g, f = fifo_es(ES)
    afficher("FIFO avec entrees-sorties", ES, g, f, bilan_es(ES, f))

    print("\n== Recapitulatif : attente moyenne")
    for titre, a in resume:
        print(f"   {titre:38} {fmt(a)}")


if __name__ == "__main__":
    main()
