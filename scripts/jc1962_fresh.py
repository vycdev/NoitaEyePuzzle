"""Generate four solver packets and separately store their synthetic answers."""
from hashlib import sha256

from cd1917_intake import encode
from cz1759_model import prefix_lengths
from cz1760_packets import practice_recipe
from fm1577_common import decrypt
from ft1578_runtime import ROOT, pin, read, verify, write
from nj1775_run import parse_body
from ra1941_model import A, N, key
from ra1941_practice import tokens


def subseed(seed, purpose):
    return int.from_bytes(sha256(f"jc1962-v1/{seed}/{purpose}".encode()).digest()[:8], "big")


def generate(plan, seeds, directory, k):
    frame = read(ROOT / plan["frame"]["path"])["framing"]
    opening = [tuple(row) for row in frame["opening_pairs"]]
    recipe = practice_recipe(opening, frame["opening_tree"])
    recipe["A"] = A
    books = read(ROOT / plan["source_plan"]["path"])["book_pins"]
    packets, records, texts = {}, {}, []
    evaluator = directory / "evaluator"
    evaluator.mkdir(parents=True)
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
        assert all(a != b for line in glyphs for a, b in zip(line, line[1:]))
        assert decrypt(glyphs, q, rows, sites) == plain and plain not in texts
        texts.append(plain)
        answer = evaluator / f"{tag}-answer.json"
        write(answer, dict(q=q, sites=sites, separator_row=rows[-1], plaintext=plain))
        folder = directory / tag
        folder.mkdir()
        packet = folder / "input.json"
        write(packet, dict(n=N, width=16, space_site=sites[-1], reader_count=len(sites),
                           ciphertext=glyphs, prefixes=[line[:k] for line in plain]))
        packets[tag] = packet
        records[tag] = dict(input=pin(packet), encoder_answer=pin(answer),
                            source_edition=spec["id"], source_offsets=offsets, subseeds=sub)
    return packets, evaluator, records
