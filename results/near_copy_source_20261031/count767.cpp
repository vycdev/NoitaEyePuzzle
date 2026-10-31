#include <algorithm>
#include <array>
#include <functional>
#include <cstdint>
#include <vector>
using namespace std;
struct H {int i,j,s,t,u,v,d,n,rich,literal;int f[83];};
struct E {int a,b,s,t,d,code;};
// Geometry-only companion. The frozen core751 algebra remains unchanged.
// out[0] total; [1..8] depth; [16+mask] participating-body set.
extern "C" void closures767(const H* h,int n,int64_t* out){
 fill(out,out+528,0);vector<E> es;vector<int> adj[9];
 for(int k=0;k<n;k++){auto x=h[k];adj[x.i].push_back(es.size());es.push_back({x.i,x.j,x.s,x.t,x.d,2*k});adj[x.j].push_back(es.size());es.push_back({x.j,x.i,x.u,x.v,-x.d,2*k+1});}
 function<void(int,int,int,int,int,int,int,int,int)> walk=[&](int root,int at,int mask,int d,int lo,int hi,int first,int last,int depth){
  for(int k:adj[at]){auto e=es[k];if(e.code==(last^1))continue;int a=max(lo,e.s-d),b=min(hi,e.t-d);if(a>=b)continue;
   if(e.b==root){if(depth+1<=8&&d+e.d==0&&first<(e.code^1)){out[0]++;out[depth+1]++;out[16+mask]++;}}
   else if(depth+1<8&&e.b>root&&!(mask&(1<<e.b)))walk(root,e.b,mask|(1<<e.b),d+e.d,a,b,first,e.code,depth+1);
  }
 };
 for(int root=0;root<9;root++)for(int k:adj[root]){auto e=es[k];if(e.b>root)walk(root,e.b,(1<<root)|(1<<e.b),e.d,e.s,e.t,e.code,e.code,1);}
}
