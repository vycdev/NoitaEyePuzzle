"""Check equivalent endings and rank their independently verified readings."""

from itertools import accumulate
from pathlib import Path

from mp1711_runtime import ENDINGS, ROOT, awake, external, pin, read, success, write

MODEL_DIR = ROOT / "results/poolselect_1648_20261123"
RULE = (
    "Keep the frozen arm's first legal key at index zero. At its fixed reset, enumerate all legal "
    "single-row replacements within the arm, in ascending row and native menu order, holding the other "
    "rows fixed. Retain the first index per distinct full reading. Prefer the highest step 1693 "
    "five-gram mean over hidden windows touching a variable letter. Break ties by lowest key index. "
    "Independently replay the selected key on all nine bodies. This finite closure can miss joint row "
    "or reset alternatives. Treat capped enumeration separately and preserve the original legal key."
)
ENDING_CAP = 35


def encode(path, data, key, fixed):
    with path.open("w") as out:
        def line(values):
            print(*values, file=out)

        line((data["n"], data["a"], len(data["ciphertext"])))
        line(data["sites"])
        line(key["q"])
        for letter, row in enumerate(key["T"]):
            line([*row, int(letter in fixed)])
        for cipher, crib, text in zip(data["ciphertext"], data["crib"], key["plaintext"], strict=True):
            line((len(cipher),))
            line(cipher)
            line(-1 if x is None else x for x in crib)
            line(text)


def candidates(path, key, lengths):
    offsets = [0, *accumulate(lengths)]
    n = len(key["q"])
    prior = -1
    output = []
    with path.open() as stream:
        for line in stream:
            index, letter, text, *cells = line.split()
            if index == "COMPLETE":
                counts = dict(menu_keys=int(letter), legal_keys=int(text), distinct_readings=int(cells[0]))
                assert len(output) == counts["distinct_readings"] and len(cells) == 1
                assert not stream.read()
                return output, counts
            index, letter = int(index), int(letter)
            assert index > prior
            prior = index
            text = bytes(x - 65 for x in text.encode("ascii"))
            assert len(text) == offsets[-1]
            bodies = tuple(text[left:right] for left, right in zip(offsets[:-1], offsets[1:], strict=True))
            row = tuple(map(int, cells))
            assert (index == 0 and letter == -1 and not row) or (index > 0 and len(row) == n)
            output.append((index, letter, row, bodies))
    raise ValueError(f"Incomplete equivalent-ending file {path.name}")


def scan(data, key, directory, end, stem, fixed=()):
    source = directory / f"{stem}.input.txt"
    result = directory / f"{stem}.readings.txt"
    encode(source, data, key, set(fixed) | dict(data["moves"]).keys())
    try:
        timing = external((ENDINGS, source, result), stem, min(ENDING_CAP, end - awake()), directory)
    finally:
        source.unlink()
    success(timing)
    rows, counts = candidates(result, key, list(map(len, data["crib"])))
    assert rows[0][3] == tuple(map(bytes, key["plaintext"]))
    return rows, counts | dict(timing=timing, readings=pin(result))


def closure_stats(rows):
    original = b"".join(rows[0][3])
    changed, maximum, maximum_index = set(), 0, 0
    for index, _, _, body in rows[1:]:
        deltas = {i for i, (x, y) in enumerate(zip(original, b"".join(body), strict=True)) if x != y}
        changed.update(deltas)
        if len(deltas) > maximum:
            maximum, maximum_index = len(deltas), index
    return dict(variable_positions=len(changed), max_single_reading_differences=maximum,
                max_difference_key_index=maximum_index)


def witness(key, candidate):
    _, letter, row, bodies = candidate
    moves = key["T"].copy()
    if letter >= 0:
        moves[letter] = list(row)
    return dict(q=key["q"], T=moves, plaintext=[list(body) for body in bodies])


def pick(data, key, rows, language):
    """Use the 1693 variable-window score with the frozen lowest-index tie rule."""
    import numpy as np
    from ps1648_selector import load_model
    from tk1693_search import flags_for_order

    if len(rows) == 1:
        return rows[0], None
    model = load_model(MODEL_DIR / f"model_{language}.ngram.gz")[5]
    matrix = np.frombuffer(b"".join(b"".join(row[3]) for row in rows), dtype=np.uint8).reshape(len(rows), -1)
    variable = (matrix != matrix[0]).any(axis=0)
    ends = np.flatnonzero(flags_for_order(data, variable))
    if ends.size == 0:
        return rows[0], None
    summed = np.zeros(len(rows), dtype=np.float64)
    for end in ends:
        codes = np.zeros(len(rows), dtype=np.int32)
        for start in range(end - 4, end + 1):
            codes *= 27
            codes += matrix[:, start]
        summed += model[codes]
    scores = summed / ends.size
    best = int(scores.argmax())
    return rows[best], dict(mean_log2=float(scores[best]), stock_mean_log2=float(scores[0]),
                            scored_windows=int(ends.size), tied_keys=int((scores == scores[best]).sum()))


def select_in_child(packet, raw, output, paths_file, stop):
    from fm1577_worker import limit_reads
    from nj1606_common import replay

    spec = read(paths_file)
    model = MODEL_DIR / f"model_{spec['language']}.ngram.gz"
    readings = Path(spec["readings"])
    limit_reads([packet, raw, output, output.with_suffix(".json.tmp"), readings, model])
    data = read(packet)
    key = read(raw)["certificate"]["witness"]
    rows, counts = candidates(readings, key, list(map(len, data["crib"])))
    best, score = pick(data, key, rows, spec["language"])
    selected = witness(key, best)
    evidence = replay(data, selected, "L1249")
    assert awake() < stop
    write(output, dict(witness=selected, key_index=best[0], score=score, physical=evidence,
                       **counts, **closure_stats(rows)))
