"""96 control-only arbitrary-LEFT identifiability. No Eye/source file access."""
import ast
import gzip
import hashlib
import json
import random
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/tier1_compact_three_cribs_20261016"
PRIOR = ROOT / "scripts/tier1_compact_ring_chaocipher.py"
PRIOR_SHA = "2a489be68a5492c7c3f88b851735ce45faebd10a73ad56b7ad52f9d728983dcc"
FI = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
CRIBBED = ("east1", "west1", "east2")
MASKS = {"west2": 15, "east3": 15, "west3": 15, "east4": 20, "west4": 20, "east5": 20}
KNOWN_EN = (
    "WISE PEOPLE SEEK THE TRUTH AND LEARN HOW MUCH REMAINS UNKNOWN THE OLD WORDS TELL A STORY ABOUT THE WORLD AND ITS HIDDEN PLACES ",
    "THE WORDS ON THESE WALLS SHARE A START BUT THEIR STORIES DO NOT ALWAYS END TOGETHER THE READER MUST FOLLOW EACH PATH WITH CARE ",
    "THE FOREST HIDES ITS PATHS BENEATH THE SNOW AND THE WANDERER MUST REMEMBER THE WAY HOME EVEN WHEN THE SUN HAS LEFT THE SKY ")
KNOWN_FI = (
    "VIISAS ETSII TOTUUTTA JA OPPII KUINKA PALJON ON VIELÄ TUNTEMATONTA VANHAT SANAT KERTOVAT MAAILMASTA JA SEN SALAISISTA PAIKOISTA ",
    "NÄIDEN SEINIEN SANAT ALKAVAT SAMALLA TAVALLA MUTTA NIIDEN TARINAT EIVÄT AINA PÄÄTY YHDESSÄ LUKIJAN ON SEURATTAVA JOKAISTA POLKUA ",
    "METSÄ PIILOTTAA POLKUNSA LUMEN ALLE JA VAELTAJAN ON MUISTETTAVA TIE KOTIIN VAIKKA AURINKO ON JO LASKENUT TAIVAANRANNAN TAAKSE ")
TAIL_EN = ("A QUIET RIVER RUNS BETWEEN THE STONES AND CARRIES NEWS FROM DISTANT MOUNTAINS "
           "NOBODY KNOWS WHICH ROAD WILL LEAD TO THE SMALL HOUSE WHERE FRIENDS ARE WAITING "
           "WHEN THE WIND RISES THE TREES BEND AND THE COLD WATER SHINES UNDER THE MOON "
           "SOMEONE HAS LEFT A LANTERN NEAR THE BRIDGE SO THAT THE NEXT TRAVELLER CAN FIND A SAFE CROSSING ")
TAIL_FI = ("HILJAINEN JOKI VIRTAA KIVIEN VÄLISSÄ JA KANTAA UUTISIA KAUKAISILTA VUORILTA "
           "KUKAAN EI TIEDÄ MIKÄ TIE JOHTAA PIENEEN TALOON JOSSA YSTÄVÄT ODOTTAVAT "
           "KUN TUULI NOUSEE PUUT TAIPUVAT JA KYLMÄ VESI KIILTÄÄ KUUN VALOSSA "
           "JOKU ON JÄTTÄNYT LYHDYN SILLAN VIEREEN JOTTA SEURAAVA KULKIJA LÖYTÄISI TURVALLISEN YLITYSPAIKAN ")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def pin(path):
    b = path.read_bytes()
    return {"path": path.relative_to(ROOT).as_posix(), "bytes": len(b), "sha256": sha(b)}


def save(name, obj):
    path = OUT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        raise FileExistsError(path)
    b = (json.dumps(obj, ensure_ascii=True, indent=2) + "\n").encode()
    path.write_bytes(gzip.compress(b, mtime=0) if name.endswith(".gz") else b)


def helpers():
    b = PRIOR.read_bytes()
    assert len(b) == 12506 and sha(b) == PRIOR_SHA
    names = {"rotate", "canonical", "update", "oracle_update", "books", "encode", "decode"}
    nodes = [n for n in ast.parse(b.decode()).body if isinstance(n, ast.FunctionDef) and n.name in names]
    assert {n.name for n in nodes} == names
    env = {}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), "95::pure-controls-only", "exec"), env)
    return env, {"source": pin(PRIOR), "definitions": sorted(names),
                 "whole_module_imported": False, "workflow_executed": False}


def normalize(text, fmt):
    text = unicodedata.normalize("NFC", text.upper())
    letters = set(FI) - {" "}
    if fmt == "L":
        return "".join(ch for ch in text if ch in letters)
    return " ".join("".join(ch if ch in letters else " " for ch in text).split())


def make_case(k, h):
    language, fmt = ("EN" if k % 2 == 0 else "FI"), ("S" if k < 2 else "L")
    known = KNOWN_EN if language == "EN" else KNOWN_FI
    tail = normalize(TAIL_EN if language == "EN" else TAIL_FI, fmt)
    prelude = normalize("THIS IS A TEXT FROM THE HIDDEN WORLD " if language == "EN" else
                        "TÄMÄ ON VIESTI SALAINEN VANHASTA MAAILMASTA ", fmt)
    prefix = prelude[:24]
    group2 = prefix[:15] + normalize("WHICH SHOWS THE WAY " if language == "EN" else
                                   "JOKA NÄYTTÄÄ TIEN ", fmt)[:5]
    assert len(prefix) == 24 and len(group2) == 20
    plains = {}
    for i, (name, length) in enumerate(zip(NAMES, LENGTHS)):
        if name in CRIBBED:
            start = prefix
            content = normalize(known[CRIBBED.index(name)], fmt)
        else:
            start = group2 if name in ("east4", "west4", "east5") else prefix[:15]
            offset = (i * 23) % 113
            content = tail[offset:] + " " + tail[:offset] if fmt == "S" else tail[offset:] + tail[:offset]
        text = (start + content * 3)[:length]
        assert len(text) == length and set(text) <= set(FI)
        plains[name] = text
    rng = random.Random(96300 + k)
    left = list(range(83))
    rng.shuffle(left)
    right = h["books"]("LUMIKKI", FI)[1]
    wires = {name: h["encode"](plains[name], left, right, check=True)[0] for name in NAMES}
    assert all(wires[name][:24] == wires["east1"][:24] for name in CRIBBED)
    assert all(wires[name][:20] == wires["east4"][:20] for name in ("east4", "west4", "east5"))
    return {"seed": 96300 + k, "language": language, "format": fmt,
            "left": left, "right": right, "plain": plains, "wire": wires}


def force_last(binding):
    binding = dict(binding)
    forced = None
    if len(binding) == 82:
        token = next(iter(set(range(83)) - set(binding)))
        card = next(iter(set(range(83)) - set(binding.values())))
        binding[token] = card
        forced = [token, card]
    return binding, forced


def compile_cribs(plains, wires, right, h):
    binding, inverse, locations = {}, {}, {}
    events = 0
    for name in CRIBBED:
        tokens, rstate = list(range(83)), right[:]
        for t, (ch, card) in enumerate(zip(plains[name], wires[name])):
            j = rstate.index(ch)
            token = tokens[j]
            if token in binding and binding[token] != card:
                return None, {"kind": "TOKEN_TWO_CARDS", "token": token, "card": card,
                              "earlier": locations[token], "here": [name, t]}, events
            if card in inverse and inverse[card] != token:
                return None, {"kind": "CARD_TWO_TOKENS", "token": token, "card": card,
                              "earlier_token": inverse[card], "here": [name, t]}, events
            binding[token], inverse[card] = card, token
            locations.setdefault(token, [name, t])
            tokens, rstate = h["update"](tokens, rstate, j)
            events += 1
    return binding, None, events


def project(wire, binding, right, h):
    inverse = {card: token for token, card in binding.items()}
    tokens, rstate, out = list(range(83)), right[:], []
    for t, card in enumerate(wire):
        if card not in inverse:
            return "".join(out), {"event": t, "reason": "UNBOUND_CARD"}
        j = tokens.index(inverse[card])
        if j == 0 or j >= len(right):
            return "".join(out), {"event": t, "reason": "INVALID_RANK", "rank": j}
        ch = rstate[j]
        assert binding[tokens[j]] == card
        out.append(ch)
        tokens, rstate = h["update"](tokens, rstate, j)
    return "".join(out), None


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    generated = OUT / "generated"
    generated.mkdir(exist_ok=True)
    snapshot = generated / "EXECUTED_SOURCE.py"
    assert not snapshot.exists()
    snapshot.write_bytes(Path(__file__).read_bytes())
    h, guarded = helpers()
    cases, rows, public_projections = [], [], []
    for k in range(4):
        case = make_case(k, h)
        binding, failure, events = compile_cribs(case["plain"], case["wire"], case["right"], h)
        assert failure is None and events == 317
        assert all(case["left"][token] == card for token, card in binding.items())
        raw_count = len(binding)
        binding, forced = force_last(binding)
        assert all(case["left"][token] == card for token, card in binding.items())
        novel, longest, outputs = 0, 0, {}
        for name in NAMES:
            text, stop = project(case["wire"][name], binding, case["right"], h)
            assert text == case["plain"][name][:len(text)]
            assert h["encode"](text, case["left"], case["right"])[0] == case["wire"][name][:len(text)]
            if name in CRIBBED:
                assert stop is None and text == case["plain"][name]
            else:
                n = max(0, len(text) - MASKS[name])
                novel += n
                longest = max(longest, n)
            outputs[name] = {"prefix": text, "stop": stop}
        complete = len(binding) == 83
        if complete:
            assert [binding[i] for i in range(83)] == case["left"]
        rows.append({"seed": case["seed"], "language": case["language"], "format": case["format"],
                     "raw_bound_slots": raw_count, "forced_last": forced, "bound_slots": len(binding),
                     "forced_complete_key": complete, "correct_novel_characters": novel,
                     "longest_novel_span": longest, "usefulness": novel >= 24 and longest >= 12,
                     "given_key_state_events": 1027, "crib_binding_events": events})
        cases.append(case)
        public_projections.append(outputs)
    # Both uniqueness conflicts on known public controls, no raw/test inputs.
    toy = cases[0]
    altered = {name: wire[:] for name, wire in toy["wire"].items()}
    altered["west1"][0] = (altered["west1"][0] + 1) % 83
    _, conflict1, _ = compile_cribs(toy["plain"], altered, toy["right"], h)
    assert conflict1 and conflict1["kind"] == "TOKEN_TWO_CARDS"
    altered = {name: wire[:] for name, wire in toy["wire"].items()}
    altered["east1"][1] = altered["east1"][0]
    _, conflict2, _ = compile_cribs(toy["plain"], altered, toy["right"], h)
    assert conflict2 and conflict2["kind"] == "CARD_TWO_TOKENS"
    assert force_last({i: i for i in range(82)}) == ({i: i for i in range(83)}, [82, 82])
    assert len(force_last({i: i for i in range(81)})[0]) == 81
    passes = sum(row["usefulness"] for row in rows)
    result = {"status": "PASS_USEFULNESS" if passes >= 3 else "STOP_USEFULNESS_GATE",
              "utc": datetime.now(timezone.utc).isoformat(), "source": pin(Path(__file__)),
              "guarded_prior_definitions": guarded, "rows": rows, "usefulness_passes": passes,
              "required_passes": 3, "given_key_state_events": 4108,
              "crib_binding_events": 1268, "conflict_toys": [conflict1, conflict2],
              "forced_last_tests": 2, "actual_inputs_opened": 0, "blind_key_gate_credit": 0,
              "interpretation": "Public deterministic propagation only; no Eye signal or actual-source release."}
    save("CONTROL.json", result)
    save("generated/PUBLIC_CONTROLS.json.gz", cases)
    save("generated/PUBLIC_PROJECTIONS.json.gz", public_projections)
    save("MANIFEST.json", {"files": [pin(Path(__file__)), pin(PRIOR), pin(snapshot),
                                        pin(generated / "PUBLIC_CONTROLS.json.gz"),
                                        pin(generated / "PUBLIC_PROJECTIONS.json.gz")],
                           "command": "python scripts/tier1_compact_three_cribs.py",
                           "dependencies": "Python3.12 standard library; exact95 source pin",
                           "rerun": "fresh result destination; refuse overwrite"})
    print(json.dumps(result))


if __name__ == "__main__":
    main()
