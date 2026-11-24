"""Draw held-out synthetic practice books and export only the solver's inputs."""
import secrets
from pathlib import Path

from fp1737_opened import CUTS as ARCHIVE_CUTS
from ft1578_runtime import ROOT, awake, pin, read, write
from ji1728_fresh import export
from nj1606_common import LENGTHS, check_packet, mask, protected_positions, replay, shuffle
from s83_1739_panel import MATCH, ORDER, PLANTS
from s83_1739_work import proposal_inputs, proposal_signature
from s83_1749_checks import FREEZE_PATH, OUT, WORK, checkpoint
from sd1716_packets import plant, source_info
from se1731_panel import checked
import sh1723_run as frozen

BOOKS = {
    "open-en": (2701, "Moby Dick", "generated/bracket83_1749/sources/pg2701.txt",
                "Moby-Dick--Or-The-Whale_2701/master/2701.txt"),
    "open-fi": (45046, "Koti-satuja Lapsille ja Nuorisolle", "data/raw/gutenberg_45046_finnish.txt", None),
    "en0": (1661, "The Adventures of Sherlock Holmes", "generated/bracket83_1749/sources/pg1661.txt",
            "The-Adventures-of-Sherlock-Holmes_1661/master/1661.txt"),
    "en1": (35, "The Time Machine", "generated/bracket83_1749/sources/pg35.txt",
            "The-Time-Machine_35/master/35.txt"),
    "fi0": (12780, "Laulu tulipunaisesta kukasta", "generated/sealed57_1709/assets/ws1709_fi0-book.txt",
            "Laulu-tulipunaisesta-kukasta_12780/master/12780-8.txt"),
    "fi1": (11879, "Vaaralla", "generated/sealed57_1709/assets/ws1709_fi1-book.txt",
            "VaarallaKuvia-laitakaupungilta_11879/master/11879-8.txt"),
}


def cuts(rung):
    # Keep the allocation of clues proportional to the archived 840-letter mask.
    scaled = [divmod(rung * amount, sum(ARCHIVE_CUTS)) for amount in ARCHIVE_CUTS]
    counts = [count for count, _ in scaled]
    extras = sorted(range(len(scaled)), key=lambda i: (-scaled[i][1], i))[:rung - sum(counts)]
    for i in extras:
        counts[i] += 1
    assert sum(counts) == rung and all(0 < cut < size for cut, size in zip(counts, LENGTHS, strict=True))
    return counts


def sources():
    inherited = read(FREEZE_PATH)
    protocol = read(checked(inherited["inherited_protocol"]))
    prior = {spec["normalized_sha256"] for spec in inherited["books"].values()}
    prior.update(spec["normalized_sha256"] for spec in read(ROOT /
        "results/fastprop83_1737_20261124/OPENED_RULE.json")["source_pins"].values())
    # Steps 1728 and 1731 used these books. Step 1736 replayed the 1731 packets.
    prior.update(source_info(checked(spec))[1]["normalized_sha256"]
                 for spec in protocol["draw"]["source_pins"].values())
    books = {}
    for tag, (ebook, title, path, mirror) in BOOKS.items():
        info = source_info(ROOT / path)[1]
        digest = info["normalized_sha256"]
        assert digest not in prior
        prior.add(digest)
        info.update(ebook=ebook, title=title, url=(f"https://raw.githubusercontent.com/GITenberg/{mirror}"
                                                 if mirror else None))
        books[tag] = info
    return books


def packet_pair(tag, packet, directory, count):
    check_packet(packet, 83)
    assert tuple(sum(x is not None for x in body) for body in packet["crib"]) == tuple(cuts(count))
    pair = export(tag, packet, directory)
    projected = proposal_inputs(pair, directory / f"{tag}.prefix.packet.json")
    return dict(packet=pin(pair[0]), root=pin(pair[1]), proposal_packet=pin(projected[0]),
                proposal_signature=proposal_signature(projected))


def make_plant(tag, book, seed):
    packet, answer = plant(tag, checked(book["source"]), *seed)
    replay(packet, answer, "L1249")
    return packet, answer


def make_shuffle(packet, count, seed):
    from h43_1607_packets import shuffle_checks

    mask_cuts, protected = cuts(count), protected_positions()
    null, evidence = shuffle(packet, mask_cuts, protected, seed)
    changed = shuffle_checks(packet, null, mask_cuts, protected, evidence)
    assert changed > 0
    return null, changed


def opened_draw(rule):
    existing = read(OUT / "OPENED_INPUTS.json")
    if existing:
        return existing
    directory = WORK / "opened"
    directory.mkdir(exist_ok=True)
    seeds, answers, packets = {}, {}, {}
    for lang in ("en", "fi"):
        tag = f"open-{lang}"
        seeds[tag] = [secrets.randbits(63), secrets.randbits(64)]
        packet, answer = make_plant(tag, rule["books"][tag], seeds[tag])
        answer_path = directory / f"{tag}.answer.json"
        write(answer_path, answer)
        answers[tag] = pin(answer_path)
        packets[tag] = {str(rung): packet_pair(f"{tag}{rung}", mask(packet, cuts(rung)), directory, rung)
                        for rung in (720, 630, 780)}
    return checkpoint("OPENED_INPUTS", status="DRAWN", seeds=seeds, inputs=packets, answers=answers,
                      shuffle_seed=secrets.randbits(64))


def locked_write(path, value):
    assert not path.exists()
    write(path, value)
    spec = pin(path)
    path.chmod(0)
    return spec


def sealed_draw(rule, bracket, bracket_commit, end):
    count = bracket["r_star"]
    solver = WORK / "solver"
    evaluator = WORK / "evaluator"
    solver.mkdir(exist_ok=True)
    evaluator.mkdir(mode=0o700, exist_ok=True)
    inputs, commits, changes = {}, {}, {}
    seeds = {tag: [secrets.randbits(63), secrets.randbits(64)] if tag in PLANTS else secrets.randbits(64)
             for tag in ORDER}
    seed_commit = locked_write(evaluator / "draw-seeds.json", seeds)
    for tag in PLANTS:
        assert awake() < end
        packet, answer = make_plant(tag, rule["books"][tag], seeds[tag])
        packet = mask(packet, cuts(count))
        inputs[tag] = packet_pair(tag, packet, solver, count)
        commits[tag] = locked_write(evaluator / f"{tag}.answer.json", answer)
        for label, match in MATCH.items():
            if match == tag:
                shuffled, changes[label] = make_shuffle(packet, count, seeds[label])
                inputs[label] = packet_pair(label, shuffled, solver, count)
                assert inputs[label]["proposal_signature"] == inputs[tag]["proposal_signature"]
        del answer
    frozen.lock_check(commits | {"seeds": seed_commit})
    return checkpoint("SEALED_INPUTS", status="SEALED_BEFORE_SEARCH", bracket_commit=bracket_commit,
                      r_star=count, cuts=cuts(count), order=ORDER, inputs=inputs, answer_commitments=commits,
                      private_seed_commitment=seed_commit, shuffle_changed_cells=changes,
                      proposal_work=rule["work_counts"], reader=rule["reader"],
                      qualification=rule["qualification"], evaluator_answer_reopens=0)
