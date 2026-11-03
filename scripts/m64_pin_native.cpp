#include <algorithm>
#include <chrono>
#include <cstdint>
using namespace std;
static int mod(int x){x%=83;return x<0?x+83:x;}
static int inv(int x){for(int i=1;i<83;i++)if(i*x%83==1)return i;return 0;}
extern "C" int census956(const int*flat,int squared,int wheel,const int*charts,int ng,int cap,double seconds,int*keys,uint64_t*stats,int*depths){
 const int L[]={98,102,117,101,136,123,118,119,113};int off[9]={};for(int b=1;b<9;b++)off[b]=off[b-1]+L[b-1];
 bool legal[83]={};for(int z=1;z<=27;z++)legal[squared?z*z%83:z]=true;
 fill(stats,stats+4,0);fill(depths,depths+9,0);stats[0]=uint64_t(ng)*6806;int found=0;auto start=chrono::steady_clock::now();
 for(int g=0;g<ng;g++)for(int m=1;m<83;m++){
  if(m==1&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>seconds){stats[3]=1;return found;}
  int mi=inv(m),tail[9],first[9];const int*I=charts+83*g;
  for(int b=0;b<9;b++){
   int ri=inv(wheel?1+(g%5+b)%5:1);first[b]=I[flat[off[b]]];tail[b]=0;
   for(int t=1;t<L[b];t++){
    int z=mod((I[flat[off[b]+t]]-I[flat[off[b]+t-1]])*mi*(t>=24?ri:1));
    if(!legal[z])break;tail[b]++;
   }
  }
  for(int q=0;q<83;q++){
   stats[1]++;bool full=true;
   for(int b=0;b<9;b++){
    bool ok=legal[mod((first[b]-q)*mi)];int d=ok?tail[b]+1:0;depths[b]=max(depths[b],d);full&=d==L[b];
   }
   if(full){stats[2]++;if(found==cap){stats[3]=2;return found;}keys[3*found]=m;keys[3*found+1]=q;keys[3*found+2]=g;found++;}
  }
 }
 return found;
}
