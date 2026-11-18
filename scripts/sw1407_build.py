"""Build the two queue orders on the pinned SUBTREE716 puzzle solver."""
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "generated/sw1407"
SOURCE = WORK / "sweep.cpp"
BINARY = WORK / "sweep"
FLAGS = ("-O3", "-std=c++17", "-Wno-deprecated-declarations", "-I", "scripts")


def build():
    source = (ROOT / "generated/st1402/sweep.cpp").read_text()

    def replace(old, new):
        nonlocal source
        assert source.count(old) == 1, old
        source = source.replace(old, new)

    replace('"st1402_order.h"', '"sw1407_order.h"')
    replace('bool active_planted=false;', 'bool active_planted=false;\n int queued_planted_rank=-1;')
    replace('<<",\\"global_pops\\":"<<sweep.global_pops', '<<",\\"cycles\\":"<<sweep.cycles')
    replace('<<",\\"recruited\\":"<<sweep.recruited', '<<",\\"turns\\":"<<sweep.turns')
    replace('<<",\\"nested_pulses\\":"<<sweep.nested_pulses',
            '''<<",\\"shallow_roots\\":"<<sweep.shallow_roots
   <<",\\"started_shallow_turns\\":"<<sweep.finished_shallow_turns
   <<",\\"evicted_shallow_turns\\":"<<sweep.empty_shallow_turns''')
    replace('<<",\\"queued_planted\\":"<<queued_planted', '''<<",\\"queued_planted_rank\\":"<<queued_planted_rank
   <<",\\"queued_planted\\":"<<queued_planted''')
    replace('bool truth=false;int subtree=-1;', 'bool truth=false;uint8_t discrepancy=0;int subtree=-1;')
    replace(' SubtreeSweep<Frontier> sweep;', ''' using Schedule = CompleteSweep<Frontier>;
 static_assert(sizeof(BeamState)==56, "preserve the pinned frontier eviction cap");
 Schedule sweep;''')
    replace('  Frontier frontier;', '''  Frontier frontier;
  auto finish_frontier = [&]() {
   if(!use_sweep || !tracker || queued_planted<0)return;
   int rank=0;
   for(auto it=frontier.rbegin();it!=frontier.rend();++it){
    ++rank;
    if((*it)->truth){queued_planted_rank=rank;return;}
   }
   throw logic_error("planted node is missing from the retained frontier");
  };
  try{''')
    replace('int depth,int subtree){', 'int depth,int subtree,int discrepancy=0){')
    replace('st->subtree=subtree;', 'st->subtree=subtree;st->discrepancy=discrepancy;')
    replace('{status="NODE_LIMIT";return;}', '{status="NODE_LIMIT";finish_frontier();return;}')
    replace('{status="SAT";return;}continue;', '{status="SAT";finish_frontier();return;}continue;')
    replace('enqueue(depth+1,depth==0&&!sweep.active?int(subtree_expanded.size()):child_subtree);if(depth==0)subtree_expanded.push_back(0);}else{++fails;if(bp<a)',
            'enqueue(depth+1,depth==0&&!sweep.active?int(subtree_expanded.size()):child_subtree,st->discrepancy+(depth<Schedule::depth_limit?arm:0));if(depth==0)subtree_expanded.push_back(0);}else{++fails;if(bp<a)')
    replace('  exhaustive=beam_pruned==0;', '  }catch(Stop&){finish_frontier();throw;}\n  finish_frontier();\n  exhaustive=beam_pruned==0;')
    replace('  else if(arg=="--subtree-sweep")s.use_sweep=true;\n  else if(arg=="--subtree-sweep-toy"){s.use_sweep=true;s.sweep.toy=true;}',
            '''  else if(arg=="--round-robin"||arg=="--discrepancy"){
   if(s.use_sweep)return 2;
   s.use_sweep=true;
   s.sweep.mode=arg=="--round-robin"?Solver::Schedule::Mode::round_robin:Solver::Schedule::Mode::discrepancy;
  }
  else if(arg=="--toy-schedule")s.sweep.toy=true;''')
    replace('if(s.sweep.toy&&(s.n!=7||s.beam_width!=0))', 'if(s.sweep.toy&&(!s.use_sweep||s.n!=7||s.beam_width!=0))')
    SOURCE.write_text(source)
    subprocess.run(["clang++", *FLAGS, SOURCE, "-o", BINARY], cwd=ROOT, check=True)


if __name__ == "__main__":
    os.environ.update(TMPDIR=str(WORK / "tmp"), CLANG_MODULE_CACHE_PATH=str(WORK / "cache/clang"))
    build()
