"""
Agente Inteligente. Prática 1. RyRdC 2025

Código del alumno
"""

import random
from dataclasses import dataclass, astuple
from typing import Optional, Callable
from copy import copy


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

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Square):
            return (self.row, self.column) == (other.row, other.column)
        if isinstance(other, tuple) and len(other) == 2:
            r, c = other
            return (self.row, self.column) == (r, c)
        return NotImplemented


@dataclass(frozen=True, slots=True)
class PerceptionVector:
    stench: bool = False
    breeze: bool = False
    glitter: bool = False
    scream: bool = False


class Agente:
    """
    Constructor del agente. En el momento de su construcción, el agente recibe el número de filas y columnas que tiene el mundo Wumpus

    """

    def __init__(self, maxF, maxC):
        """
        Parameters
        ----------
        n_rows: int
            Number of rows in the board.

        n_cols: int
            Number of columns in the board.
        """

        self.nombre = "Pablo Reig Sánchez"  # Escribe aquí tu nombre y apellidos
        random.seed()

        # Base de hechos. Declaración de los datos que el agente necesite mantener para hacer su trabajo
        self.n_rows: int = maxF
        self.n_columns: int = maxC
        self._cur_square: Optional[Square] = None
        self._has_arrow = True
        self._wumpus_dead = False
        self._square_was_just_shot: Optional[Square] = None
        self._cannot_be_marked_wumpus: Optional[Square] = None

        self.visited_squares_set: set[Square] = set()
        self.known_safe_squares_set: set[Square] = set()
        self.potential_pits: dict[Square, set[Square]] = {}
        self.potential_wumpus: dict[Square, set[Square]] = {}
        self.confirmed_pits: set[Square] = set()
        self.known_wumpus_location: Optional[Square] = None
        self.percepts: dict[Square, PerceptionVector] = {}

        self._unsafe_neighbor_count_cache: dict[Square, int] = {}
        self._wumpus_neighbor_count_cache: dict[Square, int] = {}
        self._pit_neighbor_count_cache: dict[Square, int] = {}

        self._unvisited_neighbor_count_cache: dict[Square, int] = {}
        self._suspected_dangers_in_neighbors_count_cache: dict[Square, int] = {}

        self._pit_risk_contribution_cache: dict[Square, float] = {}
        self._wumpus_risk_contribution_cache: dict[Square, float] = {}
        self._pit_total_risk_cache: dict[Square, float] = {}
        self._wumpus_total_risk_cache: dict[Square, float] = {}

        self._moves_stack: list[tuple[int, int]] = []

    # Por compatibilidad. No se puede cambiar este método
    def comenzarJuego(self, maxF=0, maxC=0):
        return True

    def notificarPercepcion(
        self, pos: tuple[int, int], percepcion: tuple[bool, bool, bool, bool]
    ):
        sq = Square(*pos)
        percept = PerceptionVector(*percepcion)

        self.map_percept(sq, percept)

    def map_percept(self, cur_square: Square, percept: PerceptionVector):
        """
        Maps a square to a perception vector.

        Production Rules
        ----------------
        IF we get perception data from a given square
        THEN that square was visited.

        IF the perception data for a square says it has neither breeze nor stench
        THEN all neighbouring squares are safe.

        IF neither stench nor breeze are perceived at a given square
        THEN all neighboring squares are safe.

        IF a breeze is perceived at a given square
        THEN all neighboring squares are suspected pits with the current square as
        source

        IF a stench is perceived at a given square
        THEN all neighboring squares are suspected wumpus locations with the current square as source
        """

        # actualización de la base de hechos con la posición y la percepción del agente
        # conjunto de reglas que permiten la actualización de la base de hechos

        self._cur_square = cur_square

        self.percepts[cur_square] = percept

        self.mark_visited(cur_square)

        neighbors: list[Square] = cur_square.neighbors(
            n_rows=self.n_rows, n_cols=self.n_columns
        )

        if percept.scream:
            self._wumpus_dead = True
            self.known_safe_squares_set.union(
                pot_wump
                for pot_wump in self.potential_wumpus.keys()
                if not self.is_potential_pit(pot_wump)
                and not self.is_confirmed_pit(pot_wump)
            )
            self._square_was_just_shot = None

        else:
            if self._square_was_just_shot:

                # Agent shot arrow and didn't kill wumpus.
                self.potential_wumpus.pop(self._square_was_just_shot)

                if not self.is_potential_pit(self._square_was_just_shot):
                    self.mark_safe(self._square_was_just_shot)

                # Even if we can't mark square as completely safe, we still update
                # wumpus risk contribution

                else:
                    for n in self._square_was_just_shot.neighbors(
                        self.n_rows, self.n_columns
                    ):
                        if self.has_stench(n):
                            self.update_wumpus_risk_contribution(n)

                    self._wumpus_total_risk_cache[self._square_was_just_shot] = 0
                    self._cannot_be_marked_wumpus = copy(self._square_was_just_shot)

                self._square_was_just_shot = None

        if (not percept.breeze and not percept.stench) or (
            not percept.breeze and self._wumpus_dead
        ):
            for neighbor in neighbors:
                self.mark_safe(neighbor)

        if percept.breeze:
            self.get_pit_risk_contribution(source=cur_square)
            for neighbor in neighbors:
                self.add_potential_pit(square=neighbor, source=cur_square)

        if percept.stench and not self._wumpus_dead:
            self.get_wumpus_risk_contribution(source=cur_square)
            for neighbor in neighbors:
                self.add_potential_wumpus(square=neighbor, source=cur_square)

    def __str__(self) -> str:
        """
        Exposes all attributes in printable format.
        """
        return (
            f"Row number: {self.n_rows}\n"
            f"Column number: {self.n_columns}\n"
            f"Visited squares: {self.visited_squares_set}\n"
            f"Safe squares: {self.known_safe_squares_set}\n"
            f"Potential pits: {self.potential_pits}\n"
            f"Potential wumpus: {self.potential_wumpus}\n"
            f"Confirmed pits: {self.confirmed_pits}\n"
            f"Confirmed wumpus: {self.known_wumpus_location}\n"
            f"Percepts: {self.percepts}\n"
            f"Unsafe neighbor count: {self._unsafe_neighbor_count_cache}\n"
        )

    """
    ADDING NEW FACTS
    ----------------
    """

    def mark_visited(self, square: Square) -> None:
        """
        Marks a square as visited by adding it to the set.

        Production Rules
        ----------------
        IF a square is successfully visited
        THEN it's safe.
        """
        self.visited_squares_set.add(square)

        self.mark_safe(square)

        # Update neighbor counts: each neighbor has one fewer unvisited neighbor
        for n in square.neighbors(self.n_rows, self.n_columns):
            if n in self._unvisited_neighbor_count_cache:

                new_count = max(0, self._unvisited_neighbor_count_cache[n] - 1)

                self._unvisited_neighbor_count_cache[n] = new_count

    def mark_safe(self, square: Square) -> None:
        """
        Marks a square as safe by adding it to the set.

        Production Rules
        ----------------
        IF a square is confirmed to be safe
        THEN all facts stating potential dangers in that square will be dropped.

        IF a square is confirmed to be safe
        THEN the cached count of unsafe neighbors is decreased by 1 FOR ALL its
        neighbors AND the square's own unsafe neighbor count is set to 0.

        """
        if square not in self.known_safe_squares_set:
            self.known_safe_squares_set.add(square)

            # Update neighbor counts: each neighbor has one fewer unsafe neighbor
            for neighbor in square.neighbors(self.n_rows, self.n_columns):
                self._update_unsafe_neighbor_count(neighbor)

                if self.is_potential_pit(square):
                    self.potential_pits.pop(square, None)
                    self._update_pit_neighbor_count(neighbor)

                if self.is_potential_wumpus(square):
                    self.potential_wumpus.pop(square, None)
                    self._update_wumpus_neighbor_count(neighbor)

                new_count = self.get_unsafe_neighbor_count(neighbor)

                if new_count == 1 and self.has_stench(neighbor):
                    # If a stench square has had its number of unsafe neighbors reduced to 1, then we know that neighbor to surely be the wumpus location.
                    for great_neighbor in neighbor.neighbors(
                        self.n_rows, self.n_columns
                    ):
                        if not self.is_safe(great_neighbor):
                            self.confirm_wumpus(great_neighbor)
                            break

                if new_count == 1 and self.has_breeze(neighbor):
                    # If a breeze square has had its number of unsafe neighbors reduced
                    # to 1, then we know that neighbor to surely be a pit.
                    for great_neighbor in neighbor.neighbors(
                        self.n_rows, self.n_columns
                    ):
                        if not self.is_safe(great_neighbor):
                            self.confirm_pit(great_neighbor)
                            break

                if neighbor in self._suspected_dangers_in_neighbors_count_cache:
                    new_count = max(
                        0,
                        self._suspected_dangers_in_neighbors_count_cache[neighbor] - 1,
                    )
                    self._suspected_dangers_in_neighbors_count_cache[neighbor] = (
                        new_count
                    )

            self.potential_pits.pop(square, None)
            self.potential_wumpus.pop(square, None)

    def add_potential_pit(self, square: Square, source: Square) -> None:
        """
        Marks a square as a potential pit and initializes its cached risk entry.

        If `square` is safe, does nothing.

        Production Rules
        ----------------
        IF a square is known to be safe
        THEN it can't be marked as a potential pit.
        """

        if not self.is_safe(square):
            if square not in self.potential_pits:

                if (
                    self.is_potential_wumpus(square)
                    and source not in self.potential_wumpus[square]
                ):
                    self.mark_safe(square)

                else:

                    self.potential_pits.setdefault(square, set()).add(source)

                    self.get_total_pit_risk(square)

            elif (
                square in self.potential_pits
                and source not in self.potential_pits[square]
            ):
                self.potential_pits[square].add(source)
                self.update_pit_risk_contribution(source)

    def add_potential_wumpus(self, square: Square, source: Square) -> None:
        """
        Marks a square as a potential Wumpus, then adds the source to its mapped set.

        Production Rules
        ----------------
        IF a square is known to be safe
        THEN it can't be marked as a potential wumpus.
        """

        if (
            not self.is_safe(square)
            and not self.known_wumpus_location
            and not square == self._cannot_be_marked_wumpus
        ):
            if square not in self.potential_wumpus:

                if (
                    square in self.potential_pits
                    and source not in self.potential_pits[square]
                ):
                    self.mark_safe(square)

                else:
                    self.potential_wumpus.setdefault(square, set()).add(source)

                    self.get_total_wumpus_risk(square)

            elif source not in self.potential_wumpus[square]:
                self.potential_wumpus[square].add(source)
                self.update_wumpus_risk_contribution(source)

    def confirm_pit(self, square: Square) -> None:
        """
        Marks a square as a confirmed pit by adding it to the set.
        """
        self.confirmed_pits.add(square)

    def confirm_wumpus(self, square: Square) -> None:
        """
        Marks a square as a confirmed Wumpus.

        Production Rules
        ----------------
        """
        self.known_wumpus_location = square
        self.potential_wumpus = {}

    def is_safe(self, square: Square) -> bool:
        """
        Checks whether a square is known to be safe.

        Returns
        -------
        bool
            True if the square is in the set of known safe squares,
            False otherwise.
        """
        return square in self.known_safe_squares_set

    def is_visited(self, square: Square) -> bool:
        return square in self.percepts

    def is_potential_pit(self, square: Square) -> bool:
        """
        Checks whether a square is suspected to be a pit.

        Returns
        -------
        bool
            True if the square is in the set of potential pits,
            False otherwise.
        """
        return square in self.potential_pits

    def is_potential_wumpus(self, square: Square) -> bool:
        """
        Checks whether a square is suspected to be the Wumpus.

        Returns
        -------
        bool
            True if the square is in the set of potential Wumpus locations,
            False otherwise.
        """
        return square in self.potential_wumpus

    def is_confirmed_pit(self, square: Square) -> bool:
        return square in self.confirmed_pits

    """
    CACHED RISK GETTERS
    -------------------
    """

    def has_breeze(self, s: Square) -> bool:
        """
        Returns whether we know a square to contain breeze.
        """
        return s in self.percepts and self.percepts[s].breeze

    def has_stench(self, s: Square) -> bool:
        """
        Returns whether we know a square to contain stench.
        """
        return s in self.percepts and self.percepts[s].stench

    def get_total_dangers_in_neighbors_count(self, square: Square) -> int:
        pass

    def get_unsafe_neighbor_count(self, square: Square) -> int:
        """
        Returns count of unsafe neighbors for a given square.

        Parameters
        ----------
        square : Square
            The square whose neighbors we want to check.

        Returns
        -------
        int
            The number of neighbors that are not confirmed safe.


        Production Rules
        ----------------
        IF the number of unsafe neighbors for a square is requested AND we have that
        value cached
        THEN we simply return the cached value.

        IF the number of unsafe neighbors for a square is requested AND we do NOT have
        that value cached
        THEN we compute it lazily on the spot.
        """

        if square not in self._unsafe_neighbor_count_cache:
            neighbors = square.neighbors(self.n_rows, self.n_columns)

            count = sum(1 for n in neighbors if n not in self.known_safe_squares_set)
            self._unsafe_neighbor_count_cache[square] = count

        return self._unsafe_neighbor_count_cache[square]

    def get_wumpus_neighbor_count(self, square: Square) -> int:
        if square not in self._wumpus_neighbor_count_cache:
            neighbors = square.neighbors(self.n_rows, self.n_columns)

            count = sum(1 for n in neighbors if n in self.potential_wumpus)
            self._wumpus_neighbor_count_cache[square] = count

        return self._wumpus_neighbor_count_cache[square]

    def get_pit_neighbor_count(self, square: Square) -> int:
        if square not in self._pit_neighbor_count_cache:
            neighbors = square.neighbors(self.n_rows, self.n_columns)

            count = sum(1 for n in neighbors if n in self.potential_pits)
            self._pit_neighbor_count_cache[square] = count

        return self._pit_neighbor_count_cache[square]

    def get_pit_risk_contribution(self, source: Square) -> float:
        return self._get_risk_contribution_generic_threat_type(
            source, self._pit_risk_contribution_cache, condition=self.has_breeze(source)
        )

    def get_wumpus_risk_contribution(self, source: Square) -> float:
        return self._get_risk_contribution_generic_threat_type(
            source, self._wumpus_risk_contribution_cache, self.has_stench(source)
        )

    def get_total_pit_risk(self, square: Square) -> float:
        return self._get_total_risk_generic_threat_type(
            square,
            self._pit_total_risk_cache,
            self.potential_pits,
            self.get_pit_risk_contribution,
        )

    def get_total_wumpus_risk(self, square: Square) -> float:
        return self._get_total_risk_generic_threat_type(
            square,
            self._wumpus_total_risk_cache,
            self.potential_wumpus,
            self.get_wumpus_risk_contribution,
        )

    def get_total_combined_risk(self, square: Square) -> float:
        return self.get_total_pit_risk(square) + (
            self.get_total_wumpus_risk(square) if not self._wumpus_dead else 0
        )

    """
    CACHED RISK UPDATERS
    --------------------
    """

    def update_pit_risk_contribution(self, source: Square):
        self._update_risk_contribution_generic_threat_type(
            source,
            self._pit_risk_contribution_cache,
            self._pit_total_risk_cache,
            self.get_pit_neighbor_count,
        )

    def update_wumpus_risk_contribution(self, source: Square):
        self._update_risk_contribution_generic_threat_type(
            source,
            self._wumpus_risk_contribution_cache,
            self._wumpus_total_risk_cache,
            self.get_wumpus_neighbor_count,
        )

    """
    PSEUDO GETTERS
    --------------
    """

    def suspected_dangers_in_neighbors_count(self, s: Square) -> int:
        if s not in self._suspected_dangers_in_neighbors_count_cache:
            neighbors = s.neighbors(self.n_rows, self.n_columns)
            count = sum(
                1
                for n in neighbors
                if n in self.potential_pits or n in self.potential_wumpus
            )
            self._suspected_dangers_in_neighbors_count_cache[s] = count

        return self._suspected_dangers_in_neighbors_count_cache[s]

    """
    CACHED RISK GETTERS GENERIC
    ---------------------------
    """

    def _get_risk_contribution_generic_threat_type(
        self,
        source: Square,
        risk_contribution_cache_generic: dict[Square, float],
        condition: bool,
    ) -> float:
        """
        Retrieve risk contribution of `source`, computing if not cached.
        """

        if source not in risk_contribution_cache_generic:
            if not condition:
                risk_contribution_cache_generic[source] = 0.0

            else:
                count = self.get_unsafe_neighbor_count(source)
                risk_contribution_cache_generic[source] = 1 / count if count else 0

        return risk_contribution_cache_generic[source]

    def _get_total_risk_generic_threat_type(
        self,
        square: Square,
        total_risk_cache_generic: dict[Square, float],
        sources_map: dict[Square, set[Square]],
        risk_contribution_method: Callable[[Square], float],
    ) -> float:
        """
        Retrieve total risk, computing if not cached.
        """

        if square not in total_risk_cache_generic:
            sources = sources_map.get(square, set())
            total_risk = sum(risk_contribution_method(s) for s in sources)
            total_risk_cache_generic[square] = total_risk

        return total_risk_cache_generic[square]

    """
    CACHED RISK UPDATERS GENERIC
    ----------------------------
    """

    def _update_unsafe_neighbor_count(self, square: Square) -> None:
        """
        Decreases the count of unsafe neighbors for a square by 1.

        To be invoked on `source` when a suspected pit/wumpus is confirmed safe.

        """
        if square in self._unsafe_neighbor_count_cache:
            self._unsafe_neighbor_count_cache[square] = max(
                0, self._unsafe_neighbor_count_cache[square] - 1
            )

        self.update_pit_risk_contribution(square)
        self.update_wumpus_risk_contribution(square)

    def _update_wumpus_neighbor_count(self, square: Square) -> None:
        if square in self._wumpus_neighbor_count_cache:
            new_count = max(0, self._wumpus_neighbor_count_cache[square] - 1)
            self._wumpus_neighbor_count_cache[square] = new_count

            """
            if new_count == 1 and self.has_stench(square):
                # find last potential wumpus in neighborhood
                for pot_wump, sources in self.potential_wumpus.items():
                    if square in sources:
                        self.confirm_wumpus(pot_wump)
                        break"""

        self.update_wumpus_risk_contribution(square)

    def _update_pit_neighbor_count(self, square: Square) -> None:
        if square in self._pit_neighbor_count_cache:
            new_count = max(0, self._pit_neighbor_count_cache[square] - 1)
            self._pit_neighbor_count_cache[square] = new_count

            """if new_count == 1 and self.has_breeze(square):
                # find last potential pit in neighborhood
                for pot_pit, sources in self.potential_pits.items():
                    if square in sources:
                        self.confirm_pit(pot_pit)
                        break"""

        self.update_pit_risk_contribution(square)

    def _update_risk_contribution_generic_threat_type(
        self,
        source: Square,
        risk_contribution_cache_generic: dict[Square, float],
        total_risk_cache_generic: dict[Square, float],
        custom_unsafe_neighbor_getter: Callable[[Square], int],
    ) -> None:
        """
        Updates the risk contribution of a square.

        To be invoked when the square's `get_unsafe_neighbor_count` changes.

        Notes
        -----
        When the risk contribution of a source is updated, all potential dangers that
        have that square as a source have their total risks updated.
        """

        if source in risk_contribution_cache_generic:
            old_contribution = risk_contribution_cache_generic[source]

            unsafe_count = custom_unsafe_neighbor_getter(source)
            new_contribution = 1 / unsafe_count if unsafe_count != 0 else 0
            # update cached risk contribution
            risk_contribution_cache_generic[source] = new_contribution

            # update total risk for neighbors
            neighbors = source.neighbors(self.n_rows, self.n_columns)
            for n in neighbors:
                if (n in self.potential_pits and source in self.potential_pits[n]) or (
                    n in self.potential_wumpus and source in self.potential_wumpus[n]
                ):
                    self._update_total_risk_generic_threat_type(
                        n, total_risk_cache_generic, old_contribution, new_contribution
                    )

    def _update_total_risk_generic_threat_type(
        self,
        square: Square,
        total_risk_cache_generic: dict[Square, float],
        old_source_contribution: float,
        updated_source_contribution: float,
    ):
        """
        Updates the total risk of a given square. To be run when updating the risk
        contribution of one of the sources.

        """

        if square in total_risk_cache_generic:
            delta = updated_source_contribution - old_source_contribution
            total_risk_cache_generic[square] = total_risk_cache_generic[square] + delta

    """
    DECISION MAKING
    ---------------
    """

    def get_unvisited_neighbor_count(self, s: Square) -> int:
        if s not in self._unvisited_neighbor_count_cache:

            neighbors = s.neighbors(self.n_rows, self.n_columns)

            self._unvisited_neighbor_count_cache[s] = sum(
                1 for n in neighbors if n not in self.visited_squares_set
            )

        return self._unvisited_neighbor_count_cache[s]

    def _choose_shoot_target(self) -> Square:
        """
        To be invoked within `tomarDecision`.
        """
        if self.known_wumpus_location:
            return self.known_wumpus_location

        else:
            return max(
                self.potential_wumpus,
                key=lambda x: (
                    self.get_total_wumpus_risk(x),
                    self.get_unvisited_neighbor_count(x),
                ),
            )

    def _choose_move_target(
        self, safe_unvisited_squares: list[Square]
    ) -> Optional[Square]:
        """
        To be invoked within `tomarDecision`.
        """

        if safe_unvisited_squares:
            return max(
                safe_unvisited_squares,
                key=lambda x: self.get_unvisited_neighbor_count(x),
            )

        return min(
            self.potential_pits.keys() | self.potential_wumpus.keys(),
            key=lambda square: (
                self.get_total_combined_risk(square),
                -self.get_unvisited_neighbor_count(square),
                -self._suspected_dangers_in_neighbors_count_cache.get(square, 0),
            ),
        )

    def _get_direction(self, from_sq: Square, to_sq: Square) -> str:
        """
        To be invoked within `tomarDecision`.
        """

        dy = to_sq.row - from_sq.row
        dx = to_sq.column - from_sq.column
        if dy == 1:
            return "N"
        if dy == -1:
            return "S"
        if dx == 1:
            return "E"
        if dx == -1:
            return "O"
        return "N"  # fallback

    """
    Método tomarDecision
    Devuelve una tupla con la acción: (N, S, E, O, D) y la dirección en caso de que la acción sea del tipo disparo. 
    """

    def tomarDecision(self):
        """

        Returns
        -------
        decision: tuple

            decision[0]:
                - Either of ("N", "S", "E", "O") to move in a certain direcction.
                - "D" to shoot the arrow.

            decision[1]:
                - Direction in which to shoot the arrow (if relevant).

        """
        current_square = self._cur_square
        shoot_to_square = None
        shoot_from_square = None

        if not self._moves_stack:
            safe_unvisited_squares = [
                sq for sq in self.known_safe_squares_set if not self.is_visited(sq)
            ]

            if (
                not safe_unvisited_squares
                and (self.potential_wumpus or self.known_wumpus_location)
                and self._has_arrow
            ):
                shoot_to_square = self._choose_shoot_target()
                shoot_from_square = next(
                    (
                        sq
                        for sq in shoot_to_square.neighbors(self.n_rows, self.n_columns)
                        if self.is_safe(sq)
                    ),
                    None,
                )
                go_to_square = shoot_from_square

            else:
                go_to_square = self._choose_move_target(safe_unvisited_squares)

            if go_to_square:
                self._moves_stack.extend(
                    self.buscarCamino(
                        astuple(current_square),
                        astuple(go_to_square),
                        self.known_safe_squares_set,
                    )
                )
                if shoot_to_square and shoot_from_square:
                    direction = self._get_direction(shoot_from_square, shoot_to_square)
                    self._moves_stack.append(("D", direction))

        next_square = self._moves_stack.pop(0)

        if next_square[0] == "D":  # agent has decided to shoot
            self._has_arrow = False
            self._square_was_just_shot = self._choose_shoot_target()
            return next_square

        direction = self._get_direction(current_square, Square(*next_square))
        return (direction, "N")

    # El siguiente código lo tendréis que integrar en vuestra clase del agente. Notad que la función buscarBackTrackingRecursivo
    #  utiliza las propiedades de clase maxFilas y maxCols. Si en vuestro código las habéis llamado de otra manera, tendréis que modificar
    #  este código para que coincida.

    # Método para buscar un camino entre dos posiciones del mundo utilizando una lista de casillas seguras
    # Este método utiliza una aproximación basada en backtracking
    # posInicial y posFinal son tuplas (fila, col) con las posiciones de inicio y fin
    # listaSeguras es un conjunto de casillas seguras
    # devolverá una lista con las casillas que han de visitarse para llegar de inicio a fin o una lista vacía si el camino no existe
    # NO es un algoritmo inteligente, no devuelve el camino más corto, devuelve un camino
    def buscarCamino(
        self, posInicial: tuple, posFinal: tuple, listaSeguras: set
    ) -> list[tuple]:
        """
        Returns
        -------
        square_stack: list[tuple]
            Squares that must be visited in order to get to `posFinal` from `posInicial`.
        """

        vistoSet = {posInicial}
        solucion = [posInicial]
        if not self.buscarBackTrackingRecursivo(
            posFinal, solucion, listaSeguras, vistoSet
        ):
            solucion.pop()
        return solucion[1::]

    # backtracking recursivo para búsqueda de un camino
    # svisto es un conjunto de casillas ya visitadas, para no volver a pasar por el mismo sitio
    def buscarBackTrackingRecursivo(self, objetivo, sol, lseguras, svisto):
        (fila, col) = sol[-1]
        if (fila, col) == objetivo:
            return True
        ret = False
        # construimos la lista de las próximas visitables
        visitables = []
        # al norte
        sig = (fila + 1, col)
        if (
            fila < self.n_rows - 1
            and (sig in lseguras or sig == objetivo)
            and sig not in svisto
        ):
            visitables.append(sig)
        # al sur
        sig = (fila - 1, col)
        if fila > 0 and (sig in lseguras or sig == objetivo) and sig not in svisto:
            visitables.append(sig)
        # al este
        sig = (fila, col + 1)
        if (
            col < self.n_columns - 1
            and (sig in lseguras or sig == objetivo)
            and sig not in svisto
        ):
            visitables.append(sig)
        # al oeste
        sig = (fila, col - 1)
        if col > 0 and (sig in lseguras or sig == objetivo) and sig not in svisto:
            visitables.append(sig)

        for siguiente in visitables:
            sol.append(siguiente)
            svisto.add(siguiente)
            ret = self.buscarBackTrackingRecursivo(objetivo, sol, lseguras, svisto)
            if ret:
                break
            else:
                sol.pop()

        return ret
