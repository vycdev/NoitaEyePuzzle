// Exact verification of a proposed weighted state-capacity certificate.
#include <algorithm>
#include <cstdint>
#include <functional>
#include <vector>
using namespace std;
extern "C" int dual999(const uint64_t* sets,const int64_t* weights,int A,uint64_t* out){
 vector<int>nodes;for(int i=0;i<83;i++)if(weights[i]>0)nodes.push_back(i);sort(nodes.begin(),nodes.end(),[&](int a,int b){return weights[a]>weights[b];});
 uint64_t visits=0,best=0,blo=0,bhi=0;vector<uint64_t>remain(nodes.size()+1);for(int j=int(nodes.size())-1;j>=0;j--)remain[j]=remain[j+1]+weights[nodes[j]];
 function<void(int,uint64_t,uint64_t,uint64_t,uint64_t,uint64_t)>dfs=[&](int at,uint64_t lo,uint64_t hi,uint64_t w,uint64_t ml,uint64_t mh){
  visits++;if(w>best){best=w;blo=ml;bhi=mh;}if(w+remain[at]<=best)return;
  for(int j=at;j<(int)nodes.size();j++){int i=nodes[j];auto a=lo|sets[2*i],b=hi|sets[2*i+1];if(__builtin_popcountll(a)+__builtin_popcountll(b)<=A)dfs(j+1,a,b,w+weights[i],ml|(i<64?uint64_t(1)<<i:0),mh|(i>=64?uint64_t(1)<<(i-64):0));}
 };
 dfs(0,0,0,0,0,0);out[0]=visits;out[1]=best;out[2]=blo;out[3]=bhi;return 1;
}
