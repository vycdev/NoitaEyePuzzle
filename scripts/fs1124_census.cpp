// Exact finite-state Noita puzzle decoder under arbitrary glyph names.
// Step1124: whole-ciphertext physical census, passage equations disabled; inherited1085 exact embedding search.
// The global bijection used by1077 is propagated on all ready trie edges at
// once: here an emitted glyph is the entire state, so repeated trie edges
// collapse exactly to directed graph constraints. No language pruning.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <functional>
#include <iostream>
#include <iomanip>
#include <fstream>
#include <cmath>
#include <map>
#include <numeric>
#include <queue>
#include <set>
#include <string>
#include <vector>
using namespace std;using Bits=__uint128_t;
int N,A;vector<vector<int>>T,decoder;
int invmod(int x){for(int y=1;y<N;y++)if(x*y%N==1)return y;return -1;}
int height(string m,int s){int z=0;if(m=="CYL7")z=s/7;else if(m=="MATRIX9")z=3*(s%9)+(s/9)%3;else return 0;return 1+z%A;}
int main(int argc,char**argv){string model=argv[1],mode=argv[2];double cap=atof(argv[3]);int limit=atoi(argv[4]);N=argc>5?atoi(argv[5]):83;A=argc>6?atoi(argv[6]):27;
 set<vector<int>> blocked; if(argc>9){ifstream bf(argv[9]);int q;while(bf>>q){vector<int> key(1,q);for(int i=0;i<N;i++){int x;bf>>x;key.push_back(x);}blocked.insert(key);}}
 T.assign(N,vector<int>(A));decoder.assign(N,vector<int>(N,-1));
 for(int s=0;s<N;s++)for(int a=0;a<A;a++){int y;if(!(cin>>y)||y<0||y>=N||y==s||decoder[s][y]>=0){cerr<<"Invalid transition table";return 2;}T[s][a]=y;decoder[s][y]=a;}
 int B;cin>>B;vector<vector<int>>ct(B);for(auto&r:ct){int n;cin>>n;r.resize(n);for(int&y:r)cin>>y;}
 int switchClock;cin>>switchClock;vector<vector<int>> inv(B,vector<int>(N));for(int b=0;b<B;b++)for(int x=0;x<N;x++){int y;cin>>y;if(y<0||y>=N)return 2;inv[b][y]=x;}
 int eqmode,H;cin>>eqmode>>H;if(eqmode||H){cerr<<"WIDEN1121fixed-codebook requires passage equations off";return 3;}vector<array<int,5>>hits(H);for(auto&h:hits)for(int&v:h)cin>>v;
 auto site=[&](int b,int t,int x){return t<switchClock?x:inv[b][x];};
 ofstream keylog;if(argc>8)keylog.open(argv[8]);auto start=chrono::steady_clock::now();bool timed=false,overflow=false;uint64_t nodes=0,mappings=0,duplicate=0,resetTrials=0,eqReject=0,accepted=0;vector<string>solutions;vector<double>lp;string table=argc>7?argv[7]:"";if(!table.empty()){ifstream f(table,ios::binary);double v;while(f.read((char*)&v,8))lp.push_back(v);} double bestScore=-1e300;string best;vector<int>bestFlat,bestSigma;int bestQ=-1;
 auto expired=[&](){if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>=cap)timed=true;return timed||overflow;};
 auto equationOK=[&](const vector<int>&pos){if(!eqmode)return true;
  for(auto h:hits){int delta=-1;int trim=eqmode==2?4:0;for(int k=trim;k<h[4]-trim;k++){
   int u=site(h[0],h[1]+k,pos[ct[h[0]][h[1]+k]]),v=site(h[2],h[3]+k,pos[ct[h[2]][h[3]+k]]);int d=(v-u+N)%N;
   if(delta<0)delta=d;else if(delta!=d)return false;
  }}return true;};
 auto save=[&](const vector<int>&pos,int q,int aa,int bb){resetTrials++;vector<vector<int>>pt;vector<int>flat;for(int b=0;b<B;b++){int s=q;vector<int>row;for(int t=0;t<(int)ct[b].size();t++){int y=ct[b][t],x=site(b,t,pos[y]);int a=decoder[s][x];if(a<0)return;row.push_back(a);flat.push_back(a);s=x;}pt.push_back(row);}
  if(accepted>=(uint64_t)limit){overflow=true;return;}
  vector<int>sigma(N,-1);for(int y=0;y<N;y++)if(pos[y]>=0)sigma[pos[y]]=y;vector<int>unused;for(int y=0;y<N;y++)if(pos[y]<0)unused.push_back(y);int j=0;for(int x=0;x<N;x++)if(sigma[x]<0)sigma[x]=unused[j++];
  vector<int> literalKey(1,q);literalKey.insert(literalKey.end(),sigma.begin(),sigma.end());if(blocked.count(literalKey))return;accepted++;
  string out="{\"key\":"+to_string(q)+",\"naming\":[";for(int x=0;x<N;x++){if(x)out+=",";out+=to_string(sigma[x]);}out+="]";if(mode=="affine")out+=",\"affine\":["+to_string(aa)+","+to_string(bb)+"]";out+=",\"text\":[";for(int b=0;b<B;b++){if(b)out+=",";out+="[";for(int t=0;t<(int)pt[b].size();t++){if(t)out+=",";out+=to_string(pt[b][t]);}out+="]";}out+="]}";if(keylog.is_open())keylog<<out<<"\n";double score=0;if(!lp.empty()){vector<uint64_t>offset(6);for(int k=2;k<=5;k++)offset[k]=offset[k-1]+(uint64_t)pow(A,k-1);for(const auto&r:pt)for(int t=0;t<(int)r.size();t++){int k=min(5,t+1);uint64_t ix=0;for(int j=t-k+1;j<=t;j++)ix=ix*A+r[j];score+=lp[offset[k]+ix];}}
  if(best.empty()||score>bestScore||(score==bestScore&&(flat<bestFlat||(flat==bestFlat&&(q<bestQ||(q==bestQ&&sigma<bestSigma)))))){bestScore=score;best=out;bestFlat=flat;bestSigma=sigma;bestQ=q;}if(N<=8||solutions.size()<8)solutions.push_back(move(out));
 };
 if(mode=="affine"){
  for(int aa=1;aa<N&&!expired();aa++)if(gcd(aa,N)==1)for(int bb=0;bb<N&&!expired();bb++){vector<int>pos(N);int ai=invmod(aa);for(int y=0;y<N;y++)pos[y]=(ai*(y-bb+N))%N;mappings++;if(!equationOK(pos)){eqReject++;continue;}for(int q=0;q<N&&!overflow;q++)save(pos,q,aa,bb);}
 }else{
  vector<int>labels;vector<int>idx(N,-1);for(auto&r:ct)for(int y:r)if(idx[y]<0){idx[y]=0;labels.push_back(y);}sort(labels.begin(),labels.end());int M=labels.size();for(int i=0;i<M;i++)idx[labels[i]]=i;
  vector<vector<int>>edge(M,vector<int>(M));map<pair<int,int>,set<pair<int,int>>> contexts;
  for(int b=0;b<B;b++)for(int t=1;t<(int)ct[b].size();t++){int u=idx[ct[b][t-1]],v=idx[ct[b][t]];edge[u][v]=1;contexts[{u,v}].insert({t-1<switchClock?0:b,t<switchClock?0:b});}
  struct Arc{int u,v;vector<Bits>support;};vector<Arc>arcs;vector<vector<int>>incoming(M);vector<int>degree(M);
  for(int i=0;i<M;i++)for(int j=0;j<M;j++)if(i!=j&&(edge[i][j]||edge[j][i])){Arc ar{i,j,vector<Bits>(N)};for(int x=0;x<N;x++)for(int y=0;y<N;y++)if(x!=y){bool ok=true;for(auto [p,c]:contexts[{i,j}])if(decoder[inv[p][x]][inv[c][y]]<0)ok=false;for(auto [p,c]:contexts[{j,i}])if(decoder[inv[p][y]][inv[c][x]]<0)ok=false;if(ok)ar.support[x]|=Bits(1)<<y;}incoming[j].push_back(arcs.size());degree[i]++;arcs.push_back(move(ar));}
  vector<Bits>initial(M,(Bits(1)<<N)-1);bool possible=true;
  // Self-edges at the chart switch have a unary predicate; constant-chart doubles remain impossible.
  for(int i=0;i<M;i++)if(edge[i][i]){Bits allowed=0;for(int x=0;x<N;x++){bool ok=true;for(auto [p,c]:contexts[{i,i}])if(decoder[inv[p][x]][inv[c][x]]<0)ok=false;if(ok)allowed|=Bits(1)<<x;}initial[i]&=allowed;if(!initial[i])possible=false;}
  auto pop=[](Bits b){return __builtin_popcountll((uint64_t)b)+__builtin_popcountll((uint64_t)(b>>64));};
  auto low=[](Bits b){uint64_t a=b;return a?__builtin_ctzll(a):64+__builtin_ctzll((uint64_t)(b>>64));};
  auto matching=[&](const vector<Bits>&d){vector<int>owner(N,-1),order(M);iota(order.begin(),order.end(),0);sort(order.begin(),order.end(),[&](int a,int b){return pop(d[a])<pop(d[b]);});function<bool(int,vector<bool>&)>aug=[&](int u,vector<bool>&v){for(Bits z=d[u];z;z&=z-1){int x=low(z);if(v[x])continue;v[x]=true;if(owner[x]<0||aug(owner[x],v)){owner[x]=u;return true;}}return false;};for(int u:order){vector<bool>v(N);if(!aug(u,v))return false;}return true;};
  function<bool(vector<Bits>&)>propagate=[&](vector<Bits>&d){queue<int>q;vector<bool>queued(arcs.size(),true);for(int i=0;i<(int)arcs.size();i++)q.push(i);bool singles=true;while(!q.empty()||singles){
    if(singles){singles=false;Bits used=0;for(int i=0;i<M;i++){if(!d[i])return false;if(pop(d[i])==1){if(used&d[i])return false;used|=d[i];}}for(int i=0;i<M;i++)if(pop(d[i])>1){Bits nd=d[i]&~used;if(!nd)return false;if(nd!=d[i]){d[i]=nd;if(pop(nd)==1)singles=true;for(int ai:incoming[i])if(!queued[ai]){queued[ai]=true;q.push(ai);}}}}
    if(q.empty())continue;int ai=q.front();q.pop();queued[ai]=false;const auto&ar=arcs[ai];Bits nd=0;for(Bits z=d[ar.u];z;z&=z-1){int x=low(z);if(ar.support[x]&d[ar.v])nd|=Bits(1)<<x;}if(!nd)return false;if(nd!=d[ar.u]){d[ar.u]=nd;if(pop(nd)==1)singles=true;for(int aj:incoming[ar.u])if(!queued[aj]){queued[aj]=true;q.push(aj);}}
   }return true;};
  function<void(vector<Bits>,int)>dfs=[&](vector<Bits>d,int depth){nodes++;if((nodes&63)==0&&expired())return;if(!propagate(d))return;if((depth%4==0)&&!matching(d))return;int v=-1,best=N+1;for(int i=0;i<M;i++){int k=pop(d[i]);if(k>1&&(k<best||(k==best&&(v<0||degree[i]>degree[v])))){v=i;best=k;}}
   if(v<0){vector<int>pos(N,-1),unseen,freeSites;Bits used=0;for(int i=0;i<M;i++){pos[labels[i]]=low(d[i]);used|=d[i];}for(int y=0;y<N;y++)if(idx[y]<0)unseen.push_back(y);for(int x=0;x<N;x++)if(!(used&(Bits(1)<<x)))freeSites.push_back(x);do{for(int k=0;k<(int)unseen.size();k++)pos[unseen[k]]=freeSites[k];mappings++;for(int q=0;q<N&&!overflow;q++)save(pos,q,0,0);if(expired())break;}while(next_permutation(freeSites.begin(),freeSites.end()));return;}
   Bits choices=d[v];while(choices&&!timed&&!overflow){int x=low(choices);choices&=choices-1;auto next=d;next[v]=Bits(1)<<x;dfs(move(next),depth+1);}
  };
  if(possible)dfs(initial,0);
 }
 cout<<setprecision(17)<<"{\"status\":\""<<(timed?"UNRESOLVED_TIME":overflow?"UNRESOLVED_STORAGE":"COMPLETE")<<"\",\"nodes\":"<<nodes<<",\"mappings\":"<<mappings<<",\"reset_trials\":"<<resetTrials<<",\"duplicate_plaintext_keys\":"<<duplicate<<",\"accepted_keys\":"<<accepted<<",\"equation_rejected_mappings\":"<<eqReject<<",\"best_score\":"<<bestScore<<",\"selected\":"<<(best.empty()?"null":best)<<",\"enumeration\":\"all full naming and reset keys, including every unobserved naming completion; all candidates scored, all keys streamed, first8 witnesses retained\",\"witnesses\":[";for(size_t i=0;i<solutions.size();i++){if(i)cout<<',';cout<<solutions[i];}cout<<"]}\n";
}
