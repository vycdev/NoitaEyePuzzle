#include <algorithm>
#include <cstdint>
#include <cstring>
using namespace std;
struct RNG{uint32_t s;int below(int n){s+=0x6D2B79F5;uint32_t t=(s^(s>>15))*(1|s);t=t+((t^(t>>7))*(61|t))^t;return int(double(t^(t>>14))/4294967296.*n);}};
extern "C" int build877(const int*S,const int*read,int A,const int*WF,int nf,const int*WN,int nn,uint32_t seed,int whole,int*actions,int*pairs,int*crosses,int*attempts){
 RNG r{seed};int W[83],T[83],U[83];bool f[83]={},bank[83]={};copy(WF,WF+nf,W);copy(WN,WN+nn,W+nf);for(int i=0;i<nf;i++)f[WF[i]]=true;for(int i=0;i<A;i++)bank[read[i]]=true;
 for(int a=0;a<A;a++){
  bool legal=false;
  for(int attempt=1;attempt<=100000;attempt++){
   for(int p=0;p<83;p++)T[p]=p;
   for(int j=0;j<8;j++){
    int x=W[r.below(nf+nn)];bool cross=r.below(1000000000)/1e9<.015673386;const int*pool=(f[x]!=cross)?WF:WN;int np=(f[x]!=cross)?nf:nn,ys[83],ny=0;
    for(int k=0;k<np;k++)if(pool[k]!=x)ys[ny++]=pool[k];int y=ys[r.below(ny)];swap(T[x],T[y]);pairs[a*16+2*j]=x;pairs[a*16+2*j+1]=y;crosses[a*8+j]=cross;
   }
   for(int p=0;p<83;p++)U[p]=S[T[p]];legal=true;for(int j=0;j<A;j++)if(whole?bank[U[read[j]]]:U[read[j]]==read[a]){legal=false;break;}
   attempts[a]=attempt;if(legal){copy(U,U+83,actions+83*a);break;}
  }
  if(!legal)return a+1;
 }
 return 0;
}
static uint64_t mix879(uint64_t x){x+=0x9e3779b97f4a7c15ULL;x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;x=(x^(x>>27))*0x94d049bb133111ebULL;return x^(x>>31);}
extern "C" int encode879(const int*body,int len,const int*deck,const int*read,const int*actions,const int*S,int A,int delay,int window,int form,int guard,int spare,uint64_t seed,int*out,int*ng,int*selected){
 int D[83],next[83],last=-1;copy(deck,deck+83,D);*ng=0;*selected=0;
 for(int t=0;t<len;t++){
  int a=body[t],sh=0;if(a<0||a>=A)return 1;
  if(form==0){for(int j=1;j<=window;j++)if(t>=j)sh+=body[t-j]+1;}
  else if(form==1){int wt=1;for(int j=1;j<=3;j++,wt*=3)if(t>=j)sh+=wt*(body[t-j]+1);}
  else if(form==2){uint64_t ix=0;for(int j=1;j<=3;j++)ix=ix*(A+1)+(t>=j?body[t-j]+1:0);sh=mix879(seed^ix)%A;}
  else if(form==3){if(t>=3)sh=body[t-3]+1;}else return 3;
  int site=read[(a+sh)%A];bool active=false;
  if(guard)for(int j=0;j<A;j++)if(D[read[j]]==last)active=true;
  if(active){(*ng)++;if(D[site]==last){site=spare;(*selected)++;}}
  int c=D[site];if(c==last)return 2;out[t]=c;last=c;
  int old=delay?(t>=delay?body[t-delay]:-1):a;const int*U=old<0?S:actions+83*old;
  for(int p=0;p<83;p++)next[p]=D[U[p]];copy(next,next+83,D);
 }return 0;
}
