from working_memory import WorkingMemory
from square import Square
from perception_vector import PerceptionVector
import unittest


class RiskCachingTestCase(unittest.TestCase):

    def setUp(self) -> None:
        self.mem = WorkingMemory(3, 3)
        self.center = Square(1, 1)

    def test_asking_for_risk_contribution_from_unvisited_source_returns_zero(self):
        unvisited_square = Square(0, 0)
        empty_cache = {}

        risk_contribution = self.mem._generic_risk_contribution(
            source=unvisited_square, cache=empty_cache, condition=lambda x: True
        )

        self.assertEqual(risk_contribution, 0)
        self.assertNotIn(unvisited_square, empty_cache)

    def test_safe_square_has_zero_risk(self):
        self.mem.map_percept(self.center, PerceptionVector())
        for n in self.center.neighbors(3, 3):
            self.assertEqual(self.mem.total_pit_risk(n), 0)
            self.assertEqual(self.mem.total_wumpus_risk(n), 0)
            self.assertEqual(self.mem.total_combined_risk(n), 0)
