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

    def test_shooting_arrow_and_not_killing_wumpus_makes_us_consider_that_square_safe_if_we_didnt_also_suspect_it_to_be_a_pit(
        self,
    ):
        self.mem.map_percept(Square(1, 2), PerceptionVector(breeze=True))
        self.mem.map_percept(Square(1, 1), PerceptionVector(stench=True))

        self.mem.tomarDecision()  # agent shoots to square (2, 1)
        self.mem.map_percept(
            Square(1, 1), PerceptionVector(stench=True)
        )  # agent hears no scream

        self.assertTrue(self.mem.is_safe(Square(2, 1)))
        action = self.mem.tomarDecision()

        self.assertEqual(action, ("N", "N"))

    def test_shooting_arrow_and_not_killing_wumpus_updates_risk_contributions_and_total_risks_properly(
        self,
    ):
        """
        Based off a test run I did.
        """

        self.mem.map_percept(Square(1, 2), PerceptionVector(breeze=True))
        self.mem.tomarDecision()
        self.mem.map_percept(Square(1, 1), PerceptionVector(breeze=True, stench=True))
        self.mem.tomarDecision()  # agent chooses to shoot north
        self.mem.map_percept(
            Square(1, 1), PerceptionVector(breeze=True, stench=True)
        )  # wumpus remains alive

        self.assertEqual(self.mem.get_wumpus_risk_contribution(Square(1, 1)), 0.5)
        self.assertFalse(self.mem.is_potential_wumpus(Square(2, 1)))
        self.assertAlmostEqual(self.mem.get_total_combined_risk(Square(2, 1)), 1 / 3)
        self.assertAlmostEqual(
            self.mem.get_total_combined_risk(Square(1, 0)), 1 / 3 + 0.5
        )
        self.assertAlmostEqual(
            self.mem.get_total_combined_risk(Square(0, 1)), 1 / 3 + 0.5
        )
