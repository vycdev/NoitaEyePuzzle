// Pinned947/759 histogram null with an explicit E1/W1 equality-mask check.
// The only new sampling predicate is the final pair-mask equality test.
#include <algorithm>
#include <array>
#include <cstdint>
#include <numeric>
#include <random>
#include <vector>
using namespace std;
extern "C" int null759(const int* input,const int* mask,const int* fixed,const int* starts,const int* lengths,uint64_t seed,int* output,int* permutation,int* info){
 mt19937_64 rng(seed);int hist[9][83]={};bool must[83]={};for(int i=0;i<9;i++)for(int t=0;t<lengths[i];t++){int p=starts[i]+t;hist[i][input[p]]++;if(fixed[p])must[input[p]]=true;}
 iota(permutation,permutation+83,0);int accepted=0;
 auto feasible=[&](){for(int i=0;i<9;i++){int remaining[83];copy(hist[i],hist[i]+83,remaining);int last=-1;for(int t=0;t<lengths[i];t++){int p=starts[i]+t,v=fixed[p]?input[p]:mask[p]?permutation[input[p]]:-1;if(v>=0){if(--remaining[v]<0||last==v)return false;}last=v;}}return true;};
 for(int it=0;it<2048;it++){int a=rng()%83,b=rng()%83;if(a==b||must[a]||must[b])continue;swap(permutation[a],permutation[b]);if(feasible())accepted++;else swap(permutation[a],permutation[b]);}
 info[0]=accepted;info[1]=0;
 for(int i=0;i<9;i++){
  int remaining[83];copy(hist[i],hist[i]+83,remaining);vector<int> free,pool;
  for(int t=0;t<lengths[i];t++){int p=starts[i]+t;if(fixed[p])output[p]=input[p];else if(mask[p])output[p]=permutation[input[p]];else{free.push_back(p);continue;}remaining[output[p]]--;}
  for(int a=0;a<83;a++)for(int j=0;j<remaining[a];j++)pool.push_back(a);if(pool.size()!=free.size())return -1;
  bool good=false;for(int attempt=1;attempt<=100000;attempt++){
   shuffle(pool.begin(),pool.end(),rng);for(int j=0;j<(int)pool.size();j++)output[free[j]]=pool[j];good=true;
   for(int t=1;t<lengths[i];t++)if(output[starts[i]+t]==output[starts[i]+t-1]){good=false;break;}
   if(good&&i==1)for(int t=0;t<min(lengths[0],lengths[1]);t++)if((output[starts[0]+t]==output[starts[1]+t])!=(input[starts[0]+t]==input[starts[1]+t])){good=false;break;}
   if(good){info[i+2]=attempt;break;}
  }
  if(!good)return -2;info[1]+=free.size();
 }return 0;
}
