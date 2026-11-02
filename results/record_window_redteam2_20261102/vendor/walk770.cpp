#include <algorithm>
#include <array>
#include <cstdint>
#include <functional>
#include <vector>
using namespace std;
struct Edge770 { int a,b,s,t,d,code; };
// 751's walk, without the count>=69 stopping rule. Depth/orientation retained.
extern "C" void closures770(const int* windows,int n,int64_t limit,int64_t* out) {
 vector<Edge770> edges; vector<int> adj[9];
 for(int x=0;x<n;x++) {
  const int* h=windows+5*x; Edge770 a{h[0],h[1],h[2],h[3],h[4],2*x};
  adj[a.a].push_back(edges.size());edges.push_back(a);
  Edge770 b{a.b,a.a,a.s+a.d,a.t+a.d,-a.d,2*x+1};
  adj[b.a].push_back(edges.size());edges.push_back(b);
 }
 int64_t count=0,nodes=0;bool capped=false;
 function<void(int,int,int,int,int,int,int,int,int)> dfs=[&](int root,int at,int mask,int d,int lo,int hi,int first,int last,int depth) {
  if(++nodes>limit){capped=true;return;}
  for(int ei:adj[at]){auto&e=edges[ei];if(e.code==(last^1))continue;
   int a=max(lo,e.s-d),b=min(hi,e.t-d);if(a>=b)continue;
   if(e.b==root){if(depth+1<=8&&d+e.d==0&&first<(e.code^1))count++;}
   else if(depth+1<8&&e.b>root&&!(mask&(1<<e.b)))dfs(root,e.b,mask|(1<<e.b),d+e.d,a,b,first,e.code,depth+1);
   if(capped)return;
  }
 };
 for(int root=0;root<9&&!capped;root++)for(int ei:adj[root]){auto&e=edges[ei];if(e.b>root)dfs(root,e.b,(1<<root)|(1<<e.b),e.d,e.s,e.t,e.code,e.code,1);if(capped)break;}
 out[0]=count;out[1]=nodes;out[2]=capped;
}
