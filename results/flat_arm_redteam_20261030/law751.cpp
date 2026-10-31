#include <cmath>
#include <cstdint>
#include <algorithm>
extern "C" void prediction751(const int* U,const int* read,const double* pi,int A,int maxgap,double* out){
 double rho[83]={},v[83]={};int inv[30][83];
 for(int a=0;a<A;a++){rho[read[a]]+=pi[a];for(int p=0;p<83;p++)inv[a][U[a*83+p]]=p;v[inv[a][read[a]]]+=pi[a];}
 for(int g=1;g<=maxgap;g++){double p=0;for(int x=0;x<83;x++)p+=v[x]*rho[x];out[g-1]=p;double w[83]={};for(int a=0;a<A;a++)for(int x=0;x<83;x++)w[inv[a][x]]+=pi[a]*v[x];std::copy(w,w+83,v);}
}
static uint64_t random751(uint64_t& s){s+=0x9e3779b97f4a7c15ULL;uint64_t z=s;z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;z=(z^(z>>27))*0x94d049bb133111ebULL;return z^(z>>31);}
extern "C" void iid751(const int* U,const int* read,const double* pi,int A,int streams,uint64_t seed,int64_t* out){
 int inv[30][83];double cdf[30];double sum=0;for(int a=0;a<A;a++){sum+=pi[a];cdf[a]=sum;for(int p=0;p<83;p++)inv[a][U[a*83+p]]=p;}
 auto letter=[&](){double x=(random751(seed)>>11)*0x1.0p-53;int a=0;while(a<A-1&&x>=cdf[a])a++;return a;};
 std::fill(out,out+64,0);
 for(int j=0;j<streams;j++){int a=letter(),pos=read[a];for(int g=1;g<=64;g++){pos=inv[a][pos];a=letter();out[g-1]+=pos==read[a];}}
}
