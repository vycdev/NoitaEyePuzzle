// Arithmetic puzzle codec inside the unchanged986 whole-key census loop.
#include <algorithm>
#include <cstdint>
#include <chrono>
#include "m71_996_tables.h"
using namespace std;
static const int lengths[9]={98,102,117,101,136,123,118,119,113};
static int inverse_name[12][83],letter[12][82][83];
static bool ready=false;
static int mod(int x){x%=83;return x<0?x+83:x;}
static void init(){
 if(ready)return;ready=true;
 for(int j:{0,1,3,4,7,8,9}){
  for(int x=0;x<83;x++)inverse_name[j][naming[j][x]]=x;
  for(int m=1;m<=82;m++){
   fill(letter[j][m-1],letter[j][m-1]+83,-1);
   for(int a=0;a<alphabet[j];a++)letter[j][m-1][m*step[j][a]%83]=a;
  }
 }
}
struct Key996 {
 int id,m,q,b;bool rejected=false;
 Key996(int j,uint32_t key,const int*check=nullptr):id(j){init();m=1+key/(83*83);q=key/83%83;b=key%83;}
 int codec(const int*input,int*output,bool decoding){
  int offset=0,depth=0;
  for(int body=0;body<9;body++){
   int x=q;
   for(int t=0;t<lengths[body];t++){
    if(decoding){
     int z=inverse_name[id][mod(input[offset+t]-b)];
     int a=letter[id][m-1][mod(z-x)];
     if(a<0)return depth;
     output[offset+t]=a;x=z;
    }else{
     int a=input[offset+t];if(a<0||a>=alphabet[id])return depth;
     x=(x+m*step[id][a])%83;output[offset+t]=(naming[id][x]+b)%83;
    }
    depth++;
   }
   offset+=lengths[body];
  }
  return depth;
 }
};
extern "C" int codec996(int id,uint32_t key,const int*input,int*out,int decode){Key996 k(id,key);return k.codec(input,out,decode);}
extern "C" uint64_t sweep996(int id,uint64_t begin,uint64_t end,const int*input,uint32_t*hits,int capacity,uint64_t*stats,double seconds){
 auto start=chrono::steady_clock::now();uint64_t count=0;int text[1027];fill(stats,stats+1031,0);
 uint64_t s=begin;
 for(;s<end;s++){
  Key996 k(id,uint32_t(s),input);int depth=k.rejected?0:k.codec(input,text,true);stats[3+depth]++;
  if(depth==1027){if(count<(uint64_t)capacity)hits[count]=uint32_t(s);count++;if(count>(uint64_t)capacity){s++;break;}}
  if((s-begin+1)%65536==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>seconds){s++;break;}
 }
 stats[0]=s;stats[1]=s-begin;stats[2]=count;return count;
}
