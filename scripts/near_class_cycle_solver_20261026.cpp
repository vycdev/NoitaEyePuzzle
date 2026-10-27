// Discrepancy proposals are a heuristic: exhausted proposal lists are UNKNOWN.
// Every accepted witness is checked by a complete physical reset replay.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <set>
#include <stdexcept>
#include <string>
#include <unordered_set>
#include <vector>
#ifdef _WIN32
#include <windows.h>
#endif
using namespace std;
double awake(){
#ifdef _WIN32
 ULONGLONG t;if(!QueryUnbiasedInterruptTime(&t))throw runtime_error("clock");return t/1e7;
#else
 return chrono::duration<double>(chrono::steady_clock::now().time_since_epoch()).count();
#endif
}
struct Wake{Wake(){
#ifdef _WIN32
 if(!SetThreadExecutionState(ES_CONTINUOUS|ES_SYSTEM_REQUIRED))throw runtime_error("wake");
#endif
}~Wake(){
#ifdef _WIN32
 SetThreadExecutionState(ES_CONTINUOUS);
#endif
}};
struct Key{array<int,83>q{};array<int,30>r{},x{},y{};uint32_t assigned=0;};
struct Event{int m,t,b,c;};
struct Eval{int prefix=0,m=-1,t=-1,pred=-1;};
struct Move{int kind,b,x,y,prefix;};
struct Solver{
 int n,a,m,total,maxq,maxr;vector<vector<int>>pt,ct;vector<Event>events;double begin,deadline;bool expired=false;Key answer;bool found=false;
 long long nodes=0,evaluations=0,proposals=0,accepted=0,visited_hits=0,leaves=0;int maxprefix=0,maxdepth=0;unordered_set<string>seen;
 Solver(string packet,string hint,double seconds,int qq,int rr):maxq(qq),maxr(rr){begin=awake();deadline=begin+seconds;ifstream f(packet);f>>n>>a>>m;if(n<2||n>83||a<1||a>30||m<1||m>9)throw runtime_error("bounds");for(int j=0;j<m;j++){int l;f>>l;if(l<1||l>136)throw runtime_error("length");vector<int>p(l),c(l);for(int&x:c){f>>x;if(x<0||x>=n)throw runtime_error("card");}for(int&x:p){f>>x;if(x<0||x>=a)throw runtime_error("letter");}ct.push_back(c);pt.push_back(p);}if(!f)throw runtime_error("packet");for(int t=0;t<136;t++)for(int j=0;j<m;j++)if(t<(int)pt[j].size())events.push_back({j,t,pt[j][t],ct[j][t]});total=events.size();
  ifstream h(hint);Key k;for(int i=0;i<n;i++)h>>k.q[i];for(int b=0;b<a;b++)h>>k.r[b];for(int b=0;b<a;b++)h>>k.x[b]>>k.y[b];h>>k.assigned;if(!h||!legal(k))throw runtime_error("illegal initial hint");search(k,0,0,0);}
 bool timeup(){if(awake()>=deadline){expired=true;return true;}return false;}
 int tr(const Key&k,int b,int z){return z==k.x[b]?k.y[b]:z==k.y[b]?k.x[b]:z;}
 bool legal(const Key&k){array<int,83>used{};for(int i=0;i<n;i++){if(k.q[i]<0||k.q[i]>=n||used[k.q[i]]++)return false;}used.fill(0);for(int b=0;b<a;b++)if(k.r[b]<0||k.r[b]>=n||used[k.r[b]]++)return false;for(int b=0;b<a;b++){if(used[k.q[k.r[b]]]||used[tr(k,b,k.q[k.r[b]])])return false;int x=k.x[b],y=k.y[b];if(!((x==-1&&y==-1)||(0<=x&&x<y&&y<n)))return false;}return true;}
 Eval eval(const Key&k){evaluations++;vector<array<int,83>>pos(m);for(auto&v:pos)iota(v.begin(),v.end(),0);Eval e;
  for(auto o:events){int predicted=-1;for(int c=0;c<n;c++)if(pos[o.m][c]==k.r[o.b]){predicted=c;break;}if(predicted!=o.c){e.m=o.m;e.t=o.t;e.pred=predicted;return e;}e.prefix++;for(int c=0;c<n;c++)pos[o.m][c]=tr(k,o.b,k.q[pos[o.m][c]]);}
  return e;
 }
 string code(const Key&k,int qe,int re){string s;s.reserve(n+3*a+8);for(int i=0;i<n;i++)s.push_back(char(k.q[i]));for(int b=0;b<a;b++){s.push_back(char(k.r[b]));s.push_back(char(k.x[b]+2));s.push_back(char(k.y[b]+2));}for(int j=0;j<4;j++)s.push_back(char((k.assigned>>(j*8))&255));s.push_back(char(qe));s.push_back(char(re));return s;}
 void apply(Key&k,Move z){if(z.kind==0){k.x[z.b]=z.x;k.y[z.b]=z.y;k.assigned|=uint32_t(1)<<z.b;}else if(z.kind==1)swap(k.q[z.x],k.q[z.y]);else{int other=-1;for(int b=0;b<a;b++)if(k.r[b]==z.x)other=b;if(other>=0)swap(k.r[z.b],k.r[other]);else k.r[z.b]=z.x;}}
 bool search(Key k,int qe,int re,int depth){
  if(timeup())return false;nodes++;maxdepth=max(maxdepth,depth);auto hash=code(k,qe,re);if(!seen.insert(hash).second){visited_hits++;return false;}if(seen.size()>1000000){expired=true;return false;}Eval e=eval(k);maxprefix=max(maxprefix,e.prefix);if(e.prefix==total){leaves++;answer=k;found=true;return true;}if(depth>=a+maxq+maxr)return false;
  vector<Move>moves;set<array<int,4>>dedup;array<int,83>pos;iota(pos.begin(),pos.end(),0);int actual=ct[e.m][e.t];
  auto propose=[&](Move z){array<int,4>id{z.kind,z.b,z.x,z.y};if(!dedup.insert(id).second)return;proposals++;Key c=k;apply(c,z);if(!legal(c))return;Eval v=eval(c);maxprefix=max(maxprefix,v.prefix);if(v.prefix<e.prefix)return;z.prefix=v.prefix;moves.push_back(z);accepted++;};
  for(int u=0;u<e.t;u++){int b=pt[e.m][u],pp=pos[e.pred],pa=pos[actual];if(qe<maxq){int x=min(pp,pa),y=max(pp,pa);propose({1,0,x,y,0});}for(int c=0;c<n;c++)pos[c]=k.q[pos[c]];if(!(k.assigned&(uint32_t(1)<<b))){int x=min(pos[e.pred],pos[actual]),y=max(pos[e.pred],pos[actual]);propose({0,b,x,y,0});}for(int c=0;c<n;c++)pos[c]=tr(k,b,pos[c]);}
  if(re<maxr)propose({2,pt[e.m][e.t],pos[actual],0,0});
  stable_sort(moves.begin(),moves.end(),[](const Move&x,const Move&y){if(x.prefix!=y.prefix)return x.prefix>y.prefix;if(x.kind!=y.kind)return x.kind<y.kind;if(x.b!=y.b)return x.b<y.b;if(x.x!=y.x)return x.x<y.x;return x.y<y.y;});
  for(auto z:moves){if(timeup())return false;Key c=k;apply(c,z);if(search(c,qe+(z.kind==1),re+(z.kind==2),depth+1))return true;if(expired)return false;}return false;
 }
 void output(string path){ofstream f(path);f<<setprecision(12)<<"{\"status\":\""<<(found?"SAT":"UNKNOWN")<<"\",\"awake_seconds\":"<<awake()-begin<<",\"nodes\":"<<nodes<<",\"evaluations\":"<<evaluations<<",\"proposals\":"<<proposals<<",\"accepted\":"<<accepted<<",\"visited_hits\":"<<visited_hits<<",\"max_prefix\":"<<maxprefix<<",\"outputs\":"<<total<<",\"max_depth\":"<<maxdepth<<",\"leaves\":"<<leaves<<",\"timed_or_memory_cap\":"<<(expired?"true":"false");if(found){f<<",\"Q\":[";for(int i=0;i<n;i++)f<<(i?",":"")<<answer.q[i];f<<"],\"read\":[";for(int b=0;b<a;b++)f<<(b?",":"")<<answer.r[b];f<<"],\"transpositions\":[";for(int b=0;b<a;b++)f<<(b?",":"")<<"["<<answer.x[b]<<","<<answer.y[b]<<"]";f<<"]";}f<<"}\n";}
};
int main(int argc,char**argv){try{if(argc!=7)throw runtime_error("packet hint output seconds max_Q_repairs max_read_repairs");Wake wake;Solver s(argv[1],argv[2],stod(argv[4]),stoi(argv[5]),stoi(argv[6]));s.output(argv[3]);return 0;}catch(exception&e){cerr<<e.what()<<"\n";return 2;}}
