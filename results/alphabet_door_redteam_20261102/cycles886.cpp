#include <vector>
#include <functional>
#include <algorithm>
#include <cstdint>
// Enumerate oriented simple-body cycles, canonical root and reversal. No
// occurrence, label or 8-body cutoff; vertex uniqueness bounds paths naturally.
extern "C" uint64_t cycles886(const int*w,int n){
 struct E{int to,d,s,t,id;};std::vector<E> graph[9];
 for(int k=0;k<n;++k){const int*p=w+5*k;graph[p[0]].push_back({p[1],p[2],p[3],p[4],2*k});graph[p[1]].push_back({p[0],-p[2],p[3]+p[2],p[4]+p[2],2*k+1});}
 uint64_t total=0;
 for(int root=0;root<9;++root){
  std::function<void(int,int,int,int,int,int,int)> visit=[&](int at,int delta,int low,int high,int seen,int first,int previous){
   for(auto e:graph[at]){
    if(e.id==(previous^1))continue;
    int lo=std::max(low,e.s-delta),hi=std::min(high,e.t-delta);if(lo>=hi)continue;
    if(e.to==root){if(first>=0&&delta+e.d==0&&first<(e.id^1))++total;}
    else if(e.to>root&&!(seen&(1<<e.to)))visit(e.to,delta+e.d,lo,hi,seen|(1<<e.to),first<0?e.id:first,e.id);
   }
  };visit(root,0,0,10000,1<<root,-1,-10000);
 }return total;
}
