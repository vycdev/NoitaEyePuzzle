// Exact two-action Noita puzzle decoder. No language score or answer input.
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
struct Mark {size_t d,r;U h0,h1;};
struct Result {int status=0;vector<int> sigma,h;vector<vector<int>> pt;long long nodes=0;int depth=0;};
struct Engine {
 int N,A,B,kind,P,L,mutant=0,hmutant=0;bool enumerate=false;Bits ALL;double seconds;
 vector<vector<int>> input,ct,crib;vector<int> suppliedSig,suppliedH,bank,act[2],align;
 vector<vector<vector<vector<int>>>> maps;array<Saved,9> s;
 array<Bits,83> q;U req[2][83][83]{},h0=0,h1=0;
 vector<pair<int,Bits>> dt;vector<tuple<int,int,int,U>> rt;
 long long nodes=0,looks=0,halls=0,memoHits=0,invalidLeaves=0;int maxdepth=0,maxh=0;vector<int> bestpos;
 chrono::steady_clock::time_point deadline;unordered_set<string> dead;set<string> keys;Result ans;
 void check(){if(chrono::steady_clock::now()>=deadline)throw runtime_error("CAP");}
 Mark mark(){return {dt.size(),rt.size(),h0,h1};}
 void undo(Mark m){while(dt.size()>m.d){auto [g,v]=dt.back();dt.pop_back();q[g]=v;}while(rt.size()>m.r){auto [b,g,x,v]=rt.back();rt.pop_back();req[b][g][x]=v;}h0=m.h0;h1=m.h1;}
 void setq(int g,Bits v){if(q[g]!=v){dt.emplace_back(g,q[g]);q[g]=v;}}
 void setreq(int b,int g,int x,U v){if(req[b][g][x]!=v){rt.emplace_back(b,g,x,req[b][g][x]);req[b][g][x]=v;}}
 vector<int> table(int b){
  if(kind==0){int j=s[b].pos==49?(49-align[b]%P+P)%P:s[b].j;return maps[b][s[b].pos>=49][j];}
  vector<int>T;for(int x:bank)T.push_back(s[b].D[x]);return T;
 }
 void advance(int b,int v){if(kind==0){if(s[b].pos==49)s[b].j=(49-align[b]%P+P)%P;s[b].j=(s[b].j+1+v)%P;}else{auto old=s[b].D;for(int x=0;x<N;x++)s[b].D[x]=old[act[v][x]];}s[b].pos++;}
 bool hall(){
  if(mutant)return true;halls++;array<int,83> owner;owner.fill(-1);vector<int> order;
  for(int g=0;g<N;g++)if(q[g]!=ALL)order.push_back(g);
  sort(order.begin(),order.end(),[&](int a,int b){return pc(q[a])<pc(q[b]);});
  auto aug=[&](auto&& self,int g,Bits& seen)->bool{Bits z=q[g]&~seen;while(z){int x=bit(z);z&=z-1;seen|=Bits(1)<<x;if(owner[x]<0||self(self,owner[x],seen)){owner[x]=g;return true;}}return false;};
  for(int g:order){Bits seen=0;if(!aug(aug,g,seen))return false;}return true;
 }
 bool propagate(){
  bool change=true;while(change){change=false;U nh0=h0,nh1=h1;array<int,83> one;one.fill(-1);
   for(int g=0;g<N;g++){
    Bits d=q[g],v=d;U common0=(U(1)<<A)-1,common1=common0;
    while(v){int x=bit(v);v&=v-1;U a=req[0][g][x],b=req[1][g][x];if((a&h1)||(b&h0)||(a&b))d&=~(Bits(1)<<x);}
    if(!d)return false;if(d!=q[g]){setq(g,d);change=true;}
    for(Bits z=d;z;z&=z-1){int x=bit(z);common0&=req[0][g][x];common1&=req[1][g][x];}
    nh0|=common0;nh1|=common1;
    if(!mutant&&pc(d)==1){int x=bit(d);if(one[x]>=0)return false;one[x]=g;}
   }
   if(nh0&nh1)return false;if(nh0!=h0||nh1!=h1){h0=nh0;h1=nh1;change=true;}
   if(!mutant)for(int g=0;g<N;g++)if(pc(q[g])>1){Bits d=q[g];for(int x=0;x<N;x++)if(one[x]>=0)d&=~(Bits(1)<<x);if(!d)return false;if(d!=q[g]){setq(g,d);change=true;}}
  }
  return hall();
 }
 // Every candidate coordinate accumulates all reusable-letter bit requirements.
 // This is an exact compressed representation of the consumed cell constraints.
 Bits support(int b,int v,const vector<int>&T){
  int g=ct[b][s[b].pos],cr=crib.empty()?-1:crib[b][s[b].pos];Bits d=0;
  for(int a=0;a<A;a++)if((cr<0||a==cr)&&!( (v==0?h1:h0)&(U(1)<<a))){int x=T[a];U r0=req[0][g][x],r1=req[1][g][x];if(!((v?r0:r1)&(U(1)<<a))&&(q[g]&(Bits(1)<<x)))d|=Bits(1)<<x;}
  return d;
 }
 bool push(int b,int v){
  auto T=table(b);int g=ct[b][s[b].pos];Bits d=support(b,v,T);if(!d)return false;setq(g,d);
  for(int a=0;a<A;a++)if(d&(Bits(1)<<T[a]))setreq(v,g,T[a],req[v][g][T[a]]|(U(1)<<a));
  if(!propagate())return false;advance(b,v);return true;
 }
 bool look(int b,int left){
  if(!left||s[b].pos==(int)ct[b].size())return true;
  if((++looks&2047)==0)check();Saved old=s[b];
  for(int v=0;v<2;v++){Mark m=mark();bool ok=push(b,v)&&look(b,left-1);undo(m);s[b]=old;if(ok)return true;}return false;
 }
 string memokey(){
  string k;auto put=[&](uint64_t v){k.append((char*)&v,sizeof(v));};put(h0);put(h1);
  for(int b=0;b<B;b++){put(s[b].pos);put(s[b].j);if(kind)for(int x=0;x<N;x++)k.push_back(char(s[b].D[x]));}
  for(int g=0;g<N;g++){put((uint64_t)q[g]);put((uint64_t)(q[g]>>64));for(Bits z=q[g];z;z&=z-1){int x=bit(z);if(req[0][g][x]||req[1][g][x]){k.push_back(char(g));k.push_back(char(x));put(req[0][g][x]);put(req[1][g][x]);}}k.push_back(char(255));}return k;
 }
 bool leaf(){
  vector<int> sig(N,-1),h(A);for(int g=0;g<N;g++){if(pc(q[g])!=1)throw logic_error("incomplete naming");sig[bit(q[g])]=g;}
  for(int a=0;a<A;a++)h[a]=(h1>>a)&1;
  if(find(sig.begin(),sig.end(),-1)!=sig.end()){
   invalidLeaves++;
   // Deliberately broken diagnostic mutant: caller must reject this non-key.
   if(mutant&&!enumerate){ans.status=1;ans.sigma=sig;ans.h=h;ans.pt=crib;return true;}return false;
  }
  // Literal physical replay of every complete leaf, using its completed naming/h.
  vector<vector<int>> pt(B);for(int b=0;b<B;b++){
   vector<int>D=sig;int j=0;
   for(int t=0;t<(int)ct[b].size();t++){
    if(!kind&&t==49)j=(49-align[b]%P+P)%P;int a=-1;
    for(int z=0;z<A;z++){int g=kind?D[bank[z]]:sig[maps[b][t>=49][j][z]];if(g==ct[b][t]&&(crib.empty()||crib[b][t]<0||crib[b][t]==z)){a=z;break;}}
    if(a<0)return false;pt[b].push_back(a);
    if(kind){auto old=D;for(int x=0;x<N;x++)D[x]=old[act[h[a]][x]];}else j=(j+1+h[a])%P;
   }
  }
  if(enumerate){ostringstream o;for(int v:sig)o<<v<<',';o<<'|';for(int v:h)o<<v;keys.insert(o.str());return false;}
  ans.status=1;ans.sigma=sig;ans.h=h;ans.pt=pt;return true;
 }
 bool finish(){
  if((++nodes&1023)==0)check();int g=-1,c=1000;for(int z=0;z<N;z++)if(pc(q[z])>1&&pc(q[z])<c){g=z;c=pc(q[z]);}
  if(g>=0){for(Bits v=q[g];v;v&=v-1){Mark m=mark();setq(g,Bits(1)<<bit(v));if(propagate()&&finish())return true;undo(m);}return false;}
  if(enumerate)for(int a=0;a<A;a++)if(!((h0|h1)&(U(1)<<a))){Mark m=mark();h0|=U(1)<<a;if(finish())return true;undo(m);m=mark();h1|=U(1)<<a;if(finish())return true;undo(m);return false;}
  return leaf();
 }
 bool dfs(int depth){
  if((++nodes&1023)==0)check();if(depth>maxdepth){maxdepth=depth;bestpos.clear();for(int b=0;b<B;b++)bestpos.push_back(s[b].pos);}maxh=max(maxh,__builtin_popcount(h0|h1));
  int b=-1,bc=3,sc=1000;for(int z=0;z<B;z++)if(s[z].pos<(int)ct[z].size()){
   auto T=table(z);int nc=0,ns=0;for(int v=0;v<2;v++){Bits d=support(z,v,T);nc+=d!=0;ns+=pc(d);}if(nc==0)return false;
   if(nc<bc||(nc==bc&&ns<sc)){b=z;bc=nc;sc=ns;}
  }
  if(b<0)return finish();bool use=!enumerate&&depth<=192&&depth%8==0&&dead.size()<4096;string k;if(use){k=memokey();if(dead.count(k)){memoHits++;return false;}}
  Saved old=s[b];for(int v=0;v<2;v++){Mark m=mark();if(push(b,v)&&look(b,L-1)&&dfs(depth+1))return true;undo(m);s[b]=old;}
  if(use)dead.insert(std::move(k));return false;
 }
 Result run(vector<vector<int>> data,vector<vector<int>> cr){
  ct=data;crib=cr;B=ct.size();h0=h1=0;memset(req,0,sizeof(req));q.fill(ALL);dt.clear();rt.clear();dead.clear();ans=Result{};
  for(int b=0;b<B;b++){s[b]=Saved{};iota(s[b].D.begin(),s[b].D.end(),0);}
  if(!suppliedSig.empty())for(int x=0;x<N;x++)q[suppliedSig[x]]=Bits(1)<<x;
  if(!suppliedH.empty())for(int a=0;a<A;a++)(suppliedH[a]?h1:h0)|=U(1)<<a;
  if(hmutant)h0=(U(1)<<A)-1;
  long long before=nodes;try{if(propagate())dfs(0);}catch(runtime_error&){ans.status=2;}ans.nodes=nodes-before;ans.depth=maxdepth;return ans;
 }
};
vector<vector<int>> cut(vector<vector<int>> v,int h){vector<vector<int>> out;for(auto&r:v){if(h<=0)break;int z=min(h,(int)r.size());out.push_back(vector<int>(r.begin(),r.begin()+z));h-=z;}return out;}
void witness(ostream&o,const Result&r){o<<"\"sigma\":";arr(o,r.sigma);o<<",\"h\":";arr(o,r.h);o<<",\"plaintext\":[";bool f=true;for(auto&v:r.pt){if(!f)o<<',';f=false;arr(o,v);}o<<']';}
int main(int argc,char**argv){
 if(argc!=3)return 2;ifstream in(argv[1]);Engine e;int fd,en;in>>e.N>>e.A>>e.B>>e.kind>>e.P>>e.seconds>>e.L>>fd>>en>>e.mutant>>e.hmutant;e.enumerate=en;e.ALL=(Bits(1)<<e.N)-1;
 auto data=rows(in),crib=rows(in);e.suppliedSig=rv(in);e.suppliedH=rv(in);
 if(e.kind){e.bank=rv(in);e.act[0]=rv(in);e.act[1]=rv(in);}else{e.align=rv(in);e.maps.resize(e.B);for(auto&b:e.maps){b.resize(2);for(auto&p:b){p.resize(e.P);for(auto&j:p)j=rv(in);}}}
 if(!in)return 3;auto start=chrono::steady_clock::now();e.deadline=start+chrono::milliseconds((long)(1000*e.seconds));int n=0;for(auto&r:data)n+=r.size();Result r,last;int lo=0,hi=n+1;vector<tuple<int,int,long long>> trace;
 if(!fd)r=e.run(data,crib);else{
  int target=min(64,n);while(true){auto z=e.run(cut(data,target),cut(crib,target));trace.emplace_back(target,z.status,z.nodes);if(z.status==1){lo=target;last=z;if(target==n){r=z;break;}target=min(n,target*2);}else if(z.status==0){hi=target;r.status=0;break;}else{r.status=2;break;}}
  while(hi<=n&&hi-lo>1){int t=(hi+lo)/2;auto z=e.run(cut(data,t),cut(crib,t));trace.emplace_back(t,z.status,z.nodes);if(z.status==1){lo=t;last=z;}else if(z.status==0)hi=t;else break;}
 }
 ofstream out(argv[2]);out.precision(15);out<<"{\"status\":\""<<(r.status==1?"SAT":r.status==0?"UNSAT":"CAPPED")<<"\",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<",\"nodes\":"<<e.nodes<<",\"lookahead_nodes\":"<<e.looks<<",\"hall_calls\":"<<e.halls<<",\"memo_hits\":"<<e.memoHits<<",\"max_depth\":"<<e.maxdepth<<",\"max_h_fixed\":"<<e.maxh<<",\"deepest_body_positions\":";arr(out,e.bestpos);out<<",\"solved_horizon\":"<<(r.status==1?n:lo)<<",\"first_death_cell\":";if(fd&&hi-lo==1)out<<hi;else out<<"null";
 out<<",\"first_death_bracket\":["<<lo+1<<','<<hi<<"],\"trace\":[";bool f=true;for(auto[t,s,k]:trace){if(!f)out<<',';f=false;out<<"{\"horizon\":"<<t<<",\"status\":"<<s<<",\"nodes\":"<<k<<'}';}out<<']';
 if(r.status==1){out<<",\"exact_reencryption\":true,";witness(out,r);}else if(last.status==1){out<<",\"prefix_witness\":{";witness(out,last);out<<'}';}
 out<<",\"invalid_leaf_namings\":"<<e.invalidLeaves;
 if(en){out<<",\"keysets\":[";bool f=true;for(auto&k:e.keys){if(!f)out<<',';f=false;out<<'\"'<<k<<'\"';}out<<']';}out<<"}\n";
}
