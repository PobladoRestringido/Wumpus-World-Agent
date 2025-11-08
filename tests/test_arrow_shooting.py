from P1Wumpus2025.agente import Agente, Square, PerceptionVector
import unittest


class ArrowShootingTestCase(unittest.TestCase):

    def setUp(self) -> None:
        self.mem = Agente(4, 4)
        return super().setUp()

    def test_agent_shoots_successfully_when_wumpus_location_is_known(self):
        self.mem.map_percept(Square(1, 1), PerceptionVector(stench=True))
        self.mem.known_wumpus_location = Square(1, 0)

        decision = self.mem.tomarDecision()
        self.assertEqual(("D", "O"), decision)

    def test_agent_doesnt_attempt_to_shoot_with_no_arrows(self):
        self.mem.map_percept(Square(1, 1), PerceptionVector(stench=True))
        self.mem.known_wumpus_location = Square(1, 0)

        self.mem.tomarDecision()  # agent uses up arrow
        decision = self.mem.tomarDecision()

        self.assertNotEqual(("D", "O"), decision)
