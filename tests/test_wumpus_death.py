from P1Wumpus2025.agente import Agente, Square, PerceptionVector
import unittest


class WumpusDeathTestCase(unittest.TestCase):

    def setUp(self) -> None:
        self.mem = Agente(4, 4)
        return super().setUp()

    def test_dead_wumpus_makes_agent_consider_wumpus_square_and_potential_wumpus_as_safe(
        self,
    ):
        stench_square = Square(1, 1)
        self.mem.map_percept(stench_square, PerceptionVector(stench=True))
        self.mem.known_wumpus_location = Square(1, 0)
        self.mem.map_percept(
            stench_square, PerceptionVector(stench=True, scream=True)
        )  # we make agent shoot the wumpus

        self.assertTrue(
            all(
                self.mem.is_safe(n)
                for n in stench_square.neighbors(self.mem.n_rows, self.mem.n_columns)
            )
        )
