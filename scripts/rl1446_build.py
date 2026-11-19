"""Materialize a local REL arm from the frozen 1445 puzzle solver."""
from et1445_build import replace
from lb1394_common import ROOT


def materialize(source):
    edits = [
        ('struct Solver{', '''#include "rl1446_deck.h"
struct Solver{
 DeckRelations relations, shuffled_relations;
 string relation_path, shuffled_path;
 bool bite_mode = false;'''),
        ('  observation_summary();', '''  observation_summary();
  relations.output(out);'''),
        ('  auto enqueue=[&](int depth,int subtree){\n   Partial p=partial();',
         '  auto enqueue=[&](int depth,int subtree){\n   Partial p=related_partial(depth);'),
        ('   int bv=prefix_choice();\n   if(bv<0){\n    Partial p=partial();',
         '   int bv=prefix_choice();\n   if(bv<0){\n    Partial p=partial();'),
        ('''     leaf(canonical());if(!seen_text.count(packed(p.text)))throw runtime_error("beam trace/certificate disagreement");
     if(enumlim>0&&survivors>=uint64_t(enumlim)){status="SAT";return;}continue;''',
         '''     auto candidate = canonical();
     if (relations.complete(candidate, p.text, n, a)) {
      leaf(candidate);
      if(!seen_text.count(packed(p.text)))throw runtime_error("beam trace/certificate disagreement");
      if(enumlim>0&&survivors>=uint64_t(enumlim)){status="SAT";return;}
      continue;
     }
     // A legal row off the read paths may still affect a window-start deck.
     // Branch on unresolved used rows before discarding this decoded text.
     bv = relation_completion_choice(p.text);
     if (bv < 0) { ++invalid_suffixes; continue; }'''),
        (' void run(){', '''#include "rl1446_bite.h"

 Partial related_partial(int depth) {
  Partial p = partial();
  if (relations.windows.empty()) return p;
  while (!p.bad) {
   bool changed;
   if (!relations.filter(*this, p.text, depth, changed)) { p.bad = true; break; }
   if (!changed) break;
   p = partial();
  }
  return p;
 }

 int relation_completion_choice(const vector<vector<int>>& text) {
  vector<int> used(a, 0);
  for (const auto& w : relations.windows) {
   for (int t = 0; t < w.s; ++t) used[text[w.i][t]] = 1;
   for (int t = 0; t < w.t; ++t) used[text[w.j][t]] = 1;
  }
  for (int x = 0; x < a; ++x) if (used[x])
   for (int p = 0; p < n; ++p) if (pc(d[ix(x,p)]) > 1) return ix(x,p);
  return -1;
 }

 void run(){'''),
        ('   trail.clear();if(use_dfs)', '''   trail.clear();
   if (bite_mode) { measure_bite(); output(); return; }
   if(use_dfs)'''),
        ('  copies.load(copy_path, knowntext);',
         '''  if (!relation_path.empty() && (!copy_path.empty() || use_dfs || rowcomplete))
   throw runtime_error("REL uses the original binary best-first arm without ties");
  relations.load(relation_path, n, a, fullcipher, links, states);
  shuffled_relations.load(shuffled_path, n, a, fullcipher, links, states);
  copies.load(copy_path, knowntext);'''),
        (' else if(arg=="--fixed-frontier")s.fixed_frontier=true;',
         ''' else if(arg=="--fixed-frontier")s.fixed_frontier=true;
 else if(arg=="--relations"&&j+1<argc)s.relation_path=argv[++j];
 else if(arg=="--bite"&&j+1<argc){s.bite_mode=true;s.shuffled_path=argv[++j];}'''),
    ]
    for before, after in edits:
        source = replace(source, before, after)
    return source


def compile_argv(work, old_work):
    source = work / "fast.cpp"
    source.write_text(materialize((old_work / "fast.cpp").read_text()))
    return ["clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations",
            "-I", ROOT / "scripts", source, "-o", work / "fast"]
