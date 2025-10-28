from square import Square
from working_memory import WorkingMemory
import unittest


class SquareClassTestCase(unittest.TestCase):

    def setUp(self) -> None:
        self.mem = WorkingMemory(4, 4)

    def test_neighbors_properly_generated(self):
        neighbors: set = set(
            Square(2, 1).neighbors(self.mem.n_rows, self.mem.n_columns)
        )
        expected = set(Square(r, c) for r, c in [(2, 0), (3, 1), (2, 2), (1, 1)])

        self.assertEqual(neighbors, expected)
