import sys, os

print("CWD:", os.getcwd())
print("sys.path:", sys.path[:5])


from working_memory import WorkingMemory
from square import Square
from perception_vector import PerceptionVector
import unittest


class RiskCachingTestCase(unittest.TestCase):

    def setUp(self) -> None:
        self.mem = WorkingMemory(4, 4)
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

        self.mem.map_percept(Square(row=2, column=1), PerceptionVector(breeze=True))
        self.mem.map_percept(Square(row=2, column=3), PerceptionVector(stench=True))
        self.mem.mark_safe(Square(1, 1))

        self.assertAlmostEqual(
            self.mem.get_total_pit_risk(Square(row=2, column=0)), 1 / 3
        )
        self.assertEqual(self.mem.get_total_wumpus_risk(Square(row=2, column=0)), 0)
        self.assertAlmostEqual(
            self.mem.get_total_combined_risk(Square(row=2, column=0)), 1 / 3
        )

        self.assertAlmostEqual(
            self.mem.get_total_wumpus_risk(Square(row=1, column=3)),
            1 / 3,
            msg="Square (1, 3) doesn't have the expected wumpus risk of 1/3",
        )
        self.assertEqual(self.mem.get_total_pit_risk(Square(row=1, column=3)), 0)
        self.assertAlmostEqual(
            self.mem.get_total_combined_risk(Square(row=1, column=3)), 1 / 3
        )

        self.assertAlmostEqual(
            self.mem.get_total_combined_risk(Square(row=2, column=2)), 2 / 3
        )


if __name__ == "__main__":
    unittest.main()
