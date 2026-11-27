"""Resume the frozen draws, retaining adjacent repeats permitted by Separator16."""
import sys
from hashlib import sha256

from cd1917_intake import encode
from cm1959_run import committed
from cz1759_model import prefix_lengths
from cz1760_packets import practice_recipe
from fm1577_common import decrypt
from ft1578_runtime import ROOT, environment, interruptible, pin, read, verify, write
from jc1962_fresh import subseed
from nj1775_run import parse_body
from ra1941_model import A, N, key
from ra1941_practice import tokens

import jc1962_fresh
import jl1966_run as run


def emit(path, data):
    """Keep partial artifacts from the first generation attempt byte-for-byte."""
    if not path.exists():
        write(path, data)
        return
    regenerated = path.with_name("regenerated.json")
    write(regenerated, data)
    verify(pin(path), regenerated)
    regenerated.unlink()


def generate(plan, seeds, directory, k):
    frame = read(ROOT / plan["frame"]["path"])["framing"]
    opening = [tuple(row) for row in frame["opening_pairs"]]
    recipe = practice_recipe(opening, frame["opening_tree"])
    recipe["A"] = A
    books = read(ROOT / plan["source_plan"]["path"])["book_pins"]
    packets, records, texts = {}, {}, []
    evaluator = directory / "evaluator"
    evaluator.mkdir(parents=True, exist_ok=True)
    for tag in plan["fresh_labels"]:
        edition = tag.removeprefix("fresh-")
        spec = books[edition]
        book = plan["fresh_books"][edition]
        verify(book)
        body = parse_body((ROOT / book["path"]).read_text(encoding="utf-8-sig"))[1]
        assert sha256(body.encode()).hexdigest() == spec["normalized_sha256"]
        corpus = tokens(body[len(body) // 4:3 * len(body) // 4])
        sub = {label: subseed(seeds[tag], label) for label in ("source", "bank", "move")}
        plain, offsets = recipe["tree_source"](corpus, sub["source"], "P")
        q, rows, sites = key("Separator16", sub["bank"], sub["move"])
        glyphs = encode(sites, q, rows, plain)
        assert list(map(len, glyphs)) == frame["lengths"]
        assert prefix_lengths(plain) == prefix_lengths(glyphs) == opening
        adjacent = sum(a == b for line in glyphs for a, b in zip(line, line[1:]))
        assert decrypt(glyphs, q, rows, sites) == plain and plain not in texts
        texts.append(plain)
        answer = evaluator / f"{tag}-answer.json"
        emit(answer, dict(q=q, sites=sites, separator_row=rows[-1], plaintext=plain))
        folder = directory / tag
        folder.mkdir(exist_ok=True)
        packet = folder / "input.json"
        emit(packet, dict(n=N, width=16, space_site=sites[-1], reader_count=len(sites),
                          ciphertext=glyphs, prefixes=[line[:k] for line in plain]))
        packets[tag] = packet
        records[tag] = dict(input=pin(packet), encoder_answer=pin(answer),
                            source_edition=spec["id"], source_offsets=offsets, subseeds=sub,
                            adjacent_equal_glyph_pairs=adjacent)
    return packets, evaluator, records


def resume():
    environment(run.WORK)
    interruptible()
    run.guard.WORK = run.WORK
    run.guard.LAUNCHER = run.WORK / "jl1966_limit"
    run.guard.launch = run.launch
    run.stage("FRESH_RESUME")
    plan, seeds = read(run.FREEZE), read(run.SEEDS)
    assert (run.OUT / "FRESH_INTAKE_STOP.json").exists()
    assert not (run.OUT / "FRESH_SEALED.json").exists()
    assert seeds["freeze_commit"] == committed(run.FREEZE)
    seed_commit = committed(run.SEEDS)
    producer_commit = committed(ROOT / "scripts/jl1966_fresh.py")
    for item in [*plan["source"], plan["launcher"], plan["frame"], plan["source_plan"],
                 *plan["fresh_books"].values()]:
        verify(item)
    decision = read(run.OUT / "STAGE3.json")
    assert decision["status"] == "COMPLETE" and decision["selected_k"]
    run.checkpoint("FRESH_RESUME", "SAME_SEEDS", seed_commit=seed_commit,
                   producer_commit=producer_commit,
                   reason="The archived packet producer asserted no adjacent glyph repeats. "
                          "The same seeded Separator16 draws are accepted at the prescribed lengths "
                          "and their adjacent repeats are counted.")
    jc1962_fresh.generate = generate
    run.fresh(decision["selected_k"], decision["solver"], plan, seeds)


if __name__ == "__main__":
    sys.exit(resume())
