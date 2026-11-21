"""Replay the frozen training counts and measure exclusion on independent prose."""
from hashlib import sha256
from itertools import product
from pathlib import Path
import html
import re
import shutil
import subprocess
import unicodedata
from urllib.error import URLError
from urllib.request import Request, urlopen

from ng1569_runtime import OUT, WORK, pin, read, verify, write

import numpy as np

ALPHABET = "abcdefghijklmnopqrstuvwxyz "
TRAINING = Path("results/tcladder_1283_20261110/v2")
# Four equally represented, previously unreserved novels per language.
HELDOUT = {
    "en": [(79655, "Connie Morgan in the cattle country", "James B. Hendryx"),
           (79697, "The mystery of Hoyle's Mouth", "Mary E. Ropes"),
           (79704, "The mountain man", "Robert J. Horton"), (79888, "Lying Lips", "William Le Queux")],
    "fi": [(78200, "Vanhempieni romaani", "Arvid Järnefelt"),
           (75963, "Kirkonkellot", "Maila Talvio"), (78858, "Ruumiin ikävä", "Iris Uurto"),
           (78667, "Tuomas Vitikka", "Eino Leino"), (78553, "Hyväntekijä", "Helvi Hämäläinen"),
           (75748, "Niniven lapset", "Maila Talvio"), (75648, "Kurjet", "Maila Talvio"),
           (78303, "Suurin rikkomus", "Dominique Dunois")],
}
HISTORICAL = [
    TRAINING / "SOURCES.json",
    Path("results/untiedgate330_1560_20261121/SOURCE_RESERVATION.json"),
    Path("results/untiedgate330_1560_20261121/SOURCE_GENRE_CORRECTION.json"),
    Path("results/tiecorrob360_1558_20261121/SOURCE_RESERVATION.json"),
    Path("results/tietrim360_1554_20261121/SOURCE_RESERVATION.json"),
]
PASSAGES, LENGTH = 50, 1027
TITLE_ALIASES = {75963: ["Kirkonkello"], 78303: ["Georgette Garou"]}


def normalize(s):
    # Byte-for-byte copy of the frozen 1283 A27 normalization.
    s = unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode()
    return " ".join(re.sub("[^a-z]+", " ", s).split())


def canonical(s):
    return " ".join(re.sub("[^a-z0-9]+", " ",
                           unicodedata.normalize("NFKD", s.casefold()).encode("ascii", "ignore").decode()).split())


def cached(url, name):
    path = WORK / "sources" / name
    if not path.exists():
        req = Request(url, headers={"User-Agent": "Mozilla/5.0 (public prose puzzle research)"})
        with urlopen(req, timeout=25) as stream:
            data = stream.read(4 << 20)
        assert len(data) < 4 << 20
        path.write_bytes(data)
    return path


def pg_body(text):
    edges = [re.search(r"\*\*\* " + edge + r" OF .*?\*\*\*", text) for edge in ("START", "END")]
    assert all(edges)
    return text[:edges[0].start()], text[edges[0].end():edges[1].start()]


def ws_body(page):
    rows = [html.unescape(re.sub("<[^>]+>", "", v)).strip()
            for v in re.findall(r"<p\b[^>]*>(.*?)</p>", page, re.S)]
    return "\n\n".join(v for v in rows if len(v) > 160 and len(v.split()) > 25) + "\n"


def mirror(code):
    digits = "/".join(str(code)[:-1])
    return f"https://mirrors.xmission.com/gutenberg/{digits}/{code}/{code}-0.txt"


def training_body(book):
    public_id = book["id"]
    name = Path(book["raw"]["path"]).name
    primary = book["url"]
    url = mirror(public_id.split(":")[1]) if public_id.startswith("PG:") else primary
    path = WORK / "sources" / Path(book["body"]["path"]).name
    try:
        capture = cached(url, name)
        text = capture.read_text(encoding="utf-8-sig")
        body = pg_body(text)[1] if public_id.startswith("PG:") else ws_body(text)
        path.write_text(body)
        raw = pin(capture)
        fallback = "body SHA-256 mismatch" if pin(path)["sha256"] != book["body"]["sha256"] else None
    except (URLError, TimeoutError) as exc:
        raw, fallback = None, str(exc)
    historical = None
    if fallback:
        # These four exact, publicly sourced body pins are named in the LM's
        # training receipt. Only the matching local copy enters the count.
        historical = Path("/Users/vycdev/code/NoitaEyePuzzle") / book["body"]["path"]
        shutil.copyfile(historical, path)
    observed = verify(dict(book["body"], path=str(path)))
    return normalize(path.read_text()), dict(id=public_id, title=book["title"], url=primary,
                attempted_url=url, raw=raw, body=observed, pg_aliases=book["PG_aliases"],
                fallback_reason=fallback, fallback_source=str(historical) if historical else None)


def encode(text):
    seq = np.frombuffer(text.encode("ascii"), dtype=np.uint8).astype(np.int64) - ord("a")
    seq[seq < 0] = 26
    return seq


def counts(texts):
    grams = [np.zeros((27,) * width, dtype=np.int64) for width in range(1, 5)]
    for text in texts:
        seq = encode(text)
        for width, table in enumerate(grams, 1):
            index = np.zeros(len(seq) - width + 1, np.int64)
            for offset in range(width):
                index = index * 27 + seq[offset:offset + len(index)]
            table.ravel()[:] += np.bincount(index, minlength=table.size)
    return grams


def replay_table(tables, language, expected):
    probability = (tables[0] + .1) / (tables[0].sum() + 2.7)
    log_tables = [np.log(probability)]
    for count in tables[1:]:
        probability = (count + 10 * np.expand_dims(probability, 0)) / (count.sum(axis=-1, keepdims=True) + 10)
        log_tables.append(np.log(probability))
    frozen = WORK / "assets" / f"lm_{language}.bin"
    frozen_pin = verify(dict(expected, path=str(frozen)))
    recreated = np.concatenate([table.ravel() for table in log_tables]).astype("<f8")
    delta = float(np.max(np.abs(recreated - np.fromfile(frozen, dtype="<f8"))))
    assert delta <= 4e-15
    return dict(table=frozen_pin, recreated_sha256=sha256(recreated.tobytes()).hexdigest(),
                max_absolute_log_error=delta)


def plant_metadata():
    records = []
    for source in HISTORICAL[1:]:
        if source.is_file():
            obj = read(source)
            if isinstance(obj.get("books"), dict):
                records.extend(obj["books"].values())
    return records


def names(record):
    titles = [record["title"], *record.get("title_aliases", [])]
    return {canonical(v) for v in titles} | {canonical(v.replace("_", " "))
            for v in record.get("provider_links", [])}


def check_training(books, plants):
    rows = []
    for book in books:
        ids = {book["id"], *(f"PG:{i}" for i in book["PG_aliases"])}
        overlaps = []
        for plant in plants:
            plant_ids = {plant["id"], *(f"PG:{i}" for i in plant.get("PG_aliases", []))}
            if ids & plant_ids or names(book) & names(plant):
                overlaps.append(plant["id"])
        rows.append(dict(train=book["id"], matching_plant_aliases=overlaps))
    return rows


def public_book(code, title, author):
    catalogue_url = f"https://www.gutenberg.org/ebooks/{code}"
    url = mirror(code)
    capture = cached(url, f"PG{code}.txt")
    head, body = pg_body(capture.read_text(encoding="utf-8-sig"))
    printed_title = re.search(r"^Title:[ \t]*(.+)", head, re.M)
    front = canonical(printed_title[1] if printed_title else body[:8000])
    aliases = [title, *TITLE_ALIASES.get(code, [])]
    assert any(canonical(alias) in front for alias in aliases), title
    return normalize(body), dict(id=f"PG:{code}", title=title, title_aliases=aliases, author=author, source=catalogue_url,
                                  body_url=url, capture=pin(capture))


def prior_source_audit():
    source = read(HISTORICAL[1])
    revision = source["metadata_revision"]
    names = {p: item["git_blob"] for p, item in source["metadata"].items()
             if re.search(r"/[^/]*(?:SOURCE|BOOK|RESERV|INPUT)[^/]*\.json$", p)
             and not re.search(r"/[^/]*(?:PRESERVATION|RESOURCES|AUDIT|POSTCHECK|RECHECK|PREFLIGHT)[^/]*\.json$", p)
             and all(s not in p.casefold() for s in ("longjob", "bg1565", "un1567", "dt1568", "tp1564"))}
    panel = [book for works in HELDOUT.values() for book in works]
    expressions = {
        code: re.compile(rf"(?:PG[: /]|ebooks/|epub/){code}\b|\b" +
                         "(?:" + "|".join(r"[^a-z0-9]+".join(map(re.escape, canonical(t).split()))
                                           for t in [title, *TITLE_ALIASES.get(code, [])]) + r")\b", re.I)
        for code, title, _ in panel}
    batch = subprocess.run(["git", "cat-file", "--batch"], input="".join(h+"\n" for h in names.values()).encode(),
                           capture_output=True, timeout=55, check=True)
    pos = 0
    hits = {}
    for p, h in names.items():
        boundary = batch.stdout.index(b"\n", pos)
        digest, kind, size = batch.stdout[pos:boundary].split()
        assert digest.decode() == h and kind == b"blob"
        pos = boundary + 1 + int(size)
        contents = unicodedata.normalize("NFKD", batch.stdout[boundary+1:pos].decode())
        contents = contents.encode("ascii", "ignore").decode()
        for code, expression in expressions.items():
            found = expression.search(contents)
            if found:
                hits.setdefault(code, []).append(p)
        assert batch.stdout[pos] == 10
        pos += 1
    assert pos == len(batch.stdout)
    return dict(revision=revision, historical_metadata_paths=len(names), candidate_matches=hits,
                basis="Exact named source-metadata paths from the 1560 audit, main titles and PG IDs.",
                omitted_candidates={
                    "PG:79898": "Conservative rejection based on the 1520 reservation retry receipt.",
                    "PG:72523": "Omitted after an initial catalogue-only alias flag.",
                    "PG:79289": "Earlier source in results/tolerant_crib_1001_20261104/SOURCES1001.json.",
                })


def passages(text):
    lo, hi = len(text) // 20, len(text) - len(text) // 20
    assert hi - lo >= PASSAGES * LENGTH
    for i in range(PASSAGES):
        start = lo + i * (hi - lo - LENGTH) // (PASSAGES - 1)
        yield start, text[start:start + LENGTH]


def run():
    all_books = read(TRAINING / "SOURCES.json")["books"]
    frozen = read(TRAINING / "LM.json")["models"]
    plants = plant_metadata()
    assert {b["id"] for b in plants} >= {"PG:40548", "PG:72945", "WS:fi:K._A._Gottlund_ja_hänen_suomenkieliset_sanomalehtensä"}
    train_meta = [b for b in all_books if b["role"] == "train"]
    aliases = check_training(train_meta, plants)
    removed = {row["train"] for row in aliases if row["matching_plant_aliases"]}
    historical = [p for p in HISTORICAL if p.is_file()] + [Path("notes/IDEAS.md"), Path("data/research-map.json")]
    source_inventory = "\n".join(p.read_text() for p in historical)
    known_titles = canonical(source_inventory)
    prior = prior_source_audit()
    matching = set(prior["candidate_matches"])
    for code, title, _ in [book for panel in HELDOUT.values() for book in panel]:
        if (re.search(rf"(?:pg[: /]|ebooks/|epub/){code}\b", source_inventory, re.I)
                or re.search(rf"\b{re.escape(canonical(title))}\b", known_titles)):
            matching.add(code)
    prior["all_candidate_alias_matches"] = sorted(matching)
    write(WORK / "sources/alias-audit.json", prior)
    results, lists = {}, {}
    for language, panel in HELDOUT.items():
        model = next(x for x in frozen if x["language"] == language)
        books = [b for b in train_meta if b["language"] == language]
        assert model["training"] == [b["id"] for b in books]
        examples = [training_body(b) for b in books]
        texts, corpus = zip(*examples, strict=True)
        assert sum(map(len, texts)) == model["training_letters"]
        baseline = counts(texts)
        replay = replay_table(baseline, language, model["native_table"])
        tables = counts([text for text, book in zip(texts, books, strict=True)
                         if book["id"] not in removed]) if removed else baseline
        zero = {k: {"".join(gram) for gram, c in zip(product(ALPHABET, repeat=k),
                                                    tables[k-1].flat, strict=True) if c == 0}
                for k in (2, 3)}
        lists[language] = {k: sorted(values) for k, values in zero.items()}
        works, samples, chosen, rejected = [], [], [], []
        for code, title, author in panel:
            if code in matching:
                continue
            try:
                text, receipt = public_book(code, title, author)
                if len(text) - 2 * (len(text) // 20) < PASSAGES * LENGTH:
                    rejected.append(dict(id=code, reason="too short for disjoint blocks"))
                    continue
            except (URLError, TimeoutError) as error:
                rejected.append(dict(id=code, reason=str(error)))
                continue
            chosen.append((text, receipt))
            if len(chosen) == 4:
                break
        assert len(chosen) == 4, (language, [r["id"] for _, r in chosen], rejected, matching)
        for text, receipt in chosen:
            rows = []
            for index, sample in passages(text):
                counts_per_order = [sum(sample[i:i+k] in zero[k] for i in range(LENGTH-k+1)) for k in zero]
                rows.append([index, *counts_per_order])
            works.append(dict(receipt, normalized_symbols=len(text), passage_results=rows))
            samples.extend(rows)
        results[language] = dict(training=corpus, frozen_count_replay=replay, works=works, samples=len(samples), unavailable_candidates=rejected,
                                 excluded={"bigram": sum(b > 0 for _, b, t in samples),
                                           "trigram": sum(t > 0 for _, b, t in samples),
                                           "combined": sum(b > 0 or t > 0 for _, b, t in samples)},
                                 list_sizes={k: len(g) for k, g in zero.items()})
    write(OUT / "FORBIDDEN.json", lists)
    write(OUT / "CORPUS.json", dict(languages=results, training_alias_checks=aliases,
                                  training_removed=sorted(removed), known_plant_ids=sorted({b["id"] for b in plants}),
                                  audit_inputs=[pin(p) for p in historical], prior_source_audit=prior, passage_length=LENGTH,
                                  blocks_per_work=PASSAGES, taboo_boundaries="Within a message only. Frozen LM has no start/end markers."))


if __name__ == "__main__":
    run()
