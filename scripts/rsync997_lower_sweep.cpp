#include <algorithm>
#include <cstdint>
#include <chrono>
using namespace std;
static const int lengths[9]={98,102,117,101,136,123,118,119,113},ks[5]={0,1,2,1,2},rates[8]={1,2,4,5,7,11,13,17};
static int inverses[83],powers[2][8][31];static bool ready=false;
static int mod(int x,int n){x%=n;return x<0?x+n:x;}
static void init(){if(ready)return;ready=true;for(int m=1;m<83;m++)for(int n=1;n<83;n++)if(m*n%83==1)inverses[m]=n;for(int p=0;p<2;p++)for(int a=0;a<31;a++){int v=1;for(int e=0;e<8;e++){v=v*(a+1)%(p?83:41);powers[p][e][a]=v;}}}
struct Key997L {
 int id,m,q,b,A,K,mode;bool rejected=false;
 Key997L(int j,uint32_t key,const int*check=nullptr):id(j){init();m=1+key/3403;q=key/83%41;b=key%83;A=j%2?30:27;K=ks[j/8];mode=j>=24;}
 int hash(int y,int z){if(K==0)return 0;int v=powers[mode][id%8][z];return K==1?v:(powers[mode][id%8][y]+2*v)%(mode?83:41);}
 int raw(int a,int y,int z,int t){if(mode)return(a+hash(y,z)+q)%83;int u=(a+hash(y,z)+q+(t/2)*rates[id%8])%41,flag=K==0?(t/2)%2:z%2;return t%2?(u==40&&flag?82:41+u):u;}
 int codec(const int*input,int*output,bool decoding){
  int offset=0,depth=0;
  for(int body=0;body<9;body++){
   int y=0,z=0;
   for(int t=0;t<lengths[body];t++){
    int a,r;
    if(decoding){
     r=mod(inverses[m]*(input[offset+t]-b),83);
     if(mode)a=mod(r-hash(y,z)-q,83);
     else{int u;if(t%2){if(r<41)return depth;u=r==82?40:r-41;}else{if(r>40)return depth;u=r;}a=mod(u-hash(y,z)-q-(t/2)*rates[id%8],41);}
     if(a>=A||raw(a,y,z,t)!=r)return depth;output[offset+t]=a;
    }else{a=input[offset+t];if(a<0||a>=A)return depth;output[offset+t]=(m*raw(a,y,z,t)+b)%83;}
    y=z;z=a;depth++;
   }
   offset+=lengths[body];
  }
  return depth;
 }
};
extern "C" int codec997l(int id,uint32_t key,const int*input,int*out,int decode){Key997L k(id,key);return k.codec(input,out,decode);}
extern "C" uint64_t sweep997l(int id,uint64_t begin,uint64_t end,const int*input,uint32_t*hits,int capacity,uint64_t*stats,double seconds){
 auto start=chrono::steady_clock::now();uint64_t count=0;int text[1027];fill(stats,stats+1031,0);
 uint64_t s=begin;
 for(;s<end;s++){
  Key997L k(id,uint32_t(s),input);int depth=k.rejected?0:k.codec(input,text,true);stats[3+depth]++;
  if(depth==1027){if(count<(uint64_t)capacity)hits[count]=uint32_t(s);count++;if(count>(uint64_t)capacity){s++;break;}}
  if((s-begin+1)%65536==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>seconds){s++;break;}
 }
 stats[0]=s;stats[1]=s-begin;stats[2]=count;return count;
}
