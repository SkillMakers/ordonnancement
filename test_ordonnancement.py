"""Tests des corriges de la video : python -m unittest -v test_ordonnancement"""
import random
import unittest

from ordonnancement import (bilan, bilan_es, changements_de_contexte, fifo, fifo_es, moyennes, priorite,
                            priorite_preemptive, sjf, srtf, tourniquet)

LOT = [("P1", 0, 6, 2), ("P2", 1, 3, 3), ("P3", 2, 8, 1), ("P4", 3, 2, 4)]


def attente_moyenne(ps, algo):
    g, f = algo(ps)
    return moyennes(bilan(ps, g, f))[1]


def lot_aleatoire(rng, n=5):
    return [(f"P{k}", rng.randint(0, 10), rng.randint(1, 8), rng.randint(1, 4)) for k in range(1, n + 1)]


class TestCorrigesDeLaVideo(unittest.TestCase):
    def test_moyennes_du_lot(self):
        # GIVEN le lot de l'enonce
        attendu = {fifo: 6.5, sjf: 4.75, srtf: 3.75, priorite: 7.75, priorite_preemptive: 8.75}
        for algo, moy in attendu.items():
            # WHEN / THEN
            self.assertAlmostEqual(attente_moyenne(LOT, algo), moy, msg=algo.__name__)

    def test_gantt_srtf(self):
        # WHEN
        g, _ = srtf(LOT)
        # THEN P1 est interrompu a 1 par P2 (3 restant contre 5)
        self.assertEqual(g, [("P1", 0, 1), ("P2", 1, 4), ("P4", 4, 6), ("P1", 6, 11), ("P3", 11, 19)])

    def test_tourniquet_les_deux_conventions(self):
        # WHEN
        a = attente_moyenne(LOT, lambda p: tourniquet(p, 2, True))
        b = attente_moyenne(LOT, lambda p: tourniquet(p, 2, False))
        # THEN la convention a l'instant 2 change le corrige
        self.assertEqual((a, b), (7.5, 7.0))

    def test_quantum_trop_grand_redonne_fifo(self):
        # GIVEN un quantum plus grand que la plus longue duree
        # WHEN / THEN
        self.assertEqual(tourniquet(LOT, 9), fifo(LOT))

    def test_quantum_un_multiplie_les_changements(self):
        # WHEN / THEN
        self.assertEqual(changements_de_contexte(tourniquet(LOT, 1)[0]), 15)

    def test_quantum_nul_refuse(self):
        # WHEN / THEN
        self.assertRaises(ValueError, tourniquet, LOT, 0)

    def test_famine_et_vieillissement(self):
        # GIVEN P4 de priorite 4 et un flot de processus de priorite 1
        flot = [("P4", 0, 2, 4)] + [(f"Q{k}", 3 * (k - 1), 3, 1) for k in range(1, 9)]
        # WHEN
        sans = next(a for n, a, b in priorite_preemptive(flot)[0] if n == "P4")
        avec = next(a for n, a, b in priorite_preemptive(flot, 2)[0] if n == "P4")
        # THEN
        self.assertEqual((sans, avec), (24, 6))

    def test_entrees_sorties(self):
        # GIVEN
        es = [("P1", 0, [4, 6, 3]), ("P2", 1, [3, 2, 2]), ("P3", 2, [2])]
        # WHEN
        g, f = fifo_es(es)
        # THEN
        self.assertEqual(g, [("P1", 0, 4), ("P2", 4, 7), ("P3", 7, 9), ("P2", 9, 11), ("P1", 11, 14)])
        self.assertEqual([l[3] for l in bilan_es(es, f)], [1, 3, 5])


class TestProprietes(unittest.TestCase):
    """Proprietes vraies sur 500 lots tires au hasard : elles verifient les algorithmes, pas un seul exemple."""

    def setUp(self):
        rng = random.Random(2026)
        self.lots = [lot_aleatoire(rng) for _ in range(500)]

    def test_srtf_jamais_pire_que_les_autres(self):
        # WHEN / THEN : SRTF minimise l'attente moyenne (resultat classique)
        for ps in self.lots:
            m = attente_moyenne(ps, srtf)
            for algo in (fifo, sjf, priorite, lambda p: tourniquet(p, 2)):
                self.assertLessEqual(m, attente_moyenne(ps, algo) + 1e-9)

    def test_attentes_positives_et_temps_conserve(self):
        for ps in self.lots:
            for algo in (fifo, sjf, srtf, priorite, priorite_preemptive, lambda p: tourniquet(p, 3)):
                # WHEN
                g, f = algo(ps)
                # THEN chaque processus recoit exactement sa duree, et personne n'attend un temps negatif
                for p in ps:
                    self.assertEqual(sum(b - a for n, a, b in g if n == p[0]), p[2])
                self.assertTrue(all(l[3] >= 0 for l in bilan(ps, g, f)))

    def test_jamais_deux_processus_en_meme_temps(self):
        for ps in self.lots:
            for algo in (fifo, sjf, srtf, priorite_preemptive, lambda p: tourniquet(p, 2, False)):
                # WHEN
                g, _ = algo(ps)
                # THEN les tranches du Gantt ne se chevauchent pas
                g = sorted(g, key=lambda x: x[1])
                self.assertTrue(all(g[k][2] <= g[k + 1][1] for k in range(len(g) - 1)))


if __name__ == "__main__":
    unittest.main()
