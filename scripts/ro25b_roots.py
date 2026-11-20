"""Export the same prefix root domains with an explicit reader vector."""
from lf1458_refute import format_rows
from ro25_inputs import ROOT_EXPORT, clamped, solver_data
from ro25b_refute import prefix_case, verdict
from ro25b_runtime import Job, pin, read, write
from sc1409_replay_io import native_input

ROOT_CAP = 90


def prepare(case, layout, folder, deadline=None):
    case = clamped(case, layout)
    folder.mkdir(parents=True, exist_ok=False)
    packet, native, readers, root = (folder / name for name in
                                    ("packet.json", "prefix.txt", "readers.txt", "root.json"))
    write(packet, solver_data(case))
    prefix = prefix_case(case)
    native_input(prefix, native, ROOT_CAP)
    readers.write_text(format_rows([case.readers]))
    argv = [ROOT_EXPORT, native, root, "root", readers]
    timing = yield Job(folder / "root-worker", ROOT_CAP, lambda _: argv, deadline)
    state = verdict(root, timing)
    records = dict(packet=pin(packet), root_input=pin(native), readers=pin(readers),
                   root=pin(root) if root.exists() else None, root_state=state, root_timing=timing)
    if state == "ROOT_COMPLETE":
        nodes = {tuple(crib[:i]) for crib in prefix.crib for i in range(len(crib))}
        masks = read(root)["root_domains"]
        assert len(masks) == (len(nodes) + case.a) * case.n
        assert all(0 < mask < 1 << case.n for mask in masks)
    return records
