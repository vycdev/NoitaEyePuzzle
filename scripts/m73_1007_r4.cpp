// Rolling-four Noita puzzle machine; drift27..56 proves nonzero steps.
#include <algorithm>
#include <chrono>
#include <cstdint>
using namespace std;
static int lens[9]={98,102,117,101,136,123,118,119,113},cube[83],root[83],inv[83];static bool ready=false;
static int mod(int x){x%=83;return x<0?x+83:x;}
static void init(){if(ready)return;ready=true;for(int x=0;x<83;x++){cube[x]=x*x*x%83;root[cube[x]]=x;}for(int x=1;x<83;x++)for(int y=1;y<83;y++)if(x*y%83==1)inv[x]=y;}
struct K {int c,m,q,b;K(uint64_t k){b=k%83;k/=83;q=k%83;k/=83;m=1+k%82;c=27+k/82;}K(int h,int mm,int qq,int bb):c(h+27),m(mm),q(qq),b(bb){}uint64_t key(){return (((uint64_t(c-27)*82+m-1)*83+q)*83+b);}};
static int codec(K k,const int*input,int*out,bool decode,const int32_t*lm=nullptr,int64_t*score=nullptr){
 init();int off=0;int64_t s=0;
 for(int n:lens){int x=k.q,h[4]={26,26,26,26},pp=26,p=26;
  for(int t=0;t<n;t++){
   int a,z;
   if(decode){z=root[mod(input[off+t]-k.b)];a=mod(mod(z-x)*inv[k.m]-k.c+h[t%4]);if(a>=27)return off+t;}
   else{a=input[off+t];if(a<0||a>=27)return off+t;z=mod(x+k.m*(k.c+a-h[t%4]));}
   if(out)out[off+t]=decode?a:(cube[z]+k.b)%83;
   if(lm)s+=lm[(pp*27+p)*27+a];pp=p;p=a;h[t%4]=a;x=z;
  }off+=n;
 }if(score)*score=s;return off;
}
extern "C" int codec1007(int id,uint64_t key,const int*input,int*out,int decode){return codec(K(key),input,out,decode);}
extern "C" uint64_t brute1007(int id,uint64_t lo,uint64_t hi,const int*input,uint64_t*hits,int cap){uint64_t n=0;int text[1027];for(uint64_t k=lo;k<hi;k++)if(codec(K(k),input,text,true)==1027){if(n<(uint64_t)cap)hits[n]=k;n++;}return n;}
extern "C" int census1007(int id,int hlo,int hhi,int mlo,int mhi,int blo,int bhi,const int*input,const int32_t*lm,uint64_t*keys,int64_t*scores,int capacity,uint64_t*stats,double seconds){
 init();fill(stats,stats+8,0);int used=0,text[1027];auto start=chrono::steady_clock::now();bool capped=false;
 for(int b=blo;b<bhi&&!capped;b++)for(int m=mlo;m<mhi;m++){
  for(int h=hlo;h<hhi;h++)for(int q=0;q<83;q++){
   int64_t score=0;K k(h,m,q,b);stats[4]++;
   if(codec(k,input,text,true,lm,&score)==1027){
    stats[1]++;uint64_t key=k.key();int at=0;while(at<used&&(scores[at]>score||(scores[at]==score&&keys[at]<key)))at++;
    if(at<capacity){for(int a=min(used,capacity-1);a>at;a--){keys[a]=keys[a-1];scores[a]=scores[a-1];}keys[at]=key;scores[at]=score;used=min(capacity,used+1);}
   }
  }
  stats[0]+=uint64_t(hhi-hlo)*83;stats[2]++;
  if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>seconds){capped=true;break;}
 }
 stats[5]=capped;stats[6]=chrono::duration_cast<chrono::microseconds>(chrono::steady_clock::now()-start).count();return used;
}
