"""Take fresh public-book draws and keep evaluator data separate from solve inputs."""
from collections import Counter
import re
import secrets
from urllib.request import urlopen

from hw1772_runtime import CUTS, OUT, ROOT, WORK, checked, checkpoint, pin, read, write

OPENED = {"en": (139, "The Lost World"), "fi": (14505, "Elämäni")}
SEALED = {"en0": (1695, "The Man Who Was Thursday"), "fi0": (45073, "Pikku kuvia elämästä"),
          "en1": (95, "The Prisoner of Zenda"), "fi1": (35011, "Torpan poika")}
ORDER = ("en0", "fi0", "en0-shuffle", "fi0-shuffle", "en1", "fi1")
PRIOR = (
    "notes/IDEAS.md",
    "notes/SEALED83_840_20261124.md",
    "notes/SEALW4_20261125.md",
    "results/sealed83_1716_20261124/FREEZE.json",
    "results/sealedhidden83_1723_20261124/FREEZE.json",
    "results/jointinit83_1728_20261124/SEALED_900_PROTOCOL.json",
    "results/fastprop83_1737_20261124/OPENED_RULE.json",
    "results/sealed83_840_1739_20261124/V4W_FREEZE.json",
    "results/sealed83_840_1739_20261124/SEALED_INPUTS.json",
    "results/jointpair_1746_20261124/OPENED_INPUTS.json",
    "results/jointpair_1746_20261124/SEALED_PROTOCOL.json",
    "results/bracket83_1749_20261125/BRACKET_PROTOCOL.json",
    "results/bracket83_1749_20261125/GRADE.json",
    "results/copyladder_1751_20261125/STAGE2_START.json",
    "results/width83_1758_20261125/FREEZE.json",
    "results/width83_1758_20261125/SEALED_INPUTS.json",
    "results/width83_1758_20261125/INPUT_w4-en.json",
    "results/width83_1758_20261125/INPUT_w4-fi.json",
    "results/sealw4_1763_20261125/STAGE0.json",
    "results/sealw4_1763_20261125/STAGE2.json",
    "results/sqwidth_1764_20261125/PROTOCOL.json",
    "results/oraclewidth2_1766_20261125/PROTOCOL.json",
    "results/cribshape83_1767_20261125/FREEZE.json",
)


def book_records(include_opened):
    paths = [ROOT / p for p in PRIOR]
    lane = ROOT.with_name("NoitaEyePuzzle-lane2") / PRIOR[-1]
    if lane.is_file():
        paths.append(lane)
    if include_opened:
        paths.extend(OUT / name for name in ("OPEN_BOOKS.json", "OPENED_INPUTS.json"))
    return [path for path in paths if path.is_file()]


def download_books(books):
    from sd1716_packets import source_info

    records = book_records(books == SEALED)
    prior = {str(p): p.read_text() for p in records}
    sources = {}
    for tag, (number, title) in books.items():
        pattern = re.compile(rf"(?i)(?:gutenberg.org/(?:ebooks|files)/{number}(?!\d)|"
                             rf"pg{number}(?!\d)|{re.escape(title)})")
        used = [path for path, contents in prior.items() if pattern.search(contents)]
        if used:
            raise ValueError(f"Previously recorded practice book {number}: {used}")
        path = WORK / "sources" / f"pg{number}.txt"
        digits = str(number)
        mirror = "https://gutenberg.pglaf.org/" + "/".join([*digits[:-1], digits])
        urls = [*[f"{mirror}/{number}{suffix}.txt" for suffix in ("-0", "-8", "")],
                f"https://www.gutenberg.org/cache/epub/{number}/pg{number}.txt",
                f"https://www.gutenberg.org/ebooks/{number}.txt.utf-8"]
        meta = path.with_suffix(".json")
        if not meta.is_file():
            errors = []
            for url in urls:
                try:
                    with urlopen(url, timeout=12) as stream:
                        path.write_bytes(stream.read())
                    _, spec = source_info(path)
                    # Recent Gutenberg files put the title just below the body marker.
                    header = path.read_bytes()[:8192]
                    header = header.decode("utf-8", errors="replace") + header.decode("latin-1")
                    assert title.casefold() in header.casefold(), (number, title)
                except (OSError, ValueError, UnicodeError, AssertionError) as error:
                    errors.append(f"{url}: {error}")
                    path.unlink(missing_ok=True)
                else:
                    write(meta, dict(url=url, **spec))
                    break
            else:
                raise OSError("; ".join(errors))
        spec = read(meta)
        checked(spec["source"])
        for digest in (spec["source"]["sha256"], spec["normalized_sha256"]):
            assert not any(digest in content for content in prior.values()), (title, digest)
        sources[tag] = dict(id=number, title=title, catalogue=f"https://www.gutenberg.org/ebooks/{number}", **spec)
    assert len(sources) == len({spec["normalized_sha256"] for spec in sources.values()})
    return dict(books=sources, compared=list(map(pin, records)))


def prepare_packet(tag, packet, law):
    from hw1772_run import root
    from s83_1739_work import proposal_inputs, proposal_signature

    inputs = WORK / "inputs"
    raw = inputs / f"{tag}.packet.json"
    if raw.exists():
        assert read(raw) == packet
    else:
        write(raw, packet)
    domains, export = root(tag + "-" + law, law, raw)
    prefix = proposal_inputs((raw, domains), inputs / f"{tag}.prefix.packet.json")
    return dict(packet=pin(raw), proposal_packet=pin(prefix[0]),
                proposal_signature=proposal_signature(prefix), **export)


def matched_shuffle(packet, cuts, seed):
    from h43_1607_packets import shuffle_checks
    from nj1606_common import check_packet, protected_positions, shuffle

    protected = protected_positions()
    result, evidence = shuffle(packet, cuts, protected, seed)
    check_packet(result, 83)
    changed = shuffle_checks(packet, result, cuts, protected, evidence)
    for before, after in zip(packet["ciphertext"], result["ciphertext"], strict=True):
        assert Counter(before) == Counter(after)
        assert all(x != y for x, y in zip(after, after[1:]))
    assert changed > 0 and all(row["changed"] > 0 for row in evidence)
    return result, dict(seed=seed, changed=changed, messages=evidence, protected_positions=len(protected))


def draw_plant(tag, book, key_seed, text_seed, cuts=CUTS):
    from nj1606_common import mask
    from w83_1758_common import plant, replay

    packet, key = plant(tag, checked(book["source"]), key_seed, text_seed, 4)
    packet = mask(packet, cuts)
    assert replay(packet, key, 4)["messages"] == 9
    return packet, key


def save_answer(tag, key, sealed):
    target = WORK / "evaluator" / f"{tag}.answer.json"
    assert not target.exists()
    write(target, key)
    target.chmod(0o600)
    spec = pin(target)
    if sealed:
        target.chmod(0)
    return spec


def opened_draw(books):
    records, answers, shuffle = {}, {}, None
    for tag, book in books.items():
        key_seed, text_seed = (1772010001, 1772020001) if tag == "en" else (1772010002, 1772020002)
        packet, answer = draw_plant(tag, book, key_seed, text_seed)
        answers[tag] = save_answer(tag, answer, False)
        records[tag] = dict(text_seed=text_seed, key_seed=key_seed,
                            **{law: prepare_packet(tag, packet, law) for law in ("A", "B")})
        if tag == "en":
            control, shuffle = matched_shuffle(packet, CUTS, 1772030001)
            records["en-shuffle"] = {"B": prepare_packet("en-shuffle", control, "B")}
            assert records["en-shuffle"]["B"]["proposal_signature"] == records[tag]["B"]["proposal_signature"]
    return checkpoint("OPENED_INPUTS", status="DRAWN", cuts=CUTS, inputs=records,
                      opened_answers=answers, shuffle=shuffle, books=books)


def sealed_draw(protocol, commit):
    from sh1723_run import lock_check

    seeds = {tag: (dict(text=secrets.randbits(63), key=secrets.randbits(64))
                   if tag in protocol["books"] else secrets.randbits(64)) for tag in ORDER}
    seed_path = WORK / "evaluator" / "sealed-draw-seeds.json"
    assert not seed_path.exists()
    write(seed_path, seeds)
    seed_path.chmod(0o600)
    seed_pin = pin(seed_path)
    seed_path.chmod(0)
    inputs, answers, controls = {}, {}, {}
    for tag, book in protocol["books"].items():
        packet, key = draw_plant(tag, book, seeds[tag]["key"], seeds[tag]["text"])
        answers[tag] = save_answer("sealed-" + tag, key, True)
        del key
        inputs[tag] = prepare_packet("sealed-" + tag, packet, "B")
        null = tag + "-shuffle"
        if null in ORDER:
            control, shuffle = matched_shuffle(packet, CUTS, seeds[null])
            del shuffle["seed"]
            controls[null] = shuffle
            inputs[null] = prepare_packet("sealed-" + null, control, "B")
            assert inputs[null]["proposal_signature"] == inputs[tag]["proposal_signature"]
    lock_check(answers | {"seeds": seed_pin})
    assert set(inputs) == set(ORDER)
    return checkpoint("SEALED_INPUTS", status="LOCKED", order=ORDER, protocol_commit=commit,
                      inputs=inputs, evaluator_commitments=answers, private_seed_commitment=seed_pin,
                      shuffle_construction=controls, solver_runs=0, evaluator_answer_reopens=0)
