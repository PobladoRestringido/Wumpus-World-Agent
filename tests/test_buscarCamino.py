from P1Wumpus2025.agente import Square, Agente
import unittest


class BuscarCaminoTestCase(unittest.TestCase):

    def setUp(self) -> None:
        self.agent = Agente(4, 4)
        return super().setUp()

    def test_returns_only_one_square_for_adjacent_squares(self):
        expected_route = [(0, 1)]
        returned_route = self.agent.buscarCamino((0, 0), (0, 1), set())

        self.assertEqual(expected_route, returned_route)
