// Literal opening-text checks and free glyph naming for public puzzle rules.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using Clock=chrono::steady_clock;
struct State { array<int,83>d{};array<int,27>r{},order{};int q=0,b=-1,c=-1,h=0,v0=0,v1=0,j=0,dir=1,run=0,align=0; };
struct Model {
 int n,A,type,k;string name;vector<int>bank,units;vector<vector<int>>U,C;vector<int>sizes,context;
 void read(){cin>>n>>A>>type>>k>>name;int z;cin>>z;bank.resize(z);for(int &v:bank)cin>>v;cin>>z;U.assign(z,vector<int>(n));for(auto &r:U)for(int &v:r)cin>>v;C.assign(9,vector<int>(n));for(auto&r:C)for(int&v:r)cin>>v;sizes.resize(A);for(int &v:sizes)cin>>v;cin>>z;context.resize(z);for(int&v:context)cin>>v;}
 State initial()const{State s;iota(s.d.begin(),s.d.end(),0);iota(s.order.begin(),s.order.end(),0);if(type==1)s.q=n-1;return s;}
 int mod(int x,int m)const{return (x%m+m)%m;}
 int mul(int key)const{return units[mod(key,units.size())];}
 bool round2()const{return name=="PAIR_INVOLUTION"||name=="EUCLID_READER"||name=="DIGRAPH_WEAVE"||name=="CONTEXT_SLOPE"||name=="COCHAIN_POLY"||name=="COCHAIN_TRIANGLE"||name=="LAG_DIFFERENCE"||name=="RUN_EDGE";}
 int raw(const State&s,int a,int t)const {
  if(type==0)return s.d[bank[a]];
  if(type==2){int off=0;for(int x=0;x<a;x++)off+=sizes[x];if(name=="EDGE_ROTORS")return off+s.r[a];return off+mod(t+k*a,sizes[a]);}
  int M=n-1,m=mul(k),r=0;
  if(round2()){
   if(name=="PAIR_INVOLUTION"||name=="EUCLID_READER"||name=="DIGRAPH_WEAVE")r=context[((s.b+1)*(A+1)+s.c+1)*M+mod(m*a,M)];
   else if(name=="CONTEXT_SLOPE")r=mod(mul(mod(s.b+1+k,4))*a+(s.b+1)*(s.c+2),M);
   else if(name=="COCHAIN_POLY")r=mod(m*a+(s.b+1)*(s.b+1)+k*(s.b+1),M);
   else if(name=="COCHAIN_TRIANGLE")r=mod(m*a+(s.b+1)*(s.b+2)/2+k*((s.b+1)%3),M);
   else if(name=="LAG_DIFFERENCE")r=mod(m*(a+s.b-s.c),M);
   else r=mod(m*a+(s.b+1)*(1+min(4,s.run)),M);
   return mod(s.q+1+r,n);
  }
  int shift=0,aa=a;
  if(name=="VOICE_SERVICE"||name=="ALT_VOICES")shift=s.j?s.v1:s.v0;
  else if(name=="TRIGRAM_COMPASS")shift=(s.b+1)*(s.c+1)+(s.b-s.c)*(s.b-s.c)+t;
  else if(name=="WALK_REFRACT")shift=s.h;
  else if(name=="PAIR_POLY")shift=(s.b+1)*(s.b+1)+k*(s.b+1);
  else if(name=="PAIR_TRIANGLE")shift=(s.b+1)*(s.b+2)/2+k*((s.b+1)%3);
  else if(name=="TWO_STEP")shift=s.b+1+k*(s.c+1)*(s.c+1);
  else if(name=="RANK_RECENCY"){shift=(s.b+1)*(s.b+2);for(int x=0;x<A;x++)if(s.order[x]==a)aa=x;}
  else {cerr<<"Unsupported model "<<name<<endl;exit(3);}
  r=mod(m*aa+shift,M);int at=0;
  // Nonround2's chart is a public ordering with the previous site deleted.
  for(int x=0;x<n;x++){int z=C[t>=49?bod:0][x];if(z==s.q)continue;if(at++==r)return z;}
  exit(4);
 }
 mutable int bod=0;
 int emit(const State&s,int a,int t,int b)const {bod=b;int z=raw(s,a,t);if(type==0)return t<49?z:C[b][z];if(type==1&&round2())return t<49?z:mod(C[b][z]+s.align,n);if(type==2)return t<49?z:C[b][z];return z;}
 void advance(State&s,int a,int t,int b)const {
  bod=b;
  if(type==0){auto old=s.d;const auto &p=U[U.size()==size_t(A)?a:a%2];for(int x=0;x<n;x++)s.d[x]=old[p[x]];return;}
  if(type==2){if(name=="EDGE_ROTORS"){for(int x=0;x<A;x++)s.r[x]=mod(s.r[x]+(x==a?1:1+(x+1)*(s.b+1)+(a+1)*(a+1)+k*x),sizes[x]);}s.b=a;return;}
  int z=raw(s,a,t),physical=emit(s,a,t,b),M=n-1;
  if(name=="VOICE_SERVICE"||name=="ALT_VOICES"){
   int &v=s.j?s.v1:s.v0;v=mod(v+1+(a+1)*(a+1)+(s.b+1),M);
   if(name=="VOICE_SERVICE")s.j=((a==0||a==4||a==8||a==14||a==20)+(a!=s.b))%2;else s.j^=1;
  }
  if(name=="WALK_REFRACT")s.h=mod(s.h+1+(a+1)*(a+1)+k*(a==0||a==4||a==8||a==14||a==20),M);
  if(round2()&&t==48)s.align=mod(physical-C[b][z],n);
  s.q=z;s.run=a==s.b?s.run+1:1;s.c=s.b;s.b=a;
  array<int,27>o=s.order;int at=0;s.order[at++]=a;for(int x=0;x<A;x++)if(o[x]!=a)s.order[at++]=o[x];
 }
};
vector<vector<int>> rows(){int b;cin>>b;vector<vector<int>>out(b);for(auto&r:out){int n;cin>>n;r.resize(n);for(int&v:r)cin>>v;}return out;}
void jvec(const vector<int>&v){cout<<'[';for(size_t i=0;i<v.size();i++){if(i)cout<<',';cout<<v[i];}cout<<']';}
void jrows(const vector<vector<int>>&v){cout<<'[';for(size_t i=0;i<v.size();i++){if(i)cout<<',';jvec(v[i]);}cout<<']';}
int check(const vector<vector<int>>&orig,const vector<vector<int>>&ct,int n,bool inject=true){vector<int>N(n,-1),iv(n,-1);for(size_t b=0;b<orig.size();b++)for(size_t t=0;t<orig[b].size();t++){int z=orig[b][t],g=ct[b][t];if((N[z]>=0&&N[z]!=g)||(inject&&iv[g]>=0&&iv[g]!=z))return -1;N[z]=g;iv[g]=z;}return count_if(N.begin(),N.end(),[](int x){return x>=0;});}
vector<vector<int>> origins(const Model&m,const vector<vector<int>>&pt){vector<vector<int>>out;for(size_t b=0;b<pt.size();b++){auto s=m.initial();vector<int>r;for(size_t t=0;t<pt[b].size();t++){int a=pt[b][t];r.push_back(m.emit(s,a,t,b));m.advance(s,a,t,b);}out.push_back(r);}return out;}
int checkpath(const Model&m,const vector<vector<int>>&pt,const vector<vector<int>>&ct){array<int,83>N,iv;N.fill(-1);iv.fill(-1);int count=0;for(size_t b=0;b<pt.size();b++){auto s=m.initial();for(size_t t=0;t<pt[b].size();t++){int a=pt[b][t],z=m.emit(s,a,t,b),g=ct[b][t];if((N[z]>=0&&N[z]!=g)||(iv[g]>=0&&iv[g]!=z))return -1;if(N[z]<0)count++;N[z]=g;iv[g]=z;m.advance(s,a,t,b);}}return count;}
struct Puzzle {vector<State>s;vector<int>at,N,iv;vector<vector<int>>pt;};
struct Solver {
 Model m;vector<vector<int>>ct,crib;long long nodes=0,cap=0,solutions=0;int maxout;bool capped=false;double seconds;Clock::time_point begin;vector<Puzzle>out;
 void dfs(Puzzle p){
  if(capped)return;if(++nodes>cap||((nodes&255)==0&&chrono::duration<double>(Clock::now()-begin).count()>=seconds)){capped=true;return;}
  for(;;){bool progress=false,done=true;int best=-1;vector<int>opts;
   for(size_t b=0;b<ct.size();b++){
    int t=p.at[b];if(t==int(ct[b].size()))continue;done=false;int g=ct[b][t];vector<int>o;
    for(int a=0;a<m.A;a++){int z=m.emit(p.s[b],a,t,b);if((p.N[z]<0||p.N[z]==g)&&(p.iv[g]<0||p.iv[g]==z))o.push_back(a);}
    if(o.empty())return;
    if(o.size()==1){int a=o[0],z=m.emit(p.s[b],a,t,b);p.N[z]=g;p.iv[g]=z;p.pt[b].push_back(a);m.advance(p.s[b],a,t,b);p.at[b]++;progress=true;break;}
    if(best<0||o.size()<opts.size()){best=b;opts=o;}
   }
   if(done){solutions++;if(int(out.size())<maxout)out.push_back(p);return;}
   if(progress)continue;
   int b=best,t=p.at[b],g=ct[b][t];
   for(int a:opts){Puzzle q=p;int z=m.emit(q.s[b],a,t,b);q.N[z]=g;q.iv[g]=z;q.pt[b].push_back(a);m.advance(q.s[b],a,t,b);q.at[b]++;dfs(move(q));if(capped)return;}
   return;
  }
 }
 void run(){begin=Clock::now();Puzzle p;p.N.assign(m.n,-1);p.iv.assign(m.n,-1);p.at.assign(ct.size(),0);p.pt=crib;for(size_t b=0;b<ct.size();b++){p.s.push_back(m.initial());for(size_t t=0;t<crib[b].size();t++){int a=crib[b][t],z=m.emit(p.s[b],a,t,b),g=ct[b][t];if((p.N[z]>=0&&p.N[z]!=g)||(p.iv[g]>=0&&p.iv[g]!=z)){print();return;}p.N[z]=g;p.iv[g]=z;m.advance(p.s[b],a,t,b);p.at[b]++;}}dfs(move(p));print();}
 void print(){cout<<"{\"status\":\""<<(capped?"CAPPED":solutions?"COMPLETE":"EMPTY")<<"\",\"nodes\":"<<nodes<<",\"solutions\":"<<solutions<<",\"seconds\":"<<chrono::duration<double>(Clock::now()-begin).count()<<",\"outputs\":[";for(size_t i=0;i<out.size();i++){if(i)cout<<',';auto p=out[i];vector<int>freeg;for(int g=0;g<m.n;g++)if(p.iv[g]<0)freeg.push_back(g);int at=0;for(int z=0;z<m.n;z++)if(p.N[z]<0)p.N[z]=freeg[at++];cout<<"{\"naming\":";jvec(p.N);cout<<",\"plaintext\":";jrows(p.pt);cout<<'}';}cout<<"]}\n";}
};
int main(){ios::sync_with_stdio(false);cin.tie(nullptr);string mode;cin>>mode;
 if(mode=="CHECK"||mode=="CHECK_MUTANT"){int n,k;cin>>n>>k;for(int i=0;i<k;i++){auto o=rows(),ct=rows();cout<<check(o,ct,n,mode=="CHECK")<<'\n';}return 0;}
 if(mode=="BATCH"){
  auto ct=rows();int jobs;cin>>jobs;vector<vector<vector<int>>>menu;for(int i=0;i<jobs;i++)menu.push_back(rows());int models;double limit;cin>>models>>limit;auto begin=Clock::now();
  for(int mi=0;mi<models;mi++){
   if(chrono::duration<double>(Clock::now()-begin).count()>=limit)break;
   Model m;m.read();for(int x=1;x<m.n-1;x++)if(gcd(x,m.n-1)==1)m.units.push_back(x);
   auto start=Clock::now();cout<<"{\"index\":"<<mi<<",\"calls\":"<<jobs<<",\"legal\":[";bool first=true;
   for(int i=0;i<jobs;i++){int x=checkpath(m,menu[i],ct);if(x>=0){if(!first)cout<<',';first=false;cout<<'['<<i<<','<<x<<']';}}
   cout<<"],\"seconds\":"<<chrono::duration<double>(Clock::now()-start).count()<<"}\n"<<flush;
  }
  return 0;
 }
 Model m;m.read();for(int x=1;x<m.n-1;x++)if(gcd(x,m.n-1)==1)m.units.push_back(x);
 if(mode=="PATH"){auto pt=rows();jrows(origins(m,pt));cout<<'\n';return 0;}
 if(mode=="SOLVE"){Solver s;s.m=m;s.ct=rows();s.crib=rows();cin>>s.cap>>s.seconds>>s.maxout;s.run();return 0;}
 if(mode=="SCAN"){auto ct=rows();int jobs;cin>>jobs;cout<<"{\"calls\":"<<jobs<<",\"legal\":[";bool first=true;for(int i=0;i<jobs;i++){auto pt=rows();int x=checkpath(m,pt,ct);if(x>=0){if(!first)cout<<',';first=false;cout<<'['<<i<<','<<x<<']';}}cout<<"]}\n";return 0;}
 return 2;
}
