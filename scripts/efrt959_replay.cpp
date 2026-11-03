// Independent direct equations from written M59-C1, M63-G1 and 956-BW specs.
// No production headers, tables, encoders, search helpers or scoring assets.
#include <algorithm>
#include <cstdint>
#include <numeric>
static const int L[9]={98,102,117,101,136,123,118,119,113};
static int mod(int x,int n){x%=n;return x<0?x+n:x;}
static int inverse(int a,int n){for(int b=1;b<n;b++)if(a*b%n==1)return b;return -1;}
static int translate(int y,int g){
 int a=g/25,b=(g/5)%5,c=g%5;
 return 25*((y/25+a)%5)+5*(((y/5)%5+b)%5)+(y%5+c)%5;
}
static int chart(int y,int g){do{y=translate(y,g);}while(y>=83);return y;}
extern "C" {
// key rows are [u,v,r0,m,h] for C1 and [m,q,g,0,0] for G1/BW.
long long census959(int kind,const int* input,int* keys,int cap,int* depth,
                    uint64_t* hist,uint64_t* visited,int* slope_bad){
 std::fill(depth,depth+9,0);std::fill(hist,hist+9*137,0);*visited=0;long long legal=0;
 if(kind==0){
  int multiplier_count=0;for(int u=1;u<27;u++)if(std::gcd(u,27)==1)multiplier_count++;
  const int mult=multiplier_count*27*27;
  for(int m=1;m<83;m++){
   int im=inverse(m,83),bad=0,off=0;
   for(int b=0;b<9;b++){for(int t=1;t<L[b];t++){int z=mod(im*(input[off+t]-input[off+t-1]),83);bad+=z<1||z>27;}off+=L[b];}
   slope_bad[m-1]=bad;
   for(int h=0;h<83;h++){
    *visited+=mult;bool all=true;off=0;
    for(int b=0;b<9;b++){
     int p=82,t=0;
     for(;t<L[b];t++){int y=mod(im*(input[off+t]-h),83),z=mod(y-p,83);if(z<1||z>27)break;p=y;}
     depth[b]=std::max(depth[b],t);hist[b*137+t]+=mult;all&=t==L[b];off+=L[b];
    }
    if(!all)continue;
    for(int u=1;u<27;u++)if(std::gcd(u,27)==1)for(int v=0;v<27;v++)for(int r=0;r<27;r++){
     if(legal<cap){int* k=keys+5*legal;k[0]=u;k[1]=v;k[2]=r;k[3]=m;k[4]=h;}legal++;
    }
   }
  }
 }else{
  int phases=kind==2?5:1;
  for(int g=0;g<125;g++){
   int invchart[83];for(int x=0;x<83;x++)invchart[chart(x,g)]=x;
   int internal[1027];for(int t=0;t<1027;t++)internal[t]=invchart[input[t]];
   for(int phase=0;phase<phases;phase++)for(int m=1;m<83;m++)for(int q=0;q<83;q++){
    (*visited)++;int im=inverse(m,83),off=0;bool all=true;
    for(int b=0;b<9;b++){
     int p=q,t=0;
     for(;t<L[b];t++){
      int rate=(kind==2&&t>=24)?1+(phase+b)%5:1;
      int z=mod((internal[off+t]-p)*im*inverse(rate,83),83);
      if(z<1||z>27)break;p=internal[off+t];
     }
     depth[b]=std::max(depth[b],t);hist[b*137+t]++;all&=t==L[b];off+=L[b];
    }
    if(all){if(legal<cap){int* k=keys+5*legal;k[0]=m;k[1]=q;k[2]=kind==2?5*g+phase:g;k[3]=k[4]=0;}legal++;}
   }
  }
 }
 return legal;
}
}
