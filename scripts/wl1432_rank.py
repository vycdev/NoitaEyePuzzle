"""Finish time-capped rank diagnostics without changing the frozen panel."""
import math

from ro1421_build import replace
import wl1432_run as run

CAP = 1200
NAME = "RANK_SUPPLEMENT"


def compile_rank():
    shared = run.ROOT / "scripts/wf1431_search.h"
    code = replace(shared.read_text(), "const vector<int>* truth,Visit& visit){",
                   "const vector<int>* truth,Visit& visit,const vector<unsigned char>* allowed=nullptr){")
    code = replace(code, " if(word>=0){", " if(word>=0&&(!allowed||((*allowed)[node]&2))){")
    code = replace(code, "  if(!next||(truth&&(*truth)[offset]!=x))continue;",
                   "  if(!next||(truth&&(*truth)[offset]!=x)||(allowed&&!((*allowed)[next]&1)))continue;")
    code = replace(code, "wf_walk_words(body,next,previous,mass,letters,truth,visit);",
                   "wf_walk_words(body,next,previous,mass,letters,truth,visit,allowed);")
    header = run.WORK / "wl1432_rank_shared.h"
    header.write_text(code)
    source = run.WORK / "wl1432_rank.cpp"
    adapted = replace(run.SRC.read_text(), '#include "wf1431_search.h"', '#include "wl1432_rank_shared.h"')
    adapted = replace(adapted, '#include "wl1432_search.h"',
                      '#include "wl1432_search.h"\n#include "wl1432_rank.h"')
    adapted = replace(adapted, "if(s.wl_lazy&&!s.wf_rank)s.wl_walk();else s.wf_walk();",
                      "if(!s.wf_rank)throw runtime_error(\"diagnostic requires --wf-rank\");s.wl_count_ranks();")
    source.write_text(adapted)
    binary = run.WORK / "wl1432_rank"
    run.launch([("build_rank", ["clang++", *run.WATCH.FLAGS, source, "-lcompression", "-o", binary], 120)],
               strict=True)
    return binary, [run.pin(path) for path in (shared, header, source, binary,
             run.ROOT / "scripts/wl1432_rank.h", run.ROOT / "scripts/wl1432_rank.py")]


def read_ranks(path):
    if not path.is_file():
        return []
    return [tuple(map(int, row.split())) for row in path.read_text().splitlines()]


def supplement():
    run.initialize()
    stage = run.load(run.OUT / "STAGE2.json")
    missing = [case for case in run.CASES if not stage["ranks"][case]["complete"]]
    if not missing:
        return
    assert run.load(run.OUT / "STAGE3.json")["grades"]
    rule = run.verified()
    batch_count = (len(missing)+1)//2
    run.before(NAME+"_START", batch_count*(CAP+12)+140)
    binary, code = compile_rank()
    verified = {}
    for start in range(0, len(missing), 2):
        pair = missing[start:start+2]
        commands = []
        for case in pair:
            tag = f"rank_filter_{case}"
            base = run.search(tag, case, CAP, True, "--wf-rank", run.numeric_answer(case))
            argv = [binary, *base[1][1:]]
            commands.append((tag, argv, base[2]))
        run.launch(commands)
        for case in pair:
            tag = f"rank_filter_{case}"
            path = run.result(tag)
            old = read_ranks(run.result(f"rank_{case}"))
            data = read_ranks(path)
            before = read_ranks(run.result(f"reach_{case}"))
            receipt = run.OUT / f"CHILD_{tag}.json"
            child = run.load(receipt) if receipt.is_file() else {}
            assert [r[:4] for r in before[:len(data)]] == [r[:4] for r in data]
            overlap = min(len(old), len(data))
            assert [r[:5] for r in old[:overlap]] == data[:overlap]
            complete = child.get("returncode") == 0
            total = sum(math.log2(r[4]) for r in data)
            if complete:
                assert len(data) == len(before)
            verified[case] = dict(stage["ranks"][case], complete=complete,
                                  word_bits=total if complete else None, partial_bits=total,
                                  choices=len(data), word_choices=sum(r[3] for r in data),
                                  original_choices=len(old), matched_prefix_ranks=overlap,
                                  output=run.pin(path) if path.is_file() else None)
        run.checkpoint(NAME+f"_BATCH_{start//2+1}", rank=verified)
    run.checkpoint(NAME, status="EXACT_FILTERED_RANKS", seconds_per_child=CAP,
                   implementation=code, method="Count only viable children strictly ahead of the planted "
                   "edge under the unchanged 1431 raw score and ties. Shared trie propagation removes "
                   "only subtrees with zero such candidates. Compare every overlapping original rank and "
                   "every reachable-path edge. This diagnostic ran after the frozen panel.",
                   stage2=run.pin(run.OUT / "STAGE2.json"), freeze=run.pin(run.FROZEN),
                   readability_floor=rule["readability_floor"], ranks=verified)


if __name__ == "__main__":
    supplement()
