"""Exercices corriges d'ordonnancement des processus : chaque diagramme de Gantt de la video est calcule ici.

Un processus est un tuple (nom, arrivee, duree) ou (nom, arrivee, duree, priorite).
Priorite : plus le nombre est PETIT, plus le processus est prioritaire (convention la plus courante en cours).
Chaque algorithme renvoie (gantt, fin) : gantt = liste de (nom, debut, fin) dans l'ordre, fin = {nom: instant de fin}.
Les tranches consecutives d'un meme processus sont fusionnees, comme on les dessine a la main.
"""


def _fusion(gantt):
    out = []
    for nom, a, b in gantt:
        if out and out[-1][0] == nom and out[-1][2] == a:
            out[-1] = (nom, out[-1][1], b)
        else:
            out.append((nom, a, b))
    return out


def fifo(ps):
    """Premier arrive, premier servi (FCFS), sans preemption."""
    t, gantt, fin = 0, [], {}
    for p in sorted(ps, key=lambda p: p[1]):
        nom, arr, d = p[0], p[1], p[2]
        t = max(t, arr)
        gantt.append((nom, t, t + d))
        t += d
        fin[nom] = t
    return gantt, fin


def _sans_preemption(ps, cle):
    """Squelette commun a SJF et a la priorite sans preemption : a chaque fin, on choisit parmi les prets."""
    t, gantt, fin, reste = 0, [], {}, list(ps)
    while reste:
        prets = [p for p in reste if p[1] <= t]
        if not prets:                     # processeur inoccupe jusqu'a la prochaine arrivee
            t = min(p[1] for p in reste)
            continue
        p = min(prets, key=cle)
        gantt.append((p[0], t, t + p[2]))
        t += p[2]
        fin[p[0]] = t
        reste.remove(p)
    return gantt, fin


def sjf(ps):
    """Le plus court d'abord, sans preemption. Egalite : le premier arrive."""
    return _sans_preemption(ps, lambda p: (p[2], p[1]))


def priorite(ps):
    """Priorite sans preemption. Egalite : le premier arrive."""
    return _sans_preemption(ps, lambda p: (p[3], p[1]))


def _avec_preemption(ps, cle, vieillissement=None):
    """Simulation unite de temps par unite de temps : a chaque instant, le pret de plus petite cle tourne.
    vieillissement = k : un processus pret gagne un niveau de priorite toutes les k unites d'attente."""
    reste = {p[0]: p[2] for p in ps}
    attente = {p[0]: 0 for p in ps}
    t, gantt, fin = 0, [], {}
    while len(fin) < len(ps):
        prets = [p for p in ps if p[1] <= t and p[0] not in fin]
        if not prets:
            t += 1
            continue
        bonus = (lambda p: attente[p[0]] // vieillissement) if vieillissement else (lambda p: 0)
        p = min(prets, key=lambda p: cle(p, reste[p[0]], bonus(p)))
        gantt.append((p[0], t, t + 1))
        reste[p[0]] -= 1
        for q in prets:
            if q[0] != p[0]:
                attente[q[0]] += 1
        t += 1
        if reste[p[0]] == 0:
            fin[p[0]] = t
    return _fusion(gantt), fin


def srtf(ps):
    """SJF avec preemption : le temps RESTANT le plus court. Egalite : le premier arrive."""
    return _avec_preemption(ps, lambda p, r, b: (r, p[1]))


def priorite_preemptive(ps, vieillissement=None):
    """Priorite avec preemption, et vieillissement optionnel (contre la famine)."""
    return _avec_preemption(ps, lambda p, r, b: (p[3] - b, p[1]), vieillissement)


def tourniquet(ps, q, nouveaux_d_abord=True):
    """Round Robin de quantum q.
    nouveaux_d_abord=True  : un processus qui arrive a l'instant ou une tranche se termine entre dans la file
                             AVANT celui qu'on vient d'interrompre (convention la plus repandue).
    nouveaux_d_abord=False : l'interrompu repasse d'abord, les nouveaux ensuite."""
    if q <= 0:
        raise ValueError("le quantum doit etre strictement positif")
    ps = sorted(ps, key=lambda p: p[1])
    reste = {p[0]: p[2] for p in ps}
    t, gantt, fin, file, i = 0, [], {}, [], 0

    def arrivees(jusqu_a, strict=False):
        nonlocal i
        while i < len(ps) and (ps[i][1] < jusqu_a if strict else ps[i][1] <= jusqu_a):
            file.append(ps[i][0])
            i += 1

    while len(fin) < len(ps):
        arrivees(t)
        if not file:
            t = ps[i][1]
            continue
        nom = file.pop(0)
        tranche = min(q, reste[nom])
        gantt.append((nom, t, t + tranche))
        t += tranche
        reste[nom] -= tranche
        arrivees(t, strict=True)          # arrives PENDANT la tranche : toujours avant l'interrompu
        if nouveaux_d_abord:
            arrivees(t)                   # arrives A L'INSTANT t : la convention decide
        if reste[nom]:
            file.append(nom)
        else:
            fin[nom] = t
        if not nouveaux_d_abord:
            arrivees(t)
    return _fusion(gantt), fin


def bilan(ps, gantt, fin):
    """Temps de rotation (fin - arrivee) et temps d'attente (rotation - duree) de chaque processus."""
    lignes = []
    for p in ps:
        rot = fin[p[0]] - p[1]
        lignes.append((p[0], fin[p[0]], rot, rot - p[2]))
    return lignes


def moyennes(lignes):
    n = len(lignes)
    return sum(l[2] for l in lignes) / n, sum(l[3] for l in lignes) / n


def changements_de_contexte(gantt):
    return len(gantt) - 1


# --- Exercice avec entrees-sorties : chaque processus alterne calcul et E/S (un seul processeur ; les E/S
# se font en parallele, sur un peripherique par processus, comme dans la plupart des sujets).

def fifo_es(ps):
    """ps : (nom, arrivee, [calcul, es, calcul, ...]). Ordonnancement FIFO : la file des prets est servie dans
    l'ordre ou les processus y entrent (arrivee, ou retour d'E/S). Renvoie (gantt, fin)."""
    phases = {nom: list(ph) for nom, _, ph in ps}
    pret_a = {nom: arr for nom, arr, _ in ps}       # instant ou le processus redevient pret
    ordre = {nom: k for k, (nom, _, _) in enumerate(ps)}
    t, gantt, fin = 0, [], {}
    while len(fin) < len(ps):
        prets = [n for n in pret_a if n not in fin and pret_a[n] <= t]
        if not prets:
            t = min(pret_a[n] for n in pret_a if n not in fin)
            continue
        nom = min(prets, key=lambda n: (pret_a[n], ordre[n]))
        calcul = phases[nom].pop(0)
        gantt.append((nom, t, t + calcul))
        t += calcul
        if phases[nom]:
            es = phases[nom].pop(0)
            pret_a[nom] = t + es
        else:
            fin[nom] = t
            pret_a[nom] = float("inf")
    return gantt, fin


def bilan_es(ps, fin):
    """Avec E/S : attente (dans la file des prets) = rotation - temps de calcul - temps d'E/S."""
    lignes = []
    for nom, arr, ph in ps:
        rot = fin[nom] - arr
        lignes.append((nom, fin[nom], rot, rot - sum(ph)))
    return lignes
