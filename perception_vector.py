from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class PerceptionVector:
    stench: bool = False
    breeze: bool = False
    glitter: bool = False
    scream: bool = False
