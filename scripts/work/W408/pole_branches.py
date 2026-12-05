"""Check both complete-map reciprocal sum ceilings and construct the next rank."""

from collections import Counter
from random import Random
import time

from core import complete, interpolation, native, replay_word
from plants import Q, SEED, high_complete
from run import verify_card, write


def main():
    started = time.monotonic()
    squares = {x * x % Q for x in range(1, Q)}
    size_counts = Counter()
    for k in range(1, Q):
        fibers = Counter((x + k * pow(x, -1, Q)) % Q for x in range(1, Q))
        assert set(fibers.values()) <= {1, 2}
        assert len(fibers) == (42 if k in squares else 41)
        size_counts[len(fibers)] += 1
    assert 2 not in squares
    receipt, word = high_complete(Q, Random(SEED + 8), numerator=2)
    if word is None:
        status = "UNKNOWN"
        ranked = None
    else:
        perm = replay_word(Q, word)
        assert complete(Q, perm)
        pairs = tuple(enumerate(perm))
        scores = native(Q, [pairs])[0]
        verify_card(Q, pairs, scores, interpolation(Q, pairs))
        assert scores["projective"]["observed"]["value"] == 41
        assert scores["projective"]["rank"]["value"] == len(word["outer_inversions"]) == 42
        status = "SAT"
        ranked = {"permutation": perm, "word": word, "scores": scores}
    write("pole_branches.json", {"fiber_count_by_numerator": size_counts, "numerator": 2,
                                 "status": status, "search": receipt, "witness": ranked,
                                 "seconds": time.monotonic() - started})


if __name__ == "__main__":
    main()
