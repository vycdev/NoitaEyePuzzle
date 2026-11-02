#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <functional>
#include <numeric>
#include <queue>
#include <random>
#include <set>
#include <vector>
using namespace std;
using Bits=unsigned __int128;
int pop(Bits b){return __builtin_popcountll((uint64_t)b)+__builtin_popcountll((uint64_t)(b>>64));}
int first(Bits b){return (uint64_t)b?__builtin_ctzll((uint64_t)b):64+__builtin_ctzll((uint64_t)(b>>64));}
extern "C" int walk872(int Q,int ne,const int* aa,const int* bb,int nt,const int* ta,const int* tb,const int* te1,const int* te2,const int* forbidden,int degree,int switches,uint64_t seed,int* values,int* graph,int* restarts,double* info){
 mt19937_64 rng(seed);array<Bits,83> adj{};
 auto add=[&](int a,int b){adj[a]|=Bits(1)<<b;adj[b]|=Bits(1)<<a;};
 auto del=[&](int a,int b){adj[a]&=~(Bits(1)<<b);adj[b]&=~(Bits(1)<<a);};
 for(int a=0;a<83;a++)for(int j=1;j<=degree/2;j++)add(a,(a+j)%83);
 int accepted=0;
 while(accepted<switches){int a=rng()%83,c=rng()%83;vector<int> av,cv;for(int b=0;b<83;b++){if(adj[a]>>b&1)av.push_back(b);if(adj[c]>>b&1)cv.push_back(b);}int b=av[rng()%av.size()],d=cv[rng()%cv.size()];
  if(a==c||a==d||b==c||b==d||(adj[a]>>d&1)||(adj[c]>>b&1))continue;
  del(a,b);del(c,d);add(a,d);add(c,b);accepted++;
 }
 vector<int> seen(83);queue<int> todo;todo.push(0);seen[0]=1;while(!todo.empty()){int a=todo.front();todo.pop();for(int b=0;b<83;b++)if((adj[a]>>b&1)&&!seen[b])seen[b]=1,todo.push(b);}if(accumulate(seen.begin(),seen.end(),0)!=83)return -1;
 long squares=0;for(int a=0;a<83;a++)for(int b=0;b<a;b++){int k=pop(adj[a]&adj[b]);squares+=k*(k-1)/2;}info[0]=squares/2.;
 for(int a=0;a<83;a++)for(int b=0;b<83;b++)graph[83*a+b]=(adj[a]>>b)&1;
 // A separate stream keeps restart flags identical across enriched/reference graphs.
 mt19937_64 flags(seed^0x49534f4d4f525048ULL);for(int e=0;e<ne;e++)restarts[e]=(flags()%1000000)<10000;
 struct Edge{int v,kind;};vector<vector<Edge>> links(Q);
 auto link=[&](int a,int b,int kind){if(a==b)return false;links[a].push_back({b,kind});links[b].push_back({a,kind});return true;};
 for(int e=0;e<ne;e++)if(!link(aa[e],bb[e],restarts[e]?0:1))return -2;
 for(int t=0;t<nt;t++)if(!restarts[te1[t]]&&!restarts[te2[t]])if(!link(ta[t],tb[t],0))return -3;
 const Bits ALL=(Bits(1)<<83)-1;vector<Bits> dom(Q,ALL);for(int a=0;a<Q;a++)if(forbidden[a]>=0)dom[a]&=~(Bits(1)<<forbidden[a]);
 // A required quotient triangle must map into an actual graph triangle.
 // Reject incompatible graph draws before search, and choose a valid image
 // of that motif before completing the rest of the conditional walk.
 array<int,3> qt{-1,-1,-1};vector<set<int>> required(Q);
 for(int e=0;e<ne;e++)if(!restarts[e]){required[aa[e]].insert(bb[e]);required[bb[e]].insert(aa[e]);}
 for(int a=0;a<Q&&qt[0]<0;a++)for(int b:required[a])if(b>a)for(int c:required[a])if(c>b&&required[b].count(c)){qt={a,b,c};break;}
 if(qt[0]>=0){vector<array<int,3>> images;for(int a=0;a<83;a++)for(int b=a+1;b<83;b++)if(adj[a]>>b&1)for(int c=b+1;c<83;c++)if((adj[a]>>c&1)&&(adj[b]>>c&1))images.push_back({a,b,c});if(images.empty())return -6;
  auto image=images[rng()%images.size()];shuffle(image.begin(),image.end(),rng);for(int j=0;j<3;j++)dom[qt[j]]&=Bits(1)<<image[j];
 }
 vector<pair<int,Bits>> trail;long nodes=0;
 auto update=[&](int a,Bits v){trail.push_back({a,dom[a]});dom[a]=v;};
 auto propagate=[&](int start){queue<int> q;q.push(start);while(!q.empty()){int a=q.front();q.pop();if(!dom[a])return false;for(auto [b,kind]:links[a]){Bits next=dom[b];if(kind==0){if(pop(dom[a])==1)next&=~dom[a];}
    else{Bits kept=0,scan=next;while(scan){int c=first(scan);scan&=scan-1;if(adj[c]&dom[a])kept|=Bits(1)<<c;}next=kept;}
    if(next!=dom[b]){update(b,next);if(!next)return false;q.push(b);}
   }}return true;};
 for(int a=0;a<Q;a++)if(pop(dom[a])==1)if(!propagate(a))return -7;
 auto begin=chrono::steady_clock::now();auto round_begin=begin;bool timed=false;auto initial=dom;trail.clear();
 function<bool()> solve=[&](){nodes++;if(nodes%1024==0&&chrono::duration<double>(chrono::steady_clock::now()-round_begin).count()>.1){timed=true;return false;}int at=-1,best=84;
  for(int a=0;a<Q;a++){int n=pop(dom[a]);if(n>1&&(n<best||(n==best&&links[a].size()>links[at].size()))){best=n;at=a;}}
  if(at<0)return true;vector<int> choices;for(Bits s=dom[at];s;s&=s-1)choices.push_back(first(s));shuffle(choices.begin(),choices.end(),rng);
  for(int c:choices){size_t mark=trail.size();update(at,Bits(1)<<c);if(propagate(at)&&solve())return true;while(trail.size()>mark){auto [a,v]=trail.back();trail.pop_back();dom[a]=v;}if(timed)return false;}return false;};
 int rounds=0;bool solved=false;while(chrono::duration<double>(chrono::steady_clock::now()-begin).count()<20){round_begin=chrono::steady_clock::now();timed=false;dom=initial;trail.clear();rounds++;if(solve()){solved=true;break;}if(!timed)break;}if(!solved){info[1]=nodes;return timed?-4:-5;}
 for(int a=0;a<Q;a++)values[a]=first(dom[a]);info[1]=nodes;info[2]=accumulate(restarts,restarts+ne,0);info[3]=chrono::duration<double>(chrono::steady_clock::now()-begin).count();return 0;
}
