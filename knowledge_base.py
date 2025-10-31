from square import Square
from perception_vector import PerceptionVector


class KnowledgeBase:
    """
    Only stores facts!
    """

    def __init__(self, row_number: int, column_number: int) -> None:

        self.n_rows = row_number
        self.n_columns = column_number

        self.visited_squares_set: set[Square] = set()
        self.known_safe_squares_set: set[Square] = set()
        self.confirmed_pits: set[Square] = set()
        self.known_wumpus_location: Square | None = None
        self.percepts: dict[Square, PerceptionVector] = {}
