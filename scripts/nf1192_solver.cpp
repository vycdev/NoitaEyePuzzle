// Exact all-cell phase-domain Noita puzzle decoder. No language score or answer input.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <iostream>
#include <numeric>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <tuple>
#include <unordered_set>
#include <vector>
using namespace std;using Bits=__uint128_t;using U=uint32_t;
int pc(Bits x){return __builtin_popcountll((uint64_t)x)+__builtin_popcountll((uint64_t)(x>>64));}
int bit(Bits x){return (uint64_t)x?__builtin_ctzll((uint64_t)x):64+__builtin_ctzll((uint64_t)(x>>64));}
vector<int> rv(istream& in){int n;in>>n;vector<int> v(n);for(int& x:v)in>>x;return v;}
vector<vector<int>> rows(istream& in){int n;in>>n;vector<vector<int>> v(n);for(auto& r:v)r=rv(in);return v;}
template<class V>void arr(ostream& o,const V& v){o<<'[';bool f=true;for(auto x:v){if(!f)o<<',';f=false;o<<x;}o<<']';}
struct Saved {int pos=0,j=0;array<int,83>D{};};
struct Mark {size_t d,r;array<U,3> hv;};
struct Result {int status=0;vector<int> sigma,h;vector<vector<int>> pt;long long nodes=0;int depth=0;};
struct Engine {
 int naming=0,reverseOrder=0;long long namingBranches=0;vector<int> valueOrder,occ;int phaseOff=0,overA=-1;long long phaseCalls=0,phaseCells=0,phaseRounds=0;int maxSingleton=0,lastSingleton=0,rootSingleton=0;double phaseSeconds=0; int N,A,B,F,kind,P,L,K=2,reset=49,joinmutant=0,resetfault=0,hybrid=0,mutant=0,hmutant=0; vector<int> fb,end,origin,prior;vector<int> anchors; long long joins=0,joinRejects=0,buckets=0,bucketCaps=0;bool enumerate=false;Bits ALL;double seconds;
 vector<vector<int>> input,ct,crib;vector<int> suppliedSig,suppliedH,bank,act[2],align;
 vector<vector<vector<vector<int>>>> maps;array<Saved,18> s;
 array<Bits,83> q;U req[3][83][83]{};array<U,3> hv{};
 vector<pair<int,Bits>> dt;vector<tuple<int,int,int,U>> rt;
 long long nodes=0,looks=0,halls=0,memoHits=0,invalidLeaves=0;int maxdepth=0,maxh=0;vector<int> bestpos;
 chrono::steady_clock::time_point deadline;unordered_set<string> dead;set<string> keys;Result ans;
 void check(){if(chrono::steady_clock::now()>=deadline)throw runtime_error("CAP");}
 Mark mark(){return {dt.size(),rt.size(),hv};}
 void undo(Mark m){while(dt.size()>m.d){auto [g,v]=dt.back();dt.pop_back();q[g]=v;}while(rt.size()>m.r){auto [b,g,x,v]=rt.back();rt.pop_back();req[b][g][x]=v;}hv=m.hv;}
 void setq(int g,Bits v){if(q[g]!=v){dt.emplace_back(g,q[g]);q[g]=v;}}
 void setreq(int b,int g,int x,U v){if(req[b][g][x]!=v){rt.emplace_back(b,g,x,req[b][g][x]);req[b][g][x]=v;}}
 bool join(int f){
  // Reset is an overwrite, not equality with the discarded prefix phase.
  // Both segments share q, req and hv. The suffix starts at the reset image.
  if(joinmutant)return true;
  int b=fb[f];if(f>=B&&origin[f]!=(reset-align[b]%P+P)%P){joinRejects++;return false;}
  if(f<B&&s[f].pos==reset&&B+f<F){joins++;if(origin[B+f]!=(reset-align[b]%P+P)%P){joinRejects++;return false;}}
  return true;
 }
 vector<int> table(int f){return maps[fb[f]][s[f].pos>=reset][s[f].j];}
 void advance(int f,int v){s[f].j=(s[f].j+1+v)%P;s[f].pos++;}
 U other(int v){U z=0;for(int w=0;w<K;w++)if(w!=v)z|=hv[w];return z;}
 bool hall(){
  if(mutant)return true;halls++;array<int,83> owner;owner.fill(-1);vector<int> order;
  for(int g=0;g<N;g++)if(q[g]!=ALL)order.push_back(g);
  sort(order.begin(),order.end(),[&](int a,int b){return pc(q[a])<pc(q[b]);});
  auto aug=[&](auto&& self,int g,Bits& seen)->bool{Bits z=q[g]&~seen;while(z){int x=bit(z);z&=z-1;seen|=Bits(1)<<x;if(owner[x]<0||self(self,owner[x],seen)){owner[x]=g;return true;}}return false;};
  for(int g:order){Bits seen=0;if(!aug(aug,g,seen))return false;}return true;
 }
 bool naming_propagate(){
  bool change=true;while(change){change=false;auto nh=hv;array<int,83> one;one.fill(-1);
   for(int g=0;g<N;g++){
    Bits d=q[g];array<U,3> common;common.fill((U(1)<<A)-1);
    for(Bits z=d;z;z&=z-1){int x=bit(z);bool bad=false;for(int v=0;v<K;v++){
     if(req[v][g][x]&other(v))bad=true;
     for(int w=0;w<v;w++)if(req[v][g][x]&req[w][g][x])bad=true;
    }if(bad)d&=~(Bits(1)<<x);}
    if(!d)return false;if(d!=q[g]){setq(g,d);change=true;}
    for(Bits z=d;z;z&=z-1){int x=bit(z);for(int v=0;v<K;v++)common[v]&=req[v][g][x];}
    for(int v=0;v<K;v++)nh[v]|=common[v];
    if(!mutant&&pc(d)==1){int x=bit(d);if(one[x]>=0)return false;one[x]=g;}
   }
   for(int v=0;v<K;v++)for(int w=0;w<v;w++)if(nh[v]&nh[w])return false;
   if(nh!=hv){hv=nh;change=true;}
   if(!mutant)for(int g=0;g<N;g++)if(pc(q[g])>1){Bits d=q[g];for(int x=0;x<N;x++)if(one[x]>=0)d&=~(Bits(1)<<x);if(!d)return false;if(d!=q[g]){setq(g,d);change=true;}}
  }
  return hall();
 }

 // Each pass computes all legal local (phase,letter,step) tuples, intersects
 // forward and backward reachability, then projects necessary q/h support.
 // Correlations between different occurrences are relaxed, never invented.
 bool phasepass(){
  phaseCalls++;check();auto tick=chrono::steady_clock::now();
  array<Bits,83> nq=q;auto nh=hv;int singles=0;
  struct Cell {array<array<U,3>,13> t{};};
  for(int f=0;f<F;f++){
   int b=fb[f],st=f<B?0:min(reset,(int)ct[b].size()),n=end[f]-st;
   if(!n)continue;
   vector<Cell> cells(n);vector<U> fw(n+1),bw(n+1);
   for(int i=0;i<n;i++){
    int t=st+i,g=ct[b][t],cr=crib.empty()?-1:crib[b][t];
    for(int j=0;j<P;j++)for(int a=0;a<A;a++)if(cr<0||a==cr){
     if(overA==a&&b==0&&t==0&&j==0)continue; // test-only lost valid support
     int x=maps[b][t>=reset][j][a];if(!(q[g]&(Bits(1)<<x)))continue;
     U ab=U(1)<<a;
     for(int v=0;v<K;v++){
      bool bad=other(v)&ab;
      for(int w=0;w<K;w++)if(w!=v&&(req[w][g][x]&ab))bad=true;
      if(!bad)cells[i].t[j][v]|=ab;
     }
    }
   }
   fw[0]=U(1)<<origin[f];
   for(int i=0;i<n;i++){
    if(st+i==s[f].pos)fw[i]&=U(1)<<s[f].j;
    if(!fw[i])return false;
    for(int j=0;j<P;j++)if(fw[i]&(U(1)<<j))for(int v=0;v<K;v++)
     if(cells[i].t[j][v])fw[i+1]|=U(1)<<((j+1+v)%P);
   }
   if(st+n==s[f].pos)fw[n]&=U(1)<<s[f].j;
   if(!fw[n])return false;bw[n]=fw[n];
   for(int i=n-1;i>=0;i--){
    for(int j=0;j<P;j++)if(fw[i]&(U(1)<<j))for(int v=0;v<K;v++)
     if((bw[i+1]&(U(1)<<((j+1+v)%P)))&&cells[i].t[j][v])bw[i]|=U(1)<<j;
    if(!bw[i])return false;
   }
   for(int i=0;i<n;i++){
    int t=st+i,g=ct[b][t];Bits coordinates=0;U letters=0,steps=0;int pairs=0;
    for(int j=0;j<P;j++)if(bw[i]&(U(1)<<j)){
     U la=0;
     for(int v=0;v<K;v++)if(bw[i+1]&(U(1)<<((j+1+v)%P))){
      U aa=cells[i].t[j][v];if(aa)steps|=U(1)<<v;la|=aa;
     }
     pairs+=__builtin_popcount(la);letters|=la;
     for(U aa=la;aa;aa&=aa-1){int a=__builtin_ctz(aa);coordinates|=Bits(1)<<maps[b][t>=reset][j][a];}
    }
    if(!coordinates)return false;nq[g]&=coordinates;if(!nq[g])return false;
    if(pairs==1)singles++;
    // An optional letter cannot restrict that letter's reusable step.
    // When the letter is forced, every transition supports its remaining steps.
    if(__builtin_popcount(letters)==1&&__builtin_popcount(steps)==1){
     int a=__builtin_ctz(letters),v=__builtin_ctz(steps);nh[v]|=U(1)<<a;
    }
   }
   phaseCells+=n;
  }
  for(int v=0;v<K;v++)for(int w=0;w<v;w++)if(nh[v]&nh[w])return false;
  for(int g=0;g<N;g++)setq(g,nq[g]);hv=nh;
  lastSingleton=singles;maxSingleton=max(maxSingleton,singles);
  if(phaseCalls==1)rootSingleton=singles;
  phaseSeconds+=chrono::duration<double>(chrono::steady_clock::now()-tick).count();return true;
 }
 bool propagate(){
  if(phaseOff)return naming_propagate();
  while(true){phaseRounds++;auto before=dt.size();auto oldh=hv;
   if(!naming_propagate()||!phasepass())return false;
   if(before==dt.size()&&oldh==hv)return hall();
  }
 }
 // Injective phase charts give one letter per candidate coordinate.
 // Every consumed occurrence adds its reusable step requirement at that coordinate.
 Bits support(int f,int v,const vector<int>&T){
  int b=fb[f],g=ct[b][s[f].pos],cr=crib.empty()?-1:crib[b][s[f].pos];Bits d=0;
  for(int a=0;a<A;a++)if((cr<0||a==cr)&&!(other(v)&(U(1)<<a))){int x=T[a];bool bad=false;for(int w=0;w<K;w++)if(w!=v&&(req[w][g][x]&(U(1)<<a)))bad=true;if(!bad&&(q[g]&(Bits(1)<<x)))d|=Bits(1)<<x;}
  return d;
 }
 bool push(int f,int v){
  auto T=table(f);int g=ct[fb[f]][s[f].pos];Bits d=support(f,v,T);if(!d)return false;setq(g,d);
  for(int a=0;a<A;a++)if(d&(Bits(1)<<T[a]))setreq(v,g,T[a],req[v][g][T[a]]|(U(1)<<a));
  advance(f,v);if(!join(f))return false;return propagate();
 }
 bool look(int b,int left){
  if(!left||s[b].pos==end[b])return true;
  if((++looks&2047)==0)check();Saved old=s[b];
  for(int v=0;v<K;v++){Mark m=mark();bool ok=push(b,v)&&look(b,left-1);undo(m);s[b]=old;if(ok)return true;}return false;
 }
 string memokey(){
  string k;auto put=[&](uint64_t v){k.append((char*)&v,sizeof(v));};for(int v=0;v<K;v++)put(hv[v]);
  for(int f=0;f<F;f++){put(s[f].pos);put(s[f].j);put(origin[f]);put(end[f]);}
  for(int g=0;g<N;g++){put((uint64_t)q[g]);put((uint64_t)(q[g]>>64));for(Bits z=q[g];z;z&=z-1){int x=bit(z);bool any=false;for(int v=0;v<K;v++)any|=req[v][g][x]!=0;if(any){k.push_back(char(g));k.push_back(char(x));for(int v=0;v<K;v++)put(req[v][g][x]);}}k.push_back(char(255));}return k;
 }
 bool leaf(){
  vector<int> sig(N,-1),h(A);for(int g=0;g<N;g++){if(pc(q[g])!=1)throw logic_error("incomplete naming");sig[bit(q[g])]=g;}
  for(int a=0;a<A;a++){h[a]=0;for(int v=0;v<K;v++)if((hv[v]>>a)&1)h[a]=v;}
  if(find(sig.begin(),sig.end(),-1)!=sig.end()){
   invalidLeaves++;
   // Deliberately broken diagnostic mutant: caller must reject this non-key.
   if(mutant&&!enumerate){ans.status=1;ans.sigma=sig;ans.h=h;ans.pt=crib;return true;}return false;
  }
  if(joinmutant&&resetfault&&!enumerate){ans.status=1;ans.sigma=sig;ans.h=h;ans.pt=crib;return true;}
  // Literal physical replay of every complete leaf, using its completed naming/h.
  vector<vector<int>> pt(B);for(int b=0;b<B;b++){
   vector<int>D=sig;int j=0;
   for(int t=0;t<(int)ct[b].size();t++){
    if(t==reset)j=(reset-align[b]%P+P)%P;int a=-1;
    for(int z=0;z<A;z++){int g=kind?D[bank[z]]:sig[maps[b][t>=reset][j][z]];if(g==ct[b][t]&&(crib.empty()||crib[b][t]<0||crib[b][t]==z)){a=z;break;}}
    if(a<0)return false;pt[b].push_back(a);
    if(kind){auto old=D;for(int x=0;x<N;x++)D[x]=old[act[h[a]][x]];}else j=(j+1+h[a])%P;
   }
  }
  if(enumerate){ostringstream o;for(int v:sig)o<<v<<',';o<<'|';for(int v:h)o<<v;keys.insert(o.str());return false;}
  ans.status=1;ans.sigma=sig;ans.h=h;ans.pt=pt;return true;
 }
 bool finish(){
  ++nodes;check();int g=-1,c=1000;for(int z=0;z<N;z++)if(pc(q[z])>1&&pc(q[z])<c){g=z;c=pc(q[z]);}
  if(g>=0){for(Bits v=q[g];v;v&=v-1){Mark m=mark();setq(g,Bits(1)<<bit(v));if(propagate()&&finish())return true;undo(m);}return false;}
  U fixed=0;for(int v=0;v<K;v++)fixed|=hv[v];
  if(enumerate)for(int a=0;a<A;a++)if(!(fixed&(U(1)<<a))){for(int v=0;v<K;v++){Mark m=mark();hv[v]|=U(1)<<a;if(finish())return true;undo(m);}return false;}
  return leaf();
 }
 vector<int> action_order(int f){
  vector<int> order(K);iota(order.begin(),order.end(),0);vector<int> score(K,0);
  for(int z=0;z+4<(int)anchors.size();z+=5)for(int side=0;side<2;side++){
   int b=anchors[z+(side?2:0)],start=anchors[z+(side?3:1)],c=anchors[z+(side?0:2)],otherStart=anchors[z+(side?1:3)],len=anchors[z+4];
   if(fb[f]!=b)continue;int off=s[f].pos-start;if(off<0||off>=len)continue;
   int t=otherStart+off,peer=(t>=reset?B:0)+c;
   if(peer==f||peer>=F||s[peer].pos!=t||t>=end[peer])continue;
   auto T=table(f),V=table(peer);
   for(int v=0;v<K;v++){Bits d=support(f,v,T),e=support(peer,v,V);
    for(int a=0;a<A;a++)if((d&(Bits(1)<<T[a]))&&(e&(Bits(1)<<V[a])))score[v]++;
   }
  }
  stable_sort(order.begin(),order.end(),[&](int a,int b){return score[a]>score[b];});return order;
 }
 bool dfs(int depth){
  ++nodes;check();if(depth>maxdepth){maxdepth=depth;bestpos.clear();for(int f=0;f<F;f++)bestpos.push_back(s[f].pos-(f<B?0:reset));}U fixed=0;for(int v=0;v<K;v++)fixed|=hv[v];maxh=max(maxh,__builtin_popcount(fixed));

  // q[g] names a public ring coordinate, not a plaintext letter. The
  // training unigram order induces a complete public-chart coordinate order.
  // Every available coordinate is tried; frequency affects ordering only.
  if(naming){
   int g=-1,c=N+1;
   for(int z=0;z<N;z++)if(pc(q[z])>1){int n=pc(q[z]);
    if(n<c||(n==c&&(g<0||occ[z]>occ[g]))){g=z;c=n;}
   }
   if(g>=0){
    namingBranches++;
    for(int x:valueOrder)if(q[g]&(Bits(1)<<x)){
     Mark m=mark();setq(g,Bits(1)<<x);
     if(propagate()&&dfs(depth+1))return true;undo(m);
    }
    return false;
   }
  }
  int b=-1,bc=K+1,sc=1000;for(int z=0;z<F;z++)if(s[z].pos<end[z]){
   auto T=table(z);int nc=0,ns=0;for(int v=0;v<K;v++){Bits d=support(z,v,T);nc+=d!=0;ns+=pc(d);}if(nc==0)return false;
   if(nc<bc||(nc==bc&&ns<sc)){b=z;bc=nc;sc=ns;}
  }
  if(b<0)return finish();bool use=!enumerate&&depth<=192&&depth%8==0&&dead.size()<4096;string k;if(use){k=memokey();if(dead.count(k)){memoHits++;return false;}}
  Saved old=s[b];for(int v:action_order(b)){Mark m=mark();if(push(b,v)&&look(b,L-1)&&dfs(depth+1))return true;undo(m);s[b]=old;}
  if(use)dead.insert(std::move(k));return false;
 }
 Result run(vector<vector<int>> data,vector<vector<int>> cr){
  occ.assign(N,0);for(auto&r:data)for(int g:r)occ[g]++;
  ct=data;crib=cr;B=ct.size();F=2*B;hv.fill(0);memset(req,0,sizeof(req));q.fill(ALL);dt.clear();rt.clear();dead.clear();ans=Result{};
  fb.resize(F);end.resize(F);origin.resize(F);
  for(int f=0;f<F;f++){int b=f%B;fb[f]=b;s[f]=Saved{};origin[f]=f<B?0:(reset-align[b]%P+P+resetfault)%P;s[f].j=origin[f];s[f].pos=f<B?0:min(reset,(int)ct[b].size());end[f]=f<B?min(reset,(int)ct[b].size()):ct[b].size();}
  if(!suppliedSig.empty())for(int x=0;x<N;x++)q[suppliedSig[x]]=Bits(1)<<x;
  if(!suppliedH.empty())for(int a=0;a<A;a++)if(suppliedH[a]>=0)hv[suppliedH[a]]|=U(1)<<a;
  if(hmutant)hv[0]=(U(1)<<A)-1;
  long long before=nodes;try{bool ok=true;for(int f=0;f<F;f++)if(end[f]>s[f].pos||f<B)ok=ok&&join(f);if(ok&&propagate())dfs(0);}catch(runtime_error&){ans.status=2;}ans.nodes=nodes-before;ans.depth=maxdepth;return ans;
 }
};
vector<vector<int>> cut(vector<vector<int>> v,int h){vector<vector<int>> out;for(auto&r:v){if(h<=0)break;int z=min(h,(int)r.size());out.push_back(vector<int>(r.begin(),r.begin()+z));h-=z;}return out;}
void witness(ostream&o,const Result&r){o<<"\"sigma\":";arr(o,r.sigma);o<<",\"h\":";arr(o,r.h);o<<",\"plaintext\":[";bool f=true;for(auto&v:r.pt){if(!f)o<<',';f=false;arr(o,v);}o<<']';}
int main(int argc,char**argv){
 if(argc!=3)return 2;ifstream in(argv[1]);Engine e;int fd,en;in>>e.N>>e.A>>e.B>>e.kind>>e.P>>e.seconds>>e.L>>fd>>en>>e.mutant>>e.hmutant;in>>e.K>>e.reset>>e.joinmutant>>e.resetfault>>e.hybrid>>e.phaseOff>>e.overA>>e.naming>>e.reverseOrder;e.valueOrder=rv(in);if(e.reverseOrder)reverse(e.valueOrder.begin(),e.valueOrder.end());e.prior=rv(in);e.enumerate=en;e.ALL=(Bits(1)<<e.N)-1;
 e.anchors=rv(in);auto data=rows(in),crib=rows(in);e.suppliedSig=rv(in);e.suppliedH=rv(in);
 if(e.kind){e.bank=rv(in);e.act[0]=rv(in);e.act[1]=rv(in);}else{e.align=rv(in);e.maps.resize(e.B);for(auto&b:e.maps){b.resize(2);for(auto&p:b){p.resize(e.P);for(auto&j:p)j=rv(in);}}}
 if(!in)return 3;auto start=chrono::steady_clock::now();e.deadline=start+chrono::milliseconds((long)(1000*e.seconds));int n=0;for(auto&r:data)n+=r.size();Result r,last;int lo=0,hi=n+1;vector<tuple<int,int,long long>> trace;
 if(!fd&&e.hybrid){
  auto global=e.deadline;auto original=e.suppliedH;int bits=min(e.hybrid,(int)e.prior.size());bool capped=false;int count=1<<bits;
  for(int mask=0;mask<count;mask++){
   if(chrono::steady_clock::now()>=global){capped=true;break;}
   e.suppliedH=original.empty()?vector<int>(e.A,-1):original;bool conflict=false;
   for(int z=0;z<bits;z++){int a=e.prior[z],v=(mask>>z)&1;if(e.suppliedH[a]>=0&&e.suppliedH[a]!=v)conflict=true;e.suppliedH[a]=v;}
   if(conflict)continue;e.buckets++;e.deadline=min(global,chrono::steady_clock::now()+chrono::milliseconds(max(1L,(long)(1000*e.seconds/count))));
   auto z=e.run(data,crib);if(z.status==1){r=z;break;}if(z.status==2){capped=true;e.bucketCaps++;}
  }
  e.deadline=global;if(r.status!=1)r.status=capped?2:0;
 }else if(!fd)r=e.run(data,crib);else{
  // A capped probe is only a computational ceiling, never an UNSAT bound.
  // Divide time across horizons to retain finer SAT certificates when a
  // distant exponential target is hard. Only a literal UNSAT sets hi.
  auto global=e.deadline;int ceiling=n+1,target=min(64,n);double quota=min(15.0,max(.05,e.seconds/6));int probes=0;
  r.status=2;
  while(chrono::steady_clock::now()<global&&probes++<128){
   e.deadline=min(global,chrono::steady_clock::now()+chrono::milliseconds((long)(1000*quota)));
   auto z=e.run(cut(data,target),cut(crib,target));e.deadline=global;trace.emplace_back(target,z.status,z.nodes);
   if(z.status==1){lo=max(lo,target);last=z;if(ceiling<=lo)ceiling=n+1;if(target==n){r=z;break;}}
   else if(z.status==0){hi=min(hi,target);r.status=0;}
   else ceiling=min(ceiling,target);
   if(hi<=n){
    if(hi-lo<=1)break;
    // Try the exact UNSAT/SAT bisection first. A capped midpoint can
    // lower a temporary computational ceiling without changing hi.
    int top=min(hi,ceiling);
    if(top<=lo+1){target=lo+1;quota=max(.001,chrono::duration<double>(global-chrono::steady_clock::now()).count());}
    else target=(lo+top)/2;
   }else if(ceiling<=n){
    if(ceiling-lo<=1){target=ceiling;quota=max(.001,chrono::duration<double>(global-chrono::steady_clock::now()).count());}
    else target=(lo+ceiling)/2;
   }else target=min(n,max(lo+1,lo*2));
  }
  e.deadline=global;

 }
 ofstream out(argv[2]);out.precision(15);out<<"{\"status\":\""<<(r.status==1?"SAT":r.status==0?"UNSAT":"CAPPED")<<"\",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<",\"nodes\":"<<e.nodes<<",\"lookahead_nodes\":"<<e.looks<<",\"hall_calls\":"<<e.halls<<",\"memo_hits\":"<<e.memoHits<<",\"max_depth\":"<<e.maxdepth<<",\"max_h_fixed\":"<<e.maxh<<",\"deepest_body_positions\":";arr(out,e.bestpos);out<<",\"solved_horizon\":"<<(r.status==1?n:lo)<<",\"first_death_cell\":";if(fd&&hi-lo==1)out<<hi;else out<<"null";
 out<<",\"first_death_bracket\":["<<lo+1<<','<<hi<<"],\"trace\":[";bool f=true;for(auto[t,s,k]:trace){if(!f)out<<',';f=false;out<<"{\"horizon\":"<<t<<",\"status\":"<<s<<",\"nodes\":"<<k<<'}';}out<<']';
 if(r.status==1){out<<",\"exact_reencryption\":true,";witness(out,r);}else if(last.status==1){out<<",\"prefix_witness\":{";witness(out,last);out<<'}';}
 out<<",\"naming_branches\":"<<e.namingBranches;
 out<<",\"phase_calls\":"<<e.phaseCalls<<",\"phase_cells\":"<<e.phaseCells<<",\"phase_rounds\":"<<e.phaseRounds<<",\"phase_seconds\":"<<e.phaseSeconds<<",\"singleton_cells\":"<<e.lastSingleton<<",\"max_singleton_cells\":"<<e.maxSingleton<<",\"root_singleton_cells\":"<<e.rootSingleton;
 out<<",\"join_checks\":"<<e.joins<<",\"join_rejections\":"<<e.joinRejects<<",\"hybrid_buckets\":"<<e.buckets<<",\"hybrid_capped_buckets\":"<<e.bucketCaps<<",\"invalid_leaf_namings\":"<<e.invalidLeaves;
 if(en){out<<",\"keysets\":[";bool f=true;for(auto&k:e.keys){if(!f)out<<',';f=false;out<<'\"'<<k<<'\"';}out<<']';}out<<"}\n";
}
