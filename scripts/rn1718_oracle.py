"""Opened-only reset-name and move-row diagnosis."""
from scipy.optimize import linear_sum_assignment
import numpy as np

from ft1578_runtime import read, write
from nj1606_common import grade
from rn1718_names import evidence
from ss1686_moves import prefix_hits


def diagnose(packet_file, root_file, proposal_file, answer_file, output, prepared):
    packet, root, guess, ans = map(read, (packet_file, root_file, proposal_file, answer_file))
    n, a = packet["n"], packet["a"]
    direct = {}
    for name, q, rows in (
        ("baseline", guess["q"], guess["T"]),
        ("names", ans["q"], guess["T"]),
        ("rows", guess["q"], ans["T"]),
        ("both", ans["q"], ans["T"]),
    ):
        direct[name] = prefix_hits(packet, dict(q=q, T=rows))
    assert direct["both"] == 960
    assignment = {}
    for label, rows in (("v2_rows", guess["T"]), ("planted_rows", ans["T"])):
        counts, allowed = evidence(packet, root, rows)
        planted = counts[np.arange(n), ans["q"]]
        slots, labels = linear_sum_assignment(np.where(allowed, -counts, np.inf))
        optimum = int(counts[slots, labels].sum())
        ranks = []
        for slot, name in enumerate(ans["q"]):
            observed = allowed[slot]
            assert observed[name]
            votes = counts[slot]
            ranks.append(dict(slot=slot, planted_votes=int(planted[slot]),
                              v2_name_votes=int(votes[guess["q"][slot]]),
                              planted_rank=1+int(np.count_nonzero(observed & (votes > planted[slot]))),
                              tied_at_planted=int(np.count_nonzero(observed & (votes == planted[slot]))),
                              v2_name_correct=guess["q"][slot] == name))
        assignment[label] = dict(optimum_hits=optimum, planted_hits=int(planted.sum()),
                                 optimal_names_right=sum(int(x == y) for x, y in zip(labels, ans["q"])),
                                 slots=ranks)
    for label in ("names", "rows"):
        masks = root["root_domains"].copy()
        updated = guess.copy()
        if label == "names":
            offset, values = a*n, ans["q"]
            updated["q"] = values
        else:
            offset, values = 0, [(old+1) % n for row in ans["T"] for old in row]
            updated["T"] = ans["T"]
            updated["rankings"] = [
                [correct] + [row for row in menu if row != correct][:len(menu)-1]
                for correct, menu in zip(ans["T"], guess["rankings"], strict=True)
            ]
        for i, value in enumerate(values, offset):
            assert masks[i] & (1 << value)
            masks[i] = 1 << value
        updated["prefix_hits"] = direct[label]
        write(prepared / f"{label}.root.json", root | dict(root_domains=masks))
        write(prepared / f"{label}.proposal.json", updated)
    write(output, dict(direct_supplied=direct, evidence=assignment,
                       both_grade=grade(packet, ans, ans, "L1249")))
