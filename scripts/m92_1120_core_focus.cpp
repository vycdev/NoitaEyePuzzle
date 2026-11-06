// Supplemental exact core explanation search; frozen Eye census is unchanged.
// No language, passage, source text or full-packet decode is used here.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <functional>
#include <iostream>
#include <map>
#include <numeric>
#include <queue>
#include <random>
#include <set>
#include <vector>
using namespace std;using Bits=__uint128_t;
int pop(Bits b){return __builtin_popcountll((uint64_t)b)+__builtin_popcountll((uint64_t)(b>>64));}
int low(Bits b){return (uint64_t)b?__builtin_ctzll((uint64_t)b):64+__builtin_ctzll((uint64_t)(b>>64));}
struct Arc{int u,v;vector<Bits>s;};
int main(int argc,char**argv){
 double cap=atof(argv[1]);mt19937_64 rng(strtoull(argv[2],nullptr,10)+1);int N,A,B,F;cin>>N>>A>>B;vector<int>D(A);for(int&d:D)cin>>d;vector<vector<int>>inv(B,vector<int>(N));
 for(int b=0;b<B;b++)for(int x=0;x<N;x++){int y;cin>>y;inv[b][y]=x;}
 cin>>F;vector<array<int,4>>facts(F);set<int>vs;for(auto&f:facts){for(int&x:f)cin>>x;vs.insert(f[0]);vs.insert(f[1]);}
 vector<int>labels(vs.begin(),vs.end());int M=labels.size();vector<int>preferred(M,-1);vector<uint64_t>tie(M);for(auto&x:tie)x=rng();map<int,int>idx;for(int i=0;i<M;i++)idx[labels[i]]=i;
 vector<int>focus;for(int k=3;k<argc;k++){int g=atoi(argv[k]);if(idx.count(g))focus.push_back(idx[g]);}
 map<pair<int,int>,vector<pair<int,int>>>ctx;for(auto f:facts)ctx[{idx[f[0]],idx[f[1]]}].push_back({f[2],f[3]});
 vector<Bits>domains(M,(Bits(1)<<N)-1);vector<Arc>arcs;vector<vector<int>>incoming(M);vector<int>degree(M);
 auto valid=[&](int p,int c,int x,int y){int u=inv[p][x],v=inv[c][y],delta=(v-u+N)%N;return find(D.begin(),D.end(),delta)!=D.end();};
 for(int i=0;i<M;i++)for(int j=0;j<M;j++){
  if(i==j){if(ctx.count({i,i})){Bits mask=0;for(int x=0;x<N;x++){bool ok=true;for(auto pc:ctx[{i,i}])ok&=valid(pc.first,pc.second,x,x);if(ok)mask|=Bits(1)<<x;}domains[i]&=mask;}continue;}
  if(!ctx.count({i,j})&&!ctx.count({j,i}))continue;
  Arc ar{i,j,vector<Bits>(N)};for(int x=0;x<N;x++)for(int y=0;y<N;y++){
   if(labels[i]!=N&&labels[j]!=N&&x==y)continue;bool ok=true;
   for(auto pc:ctx[{i,j}])ok&=valid(pc.first,pc.second,x,y);
   for(auto pc:ctx[{j,i}])ok&=valid(pc.first,pc.second,y,x);
   if(ok)ar.s[x]|=Bits(1)<<y;
  }incoming[j].push_back(arcs.size());degree[i]++;arcs.push_back(ar);
 }
 auto start=chrono::steady_clock::now();uint64_t nodes=0;bool timed=false,found=false;vector<int>witness;
 auto expired=[&](){if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>cap)timed=true;return timed;};
 auto propagate=[&](vector<Bits>&d){queue<int>q;vector<bool>queued(arcs.size(),true);for(int a=0;a<(int)arcs.size();a++)q.push(a);bool singles=true;
  while(!q.empty()||singles){if(singles){singles=false;Bits used=0;for(int i=0;i<M;i++){if(!d[i])return false;if(labels[i]!=N&&pop(d[i])==1){if(used&d[i])return false;used|=d[i];}}
   for(int i=0;i<M;i++)if(labels[i]!=N&&pop(d[i])>1){Bits nd=d[i]&~used;if(!nd)return false;if(nd!=d[i]){d[i]=nd;if(pop(nd)==1)singles=true;for(int a:incoming[i])if(!queued[a]){q.push(a);queued[a]=true;}}}}
   if(q.empty())continue;int a=q.front();q.pop();queued[a]=false;const auto&ar=arcs[a];Bits nd=0;for(Bits z=d[ar.u];z;z&=z-1){int x=low(z);if(ar.s[x]&d[ar.v])nd|=Bits(1)<<x;}
   if(!nd)return false;if(nd!=d[ar.u]){d[ar.u]=nd;if(pop(nd)==1)singles=true;for(int aa:incoming[ar.u])if(!queued[aa]){q.push(aa);queued[aa]=true;}}
  }return true;};
 auto matching=[&](const vector<Bits>&d){vector<int>owner(N,-1),order;for(int i=0;i<M;i++)if(labels[i]!=N)order.push_back(i);sort(order.begin(),order.end(),[&](int a,int b){return pop(d[a])<pop(d[b]);});
  function<bool(int,vector<bool>&)>aug=[&](int u,vector<bool>&seen){for(Bits z=d[u];z;z&=z-1){int x=low(z);if(seen[x])continue;seen[x]=true;if(owner[x]<0||aug(owner[x],seen)){owner[x]=u;return true;}}return false;};
  for(int i:order){vector<bool>s(N);if(!aug(i,s))return false;}return true;};
 function<void(vector<Bits>,int)>dfs=[&](vector<Bits>d,int depth){nodes++;if(found||expired())return;if(!propagate(d)||(depth%4==0&&!matching(d)))return;int v=-1,best=N+1;for(int i:focus)if(pop(d[i])>1){v=i;break;}if(v<0)for(int i=0;i<M;i++){int k=pop(d[i]);if(k>1&&(k<best||(k==best&&(v<0||degree[i]>degree[v]||(degree[i]==degree[v]&&tie[i]<tie[v]))))){v=i;best=k;}}
  if(v<0){found=true;for(Bits b:d)witness.push_back(low(b));return;}vector<int>values;for(Bits z=d[v];z;z&=z-1)values.push_back(low(z));shuffle(values.begin(),values.end(),rng);auto p=find(values.begin(),values.end(),preferred[v]);if(p!=values.end()&&find(focus.begin(),focus.end(),v)==focus.end())rotate(values.begin(),p,p+1);for(int x:values){if(found||timed)break;auto nd=d;nd[v]=Bits(1)<<x;dfs(nd,depth+1);}};
 if(argc>2){int K;cin>>K;while(K--){int g,x;cin>>g>>x;if(idx.count(g))domains[idx[g]]&=Bits(1)<<x;}}
 int H=0;cin>>H;while(H--){int g,x;cin>>g>>x;if(idx.count(g))preferred[idx[g]]=x;}
 dfs(domains,0);cout<<"{\"status\":\""<<(found?"SAT":timed?"CAPPED":"UNSAT")<<"\",\"nodes\":"<<nodes<<",\"assignment\":[";for(int i=0;i<(int)witness.size();i++){if(i)cout<<',';cout<<'['<<labels[i]<<','<<witness[i]<<']';}cout<<"]}\n";
}
