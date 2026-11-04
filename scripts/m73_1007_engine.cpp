// Finite-memory Noita puzzle census. The numeric naming, histories and all
// coefficients are paid key fields. No plaintext crib is accepted by this API.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <climits>
using namespace std;
static const int lengths[9]={98,102,117,101,136,123,118,119,113};
static int inv[83],root3[83],expinv[28],cube[83];
static bool ready=false;
static int mod(int x,int n){int y=x%n;return y<0?y+n:y;}
static void init(){
 if(ready)return;ready=true;
 for(int x=0;x<83;x++){cube[x]=x*x*x%83;root3[cube[x]]=x;}
 for(int x=1;x<83;x++)for(int y=1;y<83;y++)if(x*y%83==1)inv[x]=y;
 int z=1;for(int e=1;e<=27;e++){z=z*2%83;expinv[e]=inv[z];}
}
struct Param {
 int u,v,w,m,q,b;
 Param(uint64_t key){b=key%83;key/=83;q=key%83;key/=83;m=1+key%82;key/=82;u=key%27;v=key/27%27;w=key/729;}
 Param(int h,int mul,int phase,int bias):u(h%27),v(h/27%27),w(h/729),m(mul),q(phase),b(bias){}
 uint64_t key()const{return (((uint64_t(u+27*v+729*w)*82+m-1)*83+q)*83+b);}
};
static int shift(int id,int p,int pp,int ppp,const Param&k){
 switch(id){
 case 1:return mod(k.u*p*p+k.v*pp*pp+k.w*ppp*ppp,27);
 case 3:return mod(k.u*p*pp+k.v*pp*ppp+k.w*ppp*p,27);
 case 4:return mod(k.u*(p^pp)+k.v*(pp^ppp)+k.w*(ppp^p),27);
 default:return mod(k.u*p+k.v*pp+k.w*ppp,27);
 }
}
static int codec(int id,const Param&k,const int*input,int*out,bool decode,const int32_t*lm=nullptr,int64_t*score=nullptr){
 init();int off=0;int64_t total=0;
 for(int bi=0;bi<9;bi++){
  int x=k.q,iv=1,sl=1,carry=0,p=26,pp=26,ppp=26;
  for(int t=0;t<lengths[bi];t++){
   int a=decode?-1:input[off+t];
   if(!decode&&(a<0||a>=27))return off+t;
   int z=decode?root3[mod(input[off+t]-k.b,83)]:0;
   int h=id==10?carry%27:shift(id,p,pp,ppp,k);
   int sign=(id==2&&(p+pp+ppp)%2)?-1:1;
   if(decode){
    int d=mod(z-x,83)*inv[k.m]%83;
    if(id==5)d=d*iv%83;
    if(d<1||d>27)return off+t;
    a=id==5?mod(d-1-k.w,27):mod(sign*(d-1-h),27);
   }else{
    int d=id==5?1+(a+k.w)%27:1+mod(sign*a+h,27);
    z=(x+k.m*(id==5?sl:1)*d)%83;
   }
   if(out)out[off+t]=decode?a:(cube[z]+k.b)%83;
   if(lm)total+=lm[(pp*27+p)*27+a];
   if(id==5){int e=1+(k.u*a+k.v)%27;iv=iv*expinv[e]%83;sl=inv[iv];}
   carry=(k.u*p+k.v*pp+k.w*ppp)/27;ppp=pp;pp=p;p=a;x=z;
  }
  off+=lengths[bi];
 }
 if(score)*score=total;return off;
}
extern "C" int codec1007(int id,uint64_t key,const int*input,int*out,int decode){return codec(id,Param(key),input,out,decode);}
extern "C" uint64_t brute1007(int id,uint64_t lo,uint64_t hi,const int*input,uint64_t*hits,int cap){
 uint64_t n=0;int text[1027];for(uint64_t k=lo;k<hi;k++)if(codec(id,Param(k),input,text,true)==1027){if(n<(uint64_t)cap)hits[n]=k;n++;}return n;
}
struct Best {
 uint64_t *keys;int64_t*scores;int capacity,used=0;uint64_t count=0;
 void add(uint64_t key,int64_t score){
  count++;int at=0;
  while(at<used&&(scores[at]>score||(scores[at]==score&&keys[at]<key)))at++;
  if(at>=capacity)return;
  int end=min(used,capacity-1);for(int i=end;i>at;i--){keys[i]=keys[i-1];scores[i]=scores[i-1];}
  keys[at]=key;scores[at]=score;used=min(used+1,capacity);
 }
};
// stats: nominal accounted, decoded complete legal, (m,b) blocks completed,
// structural blocks rejected, keyword/first-letter continuations, capped,
// elapsed microseconds. One block has (hhi-hlo)*83 nominal q keys.
extern "C" int census1007(int id,int hlo,int hhi,int mlo,int mhi,int blo,int bhi,
 const int*input,const int32_t*lm,uint64_t*keys,int64_t*scores,int capacity,uint64_t*stats,double seconds){
 init();fill(stats,stats+8,0);Best best{keys,scores,capacity};
 auto start=chrono::steady_clock::now();int raw[1027],ranks[1027];bool capped=false;
 for(int b=blo;b<bhi&&!capped;b++){
  for(int t=0;t<1027;t++)raw[t]=root3[mod(input[t]-b,83)];
  for(int m=mlo;m<mhi;m++){
   if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>=seconds){capped=true;break;}
   bool good=true;
   if(id!=5){
    int off=0;
    for(int bi=0;bi<9&&good;bi++){
     for(int t=1;t<lengths[bi];t++){
      int d=mod(raw[off+t]-raw[off+t-1],83)*inv[m]%83;
      if(d<1||d>27){good=false;break;}ranks[off+t]=d-1;
     }off+=lengths[bi];
    }
   }
   if(!good){stats[3]++;stats[0]+=uint64_t(hhi-hlo)*83;stats[2]++;continue;}
   int off=0;
   for(int h=hlo;h<hhi;h++){
    Param k(h,m,0,b);int firstShift=id==10?0:shift(id,26,26,26,k);
    int firstSign=(id==2&&(26*3)%2)?-1:1;
    int power[27];if(id==5)for(int a=0;a<27;a++)power[a]=expinv[1+(k.u*a+k.v)%27];
    for(int first=0;first<27;first++){
     int d=id==5?1+(first+k.w)%27:1+mod(firstSign*first+firstShift,27);
     k.q=mod(raw[0]-m*d,83);int64_t score=0;bool legal=true;off=0;
     for(int bi=0;bi<9&&legal;bi++){
      int p=26,pp=26,ppp=26,carry=0,iv=1;
      for(int t=0;t<lengths[bi];t++){
       int a;
       if(t==0){
        int step=mod(raw[off]-k.q,83)*inv[m]%83;
        if(step<1||step>27){legal=false;break;}
        a=id==5?mod(step-1-k.w,27):mod(firstSign*(step-1-firstShift),27);
       }
       else if(id==5){
        int step=mod(raw[off+t]-raw[off+t-1],83)*inv[m]%83*iv%83;
        if(step<1||step>27){legal=false;break;}a=mod(step-1-k.w,27);
       }else{
        int sh=id==10?carry%27:shift(id,p,pp,ppp,k);
        int si=(id==2&&(p+pp+ppp)%2)?-1:1;
        a=mod(si*(ranks[off+t]-sh),27);
       }
       score+=lm[(pp*27+p)*27+a];
       if(id==5)iv=iv*power[a]%83;
       carry=(k.u*p+k.v*pp+k.w*ppp)/27;ppp=pp;pp=p;p=a;
      }
      off+=lengths[bi];
     }
     stats[4]++;if(legal)best.add(k.key(),score);
    }
    if((h-hlo+1)%64==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>=seconds){capped=true;break;}
   }
   if(capped)break;
   stats[0]+=uint64_t(hhi-hlo)*83;stats[2]++;
  }
 }
 stats[1]=best.count;stats[5]=capped;stats[6]=chrono::duration_cast<chrono::microseconds>(chrono::steady_clock::now()-start).count();
 return best.used;
}
