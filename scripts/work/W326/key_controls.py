"""Isolate a wrong keyword, chart assignment or printed offset from framing."""

import time

from adapters import ADAPTERS, ALPHABET, decode, encode, menu
from audit import ARMS, OUTPUT, fixture_raw, fixtures, write_json
from reference import RANK, SIZE, blocks, physical_check


def scalar_setting(arm, setting):
    if arm == "W004":
        key, schedule = setting
        other = next(k for k in ADAPTERS[arm].trial.KEYWORDS if k != key)
        return other, schedule
    if arm == "W170":
        origin, assignment, step = setting
        return origin, assignment ^ 1, step
    mask, key, reset = setting
    other = next(k for k in ADAPTERS[arm].trial.KEYWORDS if k != key)
    return mask, other, reset


def transform(digits, delta, digitwise, endian):
    k = len(digits)
    exponents = list(range(k)) if endian == "little" else list(range(k - 1, -1, -1))
    if digitwise:
        sign = 1 if delta > 0 else -1
        return [(d + sign * (abs(delta) // SIZE ** i % SIZE)) % SIZE for d, i in zip(digits, exponents)]
    before = sum(digit * SIZE ** i for digit, i in zip(digits, exponents))
    after = (before + delta) % SIZE ** k
    return [after // SIZE ** i % SIZE for i in exponents]


def wrong_112(arm, geom, setting, chart, raw):
    width, endian, mode = setting
    sign = 1 if mode == "add" else -1
    digitwise = mode == "digitwise"
    chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
    recovered = []
    rebuilt = [raw[0]]
    for a, b in blocks(arm, geom, width):
        observed = [chart_rank[glyph] for glyph in raw[a + 1:b + 1]]
        known = transform(observed, 112 * sign, digitwise, endian)
        recovered.extend(ALPHABET[rank] for rank in known)
        inverse = transform([RANK[c] for c in recovered[a:b]], -112 * sign, digitwise, endian)
        rebuilt.extend(chart[rank] for rank in inverse)
    assert rebuilt == raw
    return "".join(recovered)


def helper_probe():
    source = ADAPTERS["W279"].replay
    values = (55, 81, 82, 7)
    for sign in (-1, 1):
        for endian in ("little", "big"):
            for carry in (False, True):
                result_111 = source.column_shift(values, endian, sign * 111, carry)
                result_112 = source.column_shift(values, endian, sign * 112, carry)
                assert result_111 == result_112
                assert result_111 == transform(values, sign * 111, not carry, endian)
                assert result_112 != transform(values, sign * 112, not carry, endian)
    return {"sign_endian_mode_checks": 8, "amount_magnitude_changes_ignored": True}


def main():
    start = time.monotonic()
    report = {}
    for arm in ARMS:
        chart, panels = next(fixtures(arm))
        results = []
        for setting in menu(arm):
            differences = []
            for p in panels:
                raw, text, _ = fixture_raw(arm, p[0], setting, chart, *p[1:])
                if arm.startswith("W279"):
                    wrong = wrong_112(arm, p[0], setting, chart, raw)
                    # Interpret the same valid packet as a 112 plant and run the actual 111 menu.
                    assert decode(arm, p[0], setting, chart, raw) == text
                else:
                    other = scalar_setting(arm, setting)
                    wrong = decode(arm, p[0], other, chart, raw)
                    assert encode(arm, p[0], other, chart, wrong, raw[0]) == raw
                assert encode(arm, p[0], setting, chart, text, raw[0]) == raw
                physical_check(raw, p[0])
                differences.append(sum(a != b for a, b in zip(text, wrong)))
            assert min(differences) > 0
            results.append({"setting": setting, "other": 112 if arm.startswith("W279") else other,
                            "output_differences_by_panel": differences})
        report[arm] = results
    result = {"frame_preserving_wrong_key": report, "W279_helper_qualification": helper_probe(),
              "runtime_seconds": time.monotonic() - start}
    print(write_json(OUTPUT / "key_controls.json", result), result["runtime_seconds"], flush=True)


if __name__ == "__main__":
    main()
