// Reusable exact finite-coordinate core oracle for the Noita ring puzzle.
// Only satisfiability, with no text or language objective. Each selected fact
// contributes its literal finite relation; omission can only widen solutions.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <functional>
#include <iostream>
#include <map>
#include <numeric>
#include <queue>
#include <set>
#include <vector>
using namespace std;using Bits=__uint128_t;
int pc(Bits x){return __builtin_popcountll((uint64_t)x)+__builtin_popcountll((uint64_t)(x>>64));}
int lo(Bits x){return (uint64_t)x?__builtin_ctzll((uint64_t)x):64+__builtin_ctzll((uint64_t)(x>>64));}
struct Fact{int u,v,p,c;};struct Arc{int u,v;vector<Bits>s;};
int main(){
 int N,A,B,H,F;if(!(cin>>N>>A>>B>>H>>F))return 2;
 vector<vector<int>>D(H,vector<int>(A)),phi(B,vector<int>(N));for(auto&d:D)for(int&x:d)cin>>x;for(auto&p:phi)for(int&x:p)cin>>x;
 vector<Fact>facts(F);for(auto&f:facts)cin>>f.u>>f.v>>f.p>>f.c;
 // Independently precompute inverse-chart relations. The separate literal
 // checker instead walks every step and applies forward charts.
 vector<vector<int>>inv(B,vector<int>(N));for(int b=0;b<B;b++)for(int x=0;x<N;x++)inv[b][phi[b][x]]=x;
 vector<vector<vector<Bits>>>tables(H,vector<vector<Bits>>(F,vector<Bits>(N))),backs=tables;
 for(int h=0;h<H;h++){
  vector<bool>ok(N);for(int d:D[h]){if(d<=0||d>=N)return 3;ok[d]=true;}
  for(int f=0;f<F;f++)for(int x=0;x<N;x++)for(int y=0;y<N;y++){
   auto a=facts[f];if(a.u!=a.v&&a.u!=N&&a.v!=N&&x==y)continue;if(a.u==a.v&&x!=y)continue;
   int s=a.u==N?x:inv[a.p][x],t=inv[a.c][y];if(ok[(t-s+N)%N]){tables[h][f][x]|=Bits(1)<<y;backs[h][f][y]|=Bits(1)<<x;}
  }
 }
 cout<<"READY\n"<<flush;Bits full=(Bits(1)<<N)-1;int K;double cap;
 while(cin>>K>>cap){
  vector<int>subset(K);for(int&i:subset)cin>>i;set<int>vs;for(int i:subset){vs.insert(facts[i].u);vs.insert(facts[i].v);}vector<int>labels(vs.begin(),vs.end());int M=labels.size();vector<int>idx(N+1,-1);for(int i=0;i<M;i++)idx[labels[i]]=i;
  auto start=chrono::steady_clock::now();bool timed=false,sat=false;int chosen=-1,done=0;uint64_t nodes=0;vector<int>witness;
  for(int h=0;h<H&&!sat&&!timed;h++){
   map<pair<int,int>,vector<Bits>>rel;vector<Bits>initial(M,full);vector<Arc>arcs;vector<vector<int>>incoming(M);vector<int>degree(M);
   for(int f:subset){auto a=facts[f];int u=idx[a.u],v=idx[a.v];
    if(u==v){Bits allowed=0;for(int x=0;x<N;x++)if(tables[h][f][x]&(Bits(1)<<x))allowed|=Bits(1)<<x;initial[u]&=allowed;continue;}
    auto&fw=rel[{u,v}];if(fw.empty())fw=tables[h][f];else for(int x=0;x<N;x++)fw[x]&=tables[h][f][x];
    auto&bw=rel[{v,u}];if(bw.empty())bw=backs[h][f];else for(int x=0;x<N;x++)bw[x]&=backs[h][f][x];
   }
   for(auto&r:rel){int u=r.first.first,v=r.first.second;incoming[v].push_back(arcs.size());degree[u]++;arcs.push_back({u,v,move(r.second)});}
   auto expired=[&](){if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>cap)timed=true;return timed;};
   auto propagate=[&](vector<Bits>&d){queue<int>q;vector<bool>queued(arcs.size(),true);for(int i=0;i<(int)arcs.size();i++)q.push(i);bool singles=true;
    while(!q.empty()||singles){if(singles){singles=false;Bits used=0;for(int i=0;i<M;i++){if(!d[i])return false;if(labels[i]!=N&&pc(d[i])==1){if(used&d[i])return false;used|=d[i];}}
     for(int i=0;i<M;i++)if(labels[i]!=N&&pc(d[i])>1){Bits nd=d[i]&~used;if(!nd)return false;if(nd!=d[i]){d[i]=nd;if(pc(nd)==1)singles=true;for(int a:incoming[i])if(!queued[a]){q.push(a);queued[a]=true;}}}}
     if(q.empty())continue;int ai=q.front();q.pop();queued[ai]=false;auto&ar=arcs[ai];Bits nd=0;for(Bits z=d[ar.u];z;z&=z-1){int x=lo(z);if(ar.s[x]&d[ar.v])nd|=Bits(1)<<x;}
     if(!nd)return false;if(nd!=d[ar.u]){d[ar.u]=nd;if(pc(nd)==1)singles=true;for(int a:incoming[ar.u])if(!queued[a]){q.push(a);queued[a]=true;}}
    }return true;};
   auto matching=[&](const vector<Bits>&d){vector<int>owner(N,-1),order;for(int i=0;i<M;i++)if(labels[i]!=N)order.push_back(i);sort(order.begin(),order.end(),[&](int a,int b){return pc(d[a])<pc(d[b]);});
    function<bool(int,vector<bool>&)>aug=[&](int u,vector<bool>&seen){for(Bits z=d[u];z;z&=z-1){int x=lo(z);if(seen[x])continue;seen[x]=true;if(owner[x]<0||aug(owner[x],seen)){owner[x]=u;return true;}}return false;};
    for(int i:order){vector<bool>seen(N);if(!aug(i,seen))return false;}return true;};
   function<void(vector<Bits>,int)>dfs=[&](vector<Bits>d,int depth){nodes++;if(expired()||sat)return;if(!propagate(d)||(depth%4==0&&!matching(d)))return;
    int v=-1;for(int i=0;i<M;i++)if(pc(d[i])>1&&(v<0||pc(d[i])<pc(d[v])||(pc(d[i])==pc(d[v])&&degree[i]>degree[v])))v=i;
    if(v<0){sat=true;chosen=h;for(Bits x:d)witness.push_back(lo(x));return;}
    for(Bits z=d[v];z&&!sat&&!timed;z&=z-1){auto nd=d;nd[v]=Bits(1)<<lo(z);dfs(move(nd),depth+1);}
   };dfs(initial,0);if(!timed&&!sat)done++;
  }
  cout<<"{\"status\":\""<<(sat?"SAT":timed?"CAPPED":"UNSAT")<<"\",\"hidden\":"<<chosen<<",\"completed_hidden\":"<<done<<",\"nodes\":"<<nodes<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<",\"assignment\":[";
  for(int i=0;i<(int)witness.size();i++){if(i)cout<<',';cout<<'['<<labels[i]<<','<<witness[i]<<']';}cout<<"]}\n"<<flush;
 }
}
