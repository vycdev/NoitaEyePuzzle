"""Build the v5 pool and port v6's first-eight ranking to the frozen 43-card menus."""
import numpy as np

from c57_1732_menu import Candidates, generate, recover_index, widths
from c57_1734_order import ordered
from l57_1729_coverage import handoff_ranking
import wt1694_solver as engine
from ft1578_runtime import pin, read, write
from c43_1735_runtime import ROWS, at
from ld1719_runtime import ASSETS


def archived(data, root, selected):
    proposal = read(at(selected["proposal"]))
    first = read(at(selected["first"]))
    assert first["rankings"] == proposal["rankings"]
    with np.load(at(first["soft"]), allow_pickle=False) as bank:
        soft = bank["moves"]
    adopted = [(x, weights) for x, weights in enumerate(soft)]
    if selected.get("handoff", {}).get("status") == "IMPROVED":
        raw = read(at(selected["original_proposal"]))
        engine.BINARY = ASSETS / "rank.dylib"
        ranking = engine.NativeRanking().rank
        visits = handoff_ranking(data, root, raw, proposal, soft, ranking, selected["handoff"])
        for x, (_, weights) in visits.items():
            adopted[x] = (x, weights)
    return proposal, first, soft, adopted


def build(packet_path, root_path, selection_path, destination, hidden_width=0):
    """Only packet, prefix-root and stored solver artifacts enter this worker."""
    data, root, selected = map(read, (packet_path, root_path, selection_path))
    assert data["n"] == 43 and data["a"] == 27
    proposal, first, soft, adopted = archived(data, root, selected)
    caps = widths(data)
    if hidden_width:
        from ss1686_moves import used_rows

        observed = used_rows(data)
        caps = [width if x == 0 or x in observed else hidden_width for x, width in enumerate(caps)]
    broad = generate(data, root, proposal, soft, ROWS, adopted, caps)
    revised, scored = ordered(data, root, proposal, broad)
    for row in scored:
        if row:
            row["scores"] = [[list(candidate), list(score)] for candidate, score in row["scores"].items()]
    broad_path = destination.with_suffix(".v5.json")
    write(broad_path, broad)
    output_proposal = destination.with_suffix(".ordered.json")
    output_first = destination.with_suffix(".first.json")
    write(output_proposal, proposal | dict(rankings=revised))
    write(output_first, first | dict(rankings=revised))
    write(destination.with_suffix(".scores.json"), scored)
    write(destination, dict(proposal=pin(output_proposal), first=pin(output_first),
                            broad=pin(broad_path), row_count=sum(map(len, revised)),
                            broad_rows=sum(map(len, broad)),
                            promoted=[0 if row is None else row["promoted"] for row in scored],
                            hidden_width=hidden_width))


def audit_depth(packet_path, root_path, selection_path, target_path, destination):
    """Report absolute root-legal ranks of explicitly supplied development rows."""
    data, root, selected, targets = map(read, (packet_path, root_path, selection_path, target_path))
    _, _, soft, adopted = archived(data, root, selected)
    candidates = Candidates(ROWS, data, root)
    result = {}
    for name, target in targets.items():
        x = int(name)
        options = candidates.rows(x)
        index = recover_index(target, options[:, :4], options[:, 4:])
        ranks = {}
        for label, probability in (("smoother", soft[x]), ("adopted", adopted[x][1])):
            scores = candidates.scores(probability, options)
            ranks[label] = 1 + int((scores > scores[index]).sum()) + int(
                (scores[:index] == scores[index]).sum())
        result[name] = ranks | dict(root_legal_rows=len(options))
    write(destination, result)


def forced(proposal, truth):
    """Put each used planted alternative second and preserve the incumbent and count."""
    menus = [list(menu) for menu in proposal["rankings"]]
    used = {x for body in truth["plaintext"] for x in body[:-1]}
    for x in used:
        target = truth["T"][x]
        choices = menus[x]
        if target in choices[:8]:
            continue
        assert len(choices) >= 2
        if target in choices:
            at_index = choices.index(target)
            choices[1], choices[at_index] = target, choices[1]
        else:
            menus[x] = [choices[0], target, *choices[1:-1]]
    assert all(truth["T"][x] in menus[x][:8] for x in used)
    return proposal | dict(rankings=menus)
