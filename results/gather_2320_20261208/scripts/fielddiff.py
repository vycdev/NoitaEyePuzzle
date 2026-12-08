#!/usr/bin/env python3
"""Step 2320 audit: which pipe fields changed on which lines (HEAD vs worktree)."""
import subprocess, sys

ROOT = "/Users/vycdev/code/NoitaEyePuzzle"

def split(line):
    s = line.replace("\\|", "\x00")
    return [c.replace("\x00", "\\|") for c in s.split("|")]

def git_show(path, rev="HEAD"):
    return subprocess.run(["git", "-C", ROOT, "show", f"{rev}:{path}"],
                          capture_output=True, text=True, check=True).stdout.split("\n")

def main(path="notes/IDEAS.md", rev="HEAD"):
    old = git_show(path, rev)
    new = open(f"{ROOT}/{path}", encoding="utf-8").read().split("\n")
    print(f"{path}: old lines {len(old)} new lines {len(new)} (old = {rev})")
    # align by difflib on ids / bare lines
    import difflib
    sm = difflib.SequenceMatcher(None, old, new, autojunk=False)
    changed = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        print(f"{tag}: old[{i1+1}:{i2}] new[{j1+1}:{j2}]")
        if tag == "replace" and (i2 - i1) == (j2 - j1):
            for k in range(i2 - i1):
                a, b = split(old[i1+k]), split(new[j1+k])
                if len(a) != len(b):
                    print(f"  line {i1+k+1}: FIELD COUNT {len(a)} -> {len(b)}")
                    continue
                d = [n for n in range(len(a)) if a[n] != b[n]]
                print(f"  line {i1+k+1}: id={a[1].strip() if len(a)>1 else '?'} changed fields={d}")
                changed += 1
        else:
            for k in range(i2 - i1):
                print(f"  - {old[i1+k][:100]}")
            for k in range(j2 - j1):
                print(f"  + {new[j1+k][:100]}")
    print("replaced lines with a field diff:", changed)

main(*(sys.argv[1:] or []))
