// Step997 puzzle window codecs in the unchanged996 whole-key census loop.
#include <algorithm>
#include <cstdint>
#include <chrono>
using namespace std;
static const int lengths[9]={98,102,117,101,136,123,118,119,113};
static const int rates[8]={1,2,4,5,7,11,13,17};
static int inverses[83];static bool ready=false;
static int mod(int x,int n){x%=n;return x<0?x+n:x;}
static void init(){if(ready)return;ready=true;for(int m=1;m<83;m++)for(int n=1;n<83;n++)if(m*n%83==1)inverses[m]=n;}
static int ctx(int j,int a,int b,int c){
 int x=a+1,y=b+1,z=c+1;
 switch(j%8){case 0:return x+2*y+3*z;case 1:return x-2*y+3*z;case 2:return z-x+2*y*y;case 3:return x*x+2*y*y+3*z*z;case 4:return x*x*x+2*y*y*y+3*z*z*z;case 5:return x*y+2*y*z+3*x*z;case 6:return x*(x+1)/2+3*y*(y+1)/2+5*z*(z+1)/2;case 7:return ((x*37)^(y*71)^(z*113))+x*z;}return 0;
}
struct Key997 {
 int id,m,q,b,A;bool rejected=false;
 Key997(int j,uint32_t key,const int*check=nullptr):id(j){init();m=1+key/(41*83);q=key/83%41;b=key%83;A=j%2?30:27;}
 int raw(int a,int x,int y,int z,int t){
  if(id>=8&&id<16)return mod(a+ctx(id,x,y,z)+q,83);
  int u=mod(a+ctx(id>=16?id-16:id,x,y,z)+q+(id>=16?(t/2)*rates[id-16]:0),41);
  return t%2?((u==40&&(x+z)%2)?82:41+u):u;
 }
 int codec(const int*input,int*output,bool decoding){
  int offset=0,depth=0;
  for(int body=0;body<9;body++){
   int x=0,y=0,z=0,state=q,prev=82;
   for(int t=0;t<lengths[body];t++){
    int a,r;
    if(decoding){
     r=mod(inverses[m]*(input[offset+t]-b),83);
     if(id>=24){
      if(r==prev)return depth;
      int rank=r-(r>prev);a=mod(rank-state,82);if(a>=A)return depth;
     }else if(id>=8&&id<16){a=mod(r-ctx(id,x,y,z)-q,83);if(a>=A)return depth;}
     else{
      int u;
      if(t%2){if(r<41)return depth;u=r==82?40:r-41;}else{if(r>40)return depth;u=r;}
      a=mod(u-ctx(id>=16?id-16:id,x,y,z)-q-(id>=16?(t/2)*rates[id-16]:0),41);
      if(a>=A||raw(a,x,y,z,t)!=r)return depth;
     }
     output[offset+t]=a;
    }else{
     a=input[offset+t];if(a<0||a>=A)return depth;
     if(id>=24){int rank=(state+a)%82;r=rank+(rank>=prev);}else r=raw(a,x,y,z,t);
     output[offset+t]=(m*r+b)%83;
    }
    if(id>=24){state=a==A-1?q:mod(state+ctx(id-24,a,a,t%3)+a+1,82);prev=r;}
    x=y;y=z;z=a;depth++;
   }
   offset+=lengths[body];
  }
  return depth;
 }
};
extern "C" int codec997(int id,uint32_t key,const int*input,int*out,int decode){Key997 k(id,key);return k.codec(input,out,decode);}
extern "C" uint64_t sweep997(int id,uint64_t begin,uint64_t end,const int*input,uint32_t*hits,int capacity,uint64_t*stats,double seconds){
 auto start=chrono::steady_clock::now();uint64_t count=0;int text[1027];fill(stats,stats+1031,0);
 uint64_t s=begin;
 for(;s<end;s++){
  Key997 k(id,uint32_t(s),input);int depth=k.rejected?0:k.codec(input,text,true);stats[3+depth]++;
  if(depth==1027){if(count<(uint64_t)capacity)hits[count]=uint32_t(s);count++;if(count>(uint64_t)capacity){s++;break;}}
  if((s-begin+1)%65536==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>seconds){s++;break;}
 }
 stats[0]=s;stats[1]=s-begin;stats[2]=count;return count;
}
