from working_memory import WorkingMemory
from P1Wumpus2025.agente import Square, PerceptionVector, Agente
import unittest


class TestAddingTestCase(unittest.TestCase):

    def setUp(self) -> None:
        self.mem = Agente(4, 4)
        self.center = Square(1, 1)

    def test_mapping_perceptions_makes_neighbors_potential_dangers(self):
        breeze_square = Square(2, 1)
        stench_square = Square(1, 3)
        self.mem.map_percept(breeze_square, PerceptionVector(breeze=True))
        self.mem.map_percept(stench_square, PerceptionVector(stench=True))

        self.assertTrue(
            all(
                self.mem.is_potential_pit(n) and not self.mem.is_potential_wumpus(n)
                for n in breeze_square.neighbors(self.mem.n_rows, self.mem.n_columns)
            )
        )
        self.assertFalse(self.mem.is_potential_pit(stench_square))

        self.assertTrue(
            all(
                self.mem.is_potential_wumpus(n) and not self.mem.is_potential_pit(n)
                for n in stench_square.neighbors(self.mem.n_rows, self.mem.n_columns)
            )
        )
        self.assertFalse(self.mem.is_potential_wumpus(breeze_square))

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

    def test_potential_pit_and_potential_wumpus_coming_from_different_sources_make_square_safe(
        self,
    ):
        """
        Based on a test run I did.
        """
        self.mem.map_percept(Square(1, 0), PerceptionVector(breeze=True))
        self.mem.tomarDecision()
        self.mem.map_percept(Square(1, 1), PerceptionVector())
        self.mem.tomarDecision()
        self.mem.map_percept(Square(1, 2), PerceptionVector(breeze=True))
        self.mem.tomarDecision()
        self.mem.tomarDecision()
        self.mem.map_percept(Square(2, 1), PerceptionVector(stench=True))

        self.assertEqual(self.mem.known_wumpus_location, Square(3, 1))
        self.assertTrue(self.mem.is_safe(Square(2, 0)))
        self.assertTrue(self.mem.is_safe(Square(2, 2)))

        self.assertTrue(self.mem.is_confirmed_pit(Square(0, 0)))
        self.assertFalse(self.mem.is_potential_pit(Square(2, 0)))
        self.assertEqual(self.mem.get_pit_risk_contribution(Square(1, 0)), 1)
        self.assertEqual(self.mem.get_wumpus_risk_contribution(Square(2, 1)), 1)
