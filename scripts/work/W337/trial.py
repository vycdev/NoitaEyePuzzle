"""Run the frozen W337 menu, plants and both matched-control cohorts."""

import hashlib
import json
import random
import time
from collections import Counter

from scripts.latin_homophonic_search import constrained_shuffle
from scripts.work.W306.sampling import euler_reorder
from scripts.work.W337 import model, replay


COUNT = 39
SEED = 20261203337
PREFIX = 24
PACKET_DRAWS = 100
SHORT_NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
ARMS = ("histogram", "euler")
PROSE = (
    "AT DAWN WE LEFT THE FARM AND FOLLOWED THE FOOTPATH TO THE RIVER. "
    "THE STONES WERE WET, SO WE CARRIED THE LANTERN ACROSS ONE AT A TIME.",
    "AAMULLA LÄHDIMME TALOSTA JA KULJIMME POLKUA PITKIN JOELLE. "
    "KIVET OLIVAT MÄRKIÄ, JOTEN KANNOIMME LYHDYN SILLAN YLI VUOROTELLEN.",
    "THE ENGINE STOPPED NEAR THE LAST MARKER. I CHECKED THE FUEL AND ASKED "
    "THE WATCHMAN TO BRING A BUCKET FROM THE SHED BEFORE THE RAIN RETURNED.",
    "MOOTTORI PYSÄHTYI VIIMEISEN MERKIN LUONA. TARKISTIN POLTTOAINEEN JA "
    "PYYSIN VAHTIA TUOMAAN VAJASTA ÄMPÄRIN ENNEN KUIN SADE PALASI.",
    "I FOUND THE LETTER UNDER A PLATE ON THE TABLE. IT ASKED US TO LEAVE THE "
    "GATE OPEN UNTIL THE LAST WAGON REACHED THE VILLAGE.",
    "LÖYSIN KIRJEEN PÖYDÄLTÄ LAUTASEN ALTA. SIINÄ PYYDETTIIN PITÄMÄÄN "
    "PORTTI AUKI, KUNNES VIIMEISET VAUNUT SAAPUISIVAT KYLÄÄN.",
    "THE CHILDREN WAITED NEAR THE WELL WHILE I WALKED TO THE ORCHARD. "
    "A STRONG WIND HAD BLOWN APPLES ONTO THE ROAD DURING THE NIGHT.",
    "LAPSET ODOTTIVAT KAIVON LUONA, KUN MINÄ KÄVELIN HEDELMÄTARHAAN. "
    "KOVA TUULI OLI YÖLLÄ PUDOTTANUT OMENOITA TIELLE.",
)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def dump(path, payload, compact=False):
    data = json.dumps(payload, ensure_ascii=False, indent=None if compact else 2) + "\n"
    path.write_text(data, encoding="utf-8")
    return {"file": str(path.relative_to(model.ROOT)), "bytes": len(data.encode("utf-8")),
            "sha256": sha256(data.encode("utf-8"))}


def no_doubles(body):
    return all(a != b for a, b in zip(body, body[1:]))


def hand_checks():
    assert model.ALPHABET == replay.ORACLE_ALPHABET and len(set(model.ALPHABET)) == 83
    assert tuple(chart[:len(front)] for chart, front in zip(model.build_charts(), replay.FRONTS)) == replay.FRONTS
    alphabet = tuple(range(83))
    body = (66, 5, 0)
    cases = (
        ("encrypted", "_IB", ((0, 2, 66), (2, 1, 5), (3, 0, 0))),
        ("external", "KD", ((0, 1, 5), (1, 0, 0))),
    )
    for frame, text, trace in cases:
        setting = model.Setting("natural", frame, "pupil-feedback")
        orientation = {value: replay.digits(value)[1] for value in alphabet}
        assert model.Decoder(alphabet, setting).decode(body) == (text, trace)
        assert replay.encode(text, alphabet, setting, orientation) == (body, trace)
    rows = ((2, 3, 0), (1, 1, 4))
    geometry = replay.row_geometry(rows)
    assert tuple(rows[coords[1][0]][coords[1][1]] for _, _, coords in geometry) == (3, 1)
    assert replay.draw_rows((66, 105), (rows, geometry)) == rows


def plant_packet(setting, glyphs, orientation, wrong_chart=False):
    planted, ciphertexts, traces = [], [], []
    for text in PROSE:
        oracle = replay.Encoder(glyphs, setting, orientation, wrong_chart)
        for char in text:
            oracle.advance(char)
        planted.append(text)
        ciphertexts.append(tuple(oracle.output))
        traces.append(tuple(oracle.trace))
    oracle = replay.Encoder(glyphs, setting, orientation, wrong_chart)
    ladder = [oracle.advance(forced_glyph=66)]
    ladder.extend(oracle.advance(forced_glyph=glyph) for glyph in glyphs + glyphs[::-1])
    ladder.extend(oracle.advance(char) for char in model.ALPHABET)
    planted.append("".join(ladder))
    ciphertexts.append(tuple(oracle.output))
    traces.append(tuple(oracle.trace))
    return planted, ciphertexts, traces


def qualify():
    hand_checks()
    glyphs = tuple(glyph for glyph in range(125) if glyph % 3 != 1)[:83]
    orientation = {glyph: replay.digits(glyph)[1] for glyph in glyphs}
    assert len(glyphs) == 83 and 66 in glyphs and glyphs.index(66) != 66
    decoders = {setting: model.Decoder(glyphs, setting) for setting in model.MENU}
    receipt = []
    for setting in model.MENU:
        planted, ciphertexts, traces = plant_packet(setting, glyphs, orientation)
        assert set("".join(planted)) == set(model.ALPHABET)
        assert {rank for trace in traces for _, _, rank in trace} == set(range(83))
        assert {selected for trace in traces for _, selected, _ in trace} == set(range(3))
        assert any(66 in body[1:] for body in ciphertexts)
        assert all(any(after[0] < before[0] for before, after in zip(trace, trace[1:])) for trace in traces)
        if setting.frame == "encrypted":
            assert ciphertexts[-1][0] == 66 and traces[-1][0][0] == 0
        for plain, cipher, trace in zip(planted, ciphertexts, traces):
            assert decoders[setting].decode(cipher) == (plain, trace), setting
            assert replay.encode(plain, glyphs, setting, orientation) == (cipher, trace), setting
        wrong = 0
        for alternative, decoder in decoders.items():
            if alternative == setting:
                continue
            # Compare the shared canonical cells too, so unequal payload lengths
            # cannot by themselves pass the wrong-frame check.
            pairs = [(plain, decoder.decode(cipher)[0]) for plain, cipher in zip(planted, ciphertexts)
                     if alternative.frame != "external" or cipher[0] == 66]
            assert any(a[-min(len(a), len(b)):] != b[-min(len(a), len(b)):]
                       for a, b in pairs), (setting, alternative)
            wrong += 1
        receipt.append({"setting": setting.label, "bodies": len(planted),
                        "characters": sum(map(len, planted)), "wrong_settings_changed": wrong,
                        "internal_66": sum(body[1:].count(66) for body in ciphertexts),
                        "selector_counts": dict(Counter(slot for trace in traces for _, slot, _ in trace))})
    setting = model.MENU[0]
    planted, ciphertexts, traces = plant_packet(setting, glyphs, orientation, wrong_chart=True)
    assert set(planted[-1]) == set(model.ALPHABET) and len(traces) == len(ciphertexts) == 9
    mismatch = sum(a != b for plain, body in zip(planted, ciphertexts)
                   for a, b in zip(plain, decoders[setting].decode(body)[0]))
    assert mismatch > 0
    return {"known_settings": receipt, "mismatch_changed_characters": mismatch,
            "hand_vectors": 2, "physical_two_triangle_checks": 1}


def build_null(arm, eye, seed):
    if arm == "histogram":
        tails, attempts = constrained_shuffle([body[1:] for body in eye], seed)
        if any(tail[0] == 66 for tail in tails):
            return None, attempts, "leading-boundary double"
        return tuple((66,) + tuple(tail) for tail in tails), attempts, None
    rng = random.Random(seed)
    return tuple(euler_reorder(body, rng, protected=PREFIX - 1) for body in eye), None, None


def verify_null(arm, eye, packet):
    changes = []
    for original, new in zip(eye, packet):
        assert len(new) == len(original) and new[0] == 66 and no_doubles(new)
        assert sorted(new) == sorted(original)
        if arm == "euler":
            assert new[:PREFIX] == original[:PREFIX] and new[-1] == original[-1]
            assert sorted(zip(new, new[1:])) == sorted(zip(original, original[1:]))
        changes.append(sum(a != b for a, b in zip(original, new)))
    return changes


def generate_control_packets(eye):
    master = random.Random(SEED)
    packets = {arm: [] for arm in ARMS}
    receipt = {arm: [] for arm in ARMS}
    for arm in ARMS:
        used = {eye}
        for case in range(1, COUNT + 1):
            excluded = []
            for _ in range(PACKET_DRAWS):
                seed = master.getrandbits(64)
                packet, tries, error = build_null(arm, eye, seed)
                if error or packet in used:
                    excluded.append({"seed": seed, "reason": error or "duplicate packet"})
                    continue
                changed = verify_null(arm, eye, packet)
                used.add(packet)
                packets[arm].append(packet)
                receipt[arm].append({"case": case, "seed": seed, "prior_draws_rejected": excluded,
                                     "body_shuffle_attempts": tries, "changes_per_body": changed})
                break
            else:
                raise RuntimeError(f"{arm} enrollment capped before case {case}")
    return packets, receipt


def run_menu(packet, decoders, glyphs, frames, atlas, middle, digits_rows):
    expected_rows = tuple(replay.draw_rows((frame,) + body, panel)
                          for body, frame, panel in zip(packet, frames, atlas))
    if digits_rows:
        assert expected_rows == tuple(rows for rows, _ in atlas)
    outputs = {}
    for setting, decoder in decoders.items():
        texts, traces = [], []
        for index, (body, frame, panel) in enumerate(zip(packet, frames, atlas)):
            text, trace = decoder.decode(body)
            regenerated, independent_trace = replay.encode(text, glyphs, setting, middle)
            assert regenerated == body and independent_trace == trace, (setting, SHORT_NAMES[index])
            assert replay.draw_rows((frame,) + regenerated, panel) == expected_rows[index]
            texts.append(text)
            traces.append(trace)
        outputs[setting.label] = (texts, traces)
    return outputs


def plain(outputs):
    return {setting: texts for setting, (texts, _) in outputs.items()}


def count_letters(texts):
    return sum(char.isalpha() or char == " " for text in texts for char in text)


def readout(eye, controls, selected):
    def packet_lines(setting, texts, lead):
        lines = [f"[{lead} | {setting} | letter+space {count_letters(texts)}/{sum(map(len, texts))}]"]
        lines.extend(f"{name} |{text}|" for name, text in zip(SHORT_NAMES, texts))
        return lines + [""]

    eye_lines = []
    control_lines = []
    for setting in eye:
        eye_lines.extend(packet_lines(setting, eye[setting], "eye"))
        for arm in ARMS:
            for case in selected[setting][arm]:
                lines = packet_lines(setting, controls[arm][case - 1][setting], f"{arm} {case:02d}")
                control_lines.extend(lines)
    (model.SCRATCH / "read_eye.txt").write_text("\n".join(eye_lines), encoding="utf-8")
    (model.SCRATCH / "read_controls.txt").write_text("\n".join(control_lines), encoding="utf-8")


def main():
    start = time.perf_counter()
    note = model.ROOT / "notes/work/WORK_W337.md"
    assert "Recorded at 2026-12-05T01:02:53Z" in note.read_text(encoding="utf-8")
    known = qualify()
    qualified_seconds = time.perf_counter() - start
    inputs = {path: path.read_bytes() for path in (model.CSV, model.JSON)}
    raw, records = model.read_csv(inputs[model.CSV])
    atlas, native_middle = replay.read_physical(inputs[model.JSON], model.NAMES, records)
    frames = tuple(panel[0] for panel in raw)
    eye = tuple(panel[1:] for panel in raw)
    glyphs = tuple(sorted(set().union(*eye)))
    assert len(glyphs) == 83 and all(body[0] == 66 and no_doubles(body) for body in eye)
    for glyph in glyphs:
        assert native_middle[glyph] == replay.digits(glyph)[1], glyph
    packets, draw_receipt = generate_control_packets(eye)
    decoders = {setting: model.Decoder(glyphs, setting) for setting in model.MENU}
    context = (decoders, glyphs, frames, atlas, native_middle)
    untouched = tuple(tuple(list(body)) for body in eye)
    unmodified = run_menu(untouched, *context, True)
    eye_full = run_menu(eye, *context, True)
    assert unmodified == eye_full
    eye_texts = plain(eye_full)
    controls = {arm: [plain(run_menu(packet, *context, False)) for packet in cohort]
                for arm, cohort in packets.items()}
    chosen = {}
    density = {}
    for setting, texts in eye_texts.items():
        chosen[setting] = {}
        density[setting] = {"eye": count_letters(texts)}
        for arm, candidates in controls.items():
            totals = [count_letters(candidate[setting]) for candidate in candidates]
            best = sorted(range(COUNT), key=lambda index: (-totals[index], index))[:2]
            chosen[setting][arm] = [index + 1 for index in best]
            density[setting][arm] = {"min": min(totals), "max": max(totals),
                                      "selected_counts": [totals[index] for index in best]}
    model.RESULTS.mkdir(parents=True, exist_ok=True)
    model.SCRATCH.mkdir(parents=True, exist_ok=True)
    readout(eye_texts, controls, chosen)
    artifact = dump(model.SCRATCH / "outputs.json", {"eye": eye_texts, "controls": controls,
                    "ciphertext_controls": packets}, compact=True)
    result = {
        "regenerate": "python3 -B -m scripts.work.W337.trial",
        "inputs": {str(path.relative_to(model.ROOT)): sha256(data) for path, data in inputs.items()},
        "plant_checks": known,
        "menu": [setting.label for setting in model.MENU],
        "alphabet": model.ALPHABET,
        "rank_charts": model.build_charts(),
        "glyphs_in_rank_order": glyphs,
        "native_66_middle": native_middle[66],
        "canonical_body_lengths": dict(zip(SHORT_NAMES, map(len, eye))),
        "raw_frames": dict(zip(SHORT_NAMES, frames)),
        "draws": draw_receipt,
        "density_counts": density,
        "selected_null_packets": chosen,
        "unmodified_replay": len(model.MENU) * len(eye),
        "independent_body_replays": {
            "eye": len(model.MENU) * len(eye),
            "histogram": COUNT * len(model.MENU) * len(eye),
            "euler": COUNT * len(model.MENU) * len(eye),
        },
        "bulk": artifact,
        "qualification_seconds": qualified_seconds,
        "total_seconds": time.perf_counter() - start,
    }
    dump(model.RESULTS / "literal.json", result)
    for key in ("independent_body_replays", "native_66_middle", "total_seconds"):
        print(f"{key} = {result[key]}")


if __name__ == "__main__":
    main()
