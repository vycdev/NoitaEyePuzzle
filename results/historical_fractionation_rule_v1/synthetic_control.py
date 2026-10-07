"""Synthetic ADFGX-style coordinate fractionation control; no Eye data used."""
from __future__ import annotations

ALPHABET = "ABCDEFGHIKLMNOPQRSTUVWXYZ"


def keyed_square(keyword: str) -> str:
    out = ""
    for ch in keyword.upper() + ALPHABET:
        if ch == "J":
            ch = "I"
        if ch in ALPHABET and ch not in out:
            out += ch
    if len(out) != 25:
        raise ValueError("square must contain 25 distinct symbols")
    return out


def columnar_write(digits: list[int], order: tuple[int, ...]) -> list[int]:
    width = len(order)
    rows = (len(digits) + width - 1) // width
    matrix = [digits[r * width : min((r + 1) * width, len(digits))] for r in range(rows)]
    out: list[int] = []
    for col in order:
        out.extend(row[col] for row in matrix if col < len(row))
    return out


def columnar_read(cipher: list[int], order: tuple[int, ...], width: int) -> list[int]:
    if sorted(order) != list(range(width)):
        raise ValueError("order must be a permutation of all columns")
    rows = (len(cipher) + width - 1) // width
    long_cols = len(cipher) % width
    lengths = [rows if len(cipher) % width == 0 or col < long_cols else max(0, rows - 1) for col in range(width)]
    cols: list[list[int]] = [[] for _ in range(width)]
    offset = 0
    for col in order:
        size = lengths[col]
        cols[col] = cipher[offset : offset + size]
        offset += size
    if offset != len(cipher):
        raise ValueError("invalid column lengths")
    out = []
    for row in range(rows):
        for col in range(width):
            if row < len(cols[col]):
                out.append(cols[col][row])
    return out


def pack_trigrams(digits: list[int]) -> list[int]:
    if len(digits) % 3:
        raise ValueError("direction stream cannot be packed into complete trigrams")
    if any(not 0 <= d < 5 for d in digits):
        raise ValueError("direction outside 0..4")
    return [digits[i] * 25 + digits[i + 1] * 5 + digits[i + 2] for i in range(0, len(digits), 3)]


def unpack_trigrams(values: list[int]) -> list[int]:
    if any(not 0 <= v < 125 for v in values):
        raise ValueError("trigram outside 0..124")
    return [d for v in values for d in (v // 25, (v // 5) % 5, v % 5)]


def encode(text: str, order: tuple[int, ...], square: str) -> list[int]:
    if len(text) % 3:
        raise ValueError("strict no-padding ADFGX output packs by trigrams only when plaintext length is divisible by 3")
    digits: list[int] = []
    for ch in text:
        i = square.index(ch)
        digits.extend((i // 5, i % 5))
    return pack_trigrams(columnar_write(digits, order))


def decode(values: list[int], order: tuple[int, ...], square: str) -> str:
    digits = unpack_trigrams(values)
    if len(digits) % 2:
        raise ValueError("coordinate stream has odd length")
    coords = columnar_read(digits, order, len(order))
    if len(coords) % 2:
        raise ValueError("coordinate stream has odd length")
    out = []
    for i in range(0, len(coords), 2):
        if coords[i] > 4 or coords[i + 1] > 4:
            raise ValueError("coordinate outside 0..4")
        out.append(square[coords[i] * 5 + coords[i + 1]])
    return "".join(out)


def main() -> None:
    order = (2, 0, 1)
    square = keyed_square("ZEBRA")
    plain = "ABCDEF"
    cipher = encode(plain, order, square)
    assert decode(cipher, order, square) == plain
    # For a complete direction stream of 3N visible digits to split into
    # coordinate pairs, N must be even when bodies are independently framed.
    for n in (2, 4, 10):
        digits = [i % 5 for i in range(3 * n)]
        assert len(digits) % 2 == 0
    try:
        encode("A", order, square)
    except ValueError as exc:
        odd_rejected = "divisible by 3" in str(exc)
    else:
        raise AssertionError("non-packable strict source must be rejected")
    assert odd_rejected
    print({"plaintext": plain, "keyed_square": square, "column_order": list(order), "cipher_trigrams": cipher,
           "decoded": decode(cipher, order, square), "parity_controls": ["N=2,4,10 pass even-length check"],
           "negative_control": "one-character source rejected under strict no-padding trigram packing"})


if __name__ == "__main__":
    main()


