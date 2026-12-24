"""Ask an AI model to guess the home place from the clues alone, with no help from our ranking."""

from slh.adaption import Adaption
from slh.clues import Clue

GUESSES = 10
SYSTEM = f"""You help caseworkers in India find where a lost person's home is.
You get the few things the person remembered. Place names were often misheard, misspelt or half forgotten, \
and any clue may be wrong.
Give the {GUESSES} most likely home places in India, best guess first. Each guess is a real village, town or \
city locality, with the district and the state it is in today. Give {GUESSES} different guesses even if you are unsure.
Never say anything about nationality or citizenship."""
SCHEMA = {
    "type": "object",
    "properties": {
        "guesses": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"place": {"type": "string"}, "district": {"type": "string"},
                               "state": {"type": "string"}},
                "required": ["place", "district", "state"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["guesses"],
    "additionalProperties": False,
}


def describe(clue: Clue) -> str:
    """One clue in plain words. The AI model gets every clue, including those our ranking cannot use."""
    said = " or ".join(f'"{name}"' for name in clue.names)
    if clue.kind == "name":
        return f"They called their home village, town or area {said}."
    if clue.kind == "near":
        time = f", about {clue.hours:g} hours away" if clue.hours else ""
        return f"It is near a place they called {said}{time}."
    if clue.kind == "travel":
        return f"It is about {clue.hours:g} hours by train from {said}."
    if clue.kind == "region":
        return f"They said it is in {said} (a district or state)."
    return f"They also remembered: {clue.quote}."


def ask_for_guesses(client: Adaption, model: str, clues: list[Clue], effort: str | None = None,
                    timeout: float = 240.0) -> list[dict]:
    """Up to ten guesses, each {"place", "district", "state"}."""
    text = "\n".join(f"- {describe(clue)}" for clue in clues if clue.kind != "guess")
    answer = client.ask(model, SYSTEM, f"What the person remembered:\n{text}", SCHEMA, effort=effort,
                        max_tokens=16_000, timeout=timeout)
    good = [{key: str(guess.get(key, "")).strip() for key in ("place", "district", "state")}
            for guess in answer["guesses"] if isinstance(guess, dict)]
    return [guess for guess in good if guess["place"]][:GUESSES]
