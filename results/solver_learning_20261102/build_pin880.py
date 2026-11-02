from pathlib import Path
D=Path(__file__).resolve().parent
s=(D/'PI.cpp').read_text().replace('#include <map>','#include <map>\n#include <array>\n#include <cstdlib>')
s=s.replace('struct Solver {','''using Lit=array<int,3>;
using Reason=vector<Lit>;
struct CutReason {int index; shared_ptr<const Reason> decisions;};
struct Solver {
 string inputname;vector<Reason> nogoods;Reason decisions,failed;bool failvalid=false;
 vector<CutReason> cutreasons;shared_ptr<const Reason> reason_snapshot;
 map<int,uint64_t> nogood_lengths,backjump_lengths,cut_lengths;
 uint64_t replay_checks=0,nogood_hits=0,nogood_cuts=0,backjumps=0;
 bool clausepass(bool &changed){
  for(auto &ng:nogoods){int unknown=0;Lit last{};bool satisfied=false;
   for(auto lit:ng){int a=lit[0],p=lit[1],q=lit[2];if(!(dom[a*N+p]&bit(q))||(T[a*N+p]>=0&&T[a*N+p]!=q)){satisfied=true;break;}
    if(T[a*N+p]!=q){unknown++;last=lit;}}
   if(satisfied)continue;if(!unknown){nogood_hits++;return false;}
   if(unknown==1){size_t mark=domtrail.size();if(!cut(last[0],last[1],~bit(last[2])))return false;if(domtrail.size()>mark){nogood_cuts++;changed=true;}}
  }return true;
 }
 bool replay_conflict(const Reason &r){
  replay_checks++;Solver z;z.readinput(inputname);z.start=start;z.cap=cap;z.nogoods=nogoods;
  for(auto lit:r)if(!z.assign(lit[0],lit[1],lit[2]))return true;
  Query q;return z.propagate(q)<0;
 }
 void explain_conflict(){
  Reason r=decisions;
  // Every initial explanation is the complete active decision conjunction.
  // Deletion replay replaces it only by a separately re-propagated conflict.
  for(size_t j=r.size();j>0;j--){if(elapsed()>=cap){timedout=true;break;}Reason test=r;test.erase(test.begin()+j-1);if(replay_conflict(test))r=std::move(test);}
  if(!timedout){nogoods.push_back(r);nogood_lengths[r.size()]++;}failed=r;failvalid=true;
 }
''')
s=s.replace('domtrail.push_back({k,dom[k]});dom[k]=v;', '''domtrail.push_back({k,dom[k]});dom[k]=v;
   if(!reason_snapshot)reason_snapshot=make_shared<const Reason>(decisions);
   cutreasons.push_back({k,reason_snapshot});cut_lengths[decisions.size()]++;''')
s=s.replace('int state=baseprop(choice);if(state<0)return state;size_t d=domtrail.size(),t=trail.size();if(!paths())return -1;','int state=baseprop(choice);if(state<0)return state;size_t d=domtrail.size(),t=trail.size();bool ngchanged=false;if(!clausepass(ngchanged))return -1;if(!paths())return -1;')
s=s.replace('nodes++;maxdepth=max(maxdepth,depth);','nodes++;maxdepth=max(maxdepth,depth);failvalid=false;uint64_t solutions_before=solutions;reason_snapshot.reset();')
s=s.replace('if(state<0)return false;','if(state<0){explain_conflict();return false;}')
s=s.replace('if(state==1){size_t mark=trail.size();if(!complete())return false;','if(state==1){size_t mark=trail.size();if(!complete()){failed=decisions;failvalid=(solutions==solutions_before);return false;}')
s=s.replace('size_t mark=trail.size(),eventmark=events.size(),dm=domtrail.size(),cm=cachetrail.size();\n   if(assign(q.a,q.p,v)&&dfs(depth+1))return true;','''size_t mark=trail.size(),eventmark=events.size(),dm=domtrail.size(),cm=cachetrail.size(),rm=cutreasons.size();
   Lit lit={q.a,q.p,v};decisions.push_back(lit);reason_snapshot.reset();
   bool ok=assign(q.a,q.p,v);if(ok&&dfs(depth+1))return true;
   if(!ok){explain_conflict();}
   bool jump=failvalid&&find(failed.begin(),failed.end(),lit)==failed.end();
   if(jump){int target=0;for(auto x:failed){auto pos=find(decisions.begin(),decisions.end(),x);if(pos!=decisions.end())target=max(target,int(pos-decisions.begin())+1);}
    int checked_target=target;if(getenv("FAULT_JUMP"))checked_target=max(-1,target-1);
    if(checked_target!=target)throw runtime_error("backjump target below explanation level");
    backjumps++;backjump_lengths[int(decisions.size())-target]++;
   }
   decisions.pop_back();reason_snapshot.reset();cutreasons.resize(rm);''')
s=s.replace('if(timedout)return false;\n  }\n  return false;\n }\n void readinput','if(timedout)return false;if(jump)return false;\n  }\n  failed=decisions;failvalid=(solutions==solutions_before);return false;\n }\n void readinput')
s=s.replace('ifstream f(name);f>>N','inputname=name;ifstream f(name);f>>N')
# Per-process namespace and complete replay audit for imported test clauses.
s=s.replace('void emit(const string &path,bool sat){','''void emit(const string &path,bool sat){
  ofstream stats(path+".learning.json");stats<<"{\\"nogood_lengths\\":{";bool comma=false;for(auto [n,c]:nogood_lengths){if(comma)stats<<",";comma=true;stats<<"\\\""<<n<<"\\\":"<<c;}stats<<"},\\"backjump_lengths\\":{";comma=false;for(auto [n,c]:backjump_lengths){if(comma)stats<<",";comma=true;stats<<"\\\""<<n<<"\\\":"<<c;}
  stats<<"},\\"cut_reason_lengths\\":{";comma=false;for(auto [n,c]:cut_lengths){if(comma)stats<<",";comma=true;stats<<"\\\""<<n<<"\\\":"<<c;}stats<<"},\\"replay_checks\\":"<<replay_checks<<",\\"nogood_hits\\":"<<nogood_hits<<",\\"nogood_cuts\\":"<<nogood_cuts<<",\\"backjumps\\":"<<backjumps<<"}\\n";
''')
(D/'PIN.cpp').write_text(s)
