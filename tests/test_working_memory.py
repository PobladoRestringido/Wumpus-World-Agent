from working_memory import WorkingMemory
from square import Square
from perception_vector import PerceptionVector
import unittest


class WorkingMemoryTestCase(unittest.TestCase):

    def setUp(self) -> None:
        self.mem = WorkingMemory(n_rows=4, n_columns=4)
        return super().setUp()

    def test_map_percept_breeze(self):
        breeze_square = Square(row=2, column=1)
        self.mem.notificarPercepcion(breeze_square, PerceptionVector(breeze=True))

        self.assertTrue(self.mem.is_safe(breeze_square))
        self.assertTrue(self.mem.is_visited(breeze_square))
        # make sure square is not marked as potential danger
        self.assertFalse(self.mem.is_potential_pit(breeze_square))
        self.assertFalse(self.mem.is_potential_wumpus(breeze_square))
        # make sure square has no danger, for sanity
        self.assertEqual(self.mem.get_total_pit_risk(breeze_square), 0)
        self.assertEqual(self.mem.get_total_wumpus_risk(breeze_square), 0)
        self.assertEqual(self.mem.get_total_combined_risk(breeze_square), 0)
        # make sure square has proper risk contribution
        self.assertEqual(self.mem.get_unsafe_neighbor_count(breeze_square), 4)
        self.assertEqual(self.mem.get_pit_risk_contribution(breeze_square), 1 / 4)
        self.assertEqual(self.mem.get_wumpus_risk_contribution(breeze_square), 0)

        for n in breeze_square.neighbors(self.mem.n_rows, self.mem.n_columns):
            # make sure neighbors aren't marked as safe/visited
            self.assertFalse(self.mem.is_safe(n))
            self.assertFalse(self.mem.is_visited(n))

            # make sure neighbors are marked as potential pits
            self.assertTrue(self.mem.is_potential_pit(n))
            self.assertFalse(self.mem.is_potential_wumpus(n))
            # make sure neighbors have no risk contribution (only sources have it)
            self.assertEqual(self.mem.get_pit_risk_contribution(n), 0)
            self.assertEqual(self.mem.get_wumpus_risk_contribution(n), 0)

            self.assertEqual(self.mem.get_total_pit_risk(n), 1 / 4)
            self.assertEqual(self.mem.get_total_wumpus_risk(n), 0)
            self.assertEqual(self.mem.get_total_combined_risk(n), 1 / 4)

        # self.mem.map_percept(Square(row=2, column=3), PerceptionVector(stench=True))

    def test_map_percept_stench(self):
        stench_square = Square(row=2, column=1)
        self.mem.notificarPercepcion(stench_square, PerceptionVector(stench=True))

        self.assertTrue(self.mem.is_safe(stench_square))
        self.assertTrue(self.mem.is_visited(stench_square))
        # make sure square is not marked as potential danger
        self.assertFalse(self.mem.is_potential_pit(stench_square))
        self.assertFalse(self.mem.is_potential_wumpus(stench_square))
        # make sure square has no danger, for sanity
        self.assertEqual(self.mem.get_total_pit_risk(stench_square), 0)
        self.assertEqual(self.mem.get_total_wumpus_risk(stench_square), 0)
        self.assertEqual(self.mem.get_total_combined_risk(stench_square), 0)
        # make sure square has proper risk contribution
        self.assertEqual(self.mem.get_unsafe_neighbor_count(stench_square), 4)
        self.assertEqual(self.mem.get_pit_risk_contribution(stench_square), 0)
        self.assertEqual(self.mem.get_wumpus_risk_contribution(stench_square), 1 / 4)

        for n in stench_square.neighbors(self.mem.n_rows, self.mem.n_columns):
            # make sure neighbors aren't marked as safe/visited
            self.assertFalse(self.mem.is_safe(n))
            self.assertFalse(self.mem.is_visited(n))

            # make sure neighbors are marked as potential pits
            self.assertFalse(self.mem.is_potential_pit(n))
            self.assertTrue(self.mem.is_potential_wumpus(n))
            # make sure neighbors have no risk contribution (only sources have it)
            self.assertEqual(self.mem.get_pit_risk_contribution(n), 0)
            self.assertEqual(self.mem.get_wumpus_risk_contribution(n), 0)

            self.assertEqual(self.mem.get_total_pit_risk(n), 0)
            self.assertEqual(self.mem.get_total_wumpus_risk(n), 1 / 4)
            self.assertEqual(self.mem.get_total_combined_risk(n), 1 / 4)
