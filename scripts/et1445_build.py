"""Add exact copy constraints and synthetic observation to a local 1393 copy."""
from lb1394_common import ROOT

DEPENDENCIES = ("nc1393_fast.h", "mc1383_eval.h", "cr1413_ties.h", "tp1417_early.h")


def replace(source, before, after):
    if source.count(before) != 1:
        raise ValueError(f"Frozen source marker changed: {before[:80]}")
    return source.replace(before, after)


def materialize(source):
    edits = (
        ('struct Solver{', '''#include <map>
#include "cr1413_ties.h"
#include "tp1417_early.h"
struct Solver{
 CopyClasses copies;
 EarlyTies early_ties;
 string copy_path;
 bool fixed_frontier = false;
 int deepest_truth_enqueued = -1, deepest_truth_expanded = -1;
 uint64_t late_tie_rejections = 0;'''),
        ('  if(!f)throw runtime_error("bad logging truth key");',
         '''  if(!f)throw runtime_error("bad logging truth key");
  // Detached known islands have their own exact planted starting deck.
  // This supplement is read only by the observational tracker.
  int detached;
  while (f >> detached) {
   if (detached <= 0 || detached >= states || vals[a + detached][0] >= 0)
    throw runtime_error("bad detached logging state");
   vector<int> ordered;
   for (int& value : vals[a + detached]) {
    if (!(f >> value) || value < 0 || value >= n)
     throw runtime_error("bad detached logging deck");
    ordered.push_back(value);
   }
   sort(ordered.begin(), ordered.end());
   if (adjacent_find(ordered.begin(), ordered.end()) != ordered.end())
    throw runtime_error("duplicate detached logging card");
  }
  if (!f.eof()) throw runtime_error("trailing logging deck data");'''),
        ('   if(direct(e.text,k)!=fullcipher)throw runtime_error("physical re-encryption failed");',
         '''   if (!copies.accepts_text(e.text)) throw runtime_error("copy certificate disagreement");
   if(direct(e.text,k)!=fullcipher)throw runtime_error("physical re-encryption failed");'''),
        ('  observation_summary();', '''  observation_summary();
  early_ties.output(out);
  ofstream depth(out + ".depth.json");
  depth << "{\\"enqueued\\":" << deepest_truth_enqueued
        << ",\\"expanded\\":" << deepest_truth_expanded
        << ",\\"late_tie_rejections\\":" << late_tie_rejections << "}\\n";'''),
        ('  Partial outp;', '''  Partial outp;
  vector<int> seen_copies(copies.count, -1);'''),
        ('    if(knowntext[b][t]<0){outp.sum+=Sletter(body,x);++outp.decided;}',
         '''    if (!copies.accepts(b, t, x, seen_copies)) {
     ++late_tie_rejections;
     outp.bad = true;
     return outp;
    }
    if(knowntext[b][t]<0){outp.sum+=Sletter(body,x);++outp.decided;}'''),
        ('int bv=prefix_choice();if(bv<0){auto p=partial();if(p.bad)return 0;bv=p.need;',
         'int bv=prefix_choice();if(bv<0){auto p=partial();if(p.bad||!early_ties.accepts(*this,p.text))return 0;bv=p.need;'),
        ('   Partial p=partial();if(p.bad){++invalid_suffixes;return;}',
         '''   Partial p=partial();
   if (p.bad || !early_ties.accepts(*this, p.text)) { ++invalid_suffixes; return; }'''),
        ('   st->truth=truthcompatible();st->subtree=subtree;',
         '''   st->truth=truthcompatible();st->subtree=subtree;
   if (st->truth) deepest_truth_enqueued = max(deepest_truth_enqueued, depth);'''),
        ('  auto enqueue=[&](int depth,int subtree){',
         '''  if (fixed_frontier) frontier_cap = beam_width;
  auto enqueue=[&](int depth,int subtree){'''),
        ('   CC_SHA256_Update(&sequence_ctx,d.data(),CC_LONG(d.size()*sizeof(Mask)));',
         '''   if (st->truth) deepest_truth_expanded = max(deepest_truth_expanded, depth);
   CC_SHA256_Update(&sequence_ctx,d.data(),CC_LONG(d.size()*sizeof(Mask)));'''),
        ('  for(int i=0;i<obs;++i){int g,p,y;in>>g>>p>>y;ok=assign(a+g,p,y)&&ok;}',
         '''  vector<EarlyTies::Observation> observations;
  for(int i=0;i<obs;++i){
   int g,p,y;in>>g>>p>>y;ok=assign(a+g,p,y)&&ok;
   observations.push_back({g,p,y});
  }'''),
        ('loadtracker(trackpath);', '''loadtracker(trackpath);
  copies.load(copy_path, knowntext);
  early_ties.load(copies, knowntext, fullcipher, readers, observations, links, states);'''),
        ('else if(arg=="--retain-all")s.retainall=true;else return 2;',
         '''else if(arg=="--retain-all")s.retainall=true;
 else if(arg=="--ties"&&j+1<argc)s.copy_path=argv[++j];
 else if(arg=="--fixed-frontier")s.fixed_frontier=true;
 else return 2;'''),
    )
    for before, after in edits:
        source = replace(source, before, after)
    return source


def compile_argv(work):
    source = work / "fast.cpp"
    source.write_text(materialize((ROOT / "generated/nc1393/fast.cpp").read_text()))
    return ["clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations",
            "-I", ROOT / "scripts", source, "-o", work / "fast"]
