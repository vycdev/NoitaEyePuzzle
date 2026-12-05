"""Repeat the conditional-ablation protocol in Finnish and test English transport."""

from argparse import ArgumentParser
import re
from string import ascii_lowercase
from time import process_time
import unicodedata

import numpy as np

from bench import BULK, RESULTS, load, save, sha, utc
from conditional import ARMS, FINNISH, distributions, finish, fit_packet, grade_arm, run_phases
from conditional_audit import decisions, held_audit, replay, score_audit

ALPHABET = "".join(c for c in ascii_lowercase if c not in "qwx") + "äöå "
FIN = "finnish"
XFER = "finnish_with_english"
END = "*** END OF THE PROJECT GUTENBERG EBOOK KALEVALA ***"


def finnish_runes():
    doc = FINNISH.read_text(encoding="utf-8").split(END, 1)[0]
    anchors = list(re.finditer(r"(?m)^[ \t]+[A-ZÄÖ][a-zäöå]+ runo[ \t]*$", doc))
    assert len(anchors) == 50 and len(ALPHABET) == 27
    next_at = [*(a.start() for a in anchors[1:]), len(doc)]
    normalized = []
    for a, end in zip(anchors, next_at, strict=True):
        text = unicodedata.normalize("NFC", doc[a.end():end]).lower()
        text = text.replace("'", "").replace("’", "")
        normalized.append(" ".join(re.sub(f"[^{ALPHABET.strip()}]+", " ", text).split()))
    return normalized


def finnish_replay():
    book = []
    ordinal = False
    assert len(ALPHABET) == len(set(ALPHABET)) == 27
    for row in FINNISH.read_text(encoding="utf-8").splitlines():
        if row == END:
            break
        parts = row.strip().split()
        heading = (row.startswith(" ") and len(parts) == 2 and parts[1] == "runo"
                   and parts[0].isalpha() and parts[0].istitle())
        if heading:
            ordinal = True
            book.append([])
        elif ordinal and row.strip():
            book[-1].append(row)
    normalized = []
    for section in book:
        letters = []
        for c in unicodedata.normalize("NFC", " ".join(section)).lower():
            if c in ("'", "’"):
                continue
            if c in ALPHABET and c != " ":
                letters.append(c)
            elif letters and letters[-1] != " ":
                letters.append(" ")
        normalized.append("".join(letters).strip())
    assert normalized == finnish_runes() and len(normalized) == 50
    return normalized


def transfer_select():
    start = utc()
    draw = load(RESULTS / f"{FIN}_draw.json")
    train_path = BULK / f"{FIN}_train.json"
    assert draw["train_sha256"] == sha(train_path)
    cal_path = RESULTS / "conditional_calibration.json"
    cal = distributions(load(cal_path))
    chosen = []
    for train in load(train_path):
        selected = fit_packet(train, cal)
        chosen.append(selected)
        print(XFER, "selected", train["index"], selected["status"], round(selected["cpu_seconds"], 3),
              flush=True)
    save(RESULTS / f"{XFER}_selection.json",
         {"utc_started": start, "utc_finished": utc(), "cal_sha256": sha(cal_path),
          "train_sha256": draw["train_sha256"], "selection": chosen})


def clean_pass(summary):
    sc = summary["order"]
    arm = sc["clean"]
    return (all(s["n"] == 24 for s in sc.values()) and arm["f1_difference"] >= .10
            and arm["lower_loss"] >= 18 and all(sc[a]["flags"] <= 2 for a in ("renamed", "shuffled")))


def transfer_grade():
    start = utc()
    draw = load(RESULTS / f"{FIN}_draw.json")
    hold_path = BULK / f"{FIN}_held.json"
    assert draw["hold_sha256"] == sha(hold_path)
    cal_path = RESULTS / "conditional_calibration.json"
    fit_path = RESULTS / f"{XFER}_selection.json"
    selected = load(fit_path)
    assert selected["cal_sha256"] == sha(cal_path) and selected["train_sha256"] == draw["train_sha256"]
    nll = -np.log(distributions(load(cal_path))["timing"])
    rows = []
    for fit, hold in zip(selected["selection"], load(hold_path), strict=True):
        assert fit["index"] == hold["index"]
        metrics = {arm: grade_arm(fit["picks"][arm], hold["bodies"][arm], hold["truth"][arm][5:], nll)
                   for arm in ARMS} if fit["status"] == "complete" else {}
        rows.append({"index": fit["index"], "status": fit["status"], "metrics": metrics})
    summary, passed = finish(rows)
    same_source = load(RESULTS / f"{FIN}_graded.json")
    clean = {"finnish_bank": clean_pass(same_source["summary"]), "english_bank": clean_pass(summary)}
    result = {"utc_started": start, "utc_finished": utc(), "selection_sha256": sha(fit_path),
              "rows": rows, "summary": summary, "threshold_met": passed, "clean_order_pass": clean}
    save(RESULTS / f"{XFER}_graded.json", result)
    print("slips", passed, "clean order", clean, flush=True)


def transfer_replay():
    start = utc()
    cpu = process_time()
    english = load(RESULTS / "conditional_calibration.json")
    prob = distributions(english)
    selected = load(RESULTS / f"{XFER}_selection.json")["selection"]
    graded = load(RESULTS / f"{XFER}_graded.json")
    training = load(BULK / f"{FIN}_train.json")
    held = load(BULK / f"{FIN}_held.json")
    checked = 0
    for fit, actual, train, hold in zip(selected, graded["rows"], training, held, strict=True):
        assert fit["index"] == actual["index"] == train["index"] == hold["index"]
        if fit["status"] != "complete":
            continue
        for arm in ARMS:
            predictions, _ = score_audit(train["bodies"][arm], fit["picks"][arm], prob)
            checked += held_audit(hold["bodies"][arm], hold["truth"][arm][5:], predictions,
                                  actual["metrics"][arm], prob["timing"])
    decisions(graded)
    for name, summary in (
        ("finnish_bank", load(RESULTS / f"{FIN}_graded.json")["summary"]),
        ("english_bank", graded["summary"]),
    ):
        arm = summary["order"]["clean"]
        flag = arm["f1_difference"] >= .10 and arm["lower_loss"] >= 18
        for data in summary["order"].values():
            flag &= data["n"] == 24
        for rival in ("renamed", "shuffled"):
            flag &= summary["order"][rival]["flags"] <= 2
        assert graded["clean_order_pass"][name] == flag
    save(RESULTS / f"{XFER}_replay.json", {"utc_started": start, "utc_finished": utc(),
                                          "checked_held_gaps": checked, "cpu_seconds": process_time() - cpu})
    print("English calibration replay on Finnish gaps", checked, flush=True)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=(
        "calibrate", "draw", "select", "grade", "replay",
        "transfer_select", "transfer_grade", "transfer_replay",
    ))
    args = parser.parse_args()
    action = args.phase
    if action == "replay":
        replay(FIN, finnish_replay(), ALPHABET, FINNISH, use_main=False)
    elif action == "transfer_select":
        transfer_select()
    elif action == "transfer_grade":
        transfer_grade()
    elif action == "transfer_replay":
        transfer_replay()
    else:
        run_phases(action, FIN, finnish_runes, ALPHABET, FINNISH, use_main=False)


if __name__ == "__main__":
    main()
