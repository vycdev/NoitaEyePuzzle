// Exact finite puzzle naming/rank/Hall propagation. Single thread.
#include <bitset>
#include <vector>
#include <algorithm>
#include <functional>
#include <cstdint>
extern "C" int root1232(const int* ct,int n,const int* maps,const int* offsets,
 int nc,const int* cells,const int* fixed,uint64_t* output,int* assignment,int* failure){
 std::bitset<83> dom[83];bool used[83]={};
 for(int g=0;g<83;g++){dom[g].set();if(fixed[g]>=0){dom[g].reset();dom[g].set(fixed[g]);}}
 auto save=[&](){for(int g=0;g<83;g++){uint64_t lo=0,hi=0;for(int z=0;z<83;z++)if(dom[g][z]){if(z<64)lo|=uint64_t(1)<<z;else hi|=uint64_t(1)<<(z-64);}output[2*g]=lo;output[2*g+1]=hi;}};
 for(int i=0;i<n;i++){int g=ct[i];used[g]=true;std::bitset<83> im;for(int z=0;z<83;z++)if(maps[83*i+z]>=0)im.set(z);dom[g]&=im;if(dom[g].none()){failure[0]=1;failure[1]=i;failure[2]=g;save();return 0;}}
 bool changed=true;
 while(changed){changed=false;for(int c=0;c<nc;c++){
  uint32_t common=(uint32_t(1)<<27)-1;
  for(int j=offsets[c];j<offsets[c+1];j++){int i=cells[j],g=ct[i];uint32_t ranks=0;for(int z=0;z<83;z++)if(dom[g][z]&&maps[83*i+z]>=0)ranks|=uint32_t(1)<<maps[83*i+z];common&=ranks;if(!common){failure[0]=2;failure[1]=c;failure[2]=i;failure[3]=g;save();return 0;}}
  for(int j=offsets[c];j<offsets[c+1];j++){int i=cells[j],g=ct[i];auto old=dom[g];for(int z=0;z<83;z++)if(maps[83*i+z]<0||!(common&(uint32_t(1)<<maps[83*i+z])))dom[g].reset(z);if(old!=dom[g])changed=true;if(dom[g].none()){failure[0]=3;failure[1]=c;failure[2]=i;failure[3]=g;save();return 0;}}
 }}
 int inv[83];std::fill(inv,inv+83,-1);std::fill(assignment,assignment+83,-1);std::vector<int> gs;
 for(int g=0;g<83;g++)if(used[g])gs.push_back(g);
 std::stable_sort(gs.begin(),gs.end(),[&](int a,int b){return dom[a].count()<dom[b].count();});
 for(int start:gs){bool seen[83]={};std::function<bool(int)> dfs=[&](int g){for(int z=0;z<83;z++)if(dom[g][z]&&!seen[z]){seen[z]=true;if(inv[z]<0||dfs(inv[z])){inv[z]=g;assignment[g]=z;return true;}}return false;};if(!dfs(start)){failure[0]=4;failure[1]=start;save();return 0;}}
 save();return 1;
}
