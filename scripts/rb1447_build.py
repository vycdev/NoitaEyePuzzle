"""Materialize the bounded search from the exact 1393 source and new R2 helpers."""
from lb1394_common import ROOT
from rb1447_run import BASE, WORK


def replace(source, before, after):
    if source.count(before) != 1:
        raise ValueError(f"Native source drift at {before[:100]!r}")
    return source.replace(before, after)


def materialize():
    source = (BASE / "fast.cpp").read_text()
    edits = [
        ("struct Solver{", '''#include "rb1447_bound.h"
struct Solver{
 R2Bounds r2;
 bool r2_toy=false;'''),
        ("  observation_summary();", "  observation_summary();\n  r2.output(out);"),
        ("bool truth=false;int subtree=-1;};",
         "bool truth=false;uint8_t real_cut=0, shuffled_cut=0;int subtree=-1;};"),
        ("  auto enqueue=[&](int depth,int subtree){",
         '''  const size_t frozen_state_bytes = (d.size()*sizeof(Mask)) + 56 + 128;
  if (estimated_state_bytes != frozen_state_bytes) throw runtime_error("R2 state width changed");
  uint8_t parent_real=0, parent_shuffle=0;
  auto enqueue=[&](int depth,int subtree){'''),
        ("   scored_enqueues+=p.decided>0;", '''   uint8_t real=0, shuffled=0;
   if (r2.mode == R2Bounds::Prune) {
    if (r2.upper(*this,p.text)[0] < r2.floor) {
     ++r2.pruned;
     r2.planted_pruned += truthcompatible();
     return;
    }
   } else if (r2.mode == R2Bounds::Shadow) {
    bool check_real=r2_toy || !parent_real, check_shuffle=r2_toy || !parent_shuffle;
    auto bound = (check_real || check_shuffle)
      ? r2.upper(*this, p.text, check_real, check_shuffle) : std::array<double,2>{};
    real = parent_real ? 2 : (bound[0] < r2.floor);
    shuffled = parent_shuffle ? 2 : (bound[1] < r2.floor);
    r2.log << "e\\t" << enqueued << '\\t' << depth << '\\t' << p.decided << '\\t'
           << (check_real ? bound[0] : 0) << '\\t' << (check_shuffle ? bound[1] : 0) << '\\t'
           << int(real) << '\\t' << int(shuffled) << '\\t' << truthcompatible() << '\\n';
    if (r2_toy) {
     if (!r2.toy.is_open()) r2.toy.open(out + ".rb-domains.tsv");
     r2.toy << enqueued;
     for (Mask x : d) r2.toy << '\\t' << x;
     r2.toy << '\\n';
    }
   }
   scored_enqueues+=p.decided>0;'''),
        ("   st->truth=truthcompatible();st->subtree=subtree;",
         '''   st->truth=truthcompatible();st->subtree=subtree;
   st->real_cut=real;st->shuffled_cut=shuffled;'''),
        ("   int bv=prefix_choice();\n   if(bv<0){", '''   parent_real=st->real_cut;parent_shuffle=st->shuffled_cut;
   if (r2.mode == R2Bounds::Shadow)
    r2.log << "x\\t" << expanded << '\\t' << st->serial << '\\n';
   int bv=prefix_choice();
   if(bv<0){'''),
        (" void run(){", '#include "rb1447_probe.h"\n void run(){'),
        ("   trail.clear();if(use_dfs)", '''   trail.clear();
   if (r2.mode == R2Bounds::Probe) { r2_probe(); output(); return; }
   if(use_dfs)'''),
        ('loadtracker(trackpath);\n  if(!ok)', '''loadtracker(trackpath);
  if (r2.mode != R2Bounds::Off && (use_dfs || fair || rowcomplete))
   throw runtime_error("R2 uses the frozen binary best-first search");
  r2.init(*this);
  if(!ok)'''),
        ('else if(arg=="--retain-all")s.retainall=true;else return 2;',
         '''else if(arg=="--retain-all")s.retainall=true;
  else if(arg=="--r2-prune")s.r2.mode=R2Bounds::Prune;
  else if(arg=="--r2-shadow")s.r2.mode=R2Bounds::Shadow;
  else if(arg=="--r2-probe")s.r2.mode=R2Bounds::Probe;
  else if(arg=="--r2-toy")s.r2_toy=true;
  else if(arg=="--r2-permutation"&&j+1<argc)s.r2.permutation_path=argv[++j];
  else return 2;'''),
    ]
    for before, after in edits:
        source = replace(source, before, after)
    target = WORK / "fast.cpp"
    target.write_text(source)
    return target


def compile_args():
    return ["clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations",
            "-I", ROOT / "scripts", materialize(), "-o", WORK / "fast"]
