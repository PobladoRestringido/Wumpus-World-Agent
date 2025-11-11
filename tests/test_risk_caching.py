import sys, os

print("CWD:", os.getcwd())
print("sys.path:", sys.path[:5])


from working_memory import WorkingMemory
from P1Wumpus2025.agente import Square, PerceptionVector, Agente
import unittest


class RiskCachingTestCase(unittest.TestCase):

    def setUp(self) -> None:
        self.mem = Agente(4, 4)
        self.center = Square(1, 1)

    def test_asking_for_risk_contribution_from_unvisited_source_returns_zero(self):
        unvisited_square = Square(0, 0)
        empty_cache = {}

        risk_contribution = self.mem.get_total_combined_risk(unvisited_square)

        self.assertEqual(risk_contribution, 0)
        self.assertNotIn(unvisited_square, empty_cache)

    def test_safe_square_has_zero_risk(self):
        self.mem.map_percept(self.center, PerceptionVector())
        for n in self.center.neighbors(3, 3):
            self.assertEqual(self.mem.get_total_pit_risk(n), 0)
            self.assertEqual(self.mem.get_total_wumpus_risk(n), 0)
            self.assertEqual(self.mem.get_total_combined_risk(n), 0)

    def test_perception_sources_have_no_risk(self):
        self.mem.map_percept(Square(row=2, column=1), PerceptionVector(breeze=True))
        self.mem.map_percept(Square(row=2, column=3), PerceptionVector(stench=True))

        # Sources have no risk
        self.assertEqual(self.mem.get_total_combined_risk(Square(2, 1)), 0)
        self.assertEqual(self.mem.get_total_combined_risk(Square(2, 3)), 0)

    def test_marking_square_safe_updates_cached_risks(self):
        self.mem.map_percept(Square(row=2, column=1), PerceptionVector(breeze=True))
        self.mem.mark_safe(Square(1, 1))

        self.assertAlmostEqual(self.mem.get_pit_risk_contribution(Square(2, 1)), 1 / 3)

    def test_breeze_and_stench_make_neighbors_have_expected_risks(self):
        breeze_square = Square(2, 1)
        stench_square = Square(1, 3)

        self.mem.map_percept(breeze_square, PerceptionVector(breeze=True))
        self.mem.map_percept(stench_square, PerceptionVector(stench=True))
        self.mem.mark_safe(Square(1, 1))

        self.assertAlmostEqual(
            self.mem.get_total_pit_risk(Square(row=2, column=0)), 1 / 3
        )
        self.assertEqual(self.mem.get_total_wumpus_risk(Square(row=2, column=0)), 0)
        self.assertAlmostEqual(
            self.mem.get_total_combined_risk(Square(row=2, column=0)), 1 / 3
        )

        self.assertAlmostEqual(
            self.mem.get_total_wumpus_risk(Square(row=2, column=3)),
            1 / 3,
            msg="Square (2, 3) doesn't have the expected wumpus risk of 1/3",
        )
        self.assertEqual(self.mem.get_total_pit_risk(Square(row=2, column=3)), 0)
        self.assertAlmostEqual(
            self.mem.get_total_combined_risk(Square(row=2, column=3)), 1 / 3
        )

        self.assertAlmostEqual(
            self.mem.get_total_combined_risk(Square(row=2, column=2)), 1 / 3
        )

    def test_marking_source_with_breeze_initializes_pit_risk_caches_for_neighbors(self):
        breeze_source = Square(2, 1)
        self.mem.map_percept(breeze_source, PerceptionVector(breeze=True))
        neighbors = breeze_source.neighbors(self.mem.n_rows, self.mem.n_columns)

        self.assertTrue(
            all(
                (
                    n in self.mem._pit_total_risk_cache
                    and self.mem._pit_total_risk_cache[n] == 0.25
                )
                for n in neighbors
            )
        )

    def test_risk_caches_show_expected_values_after_series_perceptions_and_decisions(
        self,
    ):
        self.mem.map_percept(Square(0, 0), PerceptionVector())
        self.mem.tomarDecision()
        self.mem.map_percept(Square(1, 0), PerceptionVector())
        self.mem.tomarDecision()
        self.mem.map_percept(Square(1, 1), PerceptionVector(breeze=True))
        self.mem.tomarDecision()

        self.assertEqual(self.mem._unvisited_neighbor_count_cache[Square(1, 1)], 3)
        self.assertEqual(self.mem.get_unsafe_neighbor_count(Square(1, 1)), 2)
        self.assertEqual(self.mem._pit_risk_contribution_cache[Square(1, 1)], 0.5)

        self.mem = Agente(4, 4)
        self.mem.map_percept(Square(0, 0), PerceptionVector())
        self.mem.tomarDecision()
        self.mem.map_percept(Square(1, 0), PerceptionVector())
        self.mem.tomarDecision()
        self.mem.map_percept(Square(1, 1), PerceptionVector(stench=True))
        self.mem.tomarDecision()

        self.assertEqual(self.mem._unvisited_neighbor_count_cache[Square(1, 1)], 3)
        self.assertEqual(self.mem._wumpus_risk_contribution_cache[Square(1, 1)], 0.5)

    def test_potential_pit_with_multiple_breeze_sources_has_combined_risk_factor(self):
        self.mem.map_percept(Square(2, 2), PerceptionVector())
        self.mem.map_percept(Square(1, 1), PerceptionVector(breeze=True))
        self.mem.map_percept(Square(0, 2), PerceptionVector(breeze=True))

        self.assertEqual(self.mem.get_total_combined_risk(Square(0, 1)), 1)

    def test_potential_wumpus_with_multiple_breeze_sources_has_combined_risk_factor(
        self,
    ):
        self.mem.map_percept(Square(2, 2), PerceptionVector())
        self.mem.map_percept(Square(1, 1), PerceptionVector(stench=True))
        self.mem.map_percept(Square(0, 2), PerceptionVector(stench=True))

        self.assertEqual(self.mem.get_total_combined_risk(Square(0, 1)), 1)

    def test_pit_risk_contribution_for_overlapping_case_properly_calculated(self):
        """
        Based on test run.
        """

        self.mem.map_percept(Square(0, 2), PerceptionVector(stench=True))
        self.mem.tomarDecision()
        self.mem.map_percept(Square(0, 2), PerceptionVector(stench=True, scream=True))
        self.mem.tomarDecision()

        self.mem.map_percept(Square(1, 2), PerceptionVector(breeze=True))
        self.mem.tomarDecision()
        self.mem.tomarDecision()

        self.mem.map_percept(Square(0, 1), PerceptionVector(breeze=True))

        self.assertEqual(self.mem.get_pit_risk_contribution(Square(0, 1)), 0.5)
        self.assertEqual(self.mem.get_total_combined_risk(Square(0, 0)), 0.5)
        self.assertAlmostEqual(
            self.mem.get_total_combined_risk(Square(1, 1)), 1 / 3 + 0.5
        )
        self.assertAlmostEqual(self.mem.get_total_pit_risk(Square(1, 1)), 1 / 3 + 0.5)

        self.assertAlmostEqual(self.mem.get_pit_risk_contribution(Square(1, 2)), 1 / 3)

        # the test run continued
        self.mem.map_percept(Square(0, 3), PerceptionVector())
        self.mem.map_percept(Square(1, 3), PerceptionVector())
        self.mem.map_percept(Square(2, 3), PerceptionVector(breeze=True))

        self.assertEqual(self.mem.get_pit_risk_contribution(Square(2, 3)), 0.5)
        self.assertEqual(self.mem.get_total_pit_risk(Square(2, 2)), 1)
        self.assertEqual(self.mem.get_total_pit_risk(Square(3, 3)), 0.5)


if __name__ == "__main__":
    unittest.main()
