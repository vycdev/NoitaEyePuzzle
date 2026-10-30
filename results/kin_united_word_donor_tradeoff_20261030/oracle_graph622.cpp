// Independent literal graph oracle: full finite label loops and explicit path stack.
#include <iostream>
#include <vector>
#include <array>
#include <set>
#include <algorithm>
struct Passage{int i,j,s,e,t,u,o,len;std::array<int,83>map;bool extra;};
struct Arc{int i,j,s,e,o,id;std::array<int,83>map;};
struct Frame{int body,seen,delta,lo,hi,first,last,depth,next;};
int main(int argc,char**argv){
 long long cap=argc>1?std::stoll(argv[1]):20000000;int n,m;std::cin>>n>>m;std::vector<std::vector<int>>S(n);for(auto&v:S){int len;std::cin>>len;v.resize(len);for(auto&x:v)std::cin>>x;}
 std::vector<Passage>H;std::vector<std::vector<Arc>>adj(n);std::set<std::array<int,5>>exempt={{6,7,67,70,34},{7,8,33,32,33},{7,8,67,65,33},{1,2,28,33,28},{6,8,67,68,30}};std::array<std::array<std::set<int>,9>,9>offsets;
 int extras=0,maxoff=0;
 for(int k=0;k<m;k++){
  Passage p;int count;std::cin>>p.i>>p.j>>p.s>>p.e>>p.t>>p.u>>p.o>>p.len>>count;p.map.fill(-1);std::array<int,83>inverse;inverse.fill(-1);
  for(int z=0;z<count;z++){int a,b;std::cin>>a>>b;p.map[a]=b;inverse[b]=a;}
  p.extra=!exempt.count({p.i,p.j,p.s,p.t,p.len});extras+=p.extra;offsets[p.i][p.j].insert(p.o);maxoff=std::max(maxoff,(int)offsets[p.i][p.j].size());H.push_back(p);
  adj[p.i].push_back({p.i,p.j,p.s,p.e,p.o,2*k,p.map});adj[p.j].push_back({p.j,p.i,p.t,p.u,-p.o,2*k+1,inverse});
 }
 long long noncommuting=0,bad=0;int best=0;
 for(int a=0;a<m;a++)for(int b=0;b<a;b++)if(H[a].extra||H[b].extra)for(int x=0;x<83;x++){
  int f=H[a].map[x],g=H[b].map[x];if(f<0||g<0)continue;int fg=H[a].map[g],gf=H[b].map[f];if(fg>=0&&gf>=0&&fg!=gf)noncommuting++;
 }
 for(int a=0;a<n;a++)for(const auto&e:adj[a])for(const auto&f:adj[e.j]){
  if(f.j==a)continue;
  for(const auto&g:adj[f.j]){
   if(g.j!=a||e.o+f.o+g.o!=0)continue;
   int left=std::max({e.s,f.s-e.o,g.s-e.o-f.o}),right=std::min({e.e,f.e-e.o,g.e-e.o-f.o});if(left>=right)continue;
   std::array<bool,83>present{};for(int pos=left;pos<right;pos++)present[S[a][pos]]=true;int distinct=0,wrong=0;
   for(int x=0;x<83;x++)if(present[x]){distinct++;int y=e.map[x],z=y<0?-1:f.map[y],w=z<0?-1:g.map[z];if(w!=x)wrong++;}
   bad+=wrong;if(!wrong)best=std::max(best,distinct);
  }
 }
 // Every explicit stack frame is one original bounded walk call, preserving cap semantics.
 long long nodes=0;int closures=0;bool capped=false;
 for(int root=0;root<n&&!capped&&closures<70;root++)for(const auto&first:adj[root]){
  if(first.j<=root)continue;
  std::vector<Frame>stack;stack.push_back({first.j,(1<<root)|(1<<first.j),first.o,first.s,first.e,first.id,first.id,1,0});nodes++;
  if(nodes>cap){capped=true;break;}
  while(!stack.empty()&&!capped&&closures<70){
   Frame&f=stack.back();if(f.next==(int)adj[f.body].size()){stack.pop_back();continue;}
   auto e=adj[f.body][f.next++];if(e.id==(f.last^1))continue;int lo=std::max(f.lo,e.s-f.delta),hi=std::min(f.hi,e.e-f.delta);if(lo>=hi)continue;
   if(e.j==root){if(f.depth+1<=8&&f.delta+e.o==0&&f.first<(e.id^1))closures++;}
   else if(f.depth+1<8&&e.j>root&&!(f.seen&(1<<e.j))){Frame child={e.j,f.seen|(1<<e.j),f.delta+e.o,lo,hi,f.first,e.id,f.depth+1,0};stack.push_back(child);if(++nodes>cap)capped=true;}
  }
  if(capped||closures>=70)break;
 }
 std::cout<<m<<' '<<extras<<' '<<maxoff<<' '<<closures<<' '<<noncommuting<<' '<<best<<' '<<bad<<' '<<nodes<<' '<<(capped?"UNKNOWN":closures>=70?"AT_LEAST":"EXACT")<<'\n';
}
