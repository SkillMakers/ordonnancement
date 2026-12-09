# Ordonnancement des processus : exercices corrigés (FIFO, SJF, Round Robin)

Code de la vidéo **Ordonnancement des processus : exercices corrigés** de la chaîne
[IT Skills Maker](https://www.youtube.com/@ItSkillsMaker) : un seul lot de quatre processus, ordonnancé par
FIFO, SJF, SRTF, priorités (avec et sans préemption) et tourniquet, plus la famine, le vieillissement et les
entrées-sorties. Chaque diagramme de Gantt et chaque moyenne de la vidéo est calculé ici.

Python 3.11 ou plus récent, sans aucune bibliothèque. Exécuté avec Python 3.15.1 et Python 3.11.

## Lancer

```
python demo.py
python -m unittest -v test_ordonnancement
```

Les sorties réelles sont dans [`preuves/demo.txt`](preuves/demo.txt) et [`preuves/tests.txt`](preuves/tests.txt).

## Le lot de l'énoncé

| Processus | Arrivée | Durée | Priorité |
|---|---|---|---|
| P1 | 0 | 6 | 2 |
| P2 | 1 | 3 | 3 |
| P3 | 2 | 8 | 1 |
| P4 | 3 | 2 | 4 |

Priorité : plus le nombre est petit, plus le processus est prioritaire.

## Les fichiers

| Fichier | Ce qu'il montre |
|---|---|
| `ordonnancement.py` | les algorithmes : FIFO, SJF, SRTF, priorités, tourniquet (deux conventions), FIFO avec entrées-sorties, rotation et attente |
| `demo.py` | les exercices de la vidéo, exécutés : diagrammes de Gantt, temps de rotation et d'attente, moyennes |
| `test_ordonnancement.py` | 11 tests (GIVEN / WHEN / THEN) : les corrigés de la vidéo, et trois propriétés vérifiées sur 500 lots tirés au hasard |

## Le piège du tourniquet

Quand un processus arrive à l'instant exact où un autre termine son quantum, deux conventions existent : le nouveau
arrivant passe d'abord dans la file, ou le processus interrompu y retourne d'abord. Sur ce lot, avec un quantum de 2,
l'attente moyenne vaut 7,5 dans le premier cas et 7 dans le second. En partiel, écris ta convention sur la copie.
