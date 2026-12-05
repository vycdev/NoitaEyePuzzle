"""Verify exactly three Korean carrier paths across the pinned commit ancestry."""

import json
import re
from time import perf_counter

from follow_up import INTERMEDIATES
from sources import COMMIT, INPUT, OUTPUT, SEQ_BLOB, file_pin, matching_git_blob


FILES = {
    name: INTERMEDIATES[name] for name in ("eyes.json", "tri.json")
}
FILES["seq.json"] = ("noita/data/seq.json", SEQ_BLOB)
CAP = 16


def read(name, pins):
    path = INPUT / name
    pins[name] = file_pin(path)
    return json.loads(path.read_bytes())


def main():
    started = perf_counter()
    pins = {}
    source_commits = read("korean-commits.json", pins)
    assert 0 < len(source_commits) <= CAP
    assert source_commits[0]["sha"] == COMMIT
    chain = []
    for offset, commit in enumerate(source_commits):
        parents = [parent["sha"] for parent in commit["parents"]]
        if offset + 1 < len(source_commits):
            assert parents == [source_commits[offset + 1]["sha"]]
        else:
            assert parents == []
        tree_id = commit["commit"]["tree"]["sha"]
        assert re.fullmatch(r"[a-f0-9]{40}", tree_id)
        tree = read(f"tree-{tree_id}.json", pins)
        assert tree["sha"] == tree_id and tree["truncated"] is False
        names = {path for path, _ in FILES.values()}
        selected = {entry["path"]: entry["sha"] for entry in tree["tree"]
                    if entry["path"] in names and entry["type"] == "blob"}
        chain.append({
            "commit": commit["sha"], "tree": tree_id,
            "committer_utc": commit["commit"]["committer"]["date"],
            "parents": parents, "target_blobs": selected,
        })

    checks = {}
    for name, (path, pinned) in FILES.items():
        matching_git_blob(INPUT / name, pinned)
        assert chain[0]["target_blobs"][path] == pinned
        history_file = read("history-" + name, pins)
        path_commits = [entry["sha"] for entry in history_file]
        ancestor_commits = []
        previous = None
        for commit in reversed(chain):
            blob = commit["target_blobs"].get(path)
            if blob != previous:
                ancestor_commits.append(commit["commit"])
            previous = blob
        assert ancestor_commits[::-1] == path_commits
        actual_blobs = {commit["target_blobs"][path] for commit in chain
                        if path in commit["target_blobs"]}
        earliest = next(commit for commit in reversed(chain) if path in commit["target_blobs"])
        checks[path] = {
            "earliest_commit": earliest["commit"], "earliest_utc": earliest["committer_utc"],
            "revisions_present": sum(path in commit["target_blobs"] for commit in chain),
            "distinct_git_blobs": sorted(actual_blobs), "path_history": path_commits,
            "identical_to_pinned": actual_blobs == {pinned},
        }

    receipt = {"commit_cap": CAP, "checked_commits": chain, "target_paths": checks,
               "inputs": pins, "seconds": perf_counter() - started}
    (OUTPUT / "history.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(checks, indent=2))


if __name__ == "__main__":
    main()
