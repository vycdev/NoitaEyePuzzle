"""Inject a locally glyph-blind passage while holding the ordinary score fixed."""

import inspect
import time

from adapters import ADAPTERS, ALPHABET, decode, encode, menu
from audit import ARMS, OUTPUT, admissible, fixture_raw, fixtures, legal_replacements, write_json
from reference import Trace, changed_positions, physical_check


PASSAGES = ("THE LANTERN.", "AT FIRST SUN", "KEEP A LIGHT", "THE WIND WAS")


def frozen_passage(arm, geom, setting, chart, original, frame):
    for passage in PASSAGES:
        assert len(passage) == 12
        for start in range(40, 87):
            authoring = original[:start] + passage + original[start + len(passage):]
            raw = encode(arm, geom, setting, chart, authoring, frame)
            if admissible(raw, chart, arm):
                assert decode(arm, geom, setting, chart, raw) == authoring
                return raw, authoring, start, passage
    raise AssertionError(("could not forward-encode the authoring without a double", arm, setting))


def inject(actual, start, passage):
    return actual[:start] + passage + actual[start + len(passage):]


def intervention(arm, geom, setting, chart, raw, original, frozen_window, inside):
    trace = Trace(arm, geom, setting, chart, raw[0])
    palette = ALPHABET[:29] if arm == "W170" else ALPHABET[:30]
    for index in range(2, len(raw)):
        for glyph in legal_replacements(raw, index, chart, trace.rank):
            start, before, after = trace.mutation(raw, original, index, glyph)
            footprint = set(range(start, start + len(before)))
            if inside:
                if not footprint <= frozen_window:
                    continue
            elif footprint & frozen_window:
                continue
            if [(c in palette) for c in before] != [(c in palette) for c in after]:
                continue
            modified = raw[:index] + [glyph] + raw[index + 1:]
            assert admissible(modified, chart, arm)
            expected = original[:start] + after + original[start + len(before):]
            real = decode(arm, geom, setting, chart, modified)
            assert real == expected and real != original
            assert encode(arm, geom, setting, chart, real, modified[0]) == modified
            output_change = changed_positions(real, original)
            assert all((position in frozen_window) == inside for position in output_change)
            physical_check(modified, geom)
            return modified, real, {"raw_index": index, "from_to_rank": [trace.rank[raw[index]], trace.rank[glyph]],
                                    "output_positions": output_change}
    raise AssertionError(("no role intervention with identical profile membership mask", arm, setting, inside))


def run_arm(arm):
    chart, panels = next(fixtures(arm))
    geom, frame, source, cover = panels[0]
    out = []
    for setting in menu(arm):
        _, seed_text, _ = fixture_raw(arm, geom, setting, chart, frame, source, cover)
        other_panel = panels[1]
        keeper, _, _ = fixture_raw(arm, other_panel[0], setting, chart, *other_panel[1:])
        assert set(keeper[1:]) == set(chart)
        assert set(keeper[1:]) == set(chart)
        raw, original, start, passage = frozen_passage(arm, geom, setting, chart, seed_text, frame)
        window = set(range(start, start + len(passage)))
        assert inject(original, start, passage) == original
        row = {"setting": setting, "frozen_output_interval": [min(window), max(window) + 1],
               "fixed_characters": passage}
        for name, inside in (("touched_interval", True), ("disjoint_interval", False)):
            changed, actual, witness = intervention(arm, geom, setting, chart, raw, original, window, inside)
            forged = inject(actual, start, passage)
            ciphertext = encode(arm, geom, setting, chart, forged, raw[0])
            assert (forged == original) == inside
            assert (ciphertext == changed) != inside
            assert all(forged[i] == actual[i] for i in range(len(forged)) if i not in window)
            row[name] = {**witness, "forged_text_unchanged": forged == original,
                         "independent_exact_replay": ciphertext == changed}
        out.append(row)
    return out


def format_certificate():
    record = {}
    for arm, source in ADAPTERS.items():
        alphabet = source.trial.ALPHABET
        inverse = source.trial.decrypt if arm == "W004" else source.trial.decode
        actual = inspect.getsource(inverse)
        assert alphabet == ALPHABET and len(alphabet) == len(set(alphabet)) == 83
        assert all(char.isprintable() for char in alphabet)
        assert "ALPHABET[" in actual
        record[arm] = {"printable_output_characters": 83,
                       "non_ascii_printable_characters": [char for char in alphabet if not char.isascii()],
                       "renderer": str(inverse.__name__)}
    return record


def main():
    start = time.monotonic()
    report = {"arms": {arm: run_arm(arm) for arm in ARMS}, "format_certificate": format_certificate(),
              "runtime_seconds": time.monotonic() - start}
    print(write_json(OUTPUT / "partial_faults.json", report), report["runtime_seconds"], flush=True)


if __name__ == "__main__":
    main()
