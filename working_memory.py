from square import Square
from perception_vector import PerceptionVector
import random
from typing import Callable
from dataclasses import astuple


class WorkingMemory:
    """
    Stores all facts regarding a Wumpus World session.

    Attributes
    ----------
    visited: set[Square]
        set of visited squares.

    safe: set[Square]
        set of known safe squares.

    potential_pits: dict[Square, set[Square]]
        dict mapping suspected pit locations to their breeze sources.

    potential_wumpus: dict[Square, set[Square]]
        dict mapping suspected wumpus locations to their stench sources.

    confirmed_pits: set[Square]
        set of known pit locations.

    confirmed_wumpus: Square | None
        known wumpus location.

    percepts: dict[Square, PerceptionVector]
        dict mapping squares to their perception vectors.


    unsafe_neighbor_count_cache: dict[Square, int]
        dict mapping squares to their number of unsafe neighbours. Computed lazily.
        Cache is necessary to maintain O(1) risk computation.

    risk_contributions: dict[Square, dict[Square, float]]
        dict mapping squares to their risk value, organized by source. Each square has a
        different risk value coming from all the sources that made it a suspected danger.

    """

    def __init__(self, n_rows: int, n_columns: int) -> None:
        """
        Parameters
        ----------
        n_rows: int
            Number of rows in the board.

        n_cols: int
            Number of columns in the board.
        """
        self.n_rows = n_rows
        self.n_columns = n_columns

        self.visited_squares_set: set[Square] = set()
        self.known_safe_squares_set: set[Square] = set()
        self.potential_pits: dict[Square, set[Square]] = {}
        self.potential_wumpus: dict[Square, set[Square]] = {}
        self.confirmed_pits: set[Square] = set()
        self.known_wumpus_location: Square | None = None
        self.percepts: dict[Square, PerceptionVector] = {}

        self._unsafe_neighbor_count_cache: dict[Square, int] = {}
        self._unvisited_neighbor_count_cache: dict[Square, int] = {}
        self._suspected_dangers_in_neighbors_count_cache: dict[Square, int] = {}
        self._pit_risk_contribution_cache: dict[Square, float] = {}
        self._pit_total_risk_cache: dict[Square, float] = {}
        self._total_risk_cache: dict[Square, float] = {}

        self._wumpus_risk_contribution_cache: dict[Square, float] = {}
        self._wumpus_total_risk_cache: dict[Square, float] = {}

        self._moves_stack: list[tuple[int, int]] = []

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
            f"Risk contributions: {self.risk_contributions_per_source_cache}\n"
        )

    """
    ADDING NEW FACTS
    ----------------
    """

    def map_percept(self, cur_square: Square, percept: PerceptionVector) -> None:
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
        self.percepts[cur_square] = percept

        self.mark_visited(cur_square)

        neighbors: list[Square] = cur_square.neighbors(
            n_rows=self.n_rows, n_cols=self.n_columns
        )

        if not percept.breeze and not percept.stench:
            for neighbor in neighbors:
                self.mark_safe(neighbor)

        if percept.breeze:
            for neighbor in neighbors:
                self.add_potential_pit(square=neighbor, source=cur_square)
            self.get_pit_risk_contribution(source=cur_square)

        if percept.stench:
            for neighbor in neighbors:
                self.add_potential_wumpus(square=neighbor, source=cur_square)
            self.get_wumpus_risk_contribution(source=cur_square)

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
        self.known_safe_squares_set.add(square)

        self.potential_pits.pop(square, None)
        self.potential_wumpus.pop(square, None)

        # Update neighbor counts: each neighbor has one fewer unsafe neighbor
        for neighbor in square.neighbors(self.n_rows, self.n_columns):
            self._update_unsafe_neighbor_count(neighbor)
            new_count = self.get_unsafe_neighbor_count(neighbor)

            if new_count == 1 and self.has_stench(neighbor):
                # If a stench square has had its number of unsafe neighbors reduced to 1, then we know that neighbor to surely be the wumpus location.
                for great_neighbor in neighbor.neighbors(self.n_rows, self.n_columns):
                    if not self.is_safe(great_neighbor):
                        self.confirm_wumpus(great_neighbor)
                        break

            if new_count == 1 and self.has_breeze(neighbor):
                # If a breeze square has had its number of unsafe neighbors reduced
                # to 1, then we know that neighbor to surely be a pit.
                for great_neighbor in neighbor.neighbors(self.n_rows, self.n_columns):
                    if not self.is_safe(great_neighbor):
                        self.confirm_pit(great_neighbor)
                        break

            if neighbor in self._suspected_dangers_in_neighbors_count_cache:
                new_count = max(
                    0, self._suspected_dangers_in_neighbors_count_cache[neighbor] - 1
                )
                self._suspected_dangers_in_neighbors_count_cache[neighbor] = new_count

    def add_potential_pit(self, square: Square, source: Square) -> None:
        """
        Marks a square as a potential pit, then adds the source to its mapped set.

        Production Rules
        ----------------
        IF a square is known to be safe
        THEN it can't be marked as a potential pit.
        """

        if not self.is_safe(square):
            self.potential_pits.setdefault(square, set()).add(source)

    def add_potential_wumpus(self, square: Square, source: Square) -> None:
        """
        Marks a square as a potential Wumpus, then adds the source to its mapped set.

        Production Rules
        ----------------
        IF a square is known to be safe
        THEN it can't be marked as a potential wumpus.
        """
        if not self.known_wumpus_location and not self.is_safe(square):
            self.potential_wumpus.setdefault(square, set()).add(source)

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
            self._pit_risk_contribution_cache,
        )

    def get_total_wumpus_risk(self, square: Square) -> float:
        return self._get_total_risk_generic_threat_type(
            square,
            self._wumpus_total_risk_cache,
            self.potential_wumpus,
            self._wumpus_risk_contribution_cache,
        )

    def get_total_combined_risk(self, square: Square) -> float:
        return self.get_total_pit_risk(square) + self.get_total_wumpus_risk(square)

    """
    CACHED RISK UPDATERS
    --------------------
    """

    def update_pit_risk_contribution(self, source: Square):
        self._update_risk_contribution_generic_threat_type(
            source, self._pit_risk_contribution_cache, self._pit_total_risk_cache
        )

    def update_wumpus_risk_contribution(self, source: Square):
        self._update_risk_contribution_generic_threat_type(
            source, self._wumpus_risk_contribution_cache, self._wumpus_total_risk_cache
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
        risk_contribution_map: dict[Square, float],
    ) -> float:
        """
        Retrieve total risk, computing if not cached.
        """

        if square not in total_risk_cache_generic:
            sources = sources_map.get(square, set())
            total_risk_cache_generic[square] = sum(
                risk_contribution_map.get(s, 0) for s in sources
            )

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

    def _update_risk_contribution_generic_threat_type(
        self,
        source: Square,
        risk_contribution_cache_generic: dict[Square, float],
        total_risk_cache_generic: dict[Square, float],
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

            unsafe_count = self.get_unsafe_neighbor_count(source)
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

        delta = updated_source_contribution - old_source_contribution

        if square in total_risk_cache_generic:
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

    def tomarDecision(self, current_square: Square) -> tuple[str, str]:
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
        if not self._moves_stack:
            go_to_square = None
            shoot_to_square = None

            # generate safe and unvisited squares
            safe_unvisited_squares = (
                sq for sq in self.known_safe_squares_set if not self.is_visited(sq)
            )

            if not safe_unvisited_squares:

                if self.potential_wumpus:  # we suspect a wumpus location
                    if self.known_wumpus_location:
                        shoot_to_square = self.known_wumpus_location

                    else:
                        # pick square with highest wumpus risk
                        shoot_to_square = max(
                            (sq for sq in self.potential_wumpus),
                            key=lambda x: (
                                self.get_total_wumpus_risk(x),
                                self.get_unvisited_neighbor_count(x),
                            ),
                        )

                elif not self.potential_wumpus:  # there's no suspected wumpus location

                    go_to_square = min(
                        self._total_risk_cache,
                        key=lambda square: (
                            self._total_risk_cache[square],
                            -self._unvisited_neighbor_count_cache.get(square, 0),
                            -self._suspected_dangers_in_neighbors_count_cache.get(
                                square, 0
                            ),
                        ),
                    )

                    """
                    # THEN we pick the lowest-risk neighbor
                    minimum_risk = min(self._total_risk_cache.values())
                    minimum_risk_candidates = [
                        sq
                        for sq, risk in self._total_risk_cache.items()
                        if risk == minimum_risk
                    ]

                    maximum_unvisited_neighbors_count = max(
                        unvisited_count
                        for square, unvisited_count in self._unvisited_neighbor_count_cache.items()
                        if square in minimum_risk_candidates
                    )
                    maximum_unvisited_neighbors_candidates = [
                        sq
                        for sq, unvisited_count in self._unvisited_neighbor_count_cache.items()
                        if unvisited_count == maximum_unvisited_neighbors_count
                    ]

                    maximum_suspected_danger_neighbors_count = max(
                        suspected_danger_neighbors_count
                        for square, suspected_danger_neighbors_count in self._suspected_dangers_in_neighbors_count_cache.items()
                        if square in maximum_unvisited_neighbors_candidates
                    )
                    maximum_suspected_danger_neighbors_candidates = [
                        sq
                        for sq, suspected_danger_candidates in self._unvisited_neighbor_count_cache.items()
                        if suspected_danger_candidates
                        == maximum_suspected_danger_neighbors_count
                    ]

                    go_to_square = maximum_suspected_danger_neighbors_candidates[0]
            
                    """

            elif safe_unvisited_squares:
                go_to_square = max(
                    safe_unvisited_squares,
                    key=lambda x: self.get_unvisited_neighbor_count(x),
                )

            if go_to_square is not None:
                self._moves_stack.extend(
                    self.buscarCamino(
                        astuple(current_square),
                        astuple(go_to_square),
                        self.known_safe_squares_set,
                    )
                )

        next_square = self._moves_stack.pop(0)
        delta_y, delta_x = (
            next_square[0] - current_square.row,
            next_square[1] - current_square.column,
        )

        accion = "N"
        direccion = "N"
        if delta_y == 1:
            accion = "N"
        elif delta_y == -1:
            accion = "S"
        elif delta_x == 1:
            accion = "E"
        elif delta_x == -1:
            accion = "O"
        # base de conocimiento: conjunto de reglas que permiten tomar una decisión sobre la acción a realizar
        return (accion, direccion)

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
        return solucion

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
        if fila < self.n_rows - 1 and sig in lseguras and sig not in svisto:
            visitables.append(sig)
        # al sur
        sig = (fila - 1, col)
        if fila > 0 and sig in lseguras and sig not in svisto:
            visitables.append(sig)
        # al este
        sig = (fila, col + 1)
        if col < self.n_columns - 1 and sig in lseguras and sig not in svisto:
            visitables.append(sig)
        # al oeste
        sig = (fila, col - 1)
        if col > 0 and sig in lseguras and sig not in svisto:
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
