"""Public prose sources and answer commitments for step 1652 practice cases."""

from random import Random
from unittest.mock import patch

from fm1577_common import LENGTHS, awake, decrypt, encrypt, read, replay, write
from ore1638_checks import legal_witness
from ore1638_run import plant_key
from ps1648_run import work_text
import ps1648_run
from s770_1650_panel import shuffle_body
from s770_1650_run import pack
from sr1652_panel import crop
from sr1652_runtime import HIST, OLD, OUT, ROOT, SITES, STOP, WORK, checked, child, pin

DEVELOPMENT = (
    ("dev-en0", "en", 1400, 1652100), ("dev-fi0", "fi", 65928, 1652101),
    ("dev-en1", "en", 1260, 1652102), ("dev-fi1", "fi", 71242, 1652103),
)
TRIAL = (
    ("trial-en0", "en", 54463, 1652200), ("trial-fi0", "fi", 75611, 1652201),
    ("trial-en1", "en", 67567, 1652202), ("trial-fi1", "fi", 74889, 1652203),
)


def disjoint(meta, previous):
    for earlier in previous:
        for field in ("work", "title", "catalog", "normalized_sha256"):
            assert str(meta[field]).casefold() != str(earlier[field]).casefold(), (field, earlier[field])
        assert meta["raw"]["sha256"] != earlier["raw"]["sha256"], earlier["title"]


def earlier_sources():
    old = [meta for group in read(HIST / "SOURCES.json").values()
           for rows in group.values() for meta in rows]
    old.extend(read(OLD / "FRESH_FREEZE.json")["sources"].values())
    # This is the catalog receipt for the already opened step 1650 case.
    meta = read(ROOT / "results/freshgate960_1605_20261122/SOURCES.json")["books"]["EN0"]
    old.append(dict(work=meta["id"], title=meta["title"], catalog=meta["catalog_url"],
                    normalized_sha256=meta["normalized_body_sha256"], raw=meta["raw"]))
    return old


TRIAL_SOURCE_RECEIPTS = (
    "results/structgate716_1470_20261119/SOURCES.json",
    "results/selfloor_1526_20261120/HELDOUT_SOURCES.json",
)


def trial_sources():
    registry = {row["id"]: row for path in TRIAL_SOURCE_RECEIPTS for row in read(ROOT / path)["books"]}
    return {label: {field: registry[f"PG:{work}"][field] for field in (
        "title", "author", "catalog_url", "fetch_url", "raw")}
            for label, _, work, _ in TRIAL}


def parse_text(work, language, path, catalog, url):
    with patch.object(ps1648_run, "source", return_value=(path, catalog, url, None)):
        try:
            corpus, meta = work_text(work)
        except (AttributeError, TypeError):
            return None
    if meta["language"].lower() == {"en": "english", "fi": "finnish"}[language]:
        return corpus, meta
    return None


def public_text(work, language, expected=None):
    catalog = f"https://www.gutenberg.org/ebooks/{work}"
    path = WORK / "sources" / f"pg{work}.txt"
    stem = "/".join(str(work)[:-1]) + f"/{work}/{work}"
    hosts = ("https://ftp.gwdg.de/pub/misc/gutenberg", "https://mirrors.xmission.com/gutenberg",
             "https://gutenberg.pglaf.org")
    suffixes = ("-8", "-0", "") if language == "fi" else ("-0", "", "-8")
    urls = [f"{host}/{stem}{part}.txt" for host in hosts for part in suffixes]
    urls += [f"{host}/cache/epub/{work}/pg{work}.txt"
             for host in ("https://gutenberg.pglaf.org", "https://www.gutenberg.org")]
    if expected:
        # Reuse only the named public archive, verified against the frozen hash.
        archive = ROOT / expected["raw"]["path"]
        if archive.is_file():
            checked(expected["raw"], archive)
            path.write_bytes(archive.read_bytes())
            result = parse_text(work, language, path, catalog, expected["fetch_url"])
            if result is not None:
                return result
        urls = list(dict.fromkeys([expected["fetch_url"], *urls]))
    for i, url in enumerate(urls):
        receipt = child(f"source-{work}-{i}", ["curl", "-fsSL", "--max-time", "35", "--max-filesize",
                                             "5000000", url, "-o", path], 40,
                        allowed_cap=True, allow_error=True)
        if receipt["status"] != "EXIT":
            continue
        if expected is not None:
            actual = pin(path)
            if any(actual[k] != expected["raw"][k] for k in ("sha256", "bytes")):
                continue
        result = parse_text(work, language, path, catalog, url)
        if result is not None:
            return result
    raise RuntimeError(f"No public text with verified {language} language metadata for Gutenberg {work}")


def pack_trial(schedule, prior, control_seeds, names, expected=None):
    manifest, receipts = {}, {}
    for label, language, work, seed in schedule:
        corpus, meta = public_text(work, language, expected[label] if expected else None)
        disjoint(meta, [*prior, *manifest.values()])
        manifest[label] = meta
        rng = Random(seed)
        windows = [rng.randrange(len(corpus)*b//9, len(corpus)*(b+1)//9-length)
                   for b, length in enumerate(LENGTHS)]
        text = [list(corpus[at:at+size]) for at, size in zip(windows, LENGTHS, strict=True)]
        truth = plant_key(text, SITES, rng, min(STOP-180, awake()+60))
        packet = pack(text) | dict(ciphertext=encrypt(text, truth["q"], truth["T"], SITES))
        crop(packet)
        assert all(x != y for line in packet["ciphertext"] for x, y in zip(line, line[1:]))
        assert decrypt(packet["ciphertext"], truth["q"], truth["T"], SITES) == text
        assert legal_witness(packet, truth) == replay(packet, truth, "W4") == 9
        target = WORK / "packets" / f"{label}.json"
        answer = WORK / "keys" / f"{label}.answer.json"
        write(target, packet)
        write(answer, truth)
        answer.chmod(0o400)
        receipts[label] = dict(packet=pin(target), answer=pin(answer), source=label, language=language,
                               seed=seed, windows=windows, known_key_round_trips=9)
        if label not in control_seeds:
            continue
        control, details = packet, []
        control_seed = control_seeds[label]
        random = Random(control_seed)
        for body in range(9):
            control, evidence = shuffle_body(control, body, random.getrandbits(64))
            details.append(evidence)
        assert crop(control) == crop(packet)
        assert all(x != y for x, y in zip(packet["ciphertext"], control["ciphertext"], strict=True))
        label2 = label + "-shuffle"
        path = WORK / "packets" / f"{label2}.json"
        write(path, control)
        receipts[label2] = dict(packet=pin(path), source=label, language=language,
                                seed=control_seed, shuffles=details)
    write(OUT / names[0], dict(previous_disjoint_works=len(prior), sources=manifest))
    write(OUT / names[1], receipts)
    return receipts
