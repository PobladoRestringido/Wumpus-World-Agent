from working_memory import WorkingMemory
from square import Square
from perception_vector import PerceptionVector
import unittest


class TestAddingTestCase(unittest.TestCase):

    def setUp(self) -> None:
        self.mem = WorkingMemory(3, 3)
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
