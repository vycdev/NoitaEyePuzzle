// Public PRNG algorithms for seeded Noita puzzle tables. No target inputs.
#include <cstdint>
#include <algorithm>
#include <random>
#include <numeric>
#include <vector>
using namespace std;
struct RNG {
 int kind; uint64_t s; uint32_t mt[624]; int at=624;
 void mtinit(uint32_t seed){mt[0]=seed;for(int i=1;i<624;i++)mt[i]=1812433253U*(mt[i-1]^(mt[i-1]>>30))+i;at=624;}
 RNG(int k,uint32_t seed):kind(k),s(seed){
  if(k==0||k==1){s=seed%2147483647ULL;if(!s)s=1;}
  if(k==2)mtinit(seed);
  if(k==3){ // CPython integer seed, one little-endian uint32 limb.
   mtinit(19650218U);int i=1;
   for(int z=0;z<624;z++){mt[i]=(mt[i]^((mt[i-1]^(mt[i-1]>>30))*1664525U))+seed;i++;if(i==624){mt[0]=mt[623];i=1;}}
   for(int z=0;z<623;z++){mt[i]=(mt[i]^((mt[i-1]^(mt[i-1]>>30))*1566083941U))-i;i++;if(i==624){mt[0]=mt[623];i=1;}}
   mt[0]=0x80000000U;at=624;
  }
  if(k==4)s=(uint64_t(seed)^0x5deece66dULL)&((1ULL<<48)-1);
 }
 uint32_t next(){
  if(kind<2){s=(s*(kind?48271:16807))%2147483647ULL;return uint32_t(s);}
  if(kind==4){s=(s*0x5deece66dULL+11)&((1ULL<<48)-1);return uint32_t(s>>16);}
  if(kind==5){s=uint32_t(s*214013U+2531011U);return (s>>16)&32767U;}
  if(at==624){
   for(int i=0;i<227;i++){uint32_t y=(mt[i]&0x80000000U)|(mt[i+1]&0x7fffffffU);mt[i]=mt[i+397]^(y>>1)^((y&1)?0x9908b0dfU:0);}
   for(int i=227;i<623;i++){uint32_t y=(mt[i]&0x80000000U)|(mt[i+1]&0x7fffffffU);mt[i]=mt[i-227]^(y>>1)^((y&1)?0x9908b0dfU:0);}
   uint32_t y=(mt[623]&0x80000000U)|(mt[0]&0x7fffffffU);mt[623]=mt[396]^(y>>1)^((y&1)?0x9908b0dfU:0);at=0;
  }
  uint32_t y=mt[at++];y^=y>>11;y^=(y<<7)&0x9d2c5680U;y^=(y<<15)&0xefc60000U;y^=y>>18;return y;
 }
 uint32_t below(uint32_t n){
  if(kind==3){int b=32-__builtin_clz(n);uint32_t v;do{v=next()>>(32-b);}while(v>=n);return v;}
  if(kind==4){ // java.util.Random.nextInt(bound), next(31) and rejection.
   uint32_t r=next()>>1;if((n&(n-1))==0)return (uint64_t(n)*r)>>31;
   uint32_t v=r%n;while(uint64_t(r)-v+(n-1)>=0x80000000ULL){r=next()>>1;v=r%n;}return v;
  }
  return next()%n;
 }
 void shuffle(int*v,int n){for(int i=n-1;i>0;i--)swap(v[i],v[below(i+1)]);}
};
extern "C" void rng986(int kind,uint32_t seed,int n,uint32_t*out){RNG r(kind,seed);for(int i=0;i<n;i++)out[i]=r.next();}
extern "C" void shuffle986(int kind,uint32_t seed,int n,int*out){RNG r(kind,seed);iota(out,out+n,0);r.shuffle(out,n);}
