"""Report-only checks that may load the already opened English practice key."""

from ft1578_runtime import read, write


def fixed_names(packet, truth_path, output):
    import numpy as np
    from unittest.mock import patch

    import he1699_engine as archive
    import wt1694_solver as smoother

    q = read(truth_path)["q"]
    old_loader = smoother.archived_functions

    def lock_bootstrap(file, names, scope):
        old_loader(file, names, scope)
        if "bootstrap" in names:
            boot = scope["bootstrap"]
            names_by_slot = np.eye(len(q))[q].T

            def fixed(p):
                _, metadata, _ = boot(p)
                return names_by_slot.copy(), metadata, names_by_slot.copy()

            scope["bootstrap"] = fixed

    with patch.object(smoother, "archived_functions", lock_bootstrap):
        archive.proposal(packet, output)
    assert read(output)["q"] == q
    archive.diagnostic(packet, output, truth_path, output.with_suffix(".ranks.json"))


def admit(packet, root, proposal_path, truth_path, old_search, old_ranks,
          output, invoked, cap, parent):
    import he1699_engine as archive

    proposal, truth = read(proposal_path), read(truth_path)
    result, ranks = read(old_search), read(old_ranks)["used_whole_message_ranks"]
    rows = [int(x) for x, rank in ranks.items()
            if (cut := result["cutoffs"].get(x)) is not None and rank > cut]
    assert len(rows) == 8
    for x in rows:
        row = proposal["rankings"][x]
        planted = truth["T"][x]
        if planted in row:
            row.remove(planted)
        row.insert(1, planted)
        del row[128:]
        assert row[0] == proposal["T"][x] and row[1] == planted
    edited = output.with_suffix(".proposal.json")
    write(edited, dict(proposal, injected_rows=rows, injected_rank=2))
    archive.core(packet, root, edited, output, invoked, cap, parent)
