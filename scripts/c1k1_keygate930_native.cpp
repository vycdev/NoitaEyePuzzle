// Ciphertext-only census. Arrays only; one thread, no files or source/key hints.
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <vector>
static int rem(int a,int n){int z=a%n;return z<0?z+n:z;}
static int inv(int a,int n){for(int b=1;b<n;b++)if(a*b%n==1)return b;return -1;}
static int units[18]={1,2,4,5,7,8,10,11,13,14,16,17,19,20,22,23,25,26};
static std::vector<int8_t> source;
static std::vector<uint16_t> advance;
static void tables(){
 if(!source.empty())return;
 source.assign(19683*82,-1);advance.resize(19683*27);
 for(int phase=0;phase<19683;phase++){
  int x[9],z=phase;for(int i=0;i<9;i++){x[i]=z%3;z/=3;}
  int tag=(x[3]+2*x[4]+x[5])%3,rotation=x[6]+3*x[7]+9*x[8];
  for(int a=0;a<27;a++){
   int b=(a%3+x[0])%3+3*((a/3%3+x[1])%3)+9*((a/9+x[2])%3);
   source[phase*82+(3*b+tag+rotation)%82]=a;
   int w[9];std::copy(x,x+9,w);w[0]=(w[0]+a%3)%3;w[4]=(w[4]+a/3%3)%3;w[8]=(w[8]+a/9)%3;
   int y[9];for(int r=0;r<3;r++){
    int u=w[3*r],v=w[3*r+1],t=w[3*r+2];
    y[r]=(u+v)%3;y[3+r]=(v+t)%3;y[6+r]=(u+v+t)%3;
   }
   int q=0,power=1;for(int i=0;i<9;i++){q+=y[i]*power;power*=3;}
   advance[phase*27+a]=q;
  }
 }
}
extern "C" void init930(){tables();}
static uint64_t itemhash(const int *key,int nk,const int *pt,int n){
 uint64_t h=1469598103934665603ULL;
 for(int i=0;i<nk;i++){uint32_t x=key[i];for(int j=0;j<4;j++){h^=(x>>(8*j))&255;h*=1099511628211ULL;}}
 for(int i=0;i<n;i++){h^=uint8_t(pt[i]);h*=1099511628211ULL;}
 return h;
}
extern "C" int census930(int model,const int *ct,const int *lengths,int bodies,
 const double *lp,double floor,int naming_begin,int naming_end,int internal_begin,int internal_end,
 int *keys,int *pts,double *scores,int capacity,double seconds,uint64_t *stats){
 using Clock=std::chrono::steady_clock;auto start=Clock::now();
 std::fill(stats,stats+10,0);if(model)tables();
 int total=0;for(int j=0;j<bodies;j++)total+=lengths[j];if(total>2048)return -2;
 int decoded[2048],ys[2048],key[5]={0};int found=0;
 for(int naming=naming_begin;naming<naming_end;naming++){
  int m=naming/83+1,h=naming%83,mi=inv(m,83);
  for(int t=0;t<total;t++)ys[t]=rem((ct[t]-h)*mi,83);
  bool possible=true;
  if(!model){int off=0;for(int b=0;b<bodies&&possible;b++){
   int prev=82;for(int j=0;j<lengths[b];j++){int step=rem(ys[off+j]-prev,83);prev=ys[off+j];if(step<1||step>27){possible=false;break;}}
   off+=lengths[b];
  }}
  stats[0]+=internal_end-internal_begin; // Every literal key covered, including exact naming rejection.
  if(!possible)continue;
  for(int setting=internal_begin;setting<internal_end;setting++){
   if((stats[1]++&4095)==0&&std::chrono::duration<double>(Clock::now()-start).count()>seconds){stats[5]=1;return found;}
   int u=0,v=0,r0=0,ui=0;
   if(!model){u=units[setting/729];v=setting/27%27;r0=setting%27;ui=inv(u,27);key[0]=u;key[1]=v;key[2]=r0;key[3]=m;key[4]=h;}
   else{key[0]=setting;key[1]=m;key[2]=h;key[3]=key[4]=-1;}
   bool legal=true;int off=0;
   for(int b=0;b<bodies&&legal;b++){
    int prev=82,carry=r0,board=setting;
    for(int j=0;j<lengths[b];j++){
     int y=ys[off+j],a;
     if(!model){int d=rem(y-prev,83)-1;a=rem(ui*(d-v-carry),27);carry=(u*a+v+carry)/27;}
     else{if(y==prev){legal=false;break;}int rank=y-(y>prev);a=source[board*82+rank];if(a<0){legal=false;break;}board=advance[board*27+a];}
     decoded[off+j]=a;prev=y;
    }
    off+=lengths[b];
   }
   if(!legal)continue;
   // Equal reset prefixes and unequal forks are checked explicitly, with no crib.
   if(bodies==9){int offs[9];offs[0]=0;for(int i=1;i<9;i++)offs[i]=offs[i-1]+lengths[i-1];
    for(int i=0;i<9&&legal;i++)for(int j=i+1;j<9;j++){
     int f=i<3&&j<3?24:i<3?2:i>=6?20:((i==4||i>=6)&&(j==4||j>=6))?9:5;
     for(int t=0;t<f;t++)if(decoded[offs[i]+t]!=decoded[offs[j]+t]){legal=false;break;}
     if(decoded[offs[i]+f]==decoded[offs[j]+f])legal=false;
    }
   }
   if(!legal)continue;
   stats[2]++;auto hash=itemhash(key,model?3:5,decoded,total);stats[7]^=hash;stats[8]+=hash;
   double score=0;off=0;
   for(int b=0;b<bodies;b++){for(int j=0;j<lengths[b]-3;j++){
    int *p=decoded+off+j;int ix=((p[0]*27+p[1])*27+p[2])*27+p[3];score+=lp[ix];
   }off+=lengths[b];}
   if(score<floor){stats[3]++;continue;}
   stats[4]++;
   if(found==capacity){stats[6]=1;return found;}
   std::copy(key,key+5,keys+5*found);std::copy(decoded,decoded+total,pts+total*found);scores[found]=score;found++;
  }
 }
 return found;
}
