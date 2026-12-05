"""Resume a W375 marginal proof after an independently checked prefix cover."""

from pathlib import Path
import json
import shutil
import struct
import subprocess
import sys

from campaign import (BULK, PRIOR, RESULTS, WORK, INT, PATH, SECONDS, WORD, WORDS, cpu, demand_inverse,
                      packet_replay, require, save, sha, utc, words)
import ctypes as C


PATCHES = (
    ('std::FILE* out, double seconds)',
     'std::FILE* out, double seconds, Word covered = 0, Word record_limit = 0)'),
    ('p(period), need(omit), all(all_labels(n)), proof(out),',
     'p(period), need(omit), all(all_labels(n)), proof(out), covered(covered), record_limit(record_limit),'),
    ('visit(0, 1, 0, 0, initial, Matching{})', 'visit(0, 1, 0, 0, initial, Matching{}, 0)'),
    ('const Matching& match) {\n        if (omitted', '''const Matching& match, Word begin) {
        const Word span = site_bit(p - length);
        if (begin + span <= covered) return 0;
        if (record_limit && stats.records >= record_limit) return -1;
        if (omitted'''),
    ('return save(length, ones, hall, length == p);',
     'return begin < covered ? -3 : save(length, ones, hall, length == p);'),
    ('omitted + 1, ones, reduced, known);', 'omitted + 1, ones, reduced, known, begin);'),
    ('ones | site_bit(length), graph, known);',
     'ones | site_bit(length), graph, known, begin + span / 2);'),
    ('std::FILE* proof;\n    std::clock_t deadline;',
     'std::FILE* proof;\n    Word covered;\n    Word record_limit;\n    std::clock_t deadline;'),
)


ENTRY = '''
extern "C" int extend_bank_proof(int period, int labels, int omissions, const std::uint64_t* ticks,
                                const char* path, double seconds, std::uint64_t covered,
                                std::uint64_t record_limit, std::uint64_t* stats) {
    if (!valid(period, labels, omissions, seconds) || covered > site_bit(period)) return -2;
    auto* out = std::fopen(path, covered ? "ab" : "wb");
    if (!out) return -2;
    Search search(period, labels, omissions, ticks, out, seconds, covered, record_limit);
    const int status = search.run();
    export_stats(stats, search.stats);
    return std::fclose(out) ? -2 : status;
}
'''


class ResumableCatalog:
    def __init__(self):
        source = (WORK / "W375/banks.cpp").read_text()
        for before, after in PATCHES:
            require(source.count(before) == 1, f"Archived bank source changed at {before}")
            source = source.replace(before, after)
        source = source.replace('#include "../W315/matching.hpp"',
                                '#include "../../scripts/work/W315/matching.hpp"')
        generated = BULK / "banks_resume.cpp"
        generated.write_text(source + ENTRY)
        library = generated.with_suffix(".dylib")
        subprocess.run(["c++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-Werror", "-dynamiclib",
                        str(generated), "-o", str(library)], check=True)
        self.lib = C.CDLL(str(library))
        self.lib.extend_bank_proof.argtypes = [INT, INT, INT, WORDS, PATH, SECONDS, WORD, WORD, WORDS]
        self.lib.enumerate_banks.argtypes = [INT, INT, INT, WORDS, PATH, SECONDS, WORDS]
        self.lib.replay_banks.argtypes = [INT, INT, INT, WORDS, PATH, PATH, INT, SECONDS, WORDS]

    def generate(self, ticks, period, cap, proof, seconds, *, boundary=0, record_limit=0, reference=False):
        counts = (WORD * 5)()
        args = period, len(ticks), period - cap, words(ticks, period), bytes(proof), seconds
        if reference:
            status = self.lib.enumerate_banks(*args, counts)
        else:
            if boundary:
                require(boundary == checked_boundary(proof, period), "Proof end changed before append")
            status = self.lib.extend_bank_proof(*args, boundary, record_limit, counts)
        require(status in (0, -1), f"Bank extension failed: {status}")
        return status, list(counts)

    def audit(self, ticks, period, cap, proof, bank, complete, seconds):
        counts = (WORD * 5)()
        status = self.lib.replay_banks(period, len(ticks), period - cap, words(ticks, period),
                                       bytes(proof), bytes(bank), int(complete), seconds, counts)
        return status, list(counts)


def checked_boundary(proof: Path, period: int):
    size = proof.stat().st_size
    require(size % 16 == 0, "Partial proof record")
    if not size:
        return 0
    with proof.open("rb") as handle:
        handle.seek(size - 16)
        prefix, _ = struct.unpack("=QQ", handle.read(16))
    length = prefix.bit_length() - 1
    require(0 <= length <= period, "Bank prefix out of range")
    ones = prefix ^ (1 << length)
    begin = sum(1 << (period - i - 1) for i in range(length) if ones >> i & 1)
    return begin + (1 << (period - length))


def qualify():
    t0, started = cpu(), utc()
    native = ResumableCatalog()
    ticks = {label: tuple(sorted({(label * 3 + j * 2) % 7 for j in range(1 + label % 4)}))
             for label in range(11)}
    directory = BULK / "marginal_checkpoint_toy"
    directory.mkdir(exist_ok=True)
    resumed_proof, old_proof = directory / "resumed.proof", directory / "archived.proof"
    resumed_banks, old_banks = directory / "resumed.banks", directory / "archived.banks"
    period, cap, seconds = 7, 4, 10
    code, initial = native.generate(ticks, period, cap, resumed_proof, seconds, record_limit=2)
    require(code == -1 and initial[1] == 2, "Marginal fixture did not stop at two records")
    audited, first_counts = native.audit(ticks, period, cap, resumed_proof, resumed_banks, False, seconds)
    require(audited == 0 and initial[1:] == first_counts[1:], "Partial marginal proof did not replay")
    boundary = checked_boundary(resumed_proof, period)
    partial_hash = sha(resumed_proof)
    corrupt = bytearray(resumed_proof.read_bytes())
    off = next(pos for pos in range(8, len(corrupt), 16) if struct.unpack_from("=Q", corrupt, pos)[0])
    struct.pack_into("=Q", corrupt, off, 1 << period)
    corrupt_proof = directory / "corrupt.proof"
    corrupt_proof.write_bytes(corrupt)
    invalid, _ = native.audit(ticks, period, cap, corrupt_proof, directory / "corrupt.banks", False, seconds)
    require(invalid == -4, "Independent replay accepted an out-of-range Hall subset")
    prefix, = struct.unpack_from("=Q", corrupt, off - 8)
    length = prefix.bit_length() - 1
    omitted = {site for site in range(length) if not prefix >> site & 1}
    nonempty = next(origin for origin in range(period)
                    if any(all((origin + tick) % period not in omitted for tick in residues)
                           for residues in ticks.values()))
    struct.pack_into("=Q", corrupt, off, 1 << nonempty)
    corrupt_proof.write_bytes(corrupt)
    false_cut, _ = native.audit(ticks, period, cap, corrupt_proof, directory / "corrupt.banks", False, seconds)
    require(false_cut == -4, "Independent replay accepted a legal subset with enough neighbors")
    code, last = native.generate(ticks, period, cap, resumed_proof, seconds, boundary=boundary)
    reference, reference_counts = native.generate(ticks, period, cap, old_proof, seconds, reference=True)
    audit, count = native.audit(ticks, period, cap, resumed_proof, resumed_banks, True, seconds)
    old_audit, old_count = native.audit(ticks, period, cap, old_proof, old_banks, True, seconds)
    require(code == reference == audit == old_audit == 0 and count == old_count and
            [a + b for a, b in zip(initial[1:], last[1:], strict=True)] == reference_counts[1:] == count[1:] and
            0 < boundary < 1 << period and sha(resumed_proof) == sha(old_proof) and
            sha(resumed_banks) == sha(old_banks), "Resumed marginal cover differs from uninterrupted proof")
    save(RESULTS / "marginal_checkpoint.json", {"start_utc": started, "end_utc": utc(),
         "cpu_seconds": cpu() - t0, "period": period, "cap": cap, "partial_records": initial[1],
         "certified_prefix_end": boundary, "coverage_counts": count, "partial_sha256": partial_hash,
         "proof_sha256": sha(resumed_proof), "banks_sha256": sha(resumed_banks), "out_of_range_hall_status": invalid,
         "nondeficient_hall_status": false_cut})
    print("Marginal checkpoint matched uninterrupted proof and rejected corrupt Hall record", flush=True)


def replay_euler4():
    started, t0 = utc(), cpu()
    records = 3_616_163
    expected_counts = [records, 2_234_205, 1_381_958, 1_381_958]
    expected_proof = "8021cb06115136356a234796247ba3d8c8175e260c54b204f979f4d2b32b512a"
    reference = BULK / "euler_4/p37_27.proof"
    calibration = BULK / "full_marginal_checkpoint"
    calibration.mkdir(exist_ok=True)
    original, resumed = calibration / "original.proof", calibration / "resumed.proof"
    original_banks, resumed_banks = calibration / "original.banks", calibration / "resumed.banks"
    old = json.loads(PRIOR.read_text())
    wires, _ = packet_replay(old)
    ticks, _, bad = demand_inverse(wires["euler_4"], "clock", 66, 83)
    require(not bad, "Euler 4 stationary demand conflict")
    native = ResumableCatalog()

    def allowance(cap):
        remaining = min(cap, 59.5 - (cpu() - t0))
        require(remaining > 0.1, "Full-size marginal checkpoint audit budget exhausted")
        return remaining

    if not original.exists():
        if reference.is_file() and reference.stat().st_size == 16 * records and sha(reference) == expected_proof:
            shutil.copyfile(reference, original)
        else:
            _, regenerated = native.generate(ticks, 37, 27, original, allowance(25), record_limit=records)
            require(regenerated[1:] == expected_counts, "Regenerated capped marginal reference differs")
    require(sha(original) == expected_proof, "Capped marginal reference pin differs")
    prefix_records = records // 2
    bytes_remaining = 16 * prefix_records
    with original.open("rb") as source, resumed.open("wb") as target:
        while bytes_remaining:
            block = source.read(min(bytes_remaining, 1 << 20))
            require(block, "Truncated original marginal proof")
            target.write(block)
            bytes_remaining -= len(block)
    initial_status, initial = native.audit(ticks, 37, 27, resumed, resumed_banks, False, allowance(8))
    require(initial_status == 0 and initial[1] == prefix_records, "Full-size partial prefix failed audit")
    boundary = checked_boundary(resumed, 37)
    _, continued = native.generate(ticks, 37, 27, resumed, allowance(35), boundary=boundary,
                                   record_limit=records - prefix_records)
    require(continued[1] == records - prefix_records, "Full-size partial continuation capped")
    x, full = native.audit(ticks, 37, 27, original, original_banks, False, allowance(8))
    y, rebuilt = native.audit(ticks, 37, 27, resumed, resumed_banks, False, allowance(8))
    proof_pin, bank_pin = sha(original), sha(original_banks)
    require(x == y == 0 and full == rebuilt and full[1:] == expected_counts and
            sha(resumed) == proof_pin and sha(resumed_banks) == bank_pin,
            "Full-size resumed marginal proof differs from the original capped prefix")
    save(RESULTS / "full_marginal_checkpoint.json", {"start_utc": started, "end_utc": utc(),
         "cpu_seconds": cpu() - t0, "ticket": "euler_4", "period": 37, "cap": 27,
         "verified_prefix_records": prefix_records, "verified_prefix_end": boundary,
         "resumed_records": continued[1], "final_records": full[1], "hall_records": full[2],
         "banks": full[3], "proof_sha256": proof_pin, "bank_sha256": bank_pin})
    for path in (resumed, resumed_banks, original_banks):
        path.unlink()
    print(f"Full-size marginal checkpoint reproduced {full[1]} checked records", flush=True)


def certify_open():
    start, t0 = utc(), cpu()
    run = json.loads((RESULTS / "classification.json").read_text())
    require(run.get("end_utc"), "Wait for the primary search to stop before checking open frontiers")
    prior = json.loads(PRIOR.read_text())
    wires, _ = packet_replay(prior)
    native = ResumableCatalog()
    output = BULK / "partial_audit.banks"
    frontiers = []
    deadline = t0 + min(119.5, 870 - run["cpu_seconds"]["audit"])
    require(deadline - cpu() > 0, "No remaining audit budget")
    for key, ticket in sorted(run["tickets"].items()):
        if ticket["status"] != "UNKNOWN":
            continue
        ticks, _, bad = demand_inverse(wires[key], "clock", 66, 83)
        require(not bad, "Capped ticket has a physical hold conflict")
        for width, detail in sorted(ticket["catalogs"].items()):
            if detail.get("checked") or detail.get("produced") or not detail.get("last_producer"):
                continue
            period, cap = map(int, width.split("/"))
            proof = BULK / key / f"p{period}_{cap}.proof"
            expected = detail["last_producer"]
            if not expected["proof_records"]:
                continue
            remain = deadline - cpu()
            row = {"key": key, "period": period, "cap": cap, "producer_records": expected["proof_records"],
                   "verified": False}
            frontiers.append(row)
            if remain <= 0.1:
                row["reason"] = "audit budget"
                continue
            require(proof.stat().st_size == 16 * expected["proof_records"], "Partial proof file changed")
            status, counts = native.audit(ticks, period, cap, proof, output, False, remain)
            if status == -1:
                row["reason"] = "replay cap"
                continue
            require(status == 0 and counts[1:] == [expected[name] for name in
                    ("proof_records", "hall_records", "banks", "explicit_leaves")], "Capped marginal proof differs")
            bank_bytes = output.stat().st_size
            require(bank_bytes == 24 * counts[3], "Capped bank replay size differs")
            row.update(verified=True, proof_sha256=sha(proof), proof_bytes=proof.stat().st_size,
                       raw_prefix_end=checked_boundary(proof, period), bank_sha256=sha(output),
                       bank_count=counts[3], hall_cuts=counts[2])
    if output.exists():
        output.unlink()
    save(RESULTS / "frontiers.json", {"start_utc": start, "end_utc": utc(), "audit_cpu": cpu() - t0,
         "classification_sha256": sha(RESULTS / "classification.json"), "frontiers": frontiers})
    print(f"Certified {sum(row['verified'] for row in frontiers)} of {len(frontiers)} open marginal prefixes", flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["replay-euler4"]:
        replay_euler4()
    elif sys.argv[1:] == ["certify-open"]:
        certify_open()
    elif not sys.argv[1:]:
        qualify()
    else:
        raise SystemExit("usage: catalog_resume.py [replay-euler4|certify-open]")
