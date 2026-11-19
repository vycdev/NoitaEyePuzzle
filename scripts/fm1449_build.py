"""Apply FAILMEMO hooks to a new copy of the hash-pinned native source."""
from lb1394_common import ROOT
from fm1449_run import BASE, WORK


def replace(source, before, after):
    if source.count(before) != 1:
        raise ValueError(f"Native source drift at {before[:100]!r}")
    return source.replace(before, after)


def compile_args():
    source = (BASE / "fast.cpp").read_text()
    edits = [
        ("struct Solver{", '#include "fm1449_memo.h"\nstruct Solver{\n DeadMemo memo;'),
        ("  observation_summary();", "  observation_summary();\n  memo.output(out);"),
        ("  auto enqueue=[&](int depth,int subtree){\n   Partial p=partial();if(p.bad){++invalid_suffixes;return;}", """
  unordered_map<uint64_t,shared_ptr<DeadMemo::Proof>> proofs;
  shared_ptr<DeadMemo::Proof> parent_proof;
  if (memo.enabled()) memo.start_search(*this);
  auto enqueue=[&](int depth,int subtree){
   Partial p=partial();
   bool truth=false;
   if (memo.enabled() || !p.bad) truth=truthcompatible();
   auto proof=memo.issue(*this,parent_proof,truth);
   if (p.bad){++invalid_suffixes;memo.settle(proof,true);return;}
   if (memo.consider(proof,false,depth,enqueued)) return;"""),
        ("   st->truth=truthcompatible();st->subtree=subtree;",
         "   st->truth=truth;st->subtree=subtree;\n   if (proof) proofs.emplace(st->serial,proof);"),
        ("if((*frontier.begin())->truth)truth_pruned=(*frontier.begin())->depth;frontier.erase(frontier.begin());",
         """if((*frontier.begin())->truth)truth_pruned=(*frontier.begin())->depth;
    if (memo.enabled()) {
     auto dead_proof=proofs.extract((*frontier.begin())->serial);
     memo.settle(dead_proof.mapped(),false);
     ++memo.evicted;
    }
    frontier.erase(frontier.begin());"""),
        ("   auto st=*it;if(fair&&st->subtree>=0)", """   auto st=*it;
   if (memo.enabled()) {
    parent_proof=proofs.extract(st->serial).mapped();
    if (memo.consider(parent_proof,true,st->depth,st->serial)) {
     frontier.erase(it);
     parent_proof.reset();
     continue;
    }
   }
   if(fair&&st->subtree>=0)"""),
        ("    Partial p=partial();if(p.bad){++invalid_suffixes;continue;}bv=p.need;",
         "    Partial p=partial();if(p.bad){++invalid_suffixes;memo.settle(parent_proof,true);continue;}bv=p.need;"),
        ("     if(seen_text.count(packed(p.text))){++partial_text_revisits;continue;}\n     leaf(canonical());",
         """     memo.settle(parent_proof,false);
     if (parent_proof) ++memo.legal_leaves;
     if (memo.toy_keys) { vector<int> flat; fm_toy_leaves(0,flat); continue; }
     if(seen_text.count(packed(p.text))){++partial_text_revisits;continue;}
     leaf(canonical());"""),
        ("   ++branch_nodes;propagated_children+=legalchildren;",
         "   memo.settle(parent_proof,true);\n   ++branch_nodes;propagated_children+=legalchildren;"),
        (" void run(){", '#include "fm1449_probe.h"\n#include "fm1449_audit.h"\n void run(){'),
        ("   trail.clear();if(use_dfs)", """   trail.clear();
   if (!memo.audit_path.empty()) { fm_audit(); output(); return; }
   if (memo.mode == DeadMemo::Probe) { fm_probe(); output(); return; }
   if(use_dfs)"""),
        ('  }catch(Stop&){status="CAPPED";}output();',
         '  }catch(Stop&){status="CAPPED";}memo.write_sample(out);output();'),
        ("  for(int i=0;i<obs;++i){int g,p,y;in>>g>>p>>y;ok=assign(a+g,p,y)&&ok;}",
         """  unsigned observed=0;
  for(int i=0;i<obs;++i){int g,p,y;in>>g>>p>>y;observed|=1u<<y;ok=assign(a+g,p,y)&&ok;}"""),
        ("loadtracker(trackpath);\n  if(!ok)", "loadtracker(trackpath);memo.init(*this,q,observed);\n  if(!ok)"),
        ('else if(arg=="--retain-all")s.retainall=true;else return 2;',
         '''else if(arg=="--retain-all")s.retainall=true;
  else if(arg=="--fm-shadow"){s.memo.mode=DeadMemo::Shadow;s.memo.forms=7;}
  else if(arg=="--fm-exact"){s.memo.mode=DeadMemo::Live;s.memo.forms=DeadMemo::Exact;}
  else if(arg=="--fm-relabel"){s.memo.mode=DeadMemo::Live;s.memo.forms=DeadMemo::Relabel;}
  else if(arg=="--fm-wrong"){s.memo.mode=DeadMemo::Live;s.memo.forms=DeadMemo::Wrong;}
  else if(arg=="--fm-probe")s.memo.mode=DeadMemo::Probe;
  else if(arg=="--fm-toy-keys")s.memo.toy_keys=true;
  else if(arg=="--fm-sample"&&j+1<argc)s.memo.sample_limit=stoul(argv[++j]);
  else if(arg=="--fm-audit"&&j+1<argc)s.memo.audit_path=argv[++j];
  else return 2;'''),
    ]
    for before, after in edits:
        source = replace(source, before, after)
    path = WORK / "fast.cpp"
    path.write_text(source)
    return ["clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations", "-I",
            ROOT / "scripts", path, "-lz", "-o", WORK / "fast"]
