// Exact one-letter-memory puzzle clock: AF host plus reusable hidden tau.
// One numerical thread; no language model or source text enters search.
#define main af_host_main
#include "m6e1202_afhost.cpp"
#undef main
#include <unordered_set>
#include <cstring>
struct Memory:Engine {
 int A=27;bool overprune=false;long phaseCalls=0,phaseRounds=0,namingBranches=0;double phaseSeconds=0;array<int,83> occurrences{};bool enumerate=false;vector<string> solutionSet;int r=3;array<int,27> tau{},heldtau{},outtau{};bool tauGiven=false;
 long maxDepth=0;chrono::steady_clock::time_point lastProgress{};
 long branches=0,relaxed=0,memoHits=0;vector<pair<int,int>> cells;vector<int> letters;
 unordered_set<string> dead;static constexpr size_t MEMOMAX=30000;
 array<int,27> sites{};array<Bits,24> preM{};array<array<Bits,24>,9> postM{};array<array<int,27>,24> preT{};array<bool,24> preOK{};
 array<array<array<int,27>,24>,9> postT{};array<array<bool,24>,9> postOK{};
 array<Bits,24> unionPre{};array<bool,24> unionPreSeen{};array<array<Bits,24>,9> unionPost{};array<array<bool,24>,9> unionPostSeen{};
 void resetmaps(){for(int a=0;a<27;a++)sites[a]=(key.u*powers[key.e][a]+key.c)%83;preOK.fill(false);unionPreSeen.fill(false);for(auto& a:postOK)a.fill(false);for(auto& a:unionPostSeen)a.fill(false);}
 const array<int,27>& phaseTable(int b,bool post,int j){
  if(!preOK[j]){for(int a=0;a<27;a++)preT[j][a]=ranks[j+key.P*key.k][sites[a]];preM[j]=0;for(int a=0;a<A;a++)preM[j]|=Bits(1)<<preT[j][a];preOK[j]=true;}
  if(!post)return preT[j];
  if(!postOK[b][j]){for(int a=0;a<27;a++)postT[b][j][a]=charts[b][preT[j][a]];postM[b][j]=0;for(int a=0;a<A;a++)postM[b][j]|=Bits(1)<<postT[b][j][a];postOK[b][j]=true;}
  return postT[b][j];
 }
 const array<int,27>& at(int b,int t,int v){return phaseTable(b,t>=49,mod((t<49?t:t-align[b]+key.o[b])+v,key.P));}
 int known(int b,int t){return b<(int)crib.size()&&t<(int)crib[b].size()?crib[b][t]:-1;}
 Bits allstates(int b,int t){
  bool post=t>=49;int j=mod(post?t-align[b]+key.o[b]:t,key.P);bool& seen=post?unionPostSeen[b][j]:unionPreSeen[j];Bits& cache=post?unionPost[b][j]:unionPre[j];
  if(!seen){cache=0;for(int v=0;v<r;v++){int q=(j+v)%key.P;phaseTable(b,post,q);cache|=post?postM[b][q]:preM[q];}seen=true;}return cache;
 }
 Bits unary(int b,int t){
  int cr=known(b,t),pv=t?known(b,t-1):-1;Bits m=0;int vs=!t?1:(tauGiven&&pv>=0?1<<heldtau[pv]:(1<<r)-1);
  if(cr<0&&vs==(1<<r)-1)return allstates(b,t);
  for(int v=0;v<r;v++)if(vs>>v&1){int j=mod((t<49?t:t-align[b]+key.o[b])+v,key.P);const auto& T=phaseTable(b,t>=49,j);if(cr>=0)m|=Bits(1)<<T[cr];else m|=t<49?preM[j]:postM[b][j];}
  return m;
 }
 bool relax(Dom& d,int b,int lo,int hi){
  for(int t=lo;t<hi;t++){d[ct[b][t]]&=unary(b,t);if(!d[ct[b][t]])return false;}return true;
 }
 bool singleton(Dom& d){
  Bits fixed=0;for(Bits x:d)if(pop(x)==1){if(fixed&x)return false;fixed|=x;}
  for(Bits& x:d)if(pop(x)>1){x&=~fixed;if(!x)return false;}return true;
 }

 // M1's clock has no accumulated phase: tau[previous letter] selects v.
 // Each body is one chain. The chart overwrite at49 changes only the base
 // table; it MUST retain the predecessor letter across that boundary.
 bool propagate(int idx,int prev,Dom& d,array<int,27>& td,vector<unsigned>& ad){
  auto tick=chrono::steady_clock::now();phaseCalls++;
  const unsigned AA=(1u<<A)-1;int n=cells.size();ad.assign(n,AA);
  for(int z=0;z<n;z++){
   auto [b,t]=cells[z];int cr=known(b,t);
   if(cr>=0)ad[z]=1u<<cr;
   if(z<idx)ad[z]&=1u<<letters[z];
  }
  // Diagnostic mutant deliberately drops a known possible first letter.
  if(overprune&&n)ad[0]&=~1u;
  bool changed=true;
  vector<array<unsigned,6>> ca(n);vector<unsigned> fw(n),bw(n);
  while(changed){
   check();phaseRounds++;changed=false;auto old=d;
   if(!singleton(d))return false;
   if(old!=d)changed=true;
   int first=0;
   while(first<n){
    int last=first+1;while(last<n&&cells[last].second)last++;
    for(int z=first;z<last;z++){
     auto [b,t]=cells[z];int g=ct[b][t];ca[z].fill(0);
     int avail=t?0:1;
     if(t)for(unsigned pp=fw[z-1];pp;pp&=pp-1)avail|=td[__builtin_ctz(pp)];
     fw[z]=0;
     for(int v=0;v<r;v++)if(avail>>v&1){
      const auto&T=at(b,t,v);
      for(unsigned aa=ad[z];aa;aa&=aa-1){int a=__builtin_ctz(aa);if((d[g]>>T[a])&1)ca[z][v]|=1u<<a;}
      fw[z]|=ca[z][v];
     }
     if(!fw[z])return false;
    }
    bw[last-1]=fw[last-1];
    for(int z=last-1;z>first;z--){
     int useful=0;for(int v=0;v<r;v++)if(ca[z][v]&bw[z])useful|=1<<v;
     unsigned pp=0;for(unsigned a=fw[z-1];a;a&=a-1){int x=__builtin_ctz(a);if(td[x]&useful)pp|=1u<<x;}
     bw[z-1]=pp;if(!pp)return false;
    }
    for(int z=first;z<last;z++){
     auto [b,t]=cells[z];int g=ct[b][t];Bits sites=0;unsigned na=ad[z]&bw[z];if(!na)return false;
     if(na!=ad[z]){ad[z]=na;changed=true;}
     unsigned pd=t?bw[z-1]:0;int avail=t?0:1;
     if(t)for(unsigned pp=pd;pp;pp&=pp-1)avail|=td[__builtin_ctz(pp)];
     int useful=0;
     for(int v=0;v<r;v++)if(avail>>v&1){
      unsigned aa=ca[z][v]&bw[z];if(aa)useful|=1<<v;
      const auto&T=at(b,t,v);for(;aa;aa&=aa-1)sites|=Bits(1)<<T[__builtin_ctz(aa)];
     }
     Bits nd=d[g]&sites;if(!nd)return false;if(nd!=d[g]){d[g]=nd;changed=true;}
     if(t&&__builtin_popcount(pd)==1){int a=__builtin_ctz(pd),nv=td[a]&useful;if(!nv)return false;if(nv!=td[a]){td[a]=nv;changed=true;}}
    }
    first=last;
   }
  }
  array<int,83> q;bool ok=match(d,q);
  phaseSeconds+=chrono::duration<double>(chrono::steady_clock::now()-tick).count();return ok;
 }
 string signature(int idx,int prev,const Dom& d,const array<int,27>& td){
  string s;s.resize(8+27+83*16);memcpy(s.data(),&idx,4);memcpy(s.data()+4,&prev,4);for(int a=0;a<27;a++)s[8+a]=(char)td[a];memcpy(s.data()+35,d.data(),83*16);for(int z=0;z<idx;z++)s.push_back(char(letters[z]));return s;
 }
 bool dfs(int idx,int prev,Dom d,array<int,27> td,Answer& out){
  maxDepth=max(maxDepth,(long)idx);
  if((++branches&255)==0){check();auto now=chrono::steady_clock::now();if(now-lastProgress>chrono::seconds(10)){lastProgress=now;cerr<<"PROGRESS depth="<<maxDepth<<" nodes="<<nodes<<" branches="<<branches<<" globals="<<globals<<endl;}}
  if(idx==(int)cells.size()){
   if(!match(d,out.q))return false;out.status=1;out.key=key;out.pt=ct;
   for(int z=0;z<(int)cells.size();z++){auto [b,t]=cells[z];out.pt[b][t]=letters[z];}
   for(int a=0;a<27;a++)outtau[a]=__builtin_ctz((unsigned)td[a]);
   if(enumerate){
    function<void(int)> collect=[&](int a){if(a==A){ostringstream ss;ss<<key.c<<'|';for(int x=0;x<A;x++)ss<<outtau[x]<<',';ss<<'|';for(int z:letters)ss<<z;ss<<'|';array<bool,83> seen{};for(auto [b,t]:cells)seen[ct[b][t]]=true;for(int g=0;g<83;g++)if(seen[g])ss<<g<<':'<<out.q[g]<<',';solutionSet.push_back(ss.str());return;}for(int v=0;v<r;v++)if(td[a]>>v&1){outtau[a]=v;collect(a+1);}};collect(0);out.status=0;return false;
   }return true;
  }
  vector<unsigned> ad;if(!propagate(idx,prev,d,td,ad))return false;
  string sig=signature(idx,prev,d,td);if(!enumerate&&dead.count(sig)){memoHits++;return false;}

  // NAMEFIRST: smallest observed naming domain, occurrence ties, glyph id.
  // Complete coordinate order; no language score or speculative equality.
  int ng=-1,nc=84;
  for(int g=0;g<83;g++)if(occurrences[g]&&pop(d[g])>1){int c=pop(d[g]);if(c<nc||(c==nc&&(ng<0||occurrences[g]>occurrences[ng]))){ng=g;nc=c;}}
  if(ng>=0){
   namingBranches++;
   for(Bits bits=d[ng];bits;bits&=bits-1){Dom dd=d;dd[ng]=Bits(1)<<low(bits);if(dfs(idx,prev,dd,td,out))return true;}
   if(!enumerate&&dead.size()<MEMOMAX)dead.insert(move(sig));return false;
  }
  auto [b,t]=cells[idx];int g=ct[b][t],vs=t?td[prev]:1;
  for(int v=0;v<r;v++)if(vs>>v&1){
   auto nt=td;if(t)nt[prev]=1<<v;const auto& T=at(b,t,v);
   for(unsigned aa=ad[idx];aa;aa&=aa-1){int a=__builtin_ctz(aa),x=T[a];if(!((d[g]>>x)&1))continue;Dom dd=d;dd[g]=Bits(1)<<x;letters[idx]=a;
    int np=idx+1<(int)cells.size()&&cells[idx+1].second? a:-1;
    if(dfs(idx+1,np,dd,nt,out))return true;
   }
  }
  if(!enumerate&&dead.size()<MEMOMAX)dead.insert(move(sig));return false;
 }
 bool exact(Dom d,Answer& out){
  occurrences.fill(0);for(auto&row:ct)for(int g:row)occurrences[g]++;
  cells.clear();for(int b=0;b<(int)ct.size();b++)for(int t=0;t<(int)ct[b].size();t++)cells.emplace_back(b,t);letters.resize(cells.size());dead.clear();array<int,27> td;td.fill((1<<r)-1);if(tauGiven)for(int a=0;a<27;a++)td[a]=1<<heldtau[a];return dfs(0,-1,d,td,out);
 }
 bool offsetsDFS(int b,Dom d,Answer& out){
  if((++nodes&127)==0)check();if(b==(int)ct.size())return exact(d,out);
  if(ct[b].size()<=49||offsets[b].size()==1)return offsetsDFS(b+1,d,out);
  for(int o:(supplied?vector<int>{held.o[b]}:offsets[b])){
   key.o[b]=o;Dom dd=d;array<int,83> q;if(relax(dd,b,49,ct[b].size())&&match(dd,q)&&offsetsDFS(b+1,dd,out))return true;
  }return false;
 }
 Answer trial(vector<vector<int>> data,vector<vector<int>> cr){
  ct=move(data);crib=move(cr);Answer out;Dom d;d.fill(ALL83);if(!sigma.empty())for(int x=0;x<83;x++)d[sigma[x]]=Bits(1)<<x;
  for(int b=0;b<(int)ct.size();b++){
   if(!relax(d,b,0,min(49,(int)ct[b].size())))return out;
   if(offsets[b].size()==1||supplied){key.o[b]=supplied?held.o[b]:offsets[b][0];if(!relax(d,b,49,ct[b].size()))return out;}
  }
  array<int,83> q;if(!match(d,q))return out;relaxed++;offsetsDFS(0,d,out);return out;
 }
 Answer run(const vector<vector<int>>& data,const vector<vector<int>>& cr,bool frontier,int& best,Answer& witness,array<int,27>& witTau){
  Answer result;nodes=globals=branches=relaxed=memoHits=0;int n=0;for(auto& row:data)n+=row.size();
  try{
   for(int P:(supplied?vector<int>{held.P}:periods))for(int k:(supplied?vector<int>{held.k}:ks))for(int u:(supplied?vector<int>{held.u}:us))for(int e:(supplied?vector<int>{held.e}:es))for(int c:(supplied?vector<int>{held.c}:cs)){
    if((++globals&127)==0)check();key=Key{};key.P=P;key.k=k;key.u=u;key.e=e;key.c=c;resetmaps();
    if(!frontier){auto a=trial(data,cr);if(a.status==1){result=a;return result;}continue;}
    auto a=trial(cut(data,best+1),cut(cr,best+1));if(a.status!=1)continue;best++;witness=a;witTau=outtau;
    int lo=best,hi=n+1;while(hi-lo>1){int h=(lo+hi)/2;auto b=trial(cut(data,h),cut(cr,h));if(b.status==1){lo=h;best=h;witness=b;witTau=outtau;}else hi=h;}
    if(best==n){result=witness;return result;}
   }
  }catch(runtime_error&){result.status=2;}return result;
 }
};
void mw(ostream& out,const Answer& a,const array<int,27>& tau){witnessjson(out,a);out<<",\"tau\":";arrayjson(out,tau);}
#ifndef CD1186_LIBRARY
int main(int argc,char** argv){
 if(argc!=3)return 2;ifstream in(argv[1]);Memory en;double seconds;int fd;in>>seconds>>fd>>en.r;en.periods=readvec(in);en.ks=readvec(in);en.us=readvec(in);en.es=readvec(in);en.cs=readvec(in);for(auto& o:en.offsets)o=readvec(in);auto data=readrows(in),crib=readrows(in);en.sigma=readvec(in);in>>en.supplied;if(en.supplied){in>>en.held.P>>en.held.k>>en.held.u>>en.held.e>>en.held.c;for(int& o:en.held.o)in>>o;}in>>en.tauGiven;if(en.tauGiven)for(int& a:en.heldtau)in>>a;if(!in)return 3;
 auto start=chrono::steady_clock::now();en.deadline=start+chrono::milliseconds((long)(seconds*1000));en.init();int best=0,n=0;for(auto& r:data)n+=r.size();Answer last;array<int,27> wt{};auto a=en.run(data,crib,fd==2,best,last,wt);long fullGlobals=en.globals,fullBranches=en.branches,fullNodes=en.nodes;bool boundaryExact=fd==2&&a.status==0;
 if(fd==1&&a.status==0){auto boundary=en.run(data,crib,true,best,last,wt);if(boundary.status==1){cerr<<"Full UNSAT conflicts with full frontier witness"<<endl;return 4;}boundaryExact=boundary.status==0;}

 ofstream out(argv[2]);out.precision(15);out<<"{\"status\":\""<<(a.status==1?"SAT":a.status==0?"UNSAT":"CAPPED")<<"\",\"complete\":"<<(a.status==2?"false":"true")<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<",\"nodes\":"<<(en.nodes+(fd==1&&a.status==0?fullNodes:0))<<",\"branches\":"<<(en.branches+(fd==1&&a.status==0?fullBranches:0))<<",\"global_settings\":"<<(en.globals+(fd==1&&a.status==0?fullGlobals:0))<<",\"relaxation_survivors\":"<<en.relaxed<<",\"memo_hits\":"<<en.memoHits<<",\"solved_horizon\":"<<(a.status==1?n:best);
 if(a.status==1){out<<',';mw(out,a,en.outtau);}
 if(fd&&a.status==0){out<<",\"first_death_cell\":";if(boundaryExact)out<<best+1;else out<<"null";out<<",\"first_death_status\":\""<<(boundaryExact?"EXACT":"CAPPED")<<"\"";}
 if(fd&&a.status!=1&&last.status==1){out<<",\"prefix_witness\":{";mw(out,last,wt);out<<'}';}
 out<<",\"phase_calls\":"<<en.phaseCalls<<",\"phase_rounds\":"<<en.phaseRounds<<",\"phase_seconds\":"<<en.phaseSeconds<<",\"naming_branches\":"<<en.namingBranches;out<<",\"max_depth\":"<<en.maxDepth;out<<"}\n";return 0;
}

#endif
