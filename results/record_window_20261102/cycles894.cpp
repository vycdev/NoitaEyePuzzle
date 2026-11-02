#include <vector>
#include <algorithm>
#include <cstdint>
#include <functional>
extern "C" uint64_t cycles894(const int* windows,int n){
 struct Edge{int b,d,s,t,id;};std::vector<Edge> a[9];
 for(int k=0;k<n;k++){const int* w=windows+5*k;a[w[0]].push_back({w[1],w[2],w[3],w[4],2*k});a[w[1]].push_back({w[0],-w[2],w[3]+w[2],w[4]+w[2],2*k+1});}
 uint64_t count=0;std::vector<int> path;
 for(int root=0;root<9;root++){
  std::function<void(int,int,int,int,int)> walk=[&](int v,int shift,int lo,int hi,int used){
   for(const Edge&e:a[v]){
    if(!path.empty()&&e.id==(path.back()^1))continue;
    int l=std::max(lo,e.s-shift),h=std::min(hi,e.t-shift);if(l>=h)continue;
    if(e.b==root){if(!path.empty()&&path.size()+1<=8&&shift+e.d==0&&path.front()<(e.id^1))count++;}
    else if(e.b>root&&!(used&(1<<e.b))&&path.size()+1<8){path.push_back(e.id);walk(e.b,shift+e.d,l,h,used|(1<<e.b));path.pop_back();}
   }
  };walk(root,0,-10000,10000,1<<root);
 }
 return count;
}
