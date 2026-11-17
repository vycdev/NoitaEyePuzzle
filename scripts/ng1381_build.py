"""Task-local source construction; exact inherited branching and scoring retained."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'scripts/pr1380_refill.cpp').read_text().replace('"pr1380_support.h"','"ng1381_support.h"')
s=s.replace('#include <memory>','#include <memory>\n#include <unordered_map>\n#include <unordered_set>\n#include <map>')
pos=s.index(' struct BeamState{')
s=s[:pos]+r'''
 // A frozen1370 branch restricts an action-row cell (or a Q naming cell),
 // rather than assigning a whole row. Retain BOTH equality and exclusion
 // literals: forgetting name or exclusion decisions would make learning unsound.
 struct Literal{int v;Mask allowed;};
 bool nogood=false,ng_full=false;uint64_t ng_prunes=0,ng_min_calls=0,ng_bytes=0,ng_literals=0;
 double ng_seconds=0;vector<Mask> ng_root;vector<Literal> literals;
 unordered_map<uint64_t,uint32_t> literal_ids;
 vector<vector<uint32_t>> nogoods;unordered_map<uint32_t,vector<uint32_t>> ng_index;
 set<vector<uint32_t>> ng_unique;map<size_t,uint64_t> ng_hist,ng_letter_hist;
 vector<uint32_t> decisions,best_decisions;int best_decided=-1;double best_priority=-1e100;
 uint32_t intern(int v,Mask allowed){uint64_t key=(uint64_t(v)<<32)|allowed;auto it=literal_ids.find(key);if(it!=literal_ids.end())return it->second;uint32_t id=literals.size();literals.push_back({v,allowed});literal_ids.emplace(key,id);return id;}
 bool ng_contains(const vector<uint32_t>& ds){
  if(!nogood||nogoods.empty())return false;
  unordered_set<uint32_t> present(ds.begin(),ds.end());
  for(uint32_t lit:ds){auto it=ng_index.find(lit);if(it==ng_index.end())continue;
   for(uint32_t ni:it->second){bool all=true;for(auto l:nogoods[ni])if(!present.count(l)){all=false;break;}if(all){++ng_prunes;return true;}}
  }
  // An empty nogood means the root itself is contradictory.
  if(ng_unique.count(vector<uint32_t>{})){++ng_prunes;return true;}return false;
 }
 bool replay_conflict(const vector<uint32_t>& ds){
  d=ng_root;clearq();trail.clear();bool ok=true;
  for(auto id:ds){auto l=literals[id];if(!reduce(l.v,l.allowed)){ok=false;break;}}
  if(ok)ok=propagate();clearq();trail.clear();++ng_min_calls;return !ok;
 }
 void learn(const vector<uint32_t>& ds){
  if(!nogood||ng_full)return;
  double began=elapsed();auto saved_d=std::move(d);auto saved_trail=std::move(trail);clearq();
  vector<uint32_t> core=ds;sort(core.begin(),core.end());core.erase(unique(core.begin(),core.end()),core.end());
  try{
   size_t j=0;int tries=0;
   while(j<core.size()&&tries<64){auto test=core;test.erase(test.begin()+j);++tries;
    if(replay_conflict(test))core.swap(test);else ++j;
   }
  }catch(...){d=std::move(saved_d);trail=std::move(saved_trail);clearq();ng_seconds+=elapsed()-began;throw;}
  d=std::move(saved_d);trail=std::move(saved_trail);clearq();ng_seconds+=elapsed()-began;
  if(ng_unique.count(core))return;
  // Conservative accounting includes vector/set/index allocation overhead.
  uint64_t added=256+uint64_t(core.size())*48;
  if(nogoods.size()>=200000||ng_bytes+added>(512ull<<20)){ng_full=true;return;}
  uint32_t ni=nogoods.size();ng_unique.insert(core);nogoods.push_back(core);ng_bytes+=added;ng_literals+=core.size();++ng_hist[core.size()];
  set<int> letters;for(auto id:core)letters.insert(literals[id].v/(2*n));++ng_letter_hist[letters.size()];
  if(!core.empty()){auto anchor=*min_element(core.begin(),core.end(),[&](auto x,auto y){return ng_index[x].size()<ng_index[y].size();});ng_index[anchor].push_back(ni);}
 }
 void ng_output(ostream&o){
  o<<"\"nogood_enabled\":"<<(nogood?"true":"false")<<",\"nogood_prunes\":"<<ng_prunes<<",\"nogood_count\":"<<nogoods.size()<<",\"nogood_store_bytes\":"<<ng_bytes<<",\"nogood_store_capped\":"<<(ng_full?"true":"false")<<",\"nogood_mean_size\":"<<(nogoods.empty()?0:double(ng_literals)/nogoods.size())<<",\"minimisation_seconds\":"<<ng_seconds<<",\"minimisation_propagations\":"<<ng_min_calls<<",\"nogood_sizes\":{";
  bool first=true;for(auto [sz,count]:ng_hist){if(!first)o<<',';first=false;o<<'"'<<sz<<"\":"<<count;}o<<"},\"nogood_letter_sizes\":{";first=true;for(auto [sz,count]:ng_letter_hist){if(!first)o<<',';first=false;o<<'"'<<sz<<"\":"<<count;}o<<"},\"best_state_decided\":"<<best_decided<<",\"best_state_decisions\":[";
  for(size_t j=0;j<best_decisions.size();++j){if(j)o<<',';auto l=literals[best_decisions[j]];o<<'['<<l.v<<','<<l.allowed<<']';}o<<"],";
 }
 void ng_dump(){if(!nogood)return;ofstream f(out+".nogoods.jsonl");for(auto&core:nogoods){f<<'[';for(size_t j=0;j<core.size();++j){if(j)f<<',';auto l=literals[core[j]];f<<'['<<l.v<<','<<l.allowed<<']';}f<<"]\n";}}
''' +s[pos:]
s=s.replace('uint64_t serial;};','uint64_t serial;vector<uint32_t> decisions;};')
s=s.replace('sizeof(BeamState)+128','(sizeof(BeamState)-sizeof(vector<uint32_t>))+128')
s=s.replace('  auto enqueue=[&](int depth){','  if(nogood)ng_root=d;\n  auto enqueue=[&](int depth){\n   if(ng_contains(decisions))return;')
s=s.replace('st->serial=enqueued++;','st->serial=enqueued++;if(nogood)st->decisions=decisions;')
s=s.replace('   frontier.insert(std::move(st));','   if(nogood&&(st->decided>best_decided||(st->decided==best_decided&&st->priority>best_priority))){best_decided=st->decided;best_priority=st->priority;best_decisions=decisions;}\n   frontier.insert(std::move(st));')
s=s.replace('d=std::move(st->domains);int depth=st->depth;','if(ng_contains(st->decisions))continue;d=std::move(st->domains);int depth=st->depth;if(nogood)decisions=st->decisions;')
old='''    bool ok=arm==0?reduce(bv,Mask(1)<<y):reduce(bv,full&~(Mask(1)<<y));
    if(ok&&propagate())enqueue(depth+1);else{++fails;if(bp<a)activity[bp]+=1.0;}
    undo(mark);'''
new='''    Mask allowed=arm==0?(Mask(1)<<y):(full&~(Mask(1)<<y));
    if(nogood)decisions.push_back(intern(bv,allowed));
    if(!ng_contains(decisions)){
     bool ok=reduce(bv,allowed);
     if(ok&&propagate())enqueue(depth+1);else{++fails;learn(decisions);if(bp<a)activity[bp]+=1.0;}
    }
    if(nogood)decisions.pop_back();undo(mark);'''
assert old in s;s=s.replace(old,new)
s=s.replace('  o<<"{\\"expansion_hash\\":','  o<<\'{\';ng_output(o);o<<"\\"expansion_hash\\":')
s=s.replace('if(arg=="--probe")','if(arg=="--nogood")s.nogood=true;if(arg=="--probe")')
s=s.replace('s.run();}}catch(exception&e)','s.run();s.ng_dump();}}catch(exception&e)')
(R/'scripts/ng1381_refill.cpp').write_text(s)
