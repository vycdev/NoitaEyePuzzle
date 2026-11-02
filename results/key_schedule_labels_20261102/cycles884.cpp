#include <algorithm>
#include <vector>
#include <set>
#include <functional>
#include <cstdint>
using namespace std;
extern "C" int encode870(const int*body,int len,const int*deck,const int*read,const int*actions,const int*S,int A,int delay,int rotate,int guard,int spare,int*out,int*ng){
 int D[83],next[83],q[3]={-1,-1,-1},last=-1;copy(deck,deck+83,D);*ng=0;
 for(int t=0;t<len;t++){
  int a=body[t],sh=0;if(a<0||a>=A)return 1;for(int j=0;j<delay;j++)if(q[j]>=0)sh+=q[j]+1;
  int site=read[rotate?(a+sh)%A:a];bool active=false;
  if(guard)for(int j=0;j<A;j++)if(D[read[j]]==last)active=true;
  if(active){(*ng)++;if(D[site]==last)site=spare;}
  int c=D[site];if(c==last)return 2;out[t]=c;last=c;
  int old=delay?q[0]:a;const int*U=old<0?S:actions+83*old;
  for(int p=0;p<83;p++)next[p]=D[U[p]];copy(next,next+83,D);
  if(delay){for(int j=1;j<delay;j++)q[j-1]=q[j];q[delay-1]=a;}
 }return 0;
}
extern "C" uint64_t closures870(const int* windows,int n){
 struct Edge{int b,d,s,t,id;};vector<Edge> adj[9];
 for(int e=0;e<n;e++){
  const int*p=windows+5*e;int i=p[0],j=p[1],d=p[2],s=p[3],t=p[4];
  adj[i].push_back({j,d,s,t,2*e});adj[j].push_back({i,-d,s+d,t+d,2*e+1});
 }
 set<vector<int>> found;vector<int> path;
 for(int root=0;root<9;root++){
  function<void(int,int,int,int,int)> dfs=[&](int at,int d,int lo,int hi,int used){
   for(auto&e:adj[at]){
    if(!path.empty()&&e.id==(path.back()^1))continue;
    int l=max(lo,e.s-d),h=min(hi,e.t-d);if(l>=h)continue;
    path.push_back(e.id);
    if(e.b==root&&path.size()<=9&&d+e.d==0){vector<int> rev;for(auto it=path.rbegin();it!=path.rend();it++)rev.push_back(*it^1);found.insert(min(path,rev));}
    else if(e.b>root&&!(used&(1<<e.b))&&path.size()<9)dfs(e.b,d+e.d,l,h,used|(1<<e.b));
    path.pop_back();
   }
  };dfs(root,0,-10000,10000,1<<root);
 }
 return found.size();
}
