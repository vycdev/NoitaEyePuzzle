"""Replay historical branch choices with a diagnostic-only planted-key observer."""
from collections import Counter
from itertools import islice
from pathlib import Path

import mb1405_run as run


def diagnostic_source():
    source = Path("scripts/mv1401_decode.cpp").read_text()

    def replace(old, new):
        nonlocal source
        assert source.count(old) == 1, old
        source = source.replace(old, new)

    replace(" vector<int> truthvals,knownfreq;", """ ofstream diagnostics;
 long long child_ns[5]{}, phases[5]{};
 uint64_t deep_nodes=0, deep_ops=0;
 bool measure=false, left_path=false;
 static long long tick(){return clock_gettime_nsec_np(CLOCK_UPTIME_RAW);}
 struct Phase{
  long long* total;long long start;
  explicit Phase(long long* out):total(out),start(out?tick():0){}
  ~Phase(){if(total)*total+=tick()-start;}
 };
 void snapshot(const char* event,int depth,int letter,int cell,int rank,int tdepth,int choice=-1){
  diagnostics<<"{\\"event\\":\\""<<event<<"\\",\\"node\\":"<<expanded<<",\\"depth\\":"<<depth
   <<",\\"letter\\":"<<letter<<",\\"cell\\":"<<cell<<",\\"truth_rank\\":"<<rank
   <<",\\"truth_depth\\":"<<tdepth<<",\\"selected_arc\\":"<<choice<<",\\"rows\\":[";
  for(int i=0;i<a;++i){if(i)diagnostics<<',';diagnostics<<legalcount(i);}
  diagnostics<<"]}\\n";
 }
 vector<int> truthvals,knownfreq;""")
    replace("bool legalfilter(int p){", "bool legalfilter(int p){Phase phase(measure?&phases[0]:nullptr);")
    replace("bool perm(int p){", "bool perm(int p){")
    replace("  if(p<a)return legalfilter(p);", "  if(p<a)return legalfilter(p);Phase phase(measure?&phases[1]:nullptr);")
    replace("bool composition(int b,bool bi,int f,bool fi,int c,bool ci){",
            "bool composition(int b,bool bi,int f,bool fi,int c,bool ci){Phase phase(measure?&phases[2]:nullptr);")
    replace("void undo(size_t t){", "void undo(size_t t){Phase phase(measure?&phases[3]:nullptr);")
    replace("  auto enqueue=[&](int depth){", "  auto enqueue=[&](int depth){Phase phase(measure?&phases[4]:nullptr);")
    replace("  enqueue(0);\n  while", '  diagnostics.open(out+".diagnostics.jsonl");\n  enqueue(0);\n  while')
    replace("   int legalchildren=0,rowcount=tracker&&bp<a?legalcount(bp):-1;", """   int legalchildren=0,rowcount=-1;  // Keep the sealed untracked search's cache behavior.
   if(expanded==1)snapshot("root",depth,bp,br,truthrank,truthdepth,y);
   if(!st->truth&&!left_path){
    left_path=true;snapshot("first_off_path",depth,bp,br,truthrank,truthdepth,y);
   }
   if(st->truth&&expanded<50)snapshot("planted",depth,bp,br,truthrank,truthdepth,y);
   measure=depth>=64;
   if(measure)++deep_nodes;
   Phase children(measure?&child_ns[0]:nullptr);
   uint64_t before=propops;""")
    replace("   expansions.precision(17);expansions<<", """   if(measure)deep_ops+=propops-before;
   measure=false;
   expansions.precision(17);expansions<<""")
    replace('}}output();\n }\n bool supply_names', """}}output();
  diagnostics<<"{\\"event\\":\\"profile\\",\\"depth_floor\\":64,\\"nodes\\":"<<deep_nodes
     <<",\\"propagator_operations\\":"<<deep_ops<<",\\"children_ns\\":"<<child_ns[0]<<",\\"phases_ns\\":[";
  for(int j=0;j<5;++j){if(j)diagnostics<<',';diagnostics<<phases[j];}
  diagnostics<<"]}\\n";
 }
 bool supply_names""")
    target = run.WORK / "mv1401_diagnostic.cpp"
    target.write_text(source)
    return target


def branches(path):
    yield from run.read_jsonl(path)


def stage1():
    deadline = run.begin(1)
    source = diagnostic_source()
    binary = run.WORK / "diagnostic"
    run.run("diagnostic_build", ["clang++", *run.FLAGS, source, "-o", binary], 60, deadline)
    diagnostic = {}
    for tag in run.TRACE_CASES:
        lang = tag[:2]
        _, keyfile = run.packet_for(lang, 100)
        key = keyfile["key"]
        tracker = run.WORK / "inputs" / f"diagnostic_{lang}.key"
        tracker.write_text("\n".join(" ".join(map(str, row)) for row in (key["q"], *key["T"])) + "\n")
        current = f"trace_{lang}"
        inp = run.duplicate(run.old_input(tag), current, 280, limit=1100, tracker=tracker.resolve())
        path, result, usage = run.native(current, binary, inp, 280, deadline)
        ref = run.suffix(Path(run.seal(tag)["files"][1]["path"]), ".expansions.jsonl")
        actual = list(branches(run.suffix(path, ".expansions.jsonl")))
        ignore = {"truth", "truth_rank", "truth_depth", "truth_decided", "truth_priority"}
        for new, historical in zip(actual, islice(branches(ref), len(actual)), strict=True):
            assert {k: v for k, v in new.items() if k not in ignore} == {
                k: v for k, v in historical.items() if k not in ignore}, (new, historical)
        logs = list(branches(run.suffix(path, ".diagnostics.jsonl")))
        base = run.seal(tag)["native"]
        nodes = [item for item in actual if item["truth"]]
        first_wrong = next(row for row in logs if row["event"] == "first_off_path")
        root_rows = next(row["rows"] for row in logs if row["event"] == "root")
        assert root_rows == run.seal(tag)["root"]["rows"]
        parent = next(row for row in logs if row["event"] in ("root", "planted")
                      and row["node"] == first_wrong["node"] - 1)
        profile = next(row for row in logs if row["event"] == "profile")
        assert profile["nodes"] > 0
        diagnostic[lang] = dict(
            historical_case=tag, historical_nodes=base["nodes"], historical_depth=base["maximum_depth"],
            historical_beam_pruned=base["beam_pruned"], replay_record_count=len(actual),
            first_off_path=first_wrong, parent=parent, root_rows=root_rows,
            root_open={glyph: count for glyph, count in zip("abcdefghijklmnopqrstuvwxyz ", root_rows) if count > 1},
            off_path_open={glyph: count for glyph, count in zip("abcdefghijklmnopqrstuvwxyz ", first_wrong["rows"])
                           if count > 1},
            replay_planted_expansions=len(nodes), replay_deepest_planted=max(row["depth"] for row in nodes),
            replay_maximum_depth=result["maximum_depth"], arm_counts=dict(Counter(str(row["children"]) for row in actual)),
            deep_profile=dict(profile, phases=list(zip(("move_domains", "permutation_matching", "composition",
                                                       "undo", "enqueue_and_observe"), profile["phases_ns"]))),
            usage=usage)
    run.checkpoint("TRACE", status="PASS", languages=diagnostic, diagnostic_build=run.pin(binary),
                   scope="First departure from decision-identical replay of each sealed 1800-second run. Timing is from replay nodes at depth 64 or greater.")
    run.checkpoint("STAGE1", status="TRACE_COMPLETE")


if __name__ == "__main__":
    stage1()
