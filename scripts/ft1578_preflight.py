"""Check formula counts, compact source, and known-key controls before search."""
from ft1578_runtime import (OUT, ROOT, SOURCE, WORK, Child, awake, checkpoint,
                            environment, interruptible, pin, stage_begin, verify, write)

EXPECTED_COUNTS = {"43-en": 5612333, "43-fi": 5275412}
TRANSPORT = "0e6efecb744eedd3b4a4317ac21a9acd51bc594b218374bcef85dfeaec0d2043"


def preflight():
    deadline = stage_begin(0, 1200)
    output = WORK / "pins"
    output.mkdir(exist_ok=True)
    inputs = SOURCE / "inputs"
    encoder = pin(ROOT / "scripts/ck1571_transport.py")
    controls = {}
    try:
        assert encoder["sha256"] == TRANSPORT, encoder
        for cards in (43, 57, 83):
            for lang in ("en", "fi"):
                name = f"{cards}-{lang}"
                packet, root = (inputs / f"{name}-full{end}" for end in (".json", ".root.json"))
                dest = output / f"{name}.json"
                args = ("keyed", "stock" if cards == 43 else "compact", packet, root,
                        SOURCE / "answers" / f"{name}.json", dest)
                cap = min(240, deadline - awake())
                if cap <= 0:
                    raise TimeoutError("Stage 0 awake deadline")
                child = Child("ft1578_worker.py", args, output / f"{name}.log", cap)
                timing = child.wait()
                from ft1578_runtime import read
                row = read(dest)
                controls[name] = dict(result=row, timing=timing)
                write(output / "checkpoint.json", controls)
                assert timing["returncode"] == 0 and not timing["watchdog"] and row["status"] == "SAT", controls[name]
                if name in EXPECTED_COUNTS:
                    assert row["cnf"]["clauses"] == EXPECTED_COUNTS[name], controls[name]
                print(name, row["cnf"]["clauses"], round(row["load_peak_rss_bytes"] / 2**30, 3),
                      "GiB load", flush=True)
    except BaseException as error:
        checkpoint("STAGE0", status="FAIL", reason=str(error), encoder=encoder, controls=controls)
        raise
    checkpoint("STAGE0", status="PASS", encoder=encoder, controls=controls)


if __name__ == "__main__":
    environment(WORK / "tmp")
    interruptible()
    preflight()
