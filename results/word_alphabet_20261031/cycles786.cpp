#include <algorithm>
#include <vector>
#include <functional>
#include <climits>
using namespace std;
struct E{int b,s,t,d,code;};
extern "C" unsigned long long cycles786(const int*W,int n,int*overflow){
 vector<E>adj[9];for(int z=0;z<n;z++){const int*p=W+5*z;int i=p[0],j=p[1],d=p[2],s=p[3],t=p[4];adj[i].push_back({j,s,t,d,2*z});adj[j].push_back({i,s+d,t+d,-d,2*z+1});}
 unsigned long long total=0;*overflow=0;
 function<void(int,int,int,int,int,int,int,int,int)>dfs=[&](int root,int at,int mask,int d,int lo,int hi,int first,int last,int depth){
  for(const auto&e:adj[at]){if(e.code==(last^1))continue;int left=max(lo,e.s-d),right=min(hi,e.t-d);if(left>=right)continue;
   if(e.b==root){if(depth+1<=8&&d+e.d==0&&first<(e.code^1)){if(total==ULLONG_MAX){*overflow=1;return;}total++;}}
   else if(e.b>root&&!(mask&(1<<e.b))&&depth+1<8)dfs(root,e.b,mask|(1<<e.b),d+e.d,left,right,first,e.code,depth+1);
   if(*overflow)return;
  }
 };
 for(int root=0;root<9;root++)for(const auto&e:adj[root])if(e.b>root){dfs(root,e.b,(1<<root)|(1<<e.b),e.d,e.s,e.t,e.code,e.code,1);if(*overflow)return total;}
 return total;
}
