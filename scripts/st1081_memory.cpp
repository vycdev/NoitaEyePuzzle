// Exact finite-state Noita puzzle decoder under arbitrary glyph names.
// The global bijection used by1077 is propagated on all ready trie edges at
// once: here an emitted glyph is the entire state, so repeated trie edges
// collapse exactly to directed graph constraints. No language pruning.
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
#include <string>
#include <vector>
using namespace std;using Bits=__uint128_t;
int N,A;int activeQ=0;vector<vector<int>>T,decoder,D1;
int invmod(int x){for(int y=1;y<N;y++)if(x*y%N==1)return y;return -1;}
int height(string m,int s){int z=0;if(m=="CYL7")z=s/7;else if(m=="MATRIX9")z=3*(s%9)+(s/9)%3;else return 0;return 1+z%A;}
int main(int argc,char**argv){string model=argv[1],mode=argv[2];double cap=atof(argv[3]);int limit=atoi(argv[4]);N=argc>5?atoi(argv[5]):83;A=argc>6?atoi(argv[6]):27;
 T.assign(N,vector<int>(A));decoder.assign(N,vector<int>(N,-1));vector<int>units;for(int u=1;u<N;u++)if(gcd(u,N)==1)units.push_back(u);
 for(int s=0;s<N;s++){int h=units[(height(model,s)-1)%units.size()],iv=invmod(h);for(int a=0;a<A;a++){T[s][a]=(s+(a+1)*iv)%N;decoder[s][T[s][a]]=a;}}
 if(model=="TABLE"){for(int s=0;s<N;s++){fill(decoder[s].begin(),decoder[s].end(),-1);for(int a=0;a<A;a++){cin>>T[s][a];decoder[s][T[s][a]]=a;}}}
 D1.assign(N,vector<int>(N,-1));for(int x=0;x<N;x++)for(int a=0;a<A;a++){int y;cin>>y;D1[x][y]=a;}
 int B;cin>>B;vector<vector<int>>ct(B);for(auto&r:ct){int n;cin>>n;r.resize(n);for(int&y:r)cin>>y;}
 auto start=chrono::steady_clock::now();bool timed=false,overflow=false;uint64_t nodes=0,mappings=0,duplicate=0,resetTrials=0;vector<string>solutions;set<vector<int>>seenText;
 auto expired=[&](){if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>=cap)timed=true;return timed||overflow;};
 auto save=[&](const vector<int>&pos,int q,int aa,int bb){if((q==0)!=bool(activeQ))return;resetTrials++;vector<vector<int>>pt;vector<int>flat;for(auto&r:ct){int s=q,prev=q;vector<int>row;for(int y:r){int a=(prev==0?D1:decoder)[s][pos[y]];if(a<0)return;row.push_back(a);flat.push_back(a);prev=s;s=pos[y];}pt.push_back(row);}
  if(!seenText.insert(flat).second){duplicate++;return;}if((int)solutions.size()>=limit){overflow=true;return;}
  vector<int>sigma(N,-1);for(int y=0;y<N;y++)if(pos[y]>=0)sigma[pos[y]]=y;vector<int>unused;for(int y=0;y<N;y++)if(pos[y]<0)unused.push_back(y);int j=0;for(int x=0;x<N;x++)if(sigma[x]<0)sigma[x]=unused[j++];
  string out="{\"key\":"+to_string(q)+",\"naming\":[";for(int x=0;x<N;x++){if(x)out+=",";out+=to_string(sigma[x]);}out+="]";if(mode=="affine")out+=",\"affine\":["+to_string(aa)+","+to_string(bb)+"]";out+=",\"text\":[";for(int b=0;b<B;b++){if(b)out+=",";out+="[";for(int t=0;t<(int)pt[b].size();t++){if(t)out+=",";out+=to_string(pt[b][t]);}out+="]";}out+="]}";solutions.push_back(move(out));
 };
 if(mode=="affine"){
  for(int aa=1;aa<N&&!expired();aa++)if(gcd(aa,N)==1)for(int bb=0;bb<N&&!expired();bb++){vector<int>pos(N);int ai=invmod(aa);for(int y=0;y<N;y++)pos[y]=(ai*(y-bb+N))%N;mappings++;for(int q=0;q<N&&!overflow;q++)save(pos,q,aa,bb);}
 }else{
  vector<int>labels;vector<int>idx(N,-1);for(auto&r:ct)for(int y:r)if(idx[y]<0){idx[y]=0;labels.push_back(y);}sort(labels.begin(),labels.end());int M=labels.size();for(int i=0;i<M;i++)idx[labels[i]]=i;
  vector<int>zeroChoices=labels;if(M<N)zeroChoices.push_back(-1);for(int zero:zeroChoices)for(activeQ=0;activeQ<2&&!expired();activeQ++){
  vector<vector<int>>edge(M,vector<int>(M));for(auto&r:ct)for(int t=1;t<(int)r.size();t++){int flag=t==1?activeQ:int(r[t-2]==zero);edge[idx[r[t-1]]][idx[r[t]]]|=1<<flag;}
  struct Arc{int u,v;vector<Bits>support;};vector<Arc>arcs;vector<vector<int>>incoming(M);vector<int>degree(M);
  for(int i=0;i<M;i++)for(int j=0;j<M;j++)if(i!=j&&(edge[i][j]||edge[j][i])){Arc ar{i,j,vector<Bits>(N)};for(int x=0;x<N;x++)for(int y=0;y<N;y++)if(x!=y&&(!(edge[i][j]&1)||decoder[x][y]>=0)&&(!(edge[i][j]&2)||D1[x][y]>=0)&&(!(edge[j][i]&1)||decoder[y][x]>=0)&&(!(edge[j][i]&2)||D1[y][x]>=0))ar.support[x]|=Bits(1)<<y;incoming[j].push_back(arcs.size());degree[i]++;arcs.push_back(move(ar));}
  vector<Bits>initial(M,(Bits(1)<<N)-1);bool possible=true;
  for(int i=0;i<M;i++){if(edge[i][i])possible=false;if(labels[i]==zero)initial[i]=1;else initial[i]&=~Bits(1);}
  auto pop=[](Bits b){return __builtin_popcountll((uint64_t)b)+__builtin_popcountll((uint64_t)(b>>64));};
  auto low=[](Bits b){uint64_t a=b;return a?__builtin_ctzll(a):64+__builtin_ctzll((uint64_t)(b>>64));};
  auto matching=[&](const vector<Bits>&d){vector<int>owner(N,-1),order(M);iota(order.begin(),order.end(),0);sort(order.begin(),order.end(),[&](int a,int b){return pop(d[a])<pop(d[b]);});function<bool(int,vector<bool>&)>aug=[&](int u,vector<bool>&v){for(Bits z=d[u];z;z&=z-1){int x=low(z);if(v[x])continue;v[x]=true;if(owner[x]<0||aug(owner[x],v)){owner[x]=u;return true;}}return false;};for(int u:order){vector<bool>v(N);if(!aug(u,v))return false;}return true;};
  function<bool(vector<Bits>&)>propagate=[&](vector<Bits>&d){queue<int>q;vector<bool>queued(arcs.size(),true);for(int i=0;i<(int)arcs.size();i++)q.push(i);bool singles=true;while(!q.empty()||singles){
    if(singles){singles=false;Bits used=0;for(int i=0;i<M;i++){if(!d[i])return false;if(pop(d[i])==1){if(used&d[i])return false;used|=d[i];}}for(int i=0;i<M;i++)if(pop(d[i])>1){Bits nd=d[i]&~used;if(!nd)return false;if(nd!=d[i]){d[i]=nd;if(pop(nd)==1)singles=true;for(int ai:incoming[i])if(!queued[ai]){queued[ai]=true;q.push(ai);}}}}
    if(q.empty())continue;int ai=q.front();q.pop();queued[ai]=false;const auto&ar=arcs[ai];Bits nd=0;for(Bits z=d[ar.u];z;z&=z-1){int x=low(z);if(ar.support[x]&d[ar.v])nd|=Bits(1)<<x;}if(!nd)return false;if(nd!=d[ar.u]){d[ar.u]=nd;if(pop(nd)==1)singles=true;for(int aj:incoming[ar.u])if(!queued[aj]){queued[aj]=true;q.push(aj);}}
   }return true;};
  function<void(vector<Bits>,int)>dfs=[&](vector<Bits>d,int depth){nodes++;if((nodes&63)==0&&expired())return;if(!propagate(d))return;if((depth%4==0)&&!matching(d))return;int v=-1,best=N+1;for(int i=0;i<M;i++){int k=pop(d[i]);if(k>1&&(k<best||(k==best&&(v<0||degree[i]>degree[v])))){v=i;best=k;}}
   if(v<0){mappings++;vector<int>pos(N,-1);for(int i=0;i<M;i++)pos[labels[i]]=low(d[i]);for(int q=0;q<N&&!overflow;q++)save(pos,q,0,0);return;}
   Bits choices=d[v];while(choices&&!timed&&!overflow){int x=low(choices);choices&=choices-1;auto next=d;next[v]=Bits(1)<<x;dfs(move(next),depth+1);}
  };
  if(possible)dfs(initial,0);
  }
 }
 cout<<"{\"status\":\""<<(timed?"UNRESOLVED_TIME":overflow?"UNRESOLVED_STORAGE":"COMPLETE")<<"\",\"nodes\":"<<nodes<<",\"mappings\":"<<mappings<<",\"reset_trials\":"<<resetTrials<<",\"duplicate_plaintext_keys\":"<<duplicate<<",\"enumeration\":\"complete plaintext classes unless capped; unobserved naming canonical\",\"witnesses\":[";for(size_t i=0;i<solutions.size();i++){if(i)cout<<',';cout<<solutions[i];}cout<<"]}\n";
}
