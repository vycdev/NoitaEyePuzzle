"""Run the opened development panel without giving planted keys to workers."""
from pathlib import Path
import sys

from ep1610_archive import EXTRA, PANEL, export
from ep1610_runtime import OUT, WORK, before, checkpoint, timed
from fm1577_common import ROOT, decrypt, read, replay, write
from hr1604_runtime import pin

CAPS = {"TIME_CAP", "MEMORY_CAP"}
UNSAT = {"UNSAT", "UNSAT_ROOT"}


def grade(row, raw, suffix="", packet_path=None):
    if raw.get("certificate") is None:
        return dict(legal=False, passed=False, reason="no prefix certificate")
    from cf1583_worker import prefix_packet
    from gp1581_grade import grade_plant

    label = row["label"]+suffix
    path = packet_path or ROOT / row["inputs"][label]["full"]["path"]
    packet = read(path)
    prefix = prefix_packet(packet)
    key = raw["certificate"]
    assert replay(prefix, key, "W4") == 9
    plaintext = decrypt(packet["ciphertext"], key["q"], key["T"], packet["sites"])
    if plaintext is None:
        return dict(legal=False, passed=False, reason="prefix key has no legal forward ending")
    key = key | {"plaintext": plaintext, "sites": packet["sites"]}
    assert replay(packet, key, "W4") == 9
    cert_path = WORK / f"certificates/{raw['run_tag']}.json"
    write(cert_path, key)
    if suffix:
        return dict(legal=True, passed=False, reason="shuffle certificate", certificate=pin(cert_path))
    answer = read(row["answer"])
    if "sites" not in answer:
        answer["sites"] = answer["readers"]
    marked = packet | dict(kind="plant", reader_condition=row["condition"],
                           known_letter_masks={str(row["known"]): row["cuts"]})
    verdict = grade_plant(marked, answer, key, plaintext, row["known"])
    return verdict | {"legal": True, "certificate": pin(cert_path)}


def run_baseline():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    before("STAGE1")
    rows = []
    for label in (*PANEL, *EXTRA):
        if label in EXTRA:
            original_caps = sum(r["baseline"]["status"] in CAPS and "-en" in r["label"]
                                for r in rows[:len(PANEL)])
            if original_caps >= 2 or (label == EXTRA[0] and not all(r["baseline"]["status"] !=
                                                                    "DEADLINE_NOT_LAUNCHED" for r in rows)):
                break
        row = export(label)
        prefix = ROOT / row["inputs"][label]["prefix"]["path"]
        tag = f"baseline-{label}"
        result, raw = timed(tag, 900, "lg1603_prefix.py", prefix)
        rows.append(row | dict(baseline=result, grade=grade(row, raw | dict(run_tag=tag))))
        checkpoint("BASELINE", status="RUNNING", rows=rows)
    checkpoint("BASELINE", status="COMPLETE", rows=rows)


if __name__ == "__main__":
    if sys.argv[1:] == ["baseline"]:
        run_baseline()
    else:
        raise SystemExit("Use baseline.")
