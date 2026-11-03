// Independent968 census with lazily named symbolic forward decks.
// Deck entries are initial SITES, never output-label positions or cached returns.
// Each character pulls all83entries; every body resets; no history recurrence.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <functional>
using namespace std;
extern "C" int recount968(const int*ct,const unsigned char*motion,const int*dom,int capacity,double cap,int*out,uint64_t*stats){
 const int lens[9]={98,102,117,101,136,123,118,119,113};int off[9]={},key[7];fill(key,key+7,-1);for(int b=1;b<9;b++)off[b]=off[b-1]+lens[b-1];
 unsigned char forward[27*27*83];for(int a=0;a<27;a++)for(int w=0;w<27;w++)for(int p=0;p<83;p++)forward[(a*27+w)*83+motion[(a*27+w)*83+p]]=p;
 uint64_t nodes=0,covered=0,legal=0;bool stopped=false;auto start=chrono::steady_clock::now();
 auto weight=[&](){uint64_t z=1;for(int j=0;j<7;j++)if(key[j]<0)z*=dom[j];return z;};
 function<void(int)> finish=[&](int j){
  if(stopped)return;while(j<7&&key[j]>=0)j++;
  if(j<7){for(int v=0;v<dom[j]&&!stopped;v++){key[j]=v;finish(j+1);}key[j]=-1;return;}
  if(legal>=uint64_t(capacity)){stopped=true;return;}copy(key,key+7,out+7*legal);legal++;covered++;
 };
 function<void()> visit=[&](){
  if(stopped)return;nodes++;if((nodes&1023)==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>cap){stopped=true;return;}
  int need=-1;
  for(int b=8;b>=0;b--){
   int deck[83];for(int p=0;p<83;p++)deck[p]=p;int last=-1;
   for(int t=0;t<lens[b];t++){
    int y=ct[off[b]+t],g=y/28,n=g<2?28:27;
    if(key[g]<0){if(need<0)need=g;break;}
    if(t){int part=3+last%4;if(key[part]<0){if(need<0)need=part;break;}
     const unsigned char*P=forward+(last*27+key[part])*83;int next[83];for(int i=0;i<83;i++)next[i]=deck[P[i]];copy(next,next+83,deck);
    }
    int initial=28*g+(y-28*g-key[g]+n)%n,p=0;while(deck[p]!=initial)p++;
    if(p%3||p>78){covered+=weight();return;}last=p/3;
   }
  }
  if(need<0){finish(0);return;}
  for(int w=0;w<dom[need]&&!stopped;w++){key[need]=w;visit();}key[need]=-1;
 };
 visit();stats[0]=nodes;stats[1]=covered;stats[2]=legal;stats[3]=stopped;return int(legal);
}
