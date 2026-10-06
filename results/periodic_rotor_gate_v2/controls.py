from __future__ import annotations

from itertools import permutations

N = 83


def valid_period(rotor: tuple[int, ...], period: int) -> bool:
    """A permutation has a wrap-compatible schedule exactly when pi**T=id."""
    if sorted(rotor) != list(range(N)) or period < 1:
        return False
    x = tuple(range(N))
    for _ in range(period):
        x = tuple(rotor[x[i]] for i in range(N))
    return x == tuple(range(N))


def power(rotor: tuple[int, ...], k: int) -> tuple[int, ...]:
    x = tuple(range(N))
    for _ in range(k):
        x = tuple(rotor[x[i]] for i in range(N))
    return x


def encode(plain: tuple[int, ...], codebook: tuple[int, ...], rotor: tuple[int, ...], period: int) -> tuple[int, ...]:
    if len(set(codebook)) != len(codebook) or any(not 0 <= x < N for x in codebook):
        raise ValueError("E must inject K plaintext identities into the 83 labels")
    if not valid_period(rotor, period):
        raise ValueError("rotor must be a permutation with pi**T = identity")
    if any(not 0 <= p < len(codebook) for p in plain):
        raise ValueError("plaintext identity outside codebook")
    powers = [power(rotor, r) for r in range(period)]
    return tuple(powers[i % period][codebook[p]] for i, p in enumerate(plain))


def decode(cipher: tuple[int, ...], codebook: tuple[int, ...], rotor: tuple[int, ...], period: int) -> tuple[int, ...]:
    if len(set(codebook)) != len(codebook) or not valid_period(rotor, period):
        raise ValueError("invalid codebook or rotor")
    inv = [0] * N
    for i, value in enumerate(codebook):
        inv[value] = i
    powers = [power(rotor, (-r) % period) for r in range(period)]
    plain = []
    for i, value in enumerate(cipher):
        base = powers[i % period][value]
        # Ensure the inverse result belongs to E's image, not merely label 0.
        if base not in codebook:
            raise ValueError("cipher label is outside phase image of E")
        plain.append(inv[base])
    return tuple(plain)


def main() -> None:
    ident = tuple(range(N))
    # T=25, with a rotor whose order is exactly 25.
    p25 = list(range(N))
    p25[:25] = p25[1:25] + p25[:1]
    p25 = tuple(p25)
    # T=30, with a rotor order 15: proper divisor of T is valid.
    p15 = list(range(N))
    p15[:15] = p15[1:15] + p15[:1]
    p15 = tuple(p15)
    # Order 3 does not divide T=4, despite a 4-slot phase array.
    p3 = list(range(N))
    p3[:3] = p3[1:3] + p3[:1]
    p3 = tuple(p3)
    assert valid_period(p25, 25)
    assert valid_period(p15, 30)
    assert not valid_period(p3, 4)
    assert valid_period(ident, 32)  # order 1 divides every tested period

    E = (4, 19, 52, 73)
    P = (0, 1, 0, 2, 3, 1, 2, 0, 3, 3, 1, 0)
    for T, rotor in ((25, p25), (30, p15), (32, ident)):
        C = encode(P, E, rotor, T)
        assert decode(C, E, rotor, T) == P
        # Independent per-body phase-zero reset reproduces the same body.
        assert encode(P, E, rotor, T) == C
    try:
        encode(P, E, p3, 4)
        raise AssertionError("order-3 rotor incorrectly accepted for T=4")
    except ValueError:
        pass
    try:
        decode((0,), E, p25, 25)
        raise AssertionError("off-image symbol incorrectly decoded")
    except ValueError:
        pass
    try:
        encode((0,), (7, 7), ident, 25)
        raise AssertionError("noninjective E incorrectly accepted")
    except ValueError:
        pass

    # A ciphertext symbol can stand for different plaintexts at different
    # phases, so a single phase-independent injective label->plaintext map is
    # not necessary under this valid ciphertext-side rotor.
    swap = list(range(N))
    swap[0], swap[1] = 1, 0
    swap = tuple(swap)
    rotor_plain = (0, 1, 0, 1)  # A,B,A,B
    rotor_cipher = encode(rotor_plain, (0, 1), swap, 2)
    assert rotor_cipher == (0, 0, 0, 0)
    assert decode(rotor_cipher, (0, 1), swap, 2) == rotor_plain
    assert len(set(zip(rotor_cipher, rotor_plain))) == 2
    assert len(set(rotor_cipher)) == 1

    print({
        "positive": "PASS: exact order 25 at T=25; proper divisor order 15 at T=30; identity at T=32; roundtrip and phase-zero reset",
        "negative": "PASS: order 3 rejected at T=4; noninjective E rejected; off-image ciphertext rejected",
        "scope_demo": "PASS: valid order-2 rotor maps one ciphertext label to A/B at alternating phases; a static shared label map would falsely reject it",
        "eye_data": "NOT ACCESSED",
    })


if __name__ == "__main__":
    main()
