"""Build the answer-free decision observer from the adapter pinned by step 1460."""
from shutil import which

from fs1467_run import ADAPTER, OUT, ROOT, WORK, guard, load, pin, verify_pin


def instrument(source):
    def edit(old, new):
        nonlocal source
        if source.count(old) != 1:
            raise ValueError(f"Expected exactly one adapter anchor: {old}")
        source = source.replace(old, new)

    edit('#include "nc1393_fast.h"', '#include "nc1393_fast.h"\n#include "fs1467_trace.h"')
    edit("struct Solver{", "struct Solver{\n FrontierTrace observer;")
    for anchor, part in (
        ("bool legalfilter(int p){", "RowSupport"),
        ("bool composition(int b,bool bi,int f,bool fi,int c,bool ci){", "Composition"),
        ("bool propagate(){", "Propagation"),
        ("Partial partial(){", "Reader"),
        ("double Sletter(const vector<int>& body,int x){", "Score"),
        ("double old_unknown(const vector<vector<int>>& text){", "Score"),
    ):
        edit(anchor, f"{anchor}\n  FrontierTrace::Scope profile(observer, FrontierTrace::{part});")
    edit("  MatchingSupport matching(domains,n);",
         "  FrontierTrace::Scope profile(observer, FrontierTrace::Matching);\n  MatchingSupport matching(domains,n);")
    edit("  Eval e=evaluate(k,true);",
         "  Eval e;\n  { FrontierTrace::Scope profile(observer, FrontierTrace::Reader); e=evaluate(k,true); }")
    edit("  auto enqueue=[&](int depth,int subtree){\n   Partial p=partial();if(p.bad){++invalid_suffixes;return;}",
         """  auto enqueue=[&](int depth,int subtree,FrontierTrace::Offer& event){
   Partial p=partial();if(p.bad){++invalid_suffixes;event.serial=FrontierTrace::SuffixReject;return;}
""".rstrip())
    edit("   frontier.insert(std::move(st));\n   if(frontier_cap",
         """   event.serial=st->serial;event.decided=st->decided;event.priority=st->priority;
   frontier.insert(std::move(st));
   if(frontier_cap""")
    edit("if((*frontier.begin())->truth)truth_pruned=", "event.evicted=(*frontier.begin())->serial;if((*frontier.begin())->truth)truth_pruned=")
    edit("  enqueue(0,-1);", "  FrontierTrace::Offer root_offer;\n  enqueue(0,-1,root_offer);\n  observer.root(root_offer,elapsed());")
    edit("d=std::move(st->domains);int depth=st->depth;current_true=st->truth;",
         """d=std::move(st->domains);int depth=st->depth;current_true=st->truth;
   FrontierTrace::Expansion event(observer,st->serial,depth,observer.stream.is_open()?elapsed():0);""")
    edit("    Partial p=partial();if(p.bad){++invalid_suffixes;continue;}bv=p.need;",
         "    Partial p=partial();if(p.bad){++invalid_suffixes;event.terminal=-1;continue;}bv=p.need;")
    edit("     if(seen_text.count(packed(p.text))){++partial_text_revisits;continue;}",
         "     event.terminal=1;\n     if(seen_text.count(packed(p.text))){++partial_text_revisits;continue;}")
    edit("   int legalchildren=0,rowcount=tracker", "   event.variable=bv;event.pivot=y;\n   int legalchildren=0,rowcount=tracker")
    branch = "enqueue(depth+1,depth==0?int(subtree_expanded.size()):st->subtree);"
    edit(branch + "if(depth==0)subtree_expanded.push_back(0);}else{++fails;activity[bp]+=1.0;}undo(mark);}",
         "FrontierTrace::Offer unused;" + branch[:-2] + ",unused);if(depth==0)subtree_expanded.push_back(0);}else{++fails;activity[bp]+=1.0;}undo(mark);}")
    edit(branch + "if(depth==0)subtree_expanded.push_back(0);}else{++fails;if(bp<a)activity[bp]+=1.0;}",
         branch[:-2] + ",event.children[arm]);if(depth==0)subtree_expanded.push_back(0);}else{event.children[arm].serial=FrontierTrace::Contradiction;++fails;if(bp<a)activity[bp]+=1.0;}")
    edit('else if(arg=="--reader-layout"', 'else if(arg=="--decision-trace")s.observer.open(s.out+".decisions.txt");else if(arg=="--reader-layout"')
    return source


def compile_cpp(source, binary, directory, *options):
    compiler = which("clang++")
    if compiler is None:
        raise RuntimeError("clang++ is unavailable")
    child = guard.child([compiler, "-O3", "-std=c++17", "-Wno-deprecated-declarations",
                         "-I", ROOT / "scripts", *options, source, "-o", binary],
                        directory, 85)
    if child["returncode"] != 0:
        raise RuntimeError((directory / "log").read_text())
    return dict(source=pin(source), binary=pin(binary), child=child)


def adapter_source():
    source = ADAPTER.with_suffix(".cpp")
    expected = next(row for row in load(OUT / "PINS.json")["files"]
                    if row["path"] == str(source.relative_to(ROOT)))
    verify_pin(expected)
    return source


def build_observer():
    directory = WORK / "build"
    directory.mkdir(exist_ok=True)
    source, binary = directory / "observer.cpp", directory / "observer"
    source.write_text(instrument(adapter_source().read_text()))
    return binary, compile_cpp(source, binary, directory / "observer_build")
