"""Withhold F readers on the two opened English 1580 packets."""
from hashlib import sha256
from itertools import zip_longest
import sys

from cf1583_worker import prefix_packet
from ep1610_archive import HISTORY, OLD_REF, committed, old_packet
from ep1610_runtime import OUT, WORK, before, checkpoint, remaining, timed
from ep1610_run import CAPS, UNSAT
from ep1610_stages import check_freeze
from fm1577_common import ROOT, read, replay, write
from hr1604_grade import verify
from hr1604_run import choose
from hr1604_runtime import checked, pin

PLANTS = ("en0", "en1")


def make_packet(tag, layout, source, sites):
    packet = source | {"sites": sites}
    path = WORK / f"inputs/hidden-{tag}-{layout}.json"
    cut = path.with_suffix(".prefix.json")
    write(path, packet)
    write(cut, prefix_packet(packet))
    return path, cut


def physical_cert(tag, packet, key):
    assert replay(packet, key, "W4") == 9
    key_path = WORK / f"certificates/{tag}.json"
    write(key_path, key)
    return dict(certificate=pin(key_path), text_sha256=sha256(
        bytes(x for body in key["plaintext"] for x in body)).hexdigest())


def grade_hidden(packet, key, answer):
    verify(packet, answer["readers"], answer["plaintext"], answer["q"], answer["T"])
    verify(packet, key["readers"], key["plaintext"], key["q"], key["T"])
    residuals = [[b, t] for b, (left, right) in enumerate(zip(key["plaintext"], answer["plaintext"],
                                                            strict=True))
                 for t, (x, y) in enumerate(zip(left, right, strict=True)) if x != y]
    correct = 1027-len(residuals)
    return dict(passed=correct >= 1007, correct=correct, residuals=residuals,
                exact_messages=9, every_residual_certified=True)


def run_layout(mode, tag, full, cut, cap):
    run, data = timed(tag, cap, "ep1610_solve.py", mode, cut)
    trial = dict(timing=run, certificates=[])
    if run["status"] != "SAT":
        return trial
    packet = read(full)
    prior = WORK / f"certificates/{tag}-prefix-input.json"
    key = data["certificate"] | {"readers": packet["sites"]}
    assert replay(read(cut), key, "W4") == 9
    write(prior, dict(certificate=key))
    # First replay and, if needed, use the unchanged 1604 exact ending search.
    end_cap = min(900, int(remaining()-210))
    if end_cap < 5:
        trial["ending"] = dict(status="TIME_LIMIT")
        return trial
    run, data = timed(tag+"-end", end_cap, "hr1604_worker.py", "end", full, prior,
                      *("shuffle",) if "shuffle" in tag else ())
    trial["ending"] = run
    trial["certificates"] = [physical_cert(f"{tag}-{i}", packet, cert)
                             for i, cert in enumerate(data.get("certificates", []))]
    return trial


def stage4():
    check_freeze()
    stage3 = read(OUT / "STAGE3.json")
    passed = stage3["status"].startswith("ENPREFIX-READS-")
    if not passed or remaining() < 3000:
        checkpoint("STAGE4", status="NOT_TRIGGERED",
                   reason=("no passing remedy" if not passed
                           else "fewer than 50 awake minutes remained"))
        return
    before("STAGE4")
    _, mode = stage3["winner"]
    layouts = {row["id"]: row["readers"] for row in read(OLD_REF / "LAYOUTS.json")}
    assert len(layouts) == 82
    plants, cells = {}, {}
    for tag in PLANTS:
        base, shuffle, answer, _, proofs = old_packet(tag, 960, hidden=True)
        plants[tag] = str(answer)
        for suffix, packet in (("-shuffle", shuffle), ("", base)):
            cell = tag+suffix
            prior = HISTORY / f"ORDER_960-{cell}.json"
            order_pin = committed(prior, ROOT)
            order = read(prior)
            source = ROOT / order["packet"]["path"]
            checked(source, order["packet"])
            assert packet == read(source) and packet["sites"] is None
            cells[cell] = dict(source=order["packet"], prior_order=order_pin,
                               packets=proofs, survivors=order["survivor_order"],
                               refuter={}, trials=[])
    for cell in (tag+"-shuffle" for tag in PLANTS):
        info = cells[cell]
        packet = read(ROOT / info["source"]["path"])
        for layout, sites in sorted(layouts.items()):
            if remaining() < 260:
                checkpoint("STAGE4", status="TIME_LIMIT", mode=mode, cells=cells)
                return
            full, cut = make_packet(cell, layout, packet, sites)
            trial, _ = timed(f"hidden-refute-{cell}-{layout}", 50, "hr1604_worker.py", "root", cut)
            info["refuter"][layout] = trial["status"]
            if trial["status"] not in UNSAT:
                if remaining() < 450:
                    checkpoint("STAGE4", status="TIME_LIMIT", mode=mode, cells=cells)
                    return
                row = run_layout(mode, f"hidden-{cell}-{layout}", full, cut, 240)
                info["trials"].append(row | {"layout": layout})
                if row["certificates"]:
                    checkpoint("STAGE4", status="UNSOUND", mode=mode, cells=cells)
                    return
        info["silent"] = True
    candidates = {tag: tuple(cells[tag]["survivors"]) for tag in PLANTS}
    capped = {tag: [] for tag in PLANTS}
    closed = set()
    for sweep, planned in ((1, 240), (2, 900)):
        order = candidates if sweep == 1 else {tag: capped[tag][:3] for tag in PLANTS}
        for lay_tuple in zip_longest(*(order[tag] for tag in PLANTS)):
            for tag, layout in zip(PLANTS, lay_tuple, strict=True):
                if layout is None or tag in closed:
                    continue
                if remaining() < planned + 210:
                    closed.update(PLANTS)
                    break
                info = cells[tag]
                packet = read(ROOT / info["source"]["path"])
                full, cut = make_packet(tag, layout, packet, layouts[layout])
                row = run_layout(mode, f"hidden-{tag}-{layout}-p{sweep}", full, cut, planned)
                info["trials"].append(row | {"layout": layout})
                if sweep == 1 and row["timing"]["status"] in CAPS:
                    capped[tag].append(layout)
            checkpoint("STAGE4", status="RUNNING", mode=mode, cells=cells)
            if len(closed) == len(PLANTS):
                break
        if closed:
            break
    qualified = 2
    for tag, answer in plants.items():
        info = cells[tag]
        witnesses = [cert for trial in info["trials"] for cert in trial["certificates"]]
        if not witnesses:
            continue
        first = read(ROOT / witnesses[0]["certificate"]["path"])
        full = WORK / f"inputs/hidden-{tag}-score.json"
        # C1 reads only the ciphertext and prefix. Its language scores are
        # independent of which available reader layout is used for this view.
        write(full, read(ROOT / info["source"]["path"]) | {"sites": first["readers"]})
        selected, rule, rankings = choose(full, "en", witnesses)
        info.update(C1=rule, rankings=rankings, selected=selected)
        if selected:
            key = read(ROOT / selected["path"])
            packet_path = WORK / f"inputs/hidden-{tag}-picked.json"
            write(packet_path, read(full) | {"sites": key["readers"]})
            info["grade"] = grade_hidden(read(packet_path), key, read(answer))
            qualified += int(info["grade"]["passed"])
    checkpoint("STAGE4", status="TIME_LIMIT" if closed else "COMPLETE",
               mode=mode, qualified_with_carried_finnish=qualified, cells=cells)


if __name__ == "__main__":
    assert len(sys.argv) == 1
    stage4()
