// Exact finite deck-pair search with verified group-word witnesses; one thread.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using namespace std;
using V=vector<int>;using Acts=vector<V>;
V step(const V& d,const V&u){V z(d.size());for(int x=0;x<(int)d.size();x++)z[x]=d[u[x]];return z;}
uint64_t hashdeck(const V&d){uint64_t h=1469598103934665603ULL;for(int x:d){h^=x+1;h*=1099511628211ULL;}return h;}
struct Solver{
 int n,A,H;Acts U;V mask;bool strict;double cap;chrono::steady_clock::time_point start;uint64_t nodes=0,words=0;bool capped=false;V p,q,answerp,answerq;unordered_set<string> dead;
 bool timeout(){return chrono::duration<double>(chrono::steady_clock::now()-start).count()>=cap;}
 string key(int t,const V&d,const V&e){string s(1,char(t));for(int x:d)s+=char(x);for(int x:e)s+=char(x);return s;}
 bool dfs(int t,const V&d,const V&e){
  if((++nodes&1023)==0&&timeout()){capped=true;return false;}
  if(t==H){answerp=p;answerq=q;return true;}
  auto sig=key(t,d,e);if(dead.count(sig))return false;
  for(int a=0;a<A;a++)for(int b=0;b<A;b++){
   if(mask[t]&&a!=b)continue;if(!mask[t]&&strict&&a==b)continue;
   if((d[a]==e[b])!=bool(mask[t]))continue;
   p.push_back(a);q.push_back(b);bool ok=dfs(t+1,step(d,U[a]),step(e,U[b]));p.pop_back();q.pop_back();if(ok)return true;if(capped)return false;
  }
  if(dead.size()<500000)dead.insert(move(sig));return false;
 }
 V decodeword(uint32_t w){V x(4);for(int j=3;j>=0;j--){x[j]=w%A;w/=A;}return x;}
 bool bridgeok(const V&a,const V&b){V d(n),e(n);iota(d.begin(),d.end(),0);e=d;for(int t=0;t<4;t++){if(strict&&a[t]==b[t])return false;if(d[a[t]]==e[b[t]])return false;d=step(d,U[a[t]]);e=step(e,U[b[t]]);}return d==e;}
 bool collisions(){
  // A four-letter identity of actions is sufficient for both rejoin gaps.
  if(H!=25||mask!=V({0,0,0,0,1,1,1,1,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1}))return false;
  unordered_map<uint64_t,uint32_t> seen;seen.reserve(A*A*A*A);V d0(n);iota(d0.begin(),d0.end(),0);uint32_t w=0;
  for(int a=0;a<A;a++){auto d1=step(d0,U[a]);for(int b=0;b<A;b++){auto d2=step(d1,U[b]);for(int c=0;c<A;c++){auto d3=step(d2,U[c]);for(int e=0;e<A;e++,w++){
   if((++words&2047)==0&&timeout())return false;auto d4=step(d3,U[e]);uint64_t h=hashdeck(d4);auto it=seen.find(h);
   if(it!=seen.end()){auto old=decodeword(it->second);V nw={a,b,c,e};if(bridgeok(old,nw)){answerp=old;answerq=nw;answerp.insert(answerp.end(),4,0);answerq.insert(answerq.end(),4,0);answerp.insert(answerp.end(),old.begin(),old.end());answerq.insert(answerq.end(),nw.begin(),nw.end());answerp.insert(answerp.end(),13,0);answerq.insert(answerq.end(),13,0);return true;}}
   else seen[h]=w;
  }}}}return false;
 }
};
int main(){Solver s;int strong;cin>>s.n>>s.A>>s.H>>strong>>s.cap;s.strict=strong;s.mask.resize(s.H);for(int&x:s.mask)cin>>x;s.U.assign(s.A,V(s.n));for(auto&r:s.U)for(int&x:r)cin>>x;s.start=chrono::steady_clock::now();bool found=s.collisions();string method=found?"four_action_collision":"exhaustive_pair_deck_DFS";if(!found){V d(s.n);iota(d.begin(),d.end(),0);if(s.timeout())s.capped=true;else found=s.dfs(0,d,d);}
 cout<<"{\"status\":\""<<(found?"FEASIBLE":s.capped?"CAPPED":"EXHAUSTED")<<"\",\"nodes\":"<<s.nodes<<",\"words\":"<<s.words<<",\"memo_states\":"<<s.dead.size()<<",\"method\":\""<<method<<"\",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-s.start).count()<<",\"plaintext\":[";
 for(int b=0;b<2;b++){if(b)cout<<',';cout<<'[';auto&r=b?s.answerq:s.answerp;for(int j=0;j<(int)r.size();j++){if(j)cout<<',';cout<<r[j];}cout<<']';}cout<<"]}\n";
}
