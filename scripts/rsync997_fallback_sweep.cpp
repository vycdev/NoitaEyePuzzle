// Space-triggered clock resets with an injective83-label adjacency guard.
#include <algorithm>
#include <cstdint>
#include <chrono>
using namespace std;
static const int lengths[9]={98,102,117,101,136,123,118,119,113};
static const int rate[8]={1,2,3,5,7,11,13,17},mult[8]={1,7,5,11,7,13,8,17};
static int names[8][83],back[8][83],jump[8][30],letter[8][83],inverses[83];static bool ready=false;
static int mod(int x){x%=83;return x<0?x+83:x;}
static int power(int x,int n){int y=1;for(;n;n>>=1,x=x*x%83)if(n&1)y=y*x%83;return y;}
static int bitreverse(int x){int y=0;for(int i=0;i<7;i++)y=y*2+((x>>i)&1);return y;}
static void init(){
 if(ready)return;ready=true;int order[83];for(int i=0;i<83;i++)order[i]=i;sort(order,order+83,[](int a,int b){return bitreverse(a)<bitreverse(b);});
 for(int m=1;m<83;m++)for(int n=1;n<83;n++)if(m*n%83==1)inverses[m]=n;
 for(int j=0;j<8;j++){
  int A=j%2?30:27;fill(letter[j],letter[j]+83,-1);
  for(int a=0;a<A;a++){jump[j][a]=1+83*((mult[j]*a+j)%A)/A;letter[j][jump[j][a]]=a;}
  for(int x=0;x<83;x++){names[j][x]=j%4==0?power(x,3):j%4==1?power(x,5):j%4==2?power(x,81):int(find(order,order+83,x)-order);back[j][names[j][x]]=x;}
 }
}
struct Key997F {
 int id,m,q,b,A;bool rejected=false;
 Key997F(int j,uint32_t key,const int*check=nullptr):id(j){init();m=1+key/6889;q=key/83%83;b=key%83;A=j%2?30:27;}
 int codec(const int*input,int*output,bool decoding){
  int offset=0,depth=0;
  for(int body=0;body<9;body++){
   int x=q,prev=-1;
   for(int t=0;t<lengths[body];t++){
    int a,r;
    if(decoding){
     r=back[id][mod(inverses[m]*(input[offset+t]-b))];if(r==prev)return depth;
     a=letter[id][mod(r-x)];
     if(a<0&&prev>=0&&r==mod(prev+1))a=letter[id][mod(prev-x)];
     if(a<0)return depth;int e=mod(x+jump[id][a]);if(e==prev)e=mod(e+1);if(e!=r)return depth;
     output[offset+t]=a;
    }else{
     a=input[offset+t];if(a<0||a>=A)return depth;r=mod(x+jump[id][a]);if(r==prev)r=mod(r+1);output[offset+t]=(m*names[id][r]+b)%83;
    }
    prev=r;x=a==A-1?mod(q+rate[id]*(t+1)):r;depth++;
   }
   offset+=lengths[body];
  }
  return depth;
 }
};
extern "C" int codec997f(int id,uint32_t key,const int*input,int*out,int decode){Key997F k(id,key);return k.codec(input,out,decode);}
extern "C" uint64_t sweep997f(int id,uint64_t begin,uint64_t end,const int*input,uint32_t*hits,int capacity,uint64_t*stats,double seconds){
 auto start=chrono::steady_clock::now();uint64_t count=0;int text[1027];fill(stats,stats+1031,0);
 uint64_t s=begin;
 for(;s<end;s++){
  Key997F k(id,uint32_t(s),input);int depth=k.rejected?0:k.codec(input,text,true);stats[3+depth]++;
  if(depth==1027){if(count<(uint64_t)capacity)hits[count]=uint32_t(s);count++;if(count>(uint64_t)capacity){s++;break;}}
  if((s-begin+1)%65536==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>seconds){s++;break;}
 }
 stats[0]=s;stats[1]=s-begin;stats[2]=count;return count;
}
