"""Learn letter costs from the fitting pairs.

Each pair is either a respelling of one name or two unrelated names. The two cases are fitted together
(expectation-maximisation), so that unrelated names do not teach the model false letter swaps.
"""

import numpy as np

from slh.settings import SOUND
from slh.sound import SYMBOLS, SoundModel, mark_doubles
from slh.text import WIDTH, encode
from tools import spelling_pairs

ROUNDS = 20
SMOOTHING = 0.5  # imaginary extra sightings, so that no letter swap is impossible
STOP = 0.1  # chance that a respelling ends after any step


def forward(a, b, la, lb, p) -> np.ndarray:
    """Chance of producing the first i letters of one name with the first j of the other."""
    size = len(la)
    table = np.zeros((WIDTH + 1, WIDTH + 1, size))
    table[0, 0] = 1.0
    for i in range(int(la.max()) + 1):
        for j in range(int(lb.max()) + 1):
            if i:
                table[i, j] += table[i - 1, j] * p[a[:, i - 1], 0]
            if j:
                table[i, j] += table[i, j - 1] * p[0, b[:, j - 1]]
            if i and j:
                table[i, j] += table[i - 1, j - 1] * p[a[:, i - 1], b[:, j - 1]]
    return table


def backward(a, b, la, lb, p) -> np.ndarray:
    size = len(la)
    table = np.zeros((WIDTH + 2, WIDTH + 2, size))
    everyone = np.arange(size)
    table[la, lb, everyone] = 1.0
    for i in range(int(la.max()), -1, -1):
        for j in range(int(lb.max()), -1, -1):
            more_a, more_b = i < la, j < lb
            if i < WIDTH:
                table[i, j] += np.where(more_a, table[i + 1, j] * p[a[:, i], 0], 0)
            if j < WIDTH:
                table[i, j] += np.where(more_b, table[i, j + 1] * p[0, b[:, j]], 0)
            if i < WIDTH and j < WIDTH:
                table[i, j] += np.where(more_a & more_b, table[i + 1, j + 1] * p[a[:, i], b[:, j]], 0)
    return table


def fit(pairs: list[tuple[str, str]], rounds: int = ROUNDS) -> tuple[SoundModel, dict]:
    both = pairs + [(other, name) for name, other in pairs]  # hearing errors go both ways
    a, la = encode([name for name, _ in both])
    b, lb = encode([other for _, other in both])
    a, b, la, lb = mark_doubles(a), mark_doubles(b), la.astype(int), lb.astype(int)
    size, everyone = len(both), np.arange(len(both))

    seen = np.bincount(np.concatenate([a[a > 0], b[b > 0]]), minlength=SYMBOLS).astype(float)
    letter = seen / seen.sum()
    prior = np.where(np.arange(SYMBOLS) == 0, 1.0, np.maximum(letter, 1e-6))
    ends = np.log(1 / (np.mean(la) + 1))
    unrelated = (np.where(a > 0, np.log(letter[a], where=a > 0, out=np.zeros(a.shape)), 0).sum(1)
                 + np.where(b > 0, np.log(letter[b], where=b > 0, out=np.zeros(b.shape)), 0).sum(1)
                 + (la + lb) * np.log(1 - np.exp(ends)) + 2 * ends)

    p = np.outer(letter, letter) * 0.05  # start: mostly the same letter, a few changes
    p[0, 1:] = p[1:, 0] = 0.05 * letter[1:]
    p[np.arange(1, SYMBOLS), np.arange(1, SYMBOLS)] += 0.8 * letter[1:]
    p[0, 0] = 0
    p *= (1 - STOP) / p.sum()
    share = 0.5
    for _ in range(rounds):
        ahead, behind = forward(a, b, la, lb, p), backward(a, b, la, lb, p)
        chance = ahead[la, lb, everyone]
        respelt = np.log(share) + np.log(np.maximum(chance, 1e-300)) + np.log(STOP)
        weight = 1 / (1 + np.exp(np.clip(np.log(1 - share) + unrelated - respelt, -500, 500)))
        scale = weight / np.maximum(chance, 1e-300)
        counts = np.zeros((SYMBOLS, SYMBOLS))
        for i in range(int(la.max()) + 1):
            for j in range(int(lb.max()) + 1):
                here = ahead[i, j] * scale
                if i < WIDTH:
                    use = i < la
                    np.add.at(counts, (a[use, i], 0), (here * behind[i + 1, j] * p[a[:, min(i, WIDTH - 1)], 0])[use])
                if j < WIDTH:
                    use = j < lb
                    np.add.at(counts, (0, b[use, j]), (here * behind[i, j + 1] * p[0, b[:, min(j, WIDTH - 1)]])[use])
                if i < WIDTH and j < WIDTH:
                    use = (i < la) & (j < lb)
                    move = here * behind[i + 1, j + 1] * p[a[:, i], b[:, j]]
                    np.add.at(counts, (a[use, i], b[use, j]), move[use])
        counts = (counts + counts.T) / 2 + SMOOTHING * np.outer(prior, prior)
        counts[0, 0] = 0
        p = counts / counts.sum() * (1 - STOP)
        share = float(np.clip(weight.mean(), 0.05, 0.95))

    # Costs compare each change with keeping both letters, so the same spelling costs nothing.
    keep = np.sqrt(np.diag(p))
    keep[0] = 1
    with np.errstate(divide="ignore"):
        swap = -np.log(p / np.outer(keep, keep))
    gap = swap[0].copy()
    gap[0], swap[0], swap[:, 0] = 0, 0, 0
    np.fill_diagonal(swap, 0)
    model = SoundModel(np.maximum(swap, 0).astype(np.float32), np.maximum(gap, 0).astype(np.float32))
    return model, {"pairs": len(pairs), "respelling_share": round(share, 3), "rounds": rounds}


def main() -> None:
    model, about = fit(spelling_pairs.load("fit"))
    model.save(SOUND, {"fitted_on": "eval/spellings/fit.json", **about})
    print(f"learned from {about['pairs']:,} pairs; {about['respelling_share']:.0%} look like respellings")


if __name__ == "__main__":
    main()
