#include <algorithm>
#include <cmath>
#include <cstdint>
extern "C" void analytic754(const int* U,const int* read,const double* pi,int A,int G,const double* share,double* out){
 double q[83]={},h[83]={};double s2=0;for(int a=0;a<A;a++){q[read[a]]+=pi[a];s2+=pi[a]*pi[a];}double Z=1-s2;
 for(int x=0;x<83;x++){double v[83]={};for(int a=0;a<A;a++)v[U[a*83+x]]+=pi[a];double s=0;for(double p:v)s+=p*p;h[x]=(s-s2)/Z;}
 for(int g=0;g<G;g++){double w[83]={};for(int a=0;a<A;a++)for(int x=0;x<83;x++)w[U[a*83+x]]+=pi[a]*q[x];double c=0,nq=0,nw=0;for(int x=0;x<83;x++){c+=q[x]*h[x];nq+=q[x]*q[x];nw+=w[x]*w[x];}double ind=(nw-s2*nq)/Z;out[g]=ind;out[G+g]=c;out[2*G+g]=(1-share[g])*ind+share[g]*c;std::copy(w,w+83,q);}
}
static uint64_t rnd(uint64_t&s){s+=0x9e3779b97f4a7c15ULL;auto z=s;z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;z=(z^(z>>27))*0x94d049bb133111ebULL;return z^(z>>31);}
extern "C" void simulate754(const int* U,const int* read,const double* pi,int A,int G,int N,uint64_t seed,int64_t* out){
 double cdf[30],sum=0;for(int a=0;a<A;a++){sum+=pi[a];cdf[a]=sum;}auto letter=[&](){double v=(rnd(seed)>>11)*0x1.0p-53;int a=0;while(a<A-1&&v>=cdf[a])a++;return a;};std::fill(out,out+2*G,0);
 for(int rep=0;rep<N;rep++){int a=letter(),b=letter();while(a==b){a=letter();b=letter();}int da[83],db[83],ca[83],cb[83];for(int x=0;x<83;x++){da[x]=ca[x]=U[a*83+x];db[x]=cb[x]=U[b*83+x];}
 for(int g=0;g<G;g++){int x=letter(),y=letter(),z=letter();out[g]+=da[read[x]]==db[read[y]];out[G+g]+=ca[read[z]]==cb[read[z]];int ta[83],tb[83],tc[83],td[83];for(int p=0;p<83;p++){ta[p]=da[U[x*83+p]];tb[p]=db[U[y*83+p]];tc[p]=ca[U[z*83+p]];td[p]=cb[U[z*83+p]];}std::copy(ta,ta+83,da);std::copy(tb,tb+83,db);std::copy(tc,tc+83,ca);std::copy(td,td+83,cb);}}
}
extern "C" void empirical754(const int* U,const int* read,int A,const int* pt,const int* lens,int* out){
 int S[9][136],at=0;for(int i=0;i<9;i++){int d[83];for(int x=0;x<83;x++)d[x]=x;for(int t=0;t<lens[i];t++){int a=pt[at++];S[i][t]=d[read[a]];int next[83];for(int x=0;x<83;x++)next[x]=d[U[a*83+x]];std::copy(next,next+83,d);}}
 std::fill(out,out+64,0);for(int i=0;i<9;i++)for(int j=i+1;j<9;j++){int l=std::min(lens[i],lens[j]),f=0;while(f<l&&S[i][f]==S[j][f])f++;if(!f||f==l)continue;for(int g=1;g<=64&&f+g<l;g++)out[g-1]+=S[i][f+g]==S[j][f+g];}
}
