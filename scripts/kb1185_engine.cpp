// Exact prefix legality and language ordering for a synthetic deck puzzle.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <functional>
#include <iostream>
#include <numeric>
#include <queue>
#include <string>
#include <vector>
using namespace std;
using Clock=chrono::steady_clock;
struct Event{int mask,depth,g,truth,forced;};
struct State{
 array<uint8_t,747> deck{};array<int8_t,83> name{},inv{};array<int8_t,27> h{};
 array<uint8_t,1027> text{};array<int,9> ctx{},len{};
 array<uint64_t,2> freeSites{},freeGlyphs{};
 double score=0;bool truth=true;
};
struct Choice{double score;uint64_t serial;int parent,a,c,site;bool truth;};
struct Better{bool operator()(const Choice&a,const Choice&b)const{return a.score!=b.score?a.score>b.score:a.serial<b.serial;}};
int n,A,K,nb,N,mode,W,maxDisc;double cap;bool uniformLM;
array<int,27> bank;array<array<int,83>,3> U;vector<Event> events;
array<int,5> powers{1,27,729,19683,531441};vector<vector<float>> lm(5);
Clock::time_point started;uint64_t nodes=0,serialN=0;bool timed=false,pruned=false;int deepest=0;
vector<State> leaves;vector<array<long long,4>> traces; // depth, width, true rank, true copies
inline double elapsed(){return chrono::duration<double>(Clock::now()-started).count();}
inline bool expired(){if((nodes&1023)==0 && elapsed()>cap)timed=true;return timed;}
// Domains are singleton when fixed and the identical free-glyph bitset otherwise.
// Hall matching is exact: no singleton collision and equal free cardinalities.
bool hall(const State&s){int xs=0,ys=0;for(int i=0;i<n;i++){xs+=s.name[i]<0;ys+=s.inv[i]<0;if(s.name[i]>=0 && s.inv[s.name[i]]!=i)return false;}
 return xs==ys && xs==__builtin_popcountll(s.freeSites[0])+__builtin_popcountll(s.freeSites[1]) && ys==__builtin_popcountll(s.freeGlyphs[0])+__builtin_popcountll(s.freeGlyphs[1]);}
vector<Choice> options(const State&s,int e,int parent){
 const auto&v=events[e];int b=__builtin_ctz((unsigned)v.mask);vector<Choice> out;out.reserve(A*K);
 for(int a=0;a<A;a++){
  if(v.forced>=0 && a!=v.forced)continue;
  int site=s.deck[b*83+bank[a]];
  if((s.name[site]>=0 && s.name[site]!=v.g)||(s.inv[v.g]>=0 && s.inv[v.g]!=site))continue;
  double score=s.score+(uniformLM?-log(double(A)):lm[s.len[b]][s.ctx[b]*A+a]);
  int lo=s.h[a]<0?0:s.h[a],hi=s.h[a]<0?K:lo+1;
  for(int c=lo;c<hi;c++)out.push_back({score,serialN++,parent,a,c,site,s.truth&&(v.truth<0||a==v.truth)});
 }
 return out;
}
State advance(const State&s,const Choice&z,int e){
 State q=s;const auto&v=events[e];q.h[z.a]=z.c;q.text[e]=z.a;q.score=z.score;q.truth=z.truth;
 q.name[z.site]=v.g;q.inv[v.g]=z.site;q.freeSites[z.site/64]&=~(1ULL<<(z.site%64));q.freeGlyphs[v.g/64]&=~(1ULL<<(v.g%64));
 for(int b=0;b<nb;b++)if(v.mask&(1<<b)){
  array<uint8_t,83> old{};for(int x=0;x<n;x++)old[x]=s.deck[b*83+x];
  for(int x=0;x<n;x++)q.deck[b*83+x]=old[U[z.c][x]];
  q.ctx[b]=(s.ctx[b]*A+z.a)%powers[4];q.len[b]=min(4,s.len[b]+1);
 }
 return q;
}
void complete(State&s){int y=0;for(int x=0;x<n;x++)if(s.name[x]<0){while(s.inv[y]>=0)y++;s.name[x]=y;s.inv[y]=x;}for(int a=0;a<A;a++)if(s.h[a]<0)s.h[a]=0;}
void dfs(const State&s,int e,int disc,int limit){
 nodes++;if(expired())return;deepest=max(deepest,e);if(e==N){State q=s;complete(q);leaves.push_back(q);return;}
 auto oo=options(s,e,0);stable_sort(oo.begin(),oo.end(),Better());
 for(int i=0;i<(int)oo.size();i++){
  int d=disc+(i>0);if(mode==1&&d>limit)continue;
  State q=advance(s,oo[i],e);if(!hall(q)){cerr<<"HALL_INVARIANT";exit(3);}dfs(q,e+1,d,limit);
  if(timed || (mode==1&&!leaves.empty()))return;
 }
}
void printVec(ostream&f,const int8_t*p,int nn){f<<'[';for(int i=0;i<nn;i++){if(i)f<<',';f<<int(p[i]);}f<<']';}
int main(int argc,char**argv){
 if(argc!=4)return 2;ifstream in(argv[1]);in>>n>>A>>K>>nb>>N>>mode>>W>>cap>>uniformLM>>maxDisc;
 if(n>83||A>27||nb>9||N>1027||K>3)return 3;
 for(int a=0;a<A;a++)in>>bank[a];for(int c=0;c<K;c++)for(int x=0;x<n;x++)in>>U[c][x];
 State root;root.name.fill(-1);root.inv.fill(-1);root.h.fill(-1);
 for(int a=0;a<A;a++){int h;in>>h;root.h[a]=h;}for(int x=0;x<n;x++){int y;in>>y;root.name[x]=y;if(y>=0){if(root.inv[y]>=0)return 4;root.inv[y]=x;}}
 for(int x=0;x<n;x++){if(root.name[x]<0)root.freeSites[x/64]|=1ULL<<(x%64);if(root.inv[x]<0)root.freeGlyphs[x/64]|=1ULL<<(x%64);for(int b=0;b<nb;b++)root.deck[b*83+x]=x;}
 for(int i=0;i<N;i++){Event v;in>>v.mask>>v.depth>>v.g>>v.truth>>v.forced;events.push_back(v);}if(!in)return 5;
 if(!uniformLM){ifstream f(argv[2],ios::binary);for(int l=0;l<5;l++){lm[l].resize(size_t(pow(A,l+1)));f.read((char*)lm[l].data(),lm[l].size()*sizeof(float));}if(!f)return 6;}
 started=Clock::now();if(!hall(root))return 7;
 if(mode){if(mode==2)dfs(root,0,0,0);else for(int d=0;d<=maxDisc && !timed && leaves.empty();d++)dfs(root,0,0,d);}
 else{
  vector<State> beam{root};
  for(int e=0;e<N && !beam.empty();e++){
   priority_queue<Choice,vector<Choice>,Better> heap;
   for(int i=0;i<(int)beam.size();i++){
    nodes++;if(expired())break;
    for(auto&z:options(beam[i],e,i)){
     if((int)heap.size()<W)heap.push(z);else{pruned=true;if(Better()(z,heap.top())){heap.pop();heap.push(z);}}
    }
   }
   if(timed)break;
   vector<Choice> oo;oo.reserve(heap.size());while(!heap.empty()){oo.push_back(heap.top());heap.pop();}sort(oo.begin(),oo.end(),Better());
   vector<State> next;next.reserve(oo.size());for(auto&z:oo){next.push_back(advance(beam[z.parent],z,e));if(!hall(next.back()))return 8;}beam.swap(next);deepest=e+1;
   if(e==N-1 || events[e+1].depth!=events[e].depth){long long rank=-1,copies=0;for(int i=0;i<(int)beam.size();i++)if(beam[i].truth){if(rank<0)rank=i+1;copies++;}traces.push_back({events[e].depth,(long long)beam.size(),rank,copies});}
  }
  if(deepest==N && !beam.empty()){State q=beam[0];complete(q);leaves.push_back(q);}
 }
 ofstream out(argv[3]);out<<"{\"status\":\""<<(!leaves.empty()?"SAT":timed?"CAPPED":mode==2?"UNSAT":mode==1?"DISCREPANCY_EXHAUSTED":"BEAM_EXHAUSTED")<<"\",\"seconds\":"<<elapsed()<<",\"nodes\":"<<nodes<<",\"events_reached\":"<<deepest<<",\"events\":"<<N<<",\"truncated\":"<<(pruned?"true":"false")<<",\"trace\":[";
 for(size_t i=0;i<traces.size();i++){if(i)out<<',';auto z=traces[i];out<<"{\"depth\":"<<z[0]<<",\"beam\":"<<z[1]<<",\"true_rank\":"<<z[2]<<",\"true_copies\":"<<z[3]<<'}';}out<<"],\"witnesses\":[";
 for(size_t i=0;i<leaves.size();i++){if(i)out<<',';auto&s=leaves[i];out<<"{\"score\":"<<s.score<<",\"h\":";printVec(out,s.h.data(),A);out<<",\"naming\":";printVec(out,s.name.data(),n);out<<",\"letters\":[";for(int j=0;j<N;j++){if(j)out<<',';out<<int(s.text[j]);}out<<"]}";}out<<"]}\n";
 return 0;
}
