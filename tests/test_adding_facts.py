from working_memory import WorkingMemory
from P1Wumpus2025.agente import Square, PerceptionVector, Agente
import unittest


class TestAddingTestCase(unittest.TestCase):

    def setUp(self) -> None:
        self.mem = Agente(4, 4)
        self.center = Square(1, 1)

    def test_mapping_perceptions_makes_neighbors_potential_dangers(self):
        self.mem.map_percept(Square(row=2, column=1), PerceptionVector(breeze=True))
        self.mem.map_percept(Square(row=2, column=3), PerceptionVector(stench=True))

        self.assertTrue(self.mem.is_potential_pit(Square(2, 0)))
        self.assertTrue(self.mem.is_potential_pit(Square(3, 1)))
        self.assertTrue(self.mem.is_potential_pit(Square(2, 2)))
        self.assertFalse(self.mem.is_potential_pit(Square(2, 3)))

        self.assertTrue(self.mem.is_potential_wumpus(Square(2, 2)))
        self.assertTrue(self.mem.is_potential_wumpus(Square(3, 3)))
        self.assertTrue(self.mem.is_potential_wumpus(Square(1, 3)))
        self.assertFalse(self.mem.is_potential_wumpus(Square(2, 0)))

    def test_mapping_empty_perception_makes_current_square_have_no_unsafe_neighbors(
        self,
    ):
        square = Square(0, 0)
        self.mem.map_percept(square, PerceptionVector())

        self.assertEqual(self.mem.get_unsafe_neighbor_count(square), 0)

    def test_visiting_neighbors_updates_unsafe_neighbor_count_correctly(self):

        self.mem.map_percept(Square(0, 0), PerceptionVector())
        self.assertEqual(self.mem.get_unsafe_neighbor_count(Square(0, 0)), 0)
        self.assertEqual(self.mem.get_unsafe_neighbor_count(Square(1, 0)), 2)
        self.assertEqual(self.mem.get_unsafe_neighbor_count(Square(0, 1)), 2)
        self.mem.tomarDecision()
        self.assertEqual(self.mem.get_unsafe_neighbor_count(Square(0, 0)), 0)
        self.assertEqual(self.mem.get_unsafe_neighbor_count(Square(1, 0)), 2)
        self.assertEqual(self.mem.get_unsafe_neighbor_count(Square(0, 1)), 2)

        self.mem.map_percept(Square(1, 0), PerceptionVector())
        self.assertEqual(self.mem.get_unsafe_neighbor_count(Square(0, 0)), 0)
        self.assertEqual(self.mem.get_unsafe_neighbor_count(Square(1, 0)), 0)
        self.assertEqual(self.mem.get_unsafe_neighbor_count(Square(2, 0)), 2)
        self.assertEqual(self.mem.get_unsafe_neighbor_count(Square(1, 1)), 2)
        self.assertEqual(self.mem.get_unsafe_neighbor_count(Square(0, 1)), 1)
        self.mem.tomarDecision()
        self.assertEqual(self.mem.get_unsafe_neighbor_count(Square(0, 0)), 0)
        self.assertEqual(self.mem.get_unsafe_neighbor_count(Square(1, 0)), 0)
        self.assertEqual(self.mem.get_unsafe_neighbor_count(Square(2, 0)), 2)
        self.assertEqual(self.mem.get_unsafe_neighbor_count(Square(1, 1)), 2)
        self.assertEqual(self.mem.get_unsafe_neighbor_count(Square(0, 1)), 1)

        self.mem.map_percept(Square(1, 1), PerceptionVector(breeze=True))
        self.assertEqual(self.mem.get_unsafe_neighbor_count(Square(0, 0)), 0)
        self.assertEqual(self.mem.get_unsafe_neighbor_count(Square(1, 0)), 0)
        self.assertEqual(self.mem.get_unsafe_neighbor_count(Square(2, 0)), 2)
        self.assertEqual(self.mem.get_unsafe_neighbor_count(Square(1, 1)), 2)
        self.assertEqual(self.mem.get_unsafe_neighbor_count(Square(0, 1)), 1)
        self.mem.tomarDecision()
        self.assertEqual(self.mem.get_unsafe_neighbor_count(Square(0, 0)), 0)
        self.assertEqual(self.mem.get_unsafe_neighbor_count(Square(1, 0)), 0)
        self.assertEqual(self.mem.get_unsafe_neighbor_count(Square(2, 0)), 2)
        self.assertEqual(self.mem.get_unsafe_neighbor_count(Square(1, 1)), 2)
        self.assertEqual(self.mem.get_unsafe_neighbor_count(Square(0, 1)), 1)

    def test_safely_visiting_square_we_used_to_think_was_potential_pit_actually_makes_its_neighbors_have_risks(
        self,
    ):
        self.mem.map_percept(Square(3, 2), PerceptionVector())
        self.mem.tomarDecision()

        self.mem.map_percept(Square(2, 2), PerceptionVector(breeze=True))
        self.mem.tomarDecision()
        self.mem.tomarDecision()

        self.mem.map_percept(Square(3, 1), PerceptionVector())
        self.mem.tomarDecision()

        self.mem.map_percept(Square(2, 1), PerceptionVector(breeze=True))
        self.assertEqual(self.mem.get_total_combined_risk(Square(2, 0)), 0.5)
        self.assertTrue(self.mem.is_potential_pit(Square(2, 0)))

        self.assertEqual(self.mem.get_total_combined_risk(Square(1, 1)), 0.5)
        self.assertTrue(self.mem.is_potential_pit(Square(1, 1)))
