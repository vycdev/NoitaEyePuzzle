// Exact translation of step569's bounded DFS. Same traversal and 20M-node cap.
#include <algorithm>
#include <iostream>
#include <vector>
struct Edge {int a,b,lo,hi,off,id;};
std::vector<Edge> edges;
std::vector<std::vector<int>> adj;
long long limit=20000000;long long nodes=0;int closures=0;bool unknown=false;
void walk(int root,int at,int seen,int delta,int lo,int hi,int first,int last,int depth){
 ++nodes;if(nodes>limit){unknown=true;return;}
 for(int idx:adj[at]){auto e=edges[idx];if(e.id==(last^1))continue;
  int l=std::max(lo,e.lo-delta),r=std::min(hi,e.hi-delta);if(l>=r)continue;
  if(e.b==root){if(depth+1<=8&&delta+e.off==0&&first<(e.id^1))++closures;}
  else if(depth+1<8&&e.b>root&&!(seen&(1<<e.b)))walk(root,e.b,seen|(1<<e.b),delta+e.off,l,r,first,e.id,depth+1);
  if(unknown||closures>=70)return;
 }
}
int main(int argc,char**argv){if(argc>1)limit=std::stoll(argv[1]);int n,m;if(!(std::cin>>n>>m))return 1;adj.resize(n);
 for(int z=0;z<m;z++){int i,j,s,e,t,u,o;std::cin>>i>>j>>s>>e>>t>>u>>o;
  edges.push_back({i,j,s,e,o,2*z});adj[i].push_back(2*z);
  edges.push_back({j,i,t,u,-o,2*z+1});adj[j].push_back(2*z+1);
 }
 for(int root=0;root<n;root++){
  for(int idx:adj[root]){auto e=edges[idx];if(e.b>root)walk(root,e.b,(1<<root)|(1<<e.b),e.off,e.lo,e.hi,e.id,e.id,1);if(unknown||closures>=70)break;}
  if(unknown||closures>=70)break;
 }
 std::cout<<closures<<" "<<nodes<<" "<<(unknown?"UNKNOWN":closures>=70?"AT_LEAST":"EXACT")<<"\n";
}
