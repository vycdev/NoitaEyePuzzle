"""Prepare the first score-free eligible pair per frozen W338 ticket."""

from collections import Counter
import os
import subprocess
import sys

from core import (
    ALPHABET, ATTEMPTS, BULK, DOMAINS, LENGTHS, NOTE, OUT, PRIOR, ROOT, SCRIPTS,
    TALES, VERSE, cpu, dump, file, ledger, load, native, pack, phase, pin, stream, utc,
)
from decoys import book_runes
from experiment import read_tales, split_chapters
from packets import RETOOL, WindowDraws, bodies, disclose, encode_source, hidden_names, historical
from wide import load_catalogue  # Import the historical wide-catalogue module without executing it.


def sources():
    runes, _ = book_runes("FI")
    anthology, _ = read_tales()
    parts = dict(prose=split_chapters(anthology)["eval"],
                 verse=[(i, 0, text) for i, text in enumerate(runes, 1) if i >= 26])
    return runes[:16], parts


def reserved_positions():
    booked = {domain: [] for domain in DOMAINS}
    for path in PRIOR:
        for ticket in load(ROOT / path)["tickets"]:
            for domain, positions in ticket["positions"].items():
                booked[domain].extend(positions)
    return booked


def draw_bodies(parts, reserved, random):
    lookup = {section: (i, start) for i, (section, start, _) in enumerate(parts)}
    occupied = [(lookup[section][0], start - lookup[section][1], width)
                for section, start, width in reserved]
    sampler = WindowDraws([text for _, _, text in parts], occupied)
    texts, positions = [], []
    try:
        for body_width in LENGTHS:
            text, (i, loc, width) = sampler.draw(body_width, random)
            section, base, _ = parts[i]
            positions.append([section, base + loc, width])
            texts.append(text)
    except RuntimeError:
        return None, positions
    return texts, positions


def prepare():
    OUT.mkdir(exist_ok=False)
    snap = OUT / "protocol.md"
    snap.write_bytes(NOTE.read_bytes())
    inputs = [
        TALES, VERSE, "data/raw/manifest.json", "data/reference_texts/kalevala_manifest.json", *PRIOR,
        "scripts/work/W089/paired.py", "scripts/work/W089/decoys.py", "scripts/work/W028/hidden_cuts.py",
        "scripts/work/W268/experiment.py", "scripts/work/W268/metrics.py",
        *(f"scripts/work/W144/{name}.py" for name in ("packets", "score", "wide", "verify")),
        *(f"scripts/work/W305/{name}.py" for name in ("benchmark", "common", "interaction", "orders", "replay")),
        *RETOOL,
    ]
    own = [SCRIPTS / name for name in ("core.py", "enroll.py", "scoring.py", "audit.py", "fibre.cpp")]
    executable = OUT / "fibre"
    subprocess.run(
        ["clang++", "-O3", "-std=c++17", "-Wall", "-Wextra", "-pedantic", SCRIPTS / "fibre.cpp", "-o", executable],
        check=True, env=dict(os.environ, TMPDIR=str(BULK / "tmp")),
    )
    dump(ledger("freeze"), dict(utc=utc(), python=sys.version, protocol=pin(snap), native=pin(executable),
                                inputs=[pin(ROOT / path) for path in inputs] + [pin(path) for path in own]))
    train, parts = sources()
    booked = reserved_positions()
    hidden = hidden_names(train, ALPHABET)
    encoder = historical()
    pack(OUT / "train.json.gz", train)

    def enroll(ticket, deadline):
        history = []
        status = "draw-cap"
        selected = {}
        for attempt in range(1, ATTEMPTS + 1):
            if cpu() >= deadline:
                status = "capped"
                break
            key = encoder["single83"](stream("key", ticket, attempt), len(ALPHABET))
            ring = encoder["ring_key"](key)
            assert encoder["ring_legal"](ring)
            by_name = {name: site for site, name in enumerate(ring["lambda_"]) if name >= 0}
            masked = sorted(by_name[name] for name in hidden)
            attempt_stats = {}
            attempt_data = {}
            for domain in DOMAINS:
                if cpu() >= deadline:
                    status = "capped"
                    break
                texts, positions = draw_bodies(parts[domain], booked[domain], stream("windows", domain, ticket, attempt))
                if texts is None:
                    attempt_stats[domain] = dict(positions=positions, sampler_cap=True)
                    continue
                truth = encode_source(texts, ALPHABET, by_name)
                cipher = encoder["encrypt_ring"](ring, list(bodies(truth)))
                stats, decoded, menu = native(executable, ring, cipher, masked, deadline - cpu())
                assert decoded == truth.hex()
                attempt_stats[domain] = dict(positions=positions, **stats)
                if not stats["complete"]:
                    status = "capped"
                    break
                if len(menu) == 9:
                    attempt_data[domain] = dict(text=texts, positions=positions, ciphertext=cipher,
                                                truth=truth.hex(), menu=menu)
            history.append(attempt_stats)
            if status == "capped":
                break
            if len(attempt_data) != len(DOMAINS):
                continue
            if cpu() >= deadline:
                status = "capped"
                break
            status, selected = "complete", attempt_data
            break
        submitted, solutions = {}, {}
        if status == "complete":
            for domain, answer in selected.items():
                vectors = [answer["truth"], *(row["vector"] for row in answer["menu"])]
                order = list(range(len(vectors)))
                stream("menu", domain, ticket).shuffle(order)
                submitted[domain] = dict(
                    language="FI", sites=sorted(by_name.values()), mapping=disclose(ring, hidden),
                    hidden_names=hidden, vectors=[vectors[i] for i in order],
                )
                solutions[domain] = dict(answer, truth_slot=order.index(0))
            pack(file("input", ticket), submitted)
            pack(file("answer", ticket), dict(key=key, ring=ring, domains=solutions))
            for domain, answer in selected.items():
                booked[domain].extend(answer["positions"])
        pack(file("history", ticket), history)
        result = dict(status=status, attempts=len(history), history=pin(file("history", ticket)))
        by_domain = {}
        for domain in DOMAINS:
            stats = [row[domain] for row in history if domain in row]
            proper = [row for row in stats if row.get("complete")]
            by_domain[domain] = dict(
                with_menu=sum(row["matched"] >= 9 for row in proper),
                sampler_caps=sum(row.get("sampler_cap", False) for row in stats),
                evaluated=len(proper), max_matched=max((row["matched"] for row in proper), default=0),
                trials=sum(row["tried"] for row in proper),
                matched_hist=dict(Counter(row["matched"] for row in proper)),
            )
        result["by_domain"] = by_domain
        if status == "complete":
            result.update(input=pin(file("input", ticket)), answer=pin(file("answer", ticket)))
        return result

    phase("prepare", None, enroll)


if __name__ == "__main__":
    prepare()
