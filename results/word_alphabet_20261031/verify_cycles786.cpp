#include <algorithm>
#include <vector>
#include <unordered_map>
#include <functional>
#include <climits>
using namespace std;
struct Arc{int to,delta,begin,end,id;};
extern "C" unsigned long long verify_cycles786(const int*rows,int n,int*error){
 vector<Arc>g[9];for(int k=0;k<n;k++){auto p=rows+5*k;g[p[0]].push_back({p[1],p[2],p[3],p[4],2*k});g[p[1]].push_back({p[0],-p[2],p[3]+p[2],p[4]+p[2],2*k+1});}
 unsigned long long oriented=0;*error=0;
 for(int root=0;root<9;root++)for(auto initial:g[root])if(initial.to>root){
  unordered_map<unsigned long long,unsigned long long>memo;
  function<unsigned long long(int,int,int,int,int)>ways=[&](int node,int visited,int shift,int lower,int upper)->unsigned long long{
   unsigned long long key=node|((unsigned long long)visited<<4)|((unsigned long long)(shift+2048)<<13)|((unsigned long long)lower<<25)|((unsigned long long)upper<<33);
   auto got=memo.find(key);if(got!=memo.end())return got->second;unsigned long long count=0;int depth=__builtin_popcount((unsigned)visited)-1;
   for(auto a:g[node]){int l=max(lower,a.begin-shift),h=min(upper,a.end-shift);if(l>=h)continue;
    unsigned long long add=0;
    if(a.to==root){if(depth+1<=8&&shift+a.delta==0&&!(depth==1&&a.id==(initial.id^1)))add=1;}
    else if(a.to>root&&!(visited&(1<<a.to))&&depth+1<8)add=ways(a.to,visited|(1<<a.to),shift+a.delta,l,h);
    if(ULLONG_MAX-count<add){*error=1;return 0;}count+=add;
   }
   memo.emplace(key,count);return count;
  };
  auto add=ways(initial.to,(1<<root)|(1<<initial.to),initial.delta,initial.begin,initial.end);if(ULLONG_MAX-oriented<add){*error=1;return 0;}oriented+=add;
 }
 if(oriented%2){*error=2;return 0;}return oriented/2;
}
