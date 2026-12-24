"""Run one case through a method and write down where the right place came."""

from eval.cases import Case
from eval.fuzzy import FuzzySearch
from eval.hits import hit_places
from slh.engine import Engine
from slh.shortlist import LEADERS, Ranking


def where(engine: Engine, ranking: Ranking, case: Case) -> dict:
    """Ranks of the first hit, counted in lines (folded) and in single places.

    Lines are made from the best 2,000 places. Beyond those there is only the unfolded rank.
    """
    if not ranking.fits:
        return {"folded": None, "unfolded": None, "first": None}
    hits = hit_places(engine.places, case.home)
    wanted = set(hits.tolist())
    lines = engine.shortlister.lines(ranking, LEADERS)
    folded = next((number for number, line in enumerate(lines, 1) if line.lead in wanted), None)
    first = engine.describe(lines[0].lead)
    return {"folded": folded, "unfolded": ranking.position(hits),
            "first": ", ".join(part for part in (first["name"], first["district"], first["state"]) if part)}


def run_case(engine: Engine, case: Case) -> dict:
    clues = list(case.clues)
    return {"id": case.id,
            "ranking": where(engine, engine.rank(clues, "places"), case),
            "fuzzy": where(engine, FuzzySearch(engine.places, engine.shortlister).rank(clues), case)}
