"""Fresh natural books and matched decoy banks for the frozen local score."""

from collections import Counter
from pathlib import Path
import random
import sys
import time

from corpus import MODES, ROOT, crop, inventory, load_books, read_json
from decompose import combined
from decompose_run import draw as earlier_draw, reserve_fresh
from local_corpus import load_tales
from local_run import DATA as LOCAL, prune_call
from local_shape import LocalModel, canonical, local_log_table, score_local
from model import Multinomials, SHAPE_SUPPORTS, margin, shape_counts
from run import BULK, NOTE, cell_name, pack, pin, save, unpack, utc

sys.path.insert(0, str(ROOT / "scripts/work/W089"))
from decoys import draw_stack


DATA = BULK / "decoys"
HERE = Path(__file__).resolve().parent
SOURCES = ("EN", "FI", "TALES_EN", "TALES_FI")
CELLS = tuple((mode, width) for mode in MODES for width in (24, 50))
KINDS = ("histogram", "euler")
N_DRAWS = 8
EVAL_COUNT = 192


def stream(*items):
    return random.Random(":".join(map(str, ("20261205:W363:decoy",) + items)))


def freeze():
    DATA.mkdir()
    with (DATA / "protocol.md").open("xb") as file:
        file.write(NOTE.read_bytes())
    files = ("corpus.py", "run.py", "model.py", "replay.py", "decompose.py", "decompose_run.py",
             "decompose_replay.py", "local_shape.py", "local_corpus.py", "local_run.py", "local_replay.py",
             "decoy.py", "decoy_replay.py", "decoy_eval.py")
    pins = {name: pin(HERE / name) for name in files}
    pins["../W089/decoys.py"] = pin(ROOT / "scripts/work/W089/decoys.py")
    save(DATA / "freeze.json", dict(utc=utc(), protocol=pin(DATA/"protocol.md"), code=pins))


def check_frozen():
    manifest = read_json(DATA / "freeze.json")
    assert pin(DATA / "protocol.md") == manifest["protocol"]
    for script, metadata in manifest["code"].items():
        assert pin(HERE / script) == metadata
    return manifest


def reservations(books):
    priors = {s: {} for s in SOURCES}
    primary = BULK / "evaluator.json.gz"
    for row in unpack(primary).values():
        if row["source"] in priors:
            number, a, b = row["position"]
            priors[row["source"]].setdefault(number, []).append((a,b))
    for source in ("EN", "FI"):
        _, old_test = earlier_draw(books[source], source, priors[source])
        for number, a, b in old_test:
            priors[source].setdefault(number, []).append((a,b))
    for row in unpack(LOCAL / "evaluator.json.gz").values():
        if row["source"] in priors:
            number, a, b = row["position"]
            priors[row["source"]].setdefault(number, []).append((a,b))
    return priors


def fresh_positions(books):
    # Same section quotas as the local run, with this stage's independent seed.
    from corpus import SECTIONS, starts
    reserved = reservations(books)
    result = {}
    for source in SOURCES:
        if source in ("EN", "FI"):
            quotas = {s: 8 if s <= 42 else 7 for s in SECTIONS}
        elif source == "TALES_EN":
            quotas = {s: 4 if s <= 6 else 3 for s in books[source]}
        else:
            quotas = {s: 4 if s <= 42 else 3 for s in books[source]}
        result[source] = []
        for number, quota in quotas.items():
            options = [(number, lo, hi) for lo,hi in starts(books[source][number])]
            stream("draw", source, number).shuffle(options)
            result[source].extend(reserve_fresh(options, reserved[source], quota))
        assert len(result[source]) == EVAL_COUNT
    return result


def frame(body, repertory, *namespace):
    ids = stream("names", *namespace).sample(range(1,65), len(repertory))
    code = dict(zip(repertory, ids))
    return [0] + [code[ch] for ch in body]


def bigrams(chars):
    return Counter(zip(chars, chars[1:]))


def prepare():
    began = time.monotonic()
    check_frozen()
    books, pins = load_books()
    tales, extra_pins = load_tales()
    books.update(tales)
    pins.update(extra_pins)
    anchors = fresh_positions(books)
    alphabets = {s: {mode: inventory(books[s],mode) for mode in MODES} for s in SOURCES}
    order = [(s,i) for s in SOURCES for i in range(EVAL_COUNT)]
    stream("tickets").shuffle(order)
    anonymous, evaluator = {}, {}
    for number, (s,index) in enumerate(order):
        ticket = str(number)
        section, lo, hi = anchors[s][index]
        anonymous[ticket] = {}
        for mode, width in CELLS:
            key = cell_name(mode,width)
            body = crop(books[s][section],lo,hi,mode,width)
            repertoire = alphabets[s][mode]
            natural = frame(body, repertoire, s,index,key,"natural",0)
            controls = {}
            for kind in KINDS:
                bank = []
                for rep in range(N_DRAWS):
                    randomizer = stream("order", s,index,key,kind,rep)
                    if kind == "histogram":
                        positions = list(body)
                        randomizer.shuffle(positions)
                    else:
                        positions = draw_stack(body, randomizer)
                        assert positions[0] == body[0] and positions[-1] == body[-1]
                        assert bigrams(positions) == bigrams(body)
                    assert Counter(positions) == Counter(body)
                    bank.append(frame(positions,repertoire,s,index,key,kind,rep))
                controls[kind] = bank
            anonymous[ticket][key] = dict(natural=natural,controls=controls)
        evaluator[ticket] = dict(source=s,index=index,position=[section,lo,hi])
    pack(DATA/"anonymous.json.gz",anonymous)
    pack(DATA/"evaluator.json.gz",evaluator)
    save(DATA/"prepare.json", dict(
        utc=utc(), seconds=time.monotonic()-began, source_pins={s:pins[s] for s in SOURCES},
        anonymous=pin(DATA/"anonymous.json.gz"), evaluator=pin(DATA/"evaluator.json.gz"),
        earlier_truth=pin(LOCAL/"evaluator.json.gz"),
        prepared_counts={s:dict(Counter(row[0] for row in ranges)) for s,ranges in anchors.items()},
    ))


def local_training():
    counts = unpack(LOCAL / "counts.json.gz")
    local = {mode: local_log_table([
        LocalModel(Counter({bytes.fromhex(k): n for k,n in counts["local"][mode][i]}))
        for i in range(2)]) for mode in MODES}
    pooled = {cell_name(mode,width): [
        Multinomials([dict(family) for family in rows],SHAPE_SUPPORTS)
        for rows in counts["baseline"][cell_name(mode,width)]["pooled"]]
        for mode,width in CELLS}
    return local,pooled


def score():
    began = time.monotonic()
    check_frozen()
    pre = read_json(DATA/"prepare.json")
    assert pre["anonymous"] == pin(DATA/"anonymous.json.gz")
    stage = read_json(LOCAL/"seal.json")
    for name in ("counts.json.gz","calibration.json"):
        assert stage["outputs"][name] == pin(LOCAL/name)
    calibration = read_json(LOCAL/"calibration.json")
    local,pooled = local_training()
    predictions = {}
    for ticket, features in unpack(DATA/"anonymous.json.gz").items():
        predictions[ticket] = {}
        for mode, width in CELLS:
            key = cell_name(mode,width)
            fit = calibration["fits"][key]
            thresholds = calibration["thresholds"][key]
            metadata = features[key]

            def trial(packet):
                marker,*labels = packet
                assert marker == 0 and len(labels) == width and all(0 < ch <=64 for ch in labels)
                l = score_local(labels, local[mode])
                p = margin(pooled[key], shape_counts(labels))
                score = combined(l,p,fit)
                return score,prune_call(score,thresholds)

            value,call = trial(metadata["natural"])
            natural_shape = canonical(metadata["natural"][1:])
            banks = {kind:[
                [*trial(packet), canonical(packet[1:]) != natural_shape] for packet in frames
            ] for kind,frames in metadata["controls"].items()}
            predictions[ticket][key] = dict(natural=[value,call], decoys=banks)
    pack(DATA/"predictions.json.gz",predictions)
    save(DATA/"seal.json", dict(
        utc=utc(), seconds=time.monotonic()-began, predictions=pin(DATA/"predictions.json.gz"),
        source_seal=pin(LOCAL/"seal.json"), frozen_thresholds={cell_name(m,w):calibration["thresholds"][cell_name(m,w)] for m,w in CELLS},
    ))


if __name__ == "__main__":
    {"freeze":freeze, "prepare":prepare, "score":score}[sys.argv[1]]()
