#include <vector>
#include <set>
#include <algorithm>
#include <cstdint>
#include <functional>
using namespace std;
extern "C" uint64_t full_cycles879(const int*windows,int count,int max_edges){
 struct Arc{int to,delta,lo,hi,id;};vector<Arc> edges[9];
 for(int k=0;k<count;k++){const int*w=windows+5*k;edges[w[0]].push_back({w[1],w[2],w[3],w[4],2*k});edges[w[1]].push_back({w[0],-w[2],w[3]+w[2],w[4]+w[2],2*k+1});}
 set<vector<int>> cycles;
 for(int root=0;root<9;root++){
  vector<int> path;
  function<void(int,int,int,int,unsigned)> visit=[&](int body,int shift,int lo,int hi,unsigned seen){
   for(const Arc&e:edges[body]){
    if(!path.empty()&&e.id==(path.back()^1))continue;
    int a=max(lo,e.lo-shift),b=min(hi,e.hi-shift);if(a>=b)continue;
    path.push_back(e.id);int delta=shift+e.delta;
    if(e.to==root&&delta==0){vector<int> reverse;for(auto it=path.rbegin();it!=path.rend();it++)reverse.push_back(*it^1);cycles.insert(min(path,reverse));}
    else if(e.to>root&&!(seen&(1u<<e.to))&&int(path.size())<max_edges)visit(e.to,delta,a,b,seen|(1u<<e.to));
    path.pop_back();
   }
  };visit(root,0,0,10000,1u<<root);
 }
 return cycles.size();
}
