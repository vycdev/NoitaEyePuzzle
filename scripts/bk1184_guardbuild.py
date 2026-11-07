"""Add a proved public-action guard without modifying frozen engine source/binary."""
from bk1184_common import *
def replace_once(s,a,b):
 assert s.count(a)==1,a;return s.replace(a,b)
def build():
 original=ROOT/'scripts/bk1184_solver.cpp';assert pin(original)==read(R/'DEVELOPMENT_FREEZE1184.json')['solver'];s=original.read_text()
 guard='''
 long long guardRejections=0;vector<int> forbiddenLags;
 void prepareGuard(const vector<vector<int>>& data){
  if(!kind)return;int H=0;for(auto&r:data)H=max(H,(int)r.size());
  vector<int> reach(N),base(N);for(int x:bank)reach[x]=base[x]=1;
  for(int d=1;d<H;d++){
   vector<int> next(N);for(int x=0;x<N;x++)if(reach[x])for(int v=0;v<2;v++)next[act[v][x]]=1;
   reach=next;bool intersects=false;for(int x=0;x<N;x++)if(reach[x]&&base[x])intersects=true;
   if(!intersects)forbiddenLags.push_back(d);
  }
 }
 bool bankConflict(){
  if(!kind)return false;for(auto&r:ct)for(int d:forbiddenLags)for(int t=d;t<(int)r.size();t++)if(r[t]==r[t-d])return true;
  return false;
 }
'''
 s=replace_once(s,' void check(){',guard+' void check(){')
 s=replace_once(s,'dead.clear();ans=Result{};','dead.clear();ans=Result{};\n  if(bankConflict()){guardRejections++;return ans;}')
 s=replace_once(s,'if(!in)return 3;auto start=','if(!in)return 3;e.prepareGuard(data);auto start=')
 s=replace_once(s,'out<<",\\\"invalid_leaf_namings\\\":"<<e.invalidLeaves;', 'out<<",\\\"bank_guard_rejections\\\":"<<e.guardRejections<<",\\\"forbidden_lags\\\":";arr(out,e.forbiddenLags);out<<",\\\"invalid_leaf_namings\\\":"<<e.invalidLeaves;')
 p=G/'tmp/bk1184_guard.cpp';p.write_text(s);write(R/'GUARD_BUILD1184.json',dict(base_source=pin(original),base_binary=pin(G/'bk1184_solver'),generated_source=pin(p),builder=pin(Path(__file__)),change='Only public read-bank reachability impossibility guard, before search; no branching/heuristic/L/source/model change. Frozen original source/binary retained.'))
 os.execv('/usr/bin/clang++',['clang++','-std=c++17','-O3',str(p),'-o',str(G/'bk1184_solver_guard')])
if __name__=='__main__':build()
