// Single-thread numerical library. No file IO, equation solver, or answer access.
#include <algorithm>
#include <array>
#include <cmath>
#include <ctime>
#include <cstdint>
#include <cstring>
#include <numeric>
#include <random>
#include <vector>
using namespace std;
constexpr int NN=83,AA=30,LL=1600;
struct Key{int n,a,m,f;array<int,NN> R,S,F;array<array<int,NN>,AA> U;array<array<int,64>,AA>P;};
struct State{array<int,NN>d,l2c,c2l;};
struct Result{int depth=0;long long nodes=0;bool capped=false;array<int,NN> bind;array<int,LL>text;};
struct Decoder{
 int n,a,L,cap;vector<int> ct,body,end;array<int,36> prefix;const Key*k;Result res;array<int,LL>path;bool stop=false;bool requireTree=false;
 Decoder(const Key&key,const int*lens,const int*c,int nodecap):n(key.n),a(key.a),cap(nodecap),k(&key){L=0;for(int b=0;b<9;b++){for(int t=0;t<lens[b];t++){ct.push_back(c[L++]);body.push_back(b);end.push_back(t==lens[b]-1);}}res.bind.fill(-1);res.text.fill(-1);}
 bool treeOK(){int z=0,offset[10]={0};for(int t=0;t<L;t++)offset[body[t]+1]++;for(int b=1;b<10;b++)offset[b]+=offset[b-1];for(int b=0;b<9;b++)for(int q=b+1;q<9;q++){int x=offset[b],y=offset[q],l=0;while(x+l<offset[b+1]&&y+l<offset[q+1]&&path[x+l]==path[y+l])l++;if(l!=prefix[z++])return false;}return true;}
 void dfs(State s,int depth){
  if(stop)return;
  if(res.nodes>=cap){res.capped=true;stop=true;return;}res.nodes++;
  if(depth>res.depth){res.depth=depth;res.bind=s.l2c;copy(path.begin(),path.begin()+depth,res.text.begin());}
  if(depth==L){if(!requireTree||treeOK()){res.bind=s.l2c;res.text=path;stop=true;}return;}
  int label=ct[depth],card=s.l2c[label];
  for(int j=0;j<a;j++){
   int c=s.d[k->R[j]];
   if(card>=0?c!=card:s.c2l[c]>=0)continue;
   State t=s;if(card<0){t.l2c[label]=c;t.c2l[c]=label;}
   path[depth]=j;
   if(end[depth])iota(t.d.begin(),t.d.begin()+n,0);else for(int x=0;x<n;x++)t.d[x]=s.d[k->U[j][x]];
   dfs(t,depth+1);if(stop)return;
  }
 }
 Result run(bool tree=false,const int*pre=nullptr){requireTree=tree;if(pre)copy(pre,pre+36,prefix.begin());State s;iota(s.d.begin(),s.d.begin()+n,0);s.l2c.fill(-1);s.c2l.fill(-1);dfs(s,0);return res;}
 Result beam(int width){
  vector<State> states(1);iota(states[0].d.begin(),states[0].d.begin()+n,0);states[0].l2c.fill(-1);states[0].c2l.fill(-1);
  for(int depth=0;depth<L;depth++){
   vector<State> next;bool pruned=false;
   for(auto &s:states){res.nodes++;int label=ct[depth],card=s.l2c[label];for(int j=0;j<a;j++){int c=s.d[k->R[j]];if(card>=0?c!=card:s.c2l[c]>=0)continue;State t=s;if(card<0){t.l2c[label]=c;t.c2l[c]=label;}if(end[depth])iota(t.d.begin(),t.d.begin()+n,0);else for(int x=0;x<n;x++)t.d[x]=s.d[k->U[j][x]];if((int)next.size()<width)next.push_back(t);else pruned=true;}}
   res.capped|=pruned;if(next.empty())break;res.depth=depth+1;states.swap(next);
  }return res;
 }
};
Key unpack(int n,int a,int m,int f,const int*R,const int*S,const int*P,const int*F){Key k;k.n=n;k.a=a;k.m=m;k.f=f;copy(R,R+a,k.R.begin());copy(S,S+n,k.S.begin());copy(F,F+f,k.F.begin());for(int j=0;j<a;j++){copy(P+j*2*m,P+(j+1)*2*m,k.P[j].begin());k.U[j]=k.S;for(int q=0;q<m;q++)swap(k.U[j][P[j*2*m+2*q]],k.U[j][P[j*2*m+2*q+1]]);}return k;}
bool legal(const Key&k){for(int j=0;j<k.a;j++){for(int i=0;i<j;i++)if(k.R[i]==k.R[j])return false;for(int q=0;q<k.a;q++)if(k.U[j][k.R[q]]==k.R[j])return false;}return true;}
int distance(const Key&k,const int*lens,const int*ct){int at=0,D=0;for(int b=0;b<9;b++){array<int,NN>d; iota(d.begin(),d.begin()+k.n,0);bool alive=true;for(int t=0;t<lens[b];t++){int c=ct[at++];if(!alive)continue;int j=0;while(j<k.a&&d[k.R[j]]!=c)j++;if(j==k.a){alive=false;continue;}D++;auto old=d;for(int x=0;x<k.n;x++)d[x]=old[k.U[j][x]];}}return D;}
extern "C" void evaluate773(int n,int a,int m,int f,const int*lens,const int*ct,const int*R,const int*S,const int*P,const int*F,int cap,int beam,long long*out,int*bind,int*text){Key k=unpack(n,a,m,f,R,S,P,F);Decoder d(k,lens,ct,cap);Result r=beam?d.beam(beam):d.run();out[0]=r.depth;out[1]=r.nodes;out[2]=r.capped;out[3]=distance(k,lens,ct);copy(r.bind.begin(),r.bind.begin()+n,bind);copy(r.text.begin(),r.text.begin()+d.L,text);}
struct RNG{mt19937_64 g;RNG(uint64_t s):g(s){}int below(int n){return uniform_int_distribution<int>(0,n-1)(g);}double real(){return generate_canonical<double,53>(g);}template<class T>void shuffle(T&x){std::shuffle(x.begin(),x.end(),g);}};
Key randomkey(int n,int a,int m,int f,RNG&r){
 Key k;k.n=n;k.a=a;k.m=m;k.f=f;vector<int>sites(n);iota(sites.begin(),sites.end(),0);r.shuffle(sites);copy(sites.begin(),sites.begin()+a,k.R.begin());copy(sites.begin(),sites.begin()+f,k.F.begin());array<bool,NN>in{};vector<int>vF,vG;for(int i=0;i<f;i++)in[k.F[i]]=true;for(int x=0;x<n;x++)(in[x]?vF:vG).push_back(x);iota(k.S.begin(),k.S.begin()+n,0);auto xF=vF,xG=vG;r.shuffle(xF);r.shuffle(xG);for(int i=0;i<f;i++)k.S[vF[i]]=xF[i];for(int i=0;i<n-f;i++)k.S[vG[i]]=xG[i];r.shuffle(xF);r.shuffle(xG);for(int i=0;i<min(f,n-f);i++)if(r.real()<.015673386)swap(k.S[xF[i]],k.S[xG[i]]);
 for(int j=0;j<a;j++){for(;;){k.U[j]=k.S;for(int q=0;q<m;q++){int x=r.below(n);bool cross=r.real()<.015673386;auto&region=(in[x]^cross)?vF:vG;int y;do{y=region[r.below(region.size())];}while(y==x);k.P[j][2*q]=x;k.P[j][2*q+1]=y;swap(k.U[j][x],k.U[j][y]);}bool ok=true;for(int i=0;i<a;i++)if(k.U[j][k.R[i]]==k.R[j])ok=false;if(ok)break;}}
 // Same identity-deck coordinate law as historical make_key: random conjugation.
 vector<int>D(n),iv(n);iota(D.begin(),D.end(),0);r.shuffle(D);for(int i=0;i<n;i++)iv[D[i]]=i;Key t=k;for(int j=0;j<a;j++)t.R[j]=D[k.R[j]];for(int i=0;i<f;i++)t.F[i]=D[k.F[i]];for(int x=0;x<n;x++)t.S[x]=D[k.S[iv[x]]];for(int j=0;j<a;j++){for(int x=0;x<n;x++)t.U[j][x]=D[k.U[j][iv[x]]];for(int q=0;q<2*m;q++)t.P[j][q]=D[k.P[j][q]];}return t;
}
bool mutationMoved=true;
Key mutate(const Key&k,RNG&r,int kind){
 mutationMoved=true;
 auto rebuild=[&](Key&t){for(int j=0;j<k.a;j++){t.U[j]=t.S;for(int q=0;q<k.m;q++)swap(t.U[j][t.P[j][2*q]],t.U[j][t.P[j][2*q+1]]);}};
 auto reader=[&](int j,int y){Key t=k;t.R[j]=y;vector<int>f;for(int i=0;i<k.a;i++)f.push_back(t.R[i]);for(int x=0;(int)f.size()<k.f;x++)if(find(f.begin(),f.end(),x)==f.end())f.push_back(x);copy(f.begin(),f.end(),t.F.begin());return t;};
 if(kind==2){vector<pair<int,int>>v;for(int j=0;j<k.a;j++)for(int y=0;y<k.n;y++){bool used=false;for(int i=0;i<k.a;i++)if(k.R[i]==y)used=true;if(!used){Key t=reader(j,y);if(legal(t))v.emplace_back(j,y);}}if(v.empty()){mutationMoved=false;return k;}auto z=v[r.below(v.size())];return reader(z.first,z.second);}
 for(;;){Key t=k;if(kind==0){int j=r.below(k.a),q=r.below(k.m),x=r.below(k.n),y;do{y=r.below(k.n);}while(y==x);int ox=k.P[j][2*q],oy=k.P[j][2*q+1];if((x==ox&&y==oy)||(x==oy&&y==ox))continue;t.P[j][2*q]=x;t.P[j][2*q+1]=y;}else{int x=r.below(k.n),y;do{y=r.below(k.n);}while(y==x);swap(t.S[x],t.S[y]);}rebuild(t);if(legal(t))return t;}
}
void pack(const Key&k,int*out){int at=0;for(int i=0;i<k.a;i++)out[at++]=k.R[i];for(int i=0;i<k.n;i++)out[at++]=k.S[i];for(int j=0;j<k.a;j++)for(int q=0;q<2*k.m;q++)out[at++]=k.P[j][q];for(int i=0;i<k.f;i++)out[at++]=k.F[i];}
extern "C" void random773(int n,int a,int m,int f,uint64_t seed,int*out){RNG r(seed);pack(randomkey(n,a,m,f,r),out);}
extern "C" int mutate773(int n,int a,int m,int f,const int*R,const int*S,const int*P,const int*F,uint64_t seed,int dose,int kind,int*out){RNG r(seed);Key k=unpack(n,a,m,f,R,S,P,F);for(int d=0;d<dose;d++){int typ=kind<0?r.below(10):kind;typ=kind<0?(typ<7?0:typ<9?1:2):kind;Key next=mutate(k,r,typ);if(!mutationMoved){if(kind>=0){pack(k,out);return d;}d--;continue;}k=next;}pack(k,out);return dose;}
// Stateful input-only annealer, returned full-depth candidates are finished in Python.
struct Search{Key k,bestk;RNG r;int score=0,best=0,stale=0,schedule=0;bool supplied=false;long long evals=0,nodes=0,restarts=0;Search(int n,int a,int m,int f,uint64_t seed,int sc):r(seed),schedule(sc){k=randomkey(n,a,m,f,r);bestk=k;}};
extern "C" void* newsearch773(int n,int a,int m,int f,uint64_t seed,int schedule){return new Search(n,a,m,f,seed,schedule);}
extern "C" void deletesearch773(void*s){delete (Search*)s;}
extern "C" void initsearch773(void*s,const int*R,const int*S,const int*P,const int*F){Search&t=*(Search*)s;t.k=unpack(t.k.n,t.k.a,t.k.m,t.k.f,R,S,P,F);t.score=-1;t.stale=0;t.supplied=true;}
extern "C" int stepsearch773(void*s,const int*lens,const int*ct,int cap,int count,long long*stats,int*keyout,int*bind,int*text){Search&t=*(Search*)s;int found=0;for(int i=0;i<count;i++){
 if((t.evals==0&&!t.supplied)||t.stale>=(t.schedule==0?2000:t.schedule==1?10000:500)) {t.k=randomkey(t.k.n,t.k.a,t.k.m,t.k.f,t.r);t.score=-1;t.stale=0;t.restarts++;}
 if(t.score<0){Decoder dec(t.k,lens,ct,cap);auto d=dec.run();t.score=d.depth;t.evals++;t.nodes+=d.nodes;}
 int typ=t.r.below(10);typ=typ<7?0:typ<9?1:2;Key cand=t.schedule==3?randomkey(t.k.n,t.k.a,t.k.m,t.k.f,t.r):mutate(t.k,t.r,typ);if(t.schedule==3)t.restarts++;Decoder dec(cand,lens,ct,cap);auto d=dec.run();t.evals++;t.nodes+=d.nodes;t.stale++;
 if(d.depth>t.best){t.best=d.depth;t.bestk=cand;}
 double temperature=t.schedule==0?max(.1,2.0*(1-(t.stale%2000)/2000.0)):t.schedule==1?1.0:.25;
 bool improve=d.depth>t.score;if(improve||t.r.real()<exp(min(0.0,(d.depth-t.score)/temperature))){t.k=cand;t.score=d.depth;if(improve)t.stale=0;}
 if(d.depth==dec.L){pack(cand,keyout);copy(d.bind.begin(),d.bind.begin()+cand.n,bind);copy(d.text.begin(),d.text.begin()+dec.L,text);found=1;break;}
 }stats[0]=t.evals;stats[1]=t.nodes;stats[2]=t.restarts;stats[3]=t.best;stats[4]=t.score;return found;}
