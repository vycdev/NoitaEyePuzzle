// Report-only max-prefix census. Shared packet prefixes; no recovery pruning.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <functional>
#include <vector>
using namespace std;
extern "C" void batchdepth974(const int*ct,int count,int len,int N,int A,int W,const int*trie,const unsigned char*motion,double cap,int*depth,uint64_t*stats){
 int key[4];fill(key,key+4,-1);fill(depth,depth+count,0);int at=0,stride=N+4,common=len;
 for(int j=1;j<count;j++){int t=0;while(t<common&&ct[t]==ct[j*len+t])t++;common=t;}
 vector<int>prev(count*len);for(int j=0;j<count;j++){vector<int>last(N,-1);for(int t=0;t<len;t++){int y=ct[j*len+t];prev[j*len+t]=last[y];last[y]=t;}}
 uint64_t nodes=0,covered=0;bool stopped=false;auto start=chrono::steady_clock::now();
 auto weight=[&](){uint64_t z=trie[at*stride+2];for(int p=0;p<4;p++)if(key[p]<0)z*=W;return z;};
 auto probe=[&](int j,int from,int end,int*site,int*plain,int&need,int&reached){
  reached=from;
  for(int t=from;t<end;t++){
   int y=ct[j*len+t],pr=prev[j*len+t],p,s;
   if(pr>=0){p=site[pr];s=pr;}else{p=trie[at*stride+4+y];if(p<0){need=-2;return -1;}s=0;}
   for(;s<t;s++){int a=plain[s],part=a%4;if(key[part]<0){need=part;return -1;}p=motion[(a*W+key[part])*N+p];}
   if(p%3||p>=3*A)return 0;site[t]=p;plain[t]=p/3;reached=t+1;
  }return 1;
 };
 function<void(uint64_t)>visit=[&](uint64_t active){
  if(stopped)return;nodes++;if((nodes&4095)==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>cap){stopped=true;return;}
  bool allfull=true;for(int j=0;j<count;j++)if(active&(1ull<<j))allfull&=depth[j]==len;
  if(allfull){covered+=weight();return;}
  vector<int>sites(len),plain(len);int need=-3,reached=0;int status=probe(0,0,common,sites.data(),plain.data(),need,reached);
  for(int j=0;j<count;j++)if(active&(1ull<<j))depth[j]=max(depth[j],reached);
  if(status==0){covered+=weight();return;}
  if(status==1){
   int nextneed=-3;uint64_t nextactive=0;
   for(int j=0;j<count;j++){
    if(!(active&(1ull<<j))||depth[j]==len)continue;
    vector<int>sp(sites),pp(plain);int used=-3,r=common;int q=probe(j,common,len,sp.data(),pp.data(),used,r);depth[j]=max(depth[j],r);
    if(q<0){nextactive|=1ull<<j;if(nextneed==-3)nextneed=used;}
   }
   need=nextneed;active=nextactive;if(need==-3){covered+=weight();return;}
  }
  if(need==-2){int old=at;for(int c=trie[old*stride];c>=0&&!stopped;c=trie[c*stride+1]){at=c;visit(active);}at=old;}
  else if(need>=0){for(int v=0;v<W&&!stopped;v++){key[need]=v;visit(active);}key[need]=-1;}
  else stopped=true;
 };
 visit((1ull<<count)-1);stats[0]=nodes;stats[1]=covered;stats[2]=stopped;stats[3]=common;
}
