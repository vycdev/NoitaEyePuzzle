from __future__ import annotations

N = 83
T = 27


def rot(x: int) -> int:
    """Order-three cycle 0->1->2->0; fix all other 80 labels."""
    return (x + 1) % 3 if x < 3 else x


def rotor_power(x: int, exponent: int) -> int:
    for _ in range(exponent % T):
        x = rot(x)
    return x


def encode(body: tuple[int, ...], codebook: tuple[int, ...]) -> tuple[int, ...]:
    assert len(set(codebook)) == len(codebook)
    return tuple(rotor_power(codebook[p], i) for i, p in enumerate(body))


def decode(cipher: tuple[int, ...], codebook: tuple[int, ...]) -> tuple[int, ...]:
    inv = {rotor_power(codebook[p], T - (i % T)): p for i, p in enumerate(range(len(codebook)))}
    # Correct phase inversion is pi^(-i); codebook lookup is phase-specific.
    out = []
    for i, c in enumerate(cipher):
        base = rotor_power(c, -i)
        if base not in codebook:
            raise ValueError("outside phase image")
        out.append(codebook.index(base))
    return tuple(out)


def support(body: tuple[int, ...], cipher: tuple[int, ...], phase: int) -> set[int]:
    return {c for i, c in enumerate(cipher) if i % T == phase}


def main() -> None:
    E = (0, 1)  # A->0, B->1
    A = (0,) * T
    B = (1,) * T
    ca, cb = encode(A, E), encode(B, E)
    assert decode(ca, E) == A and decode(cb, E) == B
    assert T % 3 == 0  # pi**T=id, while ord(pi)=3 is a proper divisor
    assert rot(rot(rot(0))) == 0
    assert all(rot(x) == x for x in range(3, N))

    # All 83 labels round-trip through each phase permutation and its inverse.
    for phase in range(T):
        for x in range(N):
            y = rotor_power(x, phase)
            assert rotor_power(y, -phase) == x

    # Each body starts at phase zero. Across the two bodies, the observed
    # phase supports are {0,1}, {1,2}, {2,0}; their union conflict graph is K3.
    phase_sets = []
    for r in range(3):
        phase_sets.append({ca[r], cb[r]})
    assert phase_sets == [{0, 1}, {1, 2}, {2, 0}]
    edges = set()
    for S in phase_sets:
        u, v = sorted(S)
        edges.add((u, v))
    assert edges == {(0, 1), (0, 2), (1, 2)}
    assert len(phase_sets[0] | phase_sets[1] | phase_sets[2]) == 3
    # Triangle requires 3 colors, while the concrete encoder uses only A,B.
    assert len(E) == 2

    # The earlier one-body all-zero witness is valid but insufficient to show
    # a coloring failure: its aggregate graph is edgeless and 2-colorable.
    old_plain = (0, 1, 0, 1)
    old_single = tuple((1 - old_plain[i]) if i % 2 else old_plain[i] for i in range(4))
    assert old_single == (0, 0, 0, 0)  # order-2 swap, E=(0,1)
    assert len({(c, p) for c, p in zip(old_single, (0, 1, 0, 1))}) == 2

    # Independent phase-zero reset: re-encoding either body starts again at
    # E(p_0), and matches the original entire body.
    assert encode(A, E) == ca and encode(B, E) == cb
    assert ca[0] == E[0] and cb[0] == E[1]

    print({
        "result": "PASS",
        "rotor": "order 3 on labels 0,1,2; fixes remaining 80; order divides T=27",
        "full_83_inverse": "PASS for every label and every phase 0..26",
        "positive_rotor_controls": "PASS: two K=2 bodies decode exactly and independently reset at phase zero",
        "coloring_counterexample": "PASS: phase supports form triangle 01,12,20, requiring 3 colors although E uses K=2",
        "old_0000_example": "preserved; explicitly insufficient to disprove 2-colorability",
        "eye_data": "NOT ACCESSED",
    })


if __name__ == "__main__":
    main()

