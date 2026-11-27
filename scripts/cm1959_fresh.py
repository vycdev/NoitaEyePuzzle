"""Draw four fresh practice decks with the inherited opening tree and public prose."""
from hashlib import sha256

from cd1917_intake import encode
from cz1759_model import prefix_lengths
from cz1760_packets import practice_recipe
from fm1577_common import decrypt
from ft1578_runtime import ROOT, pin, read, verify, write
from nj1775_run import parse_body
from ra1941_model import A, N, key
from ra1941_practice import tokens


def subseed(root, purpose):
    return int.from_bytes(sha256(f"cm1959-v1/{root}/{purpose}".encode()).digest()[:8], "big")


def generate(plan, seeds, directory, k):
    frame = read(ROOT / plan["frame"]["path"])["framing"]
    opening = [tuple(row) for row in frame["opening_pairs"]]
    recipe = practice_recipe(opening, frame["opening_tree"])
    recipe["A"] = A
    books = read(ROOT / plan["source_plan"]["path"])["book_pins"]
    solver_files, records, texts = {}, {}, []
    answer_directory = directory / "evaluator"
    answer_directory.mkdir(parents=True, exist_ok=True)
    for tag in plan["fresh_labels"]:
        book_tag = tag.removeprefix("fresh-")
        spec = books[book_tag]
        book = plan["fresh_books"][book_tag]
        verify(book)
        raw = (ROOT / book["path"]).read_text(encoding="utf-8-sig")
        body = parse_body(raw)[1]
        assert sha256(body.encode()).hexdigest() == spec["normalized_sha256"]
        corpus = tokens(body[len(body) // 4:3 * len(body) // 4])
        sub = {label: subseed(seeds[tag], label) for label in ("source", "bank", "move")}
        plain, offsets = recipe["tree_source"](corpus, sub["source"], "P")
        q, rows, sites = key("Separator16", sub["bank"], sub["move"])
        cipher = encode(sites, q, rows, plain)
        assert list(map(len, cipher)) == frame["lengths"]
        assert prefix_lengths(plain) == prefix_lengths(cipher) == opening
        assert all(a != b for line in cipher for a, b in zip(line, line[1:]))
        assert decrypt(cipher, q, rows, sites) == plain
        assert plain not in texts
        texts.append(plain)
        answer_path = answer_directory / f"{tag}-answer.json"
        write(answer_path, dict(q=q, sites=sites, separator_row=rows[-1], plaintext=plain))
        folder = directory / tag
        folder.mkdir(exist_ok=True)
        solver = folder / "input.json"
        write(solver, dict(n=N, width=16, sites=sites, move=[], ciphertext=cipher,
                           prefixes=[line[:k] for line in plain]))
        solver_files[tag] = solver
        records[tag] = dict(input=pin(solver), encoder_answer=pin(answer_path),
                            source_edition=spec["id"], source_offsets=offsets, subseeds=sub)
    return solver_files, answer_directory, records
