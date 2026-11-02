// R1 lazy card paths. Exact DFS over partial involutions, no language model.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <vector>
using namespace std;
struct Query {int a=-1,p=-1,b=-1,step=0,target=0;vector<int> values;};
struct Event {int b,c,oldtime,oldpos;};
struct Solver {
 int N,A,B;double cap;uint64_t seed;string progresspath;double lastprogress=0;
 vector<int> bank,deck,bankindex,poolid,T,initialT;
 vector<vector<int>> pools,cipher,plain,lasttime,lastpos;
 vector<pair<int,int>> trail;vector<Event> events;
 vector<vector<int>> bestplain;vector<int> solutionT;
 uint64_t nodes=0,queries=0,pathsteps=0,conflicts=0,branches=0,solutions=0;
 int maxprefix=0,maxassigned=0,maxdepth=0;bool timedout=false;
 chrono::steady_clock::time_point start;
 double elapsed(){return chrono::duration<double>(chrono::steady_clock::now()-start).count();}
 int assigned(){int z=0;for(int a=0;a<A;a++)for(auto &pool:pools)for(int p:pool)z+=T[a*N+p]>=0;return z;}
 int paircount(int a,int side){int z=0;for(int p:pools[side])z+=T[a*N+p]>p;return z;}
 void setvalue(int a,int p,int q){int k=a*N+p;trail.push_back({k,T[k]});T[k]=q;}
 bool assign(int a,int p,int q){
  if(T[a*N+p]>=0)return T[a*N+p]==q;
  int side=poolid[p];if(side<0||poolid[q]!=side)return false;
  if(q!=p&&T[a*N+q]>=0)return false;
  setvalue(a,p,q);if(q!=p)setvalue(a,q,p);
  int pairs=paircount(a,side),free=0;
  for(int x:pools[side])free+=T[a*N+x]<0;
  if(pairs>3||free<2*(3-pairs))return false;
  if(pairs==3)for(int x:pools[side])if(T[a*N+x]<0)setvalue(a,x,x);
  return true;
 }
 vector<int> domain(int a,int p){
  int side=poolid[p],pairs=paircount(a,side),free=0;
  vector<int> out;
  for(int q:pools[side])if(T[a*N+q]<0)free++;
  if(free-1>=2*(3-pairs))out.push_back(p);
  if(pairs<3)for(int q:pools[side])if(q!=p&&T[a*N+q]<0)out.push_back(q);
  return out;
 }
 // Returns -1 conflict, 0 blocked, 1 completely propagated.
 int propagate(Query &choice){
  bool changed=true;
  while(changed){
   changed=false;choice=Query{};
   for(int b=0;b<B;b++){
    int t=plain[b].size();if(t==(int)cipher[b].size())continue;
    queries++;int c=cipher[b][t],p=lastpos[b][c],j=lasttime[b][c];
    for(;j<t;j++){
     pathsteps++;p=(p+N-1)%N;
     if(j>=3){int a=plain[b][j-3],q=T[a*N+p];
      if(q<0){
       Query z;z.a=a;z.p=p;z.b=b;z.step=j;z.target=t;z.values=domain(a,p);
       if(z.values.empty()){conflicts++;return -1;}
       if(choice.a<0||z.values.size()<choice.values.size()||
         (z.values.size()==choice.values.size()&&t-j<choice.target-choice.step))choice=z;
       break;
      }
      p=q;
     }
    }
    if(j<t)continue;
    int ri=bankindex[p];if(ri<0){conflicts++;return -1;}
    int shift=0;for(int k=max(0,t-3);k<t;k++)shift+=plain[b][k]+1;
    int a=(ri-shift)%A;if(a<0)a+=A;
    events.push_back({b,c,lasttime[b][c],lastpos[b][c]});
    plain[b].push_back(a);lasttime[b][c]=t;lastpos[b][c]=p;changed=true;
   }
  }
  int prefix=0;for(auto &s:plain)prefix+=s.size();
  if(prefix>maxprefix){maxprefix=prefix;bestplain=plain;}
  return choice.a<0?1:0;
 }
 void undo(size_t mark,size_t eventmark){
  while(events.size()>eventmark){auto e=events.back();events.pop_back();
   plain[e.b].pop_back();lasttime[e.b][e.c]=e.oldtime;lastpos[e.b][e.c]=e.oldpos;
  }
  while(trail.size()>mark){auto x=trail.back();trail.pop_back();T[x.first]=x.second;}
 }
 bool complete(){
  auto save=T;
  for(int a=0;a<A;a++)for(int side=0;side<2;side++){
   int need=3-paircount(a,side);vector<int> free;
   for(int p:pools[side])if(T[a*N+p]<0)free.push_back(p);
   if((int)free.size()<2*need){T=save;return false;}
   for(int j=0;j<2*need;j+=2){T[a*N+free[j]]=free[j+1];T[a*N+free[j+1]]=free[j];}
   for(int j=2*need;j<(int)free.size();j++)T[a*N+free[j]]=free[j];
  }
  solutionT=T;T=save;return true;
 }
 bool dfs(int depth=0){
  nodes++;maxdepth=max(maxdepth,depth);
  if((nodes&1023)==1){
   double now=elapsed();
   if(now-lastprogress>=30){ofstream f(progresspath);f<<"{\"seconds\":"<<now<<",\"nodes\":"<<nodes<<",\"max_prefix\":"<<maxprefix<<",\"max_assigned\":"<<maxassigned<<",\"conflicts\":"<<conflicts<<"}\n";lastprogress=now;}
   if(now>=cap){timedout=true;return false;}
  }
  Query q;int state=propagate(q);
  if(state<0)return false;
  maxassigned=max(maxassigned,assigned());
  if(state==1){if(!complete())return false;solutions++;bestplain=plain;return true;}
  // Fixed value order: identity first; mates in a seed-dependent cyclic order.
  // It depends on the packet namespace, never the hidden key or plaintext.
  if(q.values.size()>2){size_t skip=q.values[0]==q.p?1:0;
   uint64_t v=seed+uint64_t(q.a*131+q.p*17);
   rotate(q.values.begin()+skip,q.values.begin()+skip+v%(q.values.size()-skip),q.values.end());
  }
  branches+=q.values.size();
  for(int v:q.values){
   size_t mark=trail.size(),eventmark=events.size();
   if(assign(q.a,q.p,v)&&dfs(depth+1))return true;
   undo(mark,eventmark);if(timedout)return false;
  }
  return false;
 }
 void readinput(const string &name){
  ifstream f(name);f>>N>>A>>B>>cap>>seed;
  bank.resize(A);deck.resize(N);for(int &v:bank)f>>v;for(int &v:deck)f>>v;
  pools.resize(2);poolid.assign(N,-1);bankindex.assign(N,-1);
  for(int j=0;j<A;j++)bankindex[bank[j]]=j;
  auto sortedbank=bank;sort(sortedbank.begin(),sortedbank.end());
  for(int j=0;j<min(14,A);j++)pools[0].push_back(sortedbank[j]);
  for(int p=0;p<N&&(int)pools[1].size()<min(13,N-A);p++)if(bankindex[p]<0)pools[1].push_back(p);
  for(int side=0;side<2;side++)for(int p:pools[side])poolid[p]=side;
  T.resize(A*N);for(int &v:T)f>>v;initialT=T;
  cipher.resize(B);plain.resize(B);lasttime.assign(B,vector<int>(N,0));lastpos.assign(B,vector<int>(N,0));
  for(int b=0;b<B;b++){
   int len;f>>len;cipher[b].resize(len);for(int &v:cipher[b])f>>v;
   for(int p=0;p<N;p++)lastpos[b][deck[p]]=p;
  }
  if(!f)throw runtime_error("bad input");
 }
 void emit(const string &path,bool sat){
  ofstream o(path);o<<"{\"status\":\""<<(sat?"SAT":timedout?"UNKNOWN":"UNSAT")<<"\",\"seconds\":"<<elapsed()
   <<",\"nodes\":"<<nodes<<",\"queries\":"<<queries<<",\"path_steps\":"<<pathsteps
   <<",\"conflicts\":"<<conflicts<<",\"branches\":"<<branches<<",\"max_prefix\":"<<maxprefix
   <<",\"max_assigned\":"<<maxassigned<<",\"max_depth\":"<<maxdepth<<",\"plaintext\":[";
  for(size_t b=0;b<bestplain.size();b++){if(b)o<<",";o<<"[";for(size_t j=0;j<bestplain[b].size();j++){if(j)o<<",";o<<bestplain[b][j];}o<<"]";}
  o<<"],\"T\":[";for(size_t j=0;j<solutionT.size();j++){if(j)o<<",";o<<solutionT[j];}o<<"]}\n";
 }
};
int main(int argc,char**argv){try{if(argc!=3)return 2;Solver s;s.readinput(argv[1]);s.progresspath=string(argv[2])+".progress.json";s.start=chrono::steady_clock::now();bool sat=s.dfs();s.emit(argv[2],sat);return 0;}catch(const exception &e){cerr<<e.what()<<"\n";return 3;}}
