#include <cstdint>
#include <vector>
extern "C" int iid748(const int*read,const int*inv,const double*pi,int A,int windows,uint64_t seed,long long*out){
 std::vector<double>cdf(A);double v=0;for(int a=0;a<A;a++)cdf[a]=(v+=pi[a]);
 auto random=[&](){seed^=seed>>12;seed^=seed<<25;seed^=seed>>27;return ((seed*2685821657736338717ULL)>>11)*0x1.0p-53;};
 auto letter=[&](){double u=random();int a=0;while(a+1<A&&u>=cdf[a])a++;return a;};
 for(int g=0;g<64;g++)out[g]=0;
 // Independent iid streams of length65. Track the first physical card by
 // inverse location, without constructing M or using its expectation.
 for(int i=0;i<windows;i++){int a=letter(),p=inv[a*83+read[a]];
  for(int g=1;g<=64;g++){a=letter();out[g-1]+=p==read[a];p=inv[a*83+p];}
 }return 0;
}
