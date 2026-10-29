// Independent streaming elementary-cycle counter. Input/output documented in README.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <sys/resource.h>
#include <vector>
using namespace std;
struct Edge {int a,b,l,r,d,id;array<int,83> f;};
vector<int> ranks; int max_length=8; bool early_above=false;
vector<Edge> edges;vector<vector<int>> adj;vector<vector<int>> bodies;
uint64_t closures=0,offyes=0,offno=0,timedyes=0,timedno=0,ge24=0,visits=0,relations=0,opportunities=0;
chrono::steady_clock::time_point begin_time; double limit_s=600;uint64_t visit_cap=2000000000ULL;
void check(){if(visits>visit_cap)throw runtime_error("cap exceeded: node cap");if(chrono::duration<double>(chrono::steady_clock::now()-begin_time).count()>limit_s)throw runtime_error("cap exceeded: time cap");}
void dfs(int start,int cur,int mask,int lo,int hi,int shift,const array<int,83>& comp,int first,int depth){
 if((++visits&65535)==0)check();
 for(int ei:adj[cur]){
  if(depth && ei/2!=first/2 && ranks[ei/2]<ranks[first/2])continue;
  if(depth==0 && (ei&1))continue;
  const Edge&e=edges[ei];int l=max(lo,e.l-shift),r=min(hi,e.r-shift);if(l>=r)continue;
  if(e.b==start){
   if(depth<1||ei/2==first/2||shift+e.d!=0||depth+1>max_length)continue;
   // Anchor is the lexicographically least even directed code in the cycle.
   // This exactly reproduces the historical comma-separated-string representative.
   ++closures; if(early_above && closures>1380)throw runtime_error("ABOVE"); ge24+=r-l>=24;
   bool timed[83]={};for(int t=l;t<r;t++)timed[bodies[start][t]]=true;
   const Edge&direct=edges[ei^1];
   for(int x=0;x<83;x++)if(comp[x]>=0&&direct.f[x]>=0){
    bool ok=comp[x]==direct.f[x];
    if(timed[x]){timedyes+=ok;timedno+=!ok;}else{offyes+=ok;offno+=!ok;}
   }
  }else if(!(mask&(1<<e.b)) && depth+1<max_length && (depth==0 || ranks[ei/2]>ranks[first/2])){
   array<int,83> next;for(int x=0;x<83;x++)next[x]=comp[x]<0?-1:e.f[comp[x]];
   dfs(start,e.b,mask|(1<<e.b),l,r,shift+e.d,next,depth?first:ei,depth+1);
  }
 }
}
int main(int argc,char**argv){
 begin_time=chrono::steady_clock::now();if(argc>1)limit_s=stod(argv[1]);if(argc>2)visit_cap=stoull(argv[2]);if(argc>3)max_length=stoi(argv[3]);if(argc>4)early_above=string(argv[4])=="above";
 // One worker; bounded input sizes keep managed storage below 32 MiB (64 MiB envelope).
 // No per-cycle allocation or relation table exists. RSS is reported separately.
 int n,m;if(!(cin>>n>>m))return 2;if(n<1||n>9||m<0||m>10000||max_length<2||max_length>9){cout<<"{\"status\":\"cap exceeded: input cap\"}\n";return 3;}
 bodies.resize(n);adj.resize(n);for(auto&b:bodies){int len;if(!(cin>>len)||len<0||len>10000){cout<<"{\"status\":\"cap exceeded: body size cap\"}\n";return 3;}b.resize(len);for(int&x:b)if(!(cin>>x)||x<0||x>82)return 2;}
 vector<int> ae;
 for(int k=0;k<m;k++){
  Edge e;e.f.fill(-1);int q,flag;if(!(cin>>e.a>>e.b>>e.l>>e.r>>e.d>>flag>>q))return 2;if(e.a<0||e.b<0||e.a>=n||e.b>=n||e.a==e.b||e.l<0||e.r<e.l||e.r>(int)bodies[e.a].size()||e.l+e.d<0||e.r+e.d>(int)bodies[e.b].size()||q<0||q>83)return 2;e.id=2*k;ae.push_back(flag);
  Edge rev;rev.f.fill(-1);rev.a=e.b;rev.b=e.a;rev.l=e.l+e.d;rev.r=e.r+e.d;rev.d=-e.d;rev.id=2*k+1;
  for(int j=0,x,y;j<q;j++){if(!(cin>>x>>y)||x<0||x>82||y<0||y>82||e.f[x]>=0||rev.f[y]>=0)return 2;e.f[x]=y;rev.f[y]=x;}
  adj[e.a].push_back(edges.size());edges.push_back(e);adj[rev.a].push_back(edges.size());edges.push_back(rev);
 }
 ranks.resize(m);vector<int> order(m);for(int i=0;i<m;i++)order[i]=i;sort(order.begin(),order.end(),[](int a,int b){return to_string(2*a)+","<to_string(2*b)+",";});for(int i=0;i<m;i++)ranks[order[i]]=i;
 string status="ok";
 try {
 for(int i=0;i<m;i++)for(int j=i+1;j<m;j++)if(!(ae[i]&&ae[j]))for(int x=0;x<83;x++){
  auto&f=edges[2*i].f;auto&g=edges[2*j].f;
  if(f[x]>=0&&g[x]>=0&&f[g[x]]>=0&&g[f[x]]>=0){opportunities++;relations+=f[g[x]]!=g[f[x]]; if(early_above && relations>2380)throw runtime_error("ABOVE");}
 }
 for(int s=0;s<n;s++){array<int,83> id;for(int x=0;x<83;x++)id[x]=x;dfs(s,s,1<<s,0,bodies[s].size(),0,id,-1,0);}check();}catch(const exception&e){status=e.what();}
 rusage ru;getrusage(RUSAGE_SELF,&ru);
 #ifdef __APPLE__
 long rss=ru.ru_maxrss;
 #else
 long rss=ru.ru_maxrss*1024;
 #endif
 cout<<"{\"status\":\""<<status<<"\",\"closures\":"<<closures<<",\"closures_ge24\":"<<ge24<<",\"relations\":"<<relations<<",\"relation_opportunities\":"<<opportunities<<",\"off_agree\":"<<offyes<<",\"off_fail\":"<<offno<<",\"timed_agree\":"<<timedyes<<",\"timed_fail\":"<<timedno<<",\"nodes\":"<<visits<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-begin_time).count()<<",\"peak_rss_bytes\":"<<rss<<"}\n";
 return status=="ok"||status=="ABOVE"?0:3;
}
