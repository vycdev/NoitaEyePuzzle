"""Select local public prose distinct from the three earlier practice panels."""

from hashlib import sha256
from pathlib import Path

from hp1668_sources import norm, normalized_body
from jl1751_run import PRIOR, WORK, pin, read


SOURCE_LISTS = [
    Path("generated/hidden57_1712/opened-evaluator/sources.json"),
    Path("generated/hidden57_1712/sealed-evaluator/sources.json"),
    Path("generated/rename57_1718/sealed-evaluator/sources.json"),
]
LOCAL_SOURCES = Path("results/eyegeom_1279_20261110/SOURCES.json")
BOOKS = {"en-600": "PG:74791", "fi-600": "WS:fi:Japanilainen_kummitusjuttu", "en-450": "PG:74793"}


def select(label):
    old = [book for file in SOURCE_LISTS for book in read(file)["works"].values()]
    prior_ids = {book["id"].casefold() for book in old}
    prior_titles = {norm(book["title"]) for book in old}
    old_bodies = {book["body"]["sha256"] for book in old}
    old_norm = {book["normalized_body_sha256"] for book in old}
    # Assert that the named source inventories cover every 1746 plant's public pin.
    prior = [read(PRIOR / "OPENED_INPUTS.json")["sources"], read(PRIOR / "SEALED_PROTOCOL.json")["sources"]]
    assert all(entry["sha256"] in old_bodies for panel in prior for entry in panel.values())
    book = next(book for book in read(LOCAL_SOURCES)["books"] if book["id"] == BOOKS[label])
    edition = Path(book["body"]["path"])
    assert pin(edition) == {field: book["body"][field] for field in ("bytes", "sha256")}
    body = edition.read_text(encoding="utf-8")
    normalized = normalized_body(body)
    body_hash = sha256(body.encode()).hexdigest()
    norm_hash = sha256(normalized.encode()).hexdigest()
    assert len(normalized) >= 25000 and book["id"].casefold() not in prior_ids
    assert norm(book["title"]) not in prior_titles and body_hash not in old_bodies and norm_hash not in old_norm
    path = WORK / "sources" / f"{label}.txt"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")
    return book | dict(body=pin(path) | dict(path=str(path)), normalized_body_sha256=norm_hash,
                       original_body=book["body"], excluded_prior_ids=sorted(prior_ids),
                       prior_source_lists={str(file): pin(file) for file in SOURCE_LISTS})
