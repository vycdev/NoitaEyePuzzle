// ATLASCARRY exact puzzle decoder. S2 tie/Hall/naming machinery is preserved
// from sk1205_host.cpp; finite-state atlas tables replace its AF outer loop.
#define main preserved_af_main
#include "sk1205_host_afhost.cpp"
#undef main
#include <cstring>
#include <unordered_set>
struct Atlas:Engine{
 int states=3,rootState=0,orient=0;long branches=0,maxDepth=0,relaxed=0,memoHits=0;
 bool enumerate=false;vector<string> solutions;vector<pair<int,int>> cells;vector<int> letters,resets;
 vector<vector<pair<int,int>>> tieInput;vector<vector<int>> tieGroups;
 vector<array<array<int,27>,9>> tables;array<array<int,27>,9> transition{};
 unsigned allowed=(1u<<27)-1;unordered_set<string> dead;static constexpr size_t MEMOMAX=30000;
 void prepareTies(){
  tieGroups.clear();vector<int> parent(cells.size());iota(parent.begin(),parent.end(),0);
  function<int(int)> root=[&](int z){return parent[z]==z?z:parent[z]=root(parent[z]);};
  for(auto& cl:tieInput){int first=-1;for(auto cell:cl){auto it=find(cells.begin(),cells.end(),cell);if(it==cells.end())continue;int z=it-cells.begin();if(first<0)first=z;else parent[root(z)]=root(first);}}
  vector<vector<int>> gg(cells.size());for(int z=0;z<(int)cells.size();z++)gg[root(z)].push_back(z);for(auto&g:gg)if(g.size()>1)tieGroups.push_back(g);
 }
 bool tieReduce(int idx,vector<unsigned>&ad,bool&changed){
  for(auto&cl:tieGroups){unsigned mask=(1u<<27)-1;for(int z:cl)mask&=(z<idx?1u<<letters[z]:ad[z]);if(!mask)return false;for(int z:cl)if(z>=idx&&ad[z]!=mask){ad[z]=mask;changed=true;}}
  return true;
 }
 string tieSignature(int idx){string x;for(auto&cl:tieGroups){int a=-1;for(int z:cl)if(z<idx){a=letters[z];break;}x.push_back(char(a+1));}return x;}
 bool tieLeaf(){for(auto&cl:tieGroups)for(int z:cl)if(letters[z]!=letters[cl[0]])return false;return true;}
 bool singleton(Dom&d){Bits fixed=0;for(Bits x:d)if(pop(x)==1){if(fixed&x)return false;fixed|=x;}for(Bits&x:d)if(pop(x)>1){x&=~fixed;if(!x)return false;}return true;}
 int known(int z){auto[b,t]=cells[z];return b<(int)crib.size()&&t<(int)crib[b].size()?crib[b][t]:-1;}
 bool propagate(int idx,int state,Dom&d,vector<unsigned>&ad){
  int n=cells.size();ad.assign(n,allowed);vector<unsigned>sd(n,(1u<<states)-1);
  for(int z=idx;z<n;z++){int cr=known(z);if(cr>=0)ad[z]&=1u<<cr;if(!ad[z])return false;if(resets[z])sd[z]=1u<<rootState;}
  sd[idx]=1u<<state;
  for(int pass=0;pass<8;pass++){
   check();bool changed=false;if(!tieReduce(idx,ad,changed)||!singleton(d))return false;
   for(int direction=0;direction<2;direction++)for(int zz=idx;zz<n;zz++){
    int z=direction?n-1-(zz-idx):zz;auto[b,t]=cells[z];int g=ct[b][t];unsigned sa=0,ss=0,sn=0;Bits sites=0;
    bool connect=z+1<n&&!resets[z+1];
    for(unsigned sb=sd[z];sb;sb&=sb-1){int s=__builtin_ctz(sb);for(unsigned aa=ad[z];aa;aa&=aa-1){int a=__builtin_ctz(aa),x=tables[z][s][a],ns=transition[s][a];if(!((d[g]>>x)&1)||(connect&&!((sd[z+1]>>ns)&1)))continue;sa|=1u<<a;ss|=1u<<s;sn|=1u<<ns;sites|=Bits(1)<<x;}}
    if(!sa||!ss||!sites)return false;
    if(ad[z]!=sa){ad[z]=sa;changed=true;}if(sd[z]!=ss){sd[z]=ss;changed=true;}
    Bits nd=d[g]&sites;if(nd!=d[g]){d[g]=nd;changed=true;}
    if(connect){unsigned next=sd[z+1]&sn;if(!next)return false;if(next!=sd[z+1]){sd[z+1]=next;changed=true;}}
   }
   if(!tieReduce(idx,ad,changed))return false;if(!changed)break;
  }
  array<int,83>q;return match(d,q);
 }
 string signature(int idx,int state,const Dom&d){string s;s.resize(8+83*16);memcpy(s.data(),&idx,4);memcpy(s.data()+4,&state,4);memcpy(s.data()+8,d.data(),83*16);s+=tieSignature(idx);return s;}
 bool dfs(int idx,int state,Dom d,Answer&out){
  maxDepth=max(maxDepth,(long)idx);if((++branches&63)==0)check();
  if(idx==(int)cells.size()){
   if(!tieLeaf()||!match(d,out.q))return false;out.status=1;out.pt=ct;for(int z=0;z<(int)cells.size();z++){auto[b,t]=cells[z];out.pt[b][t]=letters[z];}
   if(enumerate){ostringstream ss;ss<<orient<<'|';for(int a:letters)ss<<a<<',';solutions.push_back(ss.str());out.status=0;return false;}return true;
  }
  vector<unsigned>ad;if(!propagate(idx,state,d,ad))return false;string sig=signature(idx,state,d);if(!enumerate&&dead.count(sig)){memoHits++;return false;}
  auto[b,t]=cells[idx];int g=ct[b][t];
  for(unsigned aa=ad[idx];aa;aa&=aa-1){int a=__builtin_ctz(aa),x=tables[idx][state][a];if(!((d[g]>>x)&1))continue;Dom dd=d;dd[g]=Bits(1)<<x;letters[idx]=a;int ns=idx+1<(int)cells.size()&&resets[idx+1]?rootState:transition[state][a];if(dfs(idx+1,ns,dd,out))return true;}
  if(!enumerate&&dead.size()<MEMOMAX)dead.insert(move(sig));return false;
 }
 Answer solve(){Answer out;Dom d;d.fill(ALL83);if(!sigma.empty())for(int x=0;x<83;x++)d[sigma[x]]=Bits(1)<<x;prepareTies();letters.resize(cells.size());dead.clear();vector<unsigned>ad;if(!propagate(0,rootState,d,ad))return out;relaxed++;dfs(0,rootState,d,out);return out;}
};
int main(int argc,char**argv){
 if(argc!=3)return 2;ifstream in(argv[1]);double seconds;Atlas en;int nk;in>>seconds>>en.states>>en.rootState>>en.enumerate>>en.allowed;en.ct=readrows(in);en.crib=readrows(in);en.sigma=readvec(in);en.resets=readvec(in);int ng;in>>ng;
 for(int i=0;i<ng;i++){int n;in>>n;vector<pair<int,int>>cl;for(int j=0;j<n;j++){int b,t;in>>b>>t;cl.emplace_back(b,t);}en.tieInput.push_back(cl);}
 for(int s=0;s<en.states;s++)for(int a=0;a<27;a++)in>>en.transition[s][a];for(int b=0;b<(int)en.ct.size();b++)for(int t=0;t<(int)en.ct[b].size();t++)en.cells.emplace_back(b,t);
 in>>nk;vector<int>keys(nk);vector<vector<array<array<int,27>,9>>>tabs(nk);for(int j=0;j<nk;j++){in>>keys[j];tabs[j].resize(en.cells.size());for(auto&row:tabs[j])for(int s=0;s<en.states;s++)for(int a=0;a<27;a++)in>>row[s][a];}if(!in||en.cells.empty()||en.states>9)return 3;
 auto start=chrono::steady_clock::now();en.deadline=start+chrono::milliseconds((long)(seconds*1000));Answer ans;int attempted=0,answerKey=-1;vector<long>keyDepths;vector<int>keyResults;
 try{for(int j=0;j<nk;j++){en.check();attempted++;en.orient=keys[j];en.tables=move(tabs[j]);auto q=en.solve();keyDepths.push_back(en.maxDepth);keyResults.push_back(q.status);if(q.status==1){ans=q;answerKey=keys[j];break;}}}catch(runtime_error&){ans.status=2;}
 ofstream out(argv[2]);out.precision(15);out<<"{\"status\":\""<<(ans.status==1?"SAT":ans.status==0?"UNSAT":"CAPPED")<<"\",\"complete\":"<<(ans.status==2?"false":"true")<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<",\"branches\":"<<en.branches<<",\"max_depth\":"<<en.maxDepth<<",\"relaxation_survivors\":"<<en.relaxed<<",\"memo_hits\":"<<en.memoHits<<",\"orientations_tested\":"<<attempted<<",\"key_depths\":";arrayjson(out,keyDepths);out<<",\"key_status_codes\":";arrayjson(out,keyResults);
 if(ans.status==1){array<int,83>sigma;for(int g=0;g<83;g++)sigma[ans.q[g]]=g;out<<",\"key\":"<<answerKey<<",\"sigma\":";arrayjson(out,sigma);out<<",\"plaintext\":[";bool first=true;for(auto&r:ans.pt){if(!first)out<<',';first=false;arrayjson(out,r);}out<<']';}
 if(en.enumerate){out<<",\"projected_solutions\":[";bool first=true;for(auto&s:en.solutions){if(!first)out<<',';first=false;out<<'"'<<s<<'"';}out<<']';}
 out<<"}\n";
}
