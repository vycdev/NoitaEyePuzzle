// Diagnostic only: simultaneous per-body maximal legal depths. Shared prefixes
// evaluated once; no cipher family, naming domain or acceptance changes.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <functional>
#include <vector>
using namespace std;
extern "C" void batchdepth968(const int*ct,int count,int len,const unsigned char*motion,const int*dom,double cap,int*depth,uint64_t*stats){
 int key[7];fill(key,key+7,-1);fill(depth,depth+count,0);int common=len;
 for(int j=1;j<count;j++){int t=0;while(t<common&&ct[t]==ct[j*len+t])t++;common=t;}
 vector<int> prev(count*len);for(int j=0;j<count;j++){int last[83];fill(last,last+83,-1);for(int t=0;t<len;t++){int y=ct[j*len+t];prev[j*len+t]=last[y];last[y]=t;}}
 uint64_t nodes=0,covered=0;bool stopped=false;auto start=chrono::steady_clock::now();
 auto weight=[&](){uint64_t n=1;for(int p=0;p<7;p++)if(key[p]<0)n*=dom[p];return n;};
 auto probe=[&](int j,int from,int end,int*site,int*plain,int&need,int&reached){
  reached=from;
  for(int t=from;t<end;t++){
   int y=ct[j*len+t],pr=prev[j*len+t],p,s;
   if(pr>=0){p=site[pr];s=pr;}else{int g=y/28,n=g<2?28:27;if(key[g]<0){need=g;return -1;}p=28*g+(y-28*g-key[g]+n)%n;s=0;}
   for(;s<t;s++){int a=plain[s],part=3+a%4;if(key[part]<0){need=part;return -1;}p=motion[(a*27+key[part])*83+p];}
   if(p%3||p>78)return 0;site[t]=p;plain[t]=p/3;reached=t+1;
  }
  return 1;
 };
 function<void(uint64_t)> visit=[&](uint64_t active){
  if(stopped)return;nodes++;if((nodes&1023)==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>cap){stopped=true;return;}
  bool allfull=true;for(int j=0;j<count;j++)if(active&(1ull<<j))allfull&=depth[j]==len;if(allfull){covered+=weight();return;}
  int sites[136],plain[136],need=-1,reached=0;int status=probe(0,0,common,sites,plain,need,reached);
  for(int j=0;j<count;j++)if(active&(1ull<<j))depth[j]=max(depth[j],reached);
  if(status==0){covered+=weight();return;}
  if(status==1){
   int nextneed=-1;uint64_t nextactive=0;
   for(int j=0;j<count;j++){
    if(!(active&(1ull<<j))||depth[j]==len)continue;
    int sp[136],pp[136],used=-1,r=common;copy(sites,sites+common,sp);copy(plain,plain+common,pp);
    int q=probe(j,common,len,sp,pp,used,r);depth[j]=max(depth[j],r);
    if(q<0){nextactive|=1ull<<j;if(nextneed<0)nextneed=used;}
   }
   need=nextneed;active=nextactive;
   if(need<0){covered+=weight();return;}
  }
  for(int v=0;v<dom[need]&&!stopped;v++){key[need]=v;visit(active);}key[need]=-1;
 };
 visit((1ull<<count)-1);stats[0]=nodes;stats[1]=covered;stats[2]=stopped;stats[3]=common;
}
