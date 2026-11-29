"""Run the pinned scout on solver packets and independently verify its candidates."""
from hashlib import sha256
import os
import subprocess

from dr2012_model import BLANK, LENGTHS, N, SPACE, legal, make_key, trace
from ft1578_runtime import awake, pin
from md2062_model import support
from sd2065_build import MODELS, SCOUT

SCOUT_CAP = 400
WIDTHS = range(8, 17)
SEED_NAMESPACE = "step-2065/2026-11-29/sd2065-v1"


def seed(*parts):
    token = "/".join(map(str, (SEED_NAMESPACE, *parts)))
    return int.from_bytes(sha256(token.encode()).digest()[:8], "little")


def wire(fields):
    return "\n".join(" ".join(map(str, row)) for row in fields) + "\n"


def strict_lengths(decoded):
    lengths = []
    for row in decoded:
        n, age = 0, -1
        for letter in row:
            if letter == BLANK or (age == 0 if letter == SPACE else age >= 20):
                break
            n += 1
            age = 0 if letter == SPACE else max(age, 0) + 1
        lengths.append(n)
    return lengths


def empty_move(packet):
    """Retain a maximal feasible pre-move prefix when the native gate rejects."""
    deck, advance, space = (packet[k] for k in ("deck", "advance", "space"))
    reset = [deck[i * advance % N] for i in range(N)]
    positions = {card: i for i, card in enumerate(reset)}
    glyphs = packet["glyphs"]
    exposed = set()
    bank = {space}
    counts = [0] * len(glyphs)

    def feasible(sites):
        path = [(space + offset) % N for offset in range(2, N - 1)]
        available = [s for s in path if s not in sites and not
                     ({(s - 1) % N, (s + 1) % N} & sites)]
        count, prev = len(sites), -2
        for site in available:
            pos = (site - space) % N
            if pos > prev + 1:
                count, prev = count + 1, pos
        return count >= BLANK

    first_conflict = None
    for i in range(max(LENGTHS)):
        for b, body in enumerate(glyphs):
            if b in exposed or i >= len(body):
                continue
            site = (positions[body[i]] - i) % N
            if {(site - 1) % N, (site + 1) % N} & bank:
                first_conflict = dict(body=b, index=i, site=site, kind="adjacent-reader-sites")
                break
            if not feasible(bank | {site}):
                first_conflict = dict(body=b, index=i, site=site, kind="reader-bank-cardinality")
                break
            if site != space and i >= 20:
                first_conflict = dict(body=b, index=i, site=site, kind="overlong-word")
                break
            counts[b] += 1
            bank.add(site)
            if site == space:
                exposed.add(b)  # The move occurs after this cell. Its edges are still unknown.
        if first_conflict is not None:
            break
    assert first_conflict is not None
    return dict(move=list(range(N)), width=0, exposed_edges=0,
                prefix_lengths=counts, first_conflict=first_conflict,
                reason="native supplied-site prelude rejected; identity completion has no legal scout width")


def parse_scout(packet, stdout, stderr, usage):
    data = stdout.read_text().splitlines()
    header, num, *spaces = data[0].split()
    assert header == "spaces" and int(num) == len(spaces)
    assert spaces in ([], [str(packet["space"])])
    timing, candidates = None, []
    i = 1
    while i < len(data):
        kind, *fields = data[i].split()
        if kind == "search":
            elapsed, proposals, evaluations, accepted, epochs, exact, awake_cap = fields
            timing = dict(native_cpu_s=float(elapsed), cpu_s=round(usage, 6),
                          proposals=int(proposals), evaluations=int(evaluations), accepted=int(accepted),
                          epochs=int(epochs), native_exact_evaluations=int(exact), awake_cap=awake_cap == "1")
            i += 1
        elif kind == "widths":
            timing["native_coverage_by_width"] = {str(s): int(fields[s - 2]) for s in WIDTHS}
            i += 1
        elif kind == "exact":
            assert data[i + 1].startswith("witness ")
            i += 5
        elif kind == "coverage":
            i += 4
        elif kind == "scout":
            width, prefix, covered = map(int, fields)
            seed_kind, seed_covered, _ = data[i + 1].split()
            assert seed_kind == "seed" and int(seed_covered) == covered
            reset, bank, move = [list(map(int, row.split())) for row in data[i + 2:i + 5]]
            key = make_key(reset, packet["advance"], bank, move)
            assert key["physical"] == packet["deck"] and key["sites"][SPACE] == packet["space"]
            assert legal(key) and len(support(move)) == width and width in WIDTHS
            decoded = trace(key, packet["glyphs"])
            lengths = strict_lengths(decoded)
            assert sum(lengths) == prefix and sum(a != BLANK for row in decoded for a in row) == covered
            candidates.append(dict(width=width, prefix=prefix, covered=covered, prefix_lengths=lengths,
                                   move=move, sites=bank, source="full-native-candidate"))
            i += 5
        else:
            raise ValueError(f"Unexpected scout output: {kind}")
    assert timing is not None
    if spaces and not candidates and not timing["awake_cap"]:
        raise ValueError("Native prelude accepted but returned no full candidate")
    candidates.sort(key=lambda c: (-c["prefix"], -c["covered"], c["width"]))
    fallback = None if spaces else empty_move(packet)
    return dict(**timing, supplied_site_admitted=bool(spaces), candidates=candidates, fallback=fallback,
                stdout=pin(stdout), stderr=pin(stderr))


def scout_panel(jobs, folder, awake_end):
    """At most two native scouts at once. The parent blocks in wait4."""
    running, solved = {}, {}
    pending = iter(jobs.items())

    def launch(label, packet):
        if awake() >= awake_end:
            raise TimeoutError("Scout panel reached the measured-awake limit")
        assert list(map(len, packet["glyphs"])) == LENGTHS
        stem = folder / label
        packet_path, stdout, stderr = [stem.with_suffix(suffix) for suffix in (".in", ".out", ".log")]
        packet_path.write_text(wire([
            [0, packet["advance"], packet["scout_seed"], SCOUT_CAP, awake_end],
            packet["deck"], *([len(row), *row] for row in packet["glyphs"]), [packet["space"]],
        ]))
        with packet_path.open() as inp, stdout.open("w") as out, stderr.open("w") as err:
            child = subprocess.Popen([str(SCOUT), *map(str, MODELS)], stdin=inp, stdout=out, stderr=err)
        running[child.pid] = (child, label, packet, packet_path, stdout, stderr)

    try:
        for label, packet in pending:
            launch(label, packet)
            if len(running) == 2:
                break
        while running:
            pid, status, usage = os.wait4(-1, 0)
            child, label, packet, packet_path, stdout, stderr = running.pop(pid)
            child.returncode = os.waitstatus_to_exitcode(status)
            if child.returncode:
                raise RuntimeError(f"{label}: scout exited {child.returncode} ({stderr})")
            solved[label] = parse_scout(packet, stdout, stderr, usage.ru_utime + usage.ru_stime)
            solved[label]["input"] = pin(packet_path)
            first = solved[label]["candidates"][:1]
            status = "prelude rejected" if solved[label]["fallback"] else "no complete candidate"
            print("scout", label, solved[label]["cpu_s"],
                  [first[0]["width"], first[0]["prefix"]] if first else status, flush=True)
            job = next(pending, None)
            if job is not None:
                launch(*job)
    finally:
        for child, *_ in running.values():
            child.kill()
            child.wait()
    return {label: solved[label] for label in jobs}
