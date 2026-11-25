"""Freeze, run and optionally seal fresh spread-720 L1249 practice packets."""
import secrets

from ft1578_runtime import ROOT, pin, read, write
from sd1786_run import OUT, PACKETS, WORK, WORKERS, grade, meter, finish, result, select, stage, worker
from se1731_panel import confirm_pushed, publish
from sy1785_fresh import make_plant, seal_secret
from sy1785_run import ARCHIVES, V4W, at, new_shuffle
from s83_1739_work import proposal_inputs, proposal_signature

OPEN_SEEDS = {
    "fresh-en": [1786720001, 1786830001],
    "fresh-fi": [1786720002, 1786830002],
    "fresh-en-shuffle": 1786720030,
}
MATCHES = {"sealed-en-shuffle": "sealed-en0", "sealed-fi-shuffle": "sealed-fi0"}
PLANTS = ("sealed-en0", "sealed-fi0", "sealed-en1", "sealed-fi1")
ORDER = ("sealed-en0", "sealed-fi0", *MATCHES, "sealed-en1", "sealed-fi1")


def freeze():
    from s83_1749_inputs import cuts
    from sd1716_packets import SOURCES, source_info
    from sh1723_run import SCHEDULE

    dev = read(OUT / "STAGE2.json")
    assert dev["status"] == "PASS"
    prior = read(V4W)
    shape = read(ARCHIVES[1753] / "BRACKET_PROTOCOL.json")["cuts"]["720"]
    assert shape == cuts(720)
    books = {lang: source_info(SOURCES[f"hidden-{lang}"])[1]
             for lang in ("en", "fi")}
    protocol = OUT / "PROTOCOL.json"
    stage("FRESH_FREEZE", status="FROZEN_BEFORE_DRAW", selected=dev["selected"],
          protocol=pin(protocol), protocol_commit=confirm_pushed(protocol),
          qualification=pin(OUT / "STAGE2.json"), reader_cpu_seconds=600,
          footprint_bytes=5 * (1 << 30), supplied=720, inferred=0, cuts=shape, cards=83,
          seeds=OPEN_SEEDS, books=books, v4w=pin(V4W), workers=1, schedule=pin(SCHEDULE),
          start_order=prior["start_order"], work_counts=prior["work_counts"],
          shuffle="1785 matched hidden ciphertext-letter shuffle with its own 600 CPU s reader",
          outcomes={"A": "2/2 with a keyless shuffle", "B": "1/2 with a keyless shuffle",
                    "C": "0/2 with a keyless shuffle", "FALSE_READ": "Any shuffle key"},
          sealed_order=ORDER, sealed_rule="At least 3/4 plants at 98% correct with each difference "
          "certified by nine exact re-encryptions under its recovered legal key. Both shuffles stay keyless.")
    return publish("Freeze the SOUNDSYM spread-720 practice trial",
                   [OUT / "STAGE2.json", OUT / "FRESH_FREEZE.json"])["FRESH_FREEZE.json"]


def packet_entry(tag, data, rule):
    packet, root, prefix = (PACKETS / f"{tag}.{part}.json" for part in ("packet", "root", "prefix"))
    write(packet, data)
    assert rule == "sound"
    timing = worker(tag + "-root", "root", [packet, root], 150)
    assert timing["status"] == "FINISHED" and read(root)["root_complete"]
    proposal_inputs((packet, root), prefix)
    return dict(packet=packet, root=root, prefix=prefix, root_timing=timing,
                signature=proposal_signature((prefix, root)))


def describe(entry):
    return {x: pin(entry[x]) for x in ("packet", "root", "prefix")} | {
        x: entry[x] for x in ("root_timing", "signature")}


def propose(tag, entry, frozen):
    from ji1728_run import choose, proposal_row
    from s83_1739_calibrate import check_work

    assert at(frozen["schedule"]).is_file()
    schedule = read(at(frozen["schedule"]))["starts"]
    rows = []
    assert frozen["selected"]["rule"] == "sound"
    for i in frozen["start_order"]:
        dst = WORKERS / f"{tag}.start{i:02}.json"
        params = [entry["prefix"], entry["root"], dst, i]
        if i == 18:
            base = next(row for row in rows if row["index"] == 17)
            params += [at(base[which]) for which in ("proposal", "soft")]
        timing = worker(dst.stem, "sound-work", params, None)
        if timing["status"] != "FINISHED":
            raise TimeoutError(f"Fixed proposal start {tag}/{i}: {timing['status']}")
        row = proposal_row(entry["prefix"], dst, i, timing)
        trace = dst.with_suffix(".trace.json")
        if trace.exists():
            row["trace"] = pin(trace)
        check_work(row, schedule)
        rows.append(row)
        write(WORKERS / f"{tag}.proposal-progress.json", rows)
        print(tag, i, row["hits"], timing["cpu_seconds"], flush=True)
    picked = choose(rows)
    stage(f"PROPOSAL_{tag}", status="SELECTED", selection=picked,
          starts=len(rows), rows=pin(WORKERS / f"{tag}.proposal-progress.json"),
          cpu_seconds=sum(row["timing"]["cpu_seconds"] for row in rows))
    return {k: at(picked[k]) for k in ("proposal", "soft")}


def seal(frozen, commit):
    started = meter()
    stage("SEALED_START", status="RUNNING", freeze_commit=commit)
    vault = WORK / "sealed-evaluator"
    vault.mkdir(mode=0o700, exist_ok=True)
    seeds = {tag: [secrets.randbits(63), secrets.randbits(64)] for tag in PLANTS}
    seeds.update({tag: secrets.randbits(64) for tag in MATCHES})
    seed_spec = seal_secret(vault / "private-seeds.json", seeds)
    stage("SEALED_SEEDS", status="LOCKED_BEFORE_DRAW", freeze_commit=commit, seeds=seed_spec)
    seed_commit = publish("Commit private seeds for the SOUNDSYM 720 practice panel",
                          [OUT / "SEALED_SEEDS.json"])["SEALED_SEEDS.json"]
    from sc1409_replay_io import text_hash

    inputs, answers, checks, match_packets = {}, {}, {}, {}
    seen = {row["text_sha256"] for row in read(OUT / "FRESH_INPUTS.json")["answers"].values()}
    rule = frozen["selected"]["rule"]
    for tag in PLANTS:
        source = at(frozen["books"][tag.split("-")[1][:2]]["source"])
        packet, answer = make_plant(tag, source, seeds[tag], frozen["cuts"])
        digest = text_hash(answer["plaintext"])
        assert digest not in seen
        seen.add(digest)
        answers[tag] = seal_secret(vault / f"{tag}.answer.json", answer)
        del answer
        inputs[tag] = describe(packet_entry(tag, packet, rule))
        if tag in MATCHES.values():
            match_packets[tag] = packet
    for tag, donor in MATCHES.items():
        packet, audit = new_shuffle(match_packets[donor], seeds[tag])
        inputs[tag] = describe(packet_entry(tag, packet, rule))
        assert inputs[tag]["signature"] == inputs[donor]["signature"]
        checks[tag] = {k: v for k, v in audit.items() if k != "seed"}
    finish("SEALED_INPUTS", started, status="SEALED_UNREAD", freeze_commit=commit,
           inputs=inputs, answers=answers, seed_commit=seed_commit, private_seeds=seed_spec,
           prior_reader_attempts=0, matches=MATCHES, shuffle_checks=checks, order=ORDER)
    publish("Seal four spread-720 practice decks and two matched shuffles",
            [OUT / "SEALED_START.json", OUT / "SEALED_INPUTS.json"])


def run_opened(started):
    from sc1409_replay_io import text_hash

    frozen_path = OUT / "FRESH_FREEZE.json"
    commit = confirm_pushed(frozen_path)
    frozen = read(frozen_path)
    protocol = read(at(frozen["protocol"]))
    for spec in (*protocol["files"], *protocol["native"].values()):
        at(spec)
    settings = frozen["selected"]
    rule = settings["rule"]
    stage("STAGE3_START", status="RUNNING", freeze_commit=commit)
    entries, truths = {}, {}
    for lang in ("en", "fi"):
        tag = "fresh-" + lang
        packet, answer = make_plant(tag, at(frozen["books"][lang]["source"]), frozen["seeds"][tag],
                                    frozen["cuts"])
        entries[tag] = packet_entry(tag, packet, rule)
        answer_path = PACKETS / f"{tag}.opened-answer.json"
        write(answer_path, answer)
        truths[tag] = pin(answer_path) | {"text_sha256": text_hash(answer["plaintext"])}
    control_tag = "fresh-en-shuffle"
    control, audit = new_shuffle(read(entries["fresh-en"]["packet"]), frozen["seeds"][control_tag])
    entries[control_tag] = packet_entry(control_tag, control, rule)
    assert entries[control_tag]["signature"] == entries["fresh-en"]["signature"]
    stage("FRESH_INPUTS", status="DRAWN", freeze_commit=commit, answers=truths, shuffle=audit,
          packets={tag: describe(data) for tag, data in entries.items()})
    trials = {}
    for tag, entry in entries.items():
        control = tag == control_tag
        entry.update({k: entries["fresh-en"][k] for k in ("proposal", "soft")} if control else
                     propose(tag, entry, frozen))
        pick, timing = select(tag, entry)
        trial = result(tag, entry, pick, settings["symbols"], rule, 600, profile=settings["profile"])
        trials[tag] = trial | dict(pick=pin(pick), pick_timing=timing, inputs=describe(entry),
                                  proposal={k: pin(entry[k]) for k in ("proposal", "soft")})
        stage(f"FRESH_{tag}", **trials[tag])
    for tag, trial in trials.items():
        control = tag == control_tag
        trial["grade"] = grade(entries[tag], trial, rule, control=control,
                               truth=None if control else read(at(truths[tag])))
    count = sum(trials[tag]["grade"]["qualifies"] for tag in truths)
    null = trials[control_tag]["grade"]
    outcome = ("FALSE_READ" if null["has_key"] else "INCOMPLETE" if not null["keyless"]
               or any(trials[tag]["status"] in {"MEMORY_CAP", "SESSION_LIMIT", "AWAKE_CAP"} for tag in truths)
               else ("C", "B", "A")[count])
    finish("STAGE3", started, status=outcome, qualified=count, trials=trials, shuffle_keyless=null["keyless"])
    if outcome == "A":
        seal(frozen, commit)


def opened():
    started = meter()
    try:
        return run_opened(started)
    except TimeoutError as error:
        # Keep the individual opened decisions and any completed sealed pins
        # if the shared four-hour watchdog ends a later stage.
        if read(OUT / "STAGE3.json"):
            return stage("SEALED_INCOMPLETE", status="TIME_LIMIT", reason=str(error))
        inputs = read(OUT / "FRESH_INPUTS.json") or {}
        trials = {}
        frozen = read(OUT / "FRESH_FREEZE.json")
        for tag in OPEN_SEEDS:
            trial = read(OUT / f"FRESH_{tag}.json")
            if trial:
                control = tag.endswith("-shuffle")
                entry = {"packet": at(inputs["packets"][tag]["packet"])}
                trial["grade"] = grade(entry, trial, frozen["selected"]["rule"], control=control,
                                       truth=None if control else read(at(inputs["answers"][tag])))
                trials[tag] = trial
        return finish("STAGE3", started, status="INCOMPLETE", reason=str(error), trials=trials)
