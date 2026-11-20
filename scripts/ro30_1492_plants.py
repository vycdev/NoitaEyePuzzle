"""Generate only public-prose or constructed synthetic puzzles for step 1492."""
from pathlib import Path
from random import Random

from ds1484_packets import replay
from fg1389_run import model_source
from lf1458_family import make_context
from lb1394_common import LENGTHS, PREFIXES
from sg1470_packets import normalized_hash, solver_packet
from ro30_1492_sources import audit
from ro30_1492_watch import OUT, WORK, read, write
from ro30_1492_pipeline import ASSETS, checked, withheld

FRAME = Path("results/freshgate716c_1412_20261118/GENERATION_FREEZE.json")
HIST = Path("results/readersoff_1475_20261119")
PILOT = ("en0", "fi0")
PILOT_SEED = 1492300716


def pack(n, label, readers, plaintext, key_seed):
    context = make_context(readers)
    key, tries = context["keygen"](key_seed, n, len(readers))
    cipher = context["encrypt"](plaintext, key, n, len(readers))
    assert context["decrypt"](cipher, key, n, len(readers)) == plaintext
    crib = [row[:k] + [None] * (len(row)-k) for row, k in zip(plaintext, PREFIXES, strict=True)]
    assert all(x != y for row in cipher for x, y in zip(row, row[1:]))
    packet = dict(n=n, a=len(readers), ciphertext=cipher, crib=crib, readers=readers)
    key["plaintext"] = plaintext
    assert len(replay(packet, key)) == 1027
    solver = {k: packet[k] for k in ("n", "a", "ciphertext", "crib")}
    solver.update(names=[], moves=[[0, list(range(n))]],
                  lm=str((ASSETS / f"lm_{label[:2]}.bin").resolve()),
                  source_model=str((ASSETS / f"S_{label[:2]}.bin").resolve()))
    return solver, key, tries


def public_model():
    config = read(FRAME)
    for item in config["source_model_pins"]:
        checked(item)
    assert tuple(config["framing"]["lengths"]) == LENGTHS
    assert tuple(config["framing"]["known_prefixes"]) == PREFIXES
    return model_source(config["framing"])


def stage_plant(folder, label, layout, book, source_seed, key_seed, model):
    body = Path(checked(book["body"])["path"]).read_text()
    plain, offsets = model["source"](body, source_seed)
    data, key, tries = pack(30, label, layout["readers"], plain, key_seed)
    target = folder / f"{label}.json"
    write(target, data)
    withheld(target)
    return target, dict(layout=layout["id"], answer=key, offsets=offsets, row_rejections=tries)


def manifest_pilot(menu):
    path = OUT / "SOURCES.json"
    books = read(path)["books"]
    rng = Random(PILOT_SEED)
    family = read(OUT / "FAMILY.json")
    chosen = rng.sample(family["non_default"], len(PILOT))
    plan = [dict(label=book["case"], layout=layout, book=book["id"],
                 source_seed=rng.getrandbits(64), key_seed=rng.getrandbits(64))
            for layout, book in zip(chosen, books, strict=True)]
    model = public_model()
    target = WORK / "inputs/pilot"
    target.mkdir(parents=True, exist_ok=True)
    answers = WORK / "answers/pilot"
    answers.mkdir(parents=True, exist_ok=True, mode=0o700)
    for book, row in zip(books, plan, strict=True):
        keys = {k: row[k] for k in ("source_seed", "key_seed")}
        _, answer = stage_plant(target, row["label"], menu[row["layout"]], book=book, model=model, **keys)
        write(answers / f'{row["label"]}.json', answer)
    return plan


def archive_packet():
    """Regenerate the exact published 1475 English input from its released seed."""
    label = "en1"
    books = read(HIST / "SOURCES.json")["books"]
    archived = next(book for book in books if book["case"] == label)
    number = int(archived["id"].split(":")[1])
    book = audit.content(audit.catalog()[number], label)
    for key in ("body", "raw"):
        checked(archived[key], Path(book[key]["path"]))
    protocol, grade = (read(HIST / f"{name}.json") for name in ("PROTOCOL", "STAGE2"))
    tags = ("en0", "en1", "fi0", "fi1")
    layouts = Random(grade["seed"]["layout"]).sample(protocol["layouts"]["draw_menu"], len(tags))
    rng = Random(grade["seed"]["draws"])
    seeds = {tag: (rng.getrandbits(64), rng.getrandbits(64)) for tag in tags}
    source_seed, key_seed = seeds[label]
    layout = dict(zip(tags, layouts, strict=True))[label]
    from ro30_1492_family import family

    row = next(row for row in family(29, 27)[0] if row["id"] == layout)
    assert layout == grade["cases"][label]["true_layout"]
    body = Path(book["body"]["path"]).read_text()
    plain, offsets = public_model()["source"](body, source_seed)
    data, key, tries = pack(29, label, row["readers"], plain, key_seed)
    _, solver = solver_packet(label, row["readers"], plain, data["ciphertext"])
    assert solver.pop("sites") == row["readers"]
    folder = WORK / "inputs/archive1475"
    folder.mkdir(exist_ok=True)
    original = folder / "sealed.json"
    write(original, solver)
    commitments = read(HIST / "INPUT_SEAL.json")["cases"][label]
    checked(commitments["input"], original)
    answer = dict(layout=layout, answer=key, offsets=offsets, row_rejections=tries)
    assert normalized_hash(answer) == commitments["answer_sha256"]
    original = folder / "withheld.json"
    write(original, data)
    return original, row, answer, commitments
