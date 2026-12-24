"""One thing a person remembered."""

from dataclasses import dataclass

KINDS = ("name", "near", "travel", "region", "guess", "other")


@dataclass(frozen=True)
class Clue:
    id: str
    kind: str  # one of KINDS
    # Remembered versions of one name. For "travel", the city. For "guess", an AI model's guesses,
    # each written "place, district, state".
    names: tuple[str, ...] = ()
    hours: float | None = None  # travel time, for "travel" and sometimes "near"
    quote: str = ""  # the exact words it came from

    def __post_init__(self) -> None:
        if self.kind not in KINDS:
            raise ValueError("unknown kind of clue")
        if self.kind != "other" and not self.names:
            raise ValueError("this clue needs a name")
        if self.kind == "travel" and not self.hours:
            raise ValueError("a train journey needs a number of hours")
        if self.hours is not None and not 0 < self.hours <= 200:
            raise ValueError("hours must be between 0 and 200")
