from P1Wumpus2025.agente import Square, PerceptionVector, Agente
import unittest


class MoveSelectionTestCase(unittest.TestCase):

    def setUp(self) -> None:
        self.agent = Agente(4, 4)
        return super().setUp()

    def test_weird_attempting_to_shoot_when_there_were_no_stenches_bug(self):
        """
        Emulates a scenario I found when running `mundoWumpus.py`.
        Agent added shoot square to its stack when there were no suspected wumpus
        locations, and there were still safe and unexplored squares to visit.
        """

        self.agent.map_percept(
            Square(row=3, column=0),
            PerceptionVector(stench=False, breeze=False, glitter=False, scream=False),
        )
        self.agent.map_percept(
            Square(row=3, column=1),
            PerceptionVector(stench=False, breeze=False, glitter=False, scream=False),
        )
        self.agent.map_percept(
            Square(row=2, column=1),
            PerceptionVector(stench=False, breeze=False, glitter=False, scream=False),
        )
        self.agent._cur_square = Square(2, 1)

        try:
            self.agent.tomarDecision()
        except Exception as e:
            self.fail(f"Exception raised: {e}")

    def test_agent_doesnt_stay_stationary_when_current_square_has_leftover_cached_risk_that_is_lower(
        self,
    ):
        """
        Based on test run I did.
        """

        self.agent.map_percept(Square(1, 2), PerceptionVector(breeze=True))
        self.agent.tomarDecision()
        self.agent.map_percept(Square(1, 1), PerceptionVector(stench=True))
        self.agent.tomarDecision()  # agent shoots arrow

        # if agent chooses to stay stationary, popping from empty list error will occur.
        try:
            self.agent.tomarDecision()
        except Exception as e:
            self.fail(f"Exception raised: {e}")
