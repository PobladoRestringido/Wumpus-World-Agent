from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Square:
    row: int
    column: int

    def neighbors(self, n_rows: int, n_cols: int) -> list["Square"]:
        """
        Return valid neighbors within the board bounds.

        Parameters
        ----------
        n_rows : int
            Total number of rows in the board.
        n_cols : int
            Total number of columns in the board.

        Returns
        -------
        list[Square]
            List of neighboring squares (N, S, E, W).
        """
        deltas = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        return [
            Square(self.row + delta_row, self.column + delta_column)
            for delta_row, delta_column in deltas
            if 0 <= self.row + delta_row < n_rows
            and 0 <= self.column + delta_column < n_cols
        ]

    def __str__(self):
        return f"({self.row}, {self.column})"
