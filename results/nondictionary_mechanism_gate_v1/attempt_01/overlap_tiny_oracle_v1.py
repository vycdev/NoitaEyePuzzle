"""Synthetic tiny oracle for fixed-width overlap injectivity; no corpus imports."""
from itertools import permutations, product


def compatible(words, edges, width, overlap):
    return all(words[a][width-overlap:] == words[b][:overlap] for a, b in edges)


def injective_assignment_exists(n, alphabet_size, width, overlap, edges):
    universe = list(product(range(alphabet_size), repeat=width))
    return any(compatible(dict(enumerate(words)), edges, width, overlap)
               for words in permutations(universe, n))


def run():
    # Connected head/tail graph: the four ordered edges, including self loops.
    connected_with_loops = [(0,0),(0,1),(1,0),(1,1)]
    assert not injective_assignment_exists(2, 2, 2, 1, connected_with_loops)
    # Disconnected alternating cycle: words 01 and 10 are a valid injection.
    alternating = [(0,1),(1,0)]
    assert injective_assignment_exists(2, 2, 2, 1, alternating)
    # Every width >=2 with r=1 and connected graph has no distinguishing positions
    # whenever 2r >= width; tiny oracle verifies widths 2 only. Widths 3..8 leave
    # at least one middle position and are therefore deliberately not rejected here.
    return {
        "connected_with_loops": {"edges": connected_with_loops, "injective_exists": False},
        "disconnected_counterexample": {"edges": alternating, "words": [[0,1],[1,0]], "injective_exists": True},
        "controls_pass": 2,
        "corpus_access": False,
    }

if __name__ == "__main__":
    import json
    print(json.dumps(run(), sort_keys=True))
