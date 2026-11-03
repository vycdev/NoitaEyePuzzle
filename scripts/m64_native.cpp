#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstring>
using namespace std;
extern "C" int census958(const int*ct,const int*positions,const int*actions,int cap,double seconds,int*keys,uint64_t*stats,int*depth){
 const int L[]={98,102,117,101,136,123,118,119,113};int off[9]={};for(int b=1;b<9;b++)off[b]=off[b-1]+L[b-1];
 fill(stats,stats+4,0);fill(depth,depth+9,0);stats[0]=729*3*83;int found=0;auto start=chrono::steady_clock::now();
 for(int kw=0;kw<729;kw++)for(int dial=0;dial<3;dial++){
  if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>seconds){stats[3]=1;return found;}
  for(int q=0;q<83;q++){
   bool joint=true;stats[1]++;
   for(int b=0;b<9;b++){
    int deck[83],next[83];for(int y=0;y<83;y++)deck[(positions[kw*83+y]-q+83)%83]=y;
    int t=0;for(;t<L[b];t++){
     int site=0;while(site<83&&deck[site]!=ct[off[b]+t])site++;
     if(site>78||site%3)break;
     const int*A=actions+(dial*27+site/3)*83;
     for(int s=0;s<83;s++)next[s]=deck[A[s]];
     memcpy(deck,next,sizeof(deck));
    }
    depth[b]=max(depth[b],t);joint&=t==L[b];
   }
   if(joint){stats[2]++;if(found==cap){stats[3]=2;return found;}keys[4*found]=kw/27;keys[4*found+1]=kw%27;keys[4*found+2]=dial;keys[4*found+3]=q;found++;}
  }
 }
 return found;
}
extern "C" int census_wd958(const int*ct,const int*positions,int cap,double seconds,int*keys,uint64_t*stats,int*depth){
 const int L[]={98,102,117,101,136,123,118,119,113};int off[9]={};for(int b=1;b<9;b++)off[b]=off[b-1]+L[b-1];fill(stats,stats+4,0);fill(depth,depth+9,0);stats[0]=729*3*83;int found=0;auto start=chrono::steady_clock::now();
 for(int kw=0;kw<729;kw++)for(int d=0;d<3;d++){
  if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>seconds){stats[3]=1;return found;}
  bool allowed[83]={};for(int delta=1;delta<=27;delta++)allowed[delta+delta/(2+d)]=true;const int*P=positions+kw*83;int tail[9];
  for(int b=0;b<9;b++){tail[b]=0;for(int t=1;t<L[b];t++){int delta=(P[ct[off[b]+t]]-P[ct[off[b]+t-1]]+83)%83;if(!allowed[delta])break;tail[b]++;}}
  for(int q=0;q<83;q++){
   stats[1]++;bool joint=true;for(int b=0;b<9;b++){int delta=(P[ct[off[b]]]-q+83)%83;int consumed=allowed[delta]?1+tail[b]:0;depth[b]=max(depth[b],consumed);joint&=consumed==L[b];}
   if(joint){stats[2]++;if(found==cap){stats[3]=2;return found;}keys[4*found]=kw/27;keys[4*found+1]=kw%27;keys[4*found+2]=d;keys[4*found+3]=q;found++;}
  }
 }
 return found;
}
