// Step968: single-threaded reader-driven lazy binding, weighted exact-domain census.
// Integer legality only; contains no filesystem, raw-input, source or LM access.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <cstring>
#include <functional>
#include <numeric>
#include <vector>
using namespace std;
static const int lengths[9]={98,102,117,101,136,123,118,119,113};
static const int order[9]={4,0,1,2,3,5,6,7,8};
struct Search {
 const int* ct;const unsigned char* motion;int dom[7],key[7],off[9],prev[1027],mode,fault,capacity;
 int* output;uint64_t* stats;int* depth;double cap;chrono::steady_clock::time_point begin;
 bool stopped=false;uint64_t nodes=0,covered=0,legal=0,rejected=0;
 Search(const int*c,const unsigned char*m,const int*d,int mo,int f,int cp,double seconds,int*out,uint64_t*s,int*dep):ct(c),motion(m),mode(mo),fault(f),capacity(cp),output(out),stats(s),depth(dep),cap(seconds){
  copy(d,d+7,dom);fill(key,key+7,-1);fill(depth,depth+9,0);off[0]=0;
  for(int b=1;b<9;b++)off[b]=off[b-1]+lengths[b-1];
  for(int b=0;b<9;b++){int last[83];fill(last,last+83,-1);for(int t=0;t<lengths[b];t++){int i=off[b]+t;prev[i]=last[ct[i]];last[ct[i]]=t;}}
  begin=chrono::steady_clock::now();
 }
 uint64_t weight(){uint64_t n=1;for(int j=0;j<7;j++)if(key[j]<0)n*=dom[j];return n;}
 bool expired(){return chrono::duration<double>(chrono::steady_clock::now()-begin).count()>cap;}
 int query(int&need){
  need=-1;bool blocked_any=false;
  for(int bb=0;bb<(mode<0?9:1);bb++){
   int b=mode<0?order[bb]:mode,o=off[b],n=lengths[b];if(fault==6&&b==8)n--;
   int site[136],plain[136];bool blocked=false;
   for(int t=0;t<n;t++){
    int y=ct[o+t],prior=prev[o+t],s,p;
    if(prior>=0){p=site[prior];s=prior;}
    else{
     int g=y<28?0:y<56?1:2,base=g*28,len=g<2?28:27;
     if(key[g]<0){if(need<0)need=g;blocked=true;break;}
     p=base+(y-base+(fault==3?key[g]:-key[g])+len)%len;s=0;
     if(fault==2&&b>0)p=(p+1)%83;
    }
    for(;s<t;s++){
     int a=plain[s],part=3+(a+(fault==5?1:0))%4;
     if(key[part]<0){if(need<0)need=part;blocked=true;break;}
     const unsigned char* P=motion+(a*27+key[part])*83;
     if(fault==4){int z=0;while(P[z]!=p)z++;p=z;}else p=P[p];
    }
    if(blocked)break;
    site[t]=p;bool ok=fault==1?(p%3==1&&p<=79):(p%3==0&&p<=78);
    if(!ok)return 0;
    plain[t]=p/3;depth[b]=max(depth[b],t+1);
   }
   blocked_any|=blocked;
  }
  return blocked_any?-1:1;
 }
 void finish(int j){
  if(stopped)return;
  while(j<7&&key[j]>=0)j++;
  if(j<7){for(int v=0;v<dom[j]&&!stopped;v++){key[j]=v;finish(j+1);}key[j]=-1;return;}
  if(legal>=uint64_t(capacity)){stopped=true;return;}
  copy(key,key+7,output+7*legal);legal++;covered++;
 }
 void dfs(){
  if(stopped)return;nodes++;
  if((nodes&1023)==0&&expired()){stopped=true;return;}
  int need=-1,status=query(need);
  if(status==0){covered+=weight();rejected++;return;}
  if(status==1){finish(0);return;}
  if(need<0||key[need]>=0){stopped=true;return;}
  for(int v=0;v<dom[need]&&!stopped;v++){key[need]=v;dfs();}key[need]=-1;
 }
 int run(){dfs();stats[0]=nodes;stats[1]=covered;stats[2]=legal;stats[3]=stopped;stats[4]=rejected;return int(legal);}
};
extern "C" int lazy968(const int*ct,const unsigned char*motion,const int*dom,int mode,int fault,int capacity,double seconds,int*out,uint64_t*stats,int*depth){return Search(ct,motion,dom,mode,fault,capacity,seconds,out,stats,depth).run();}
// Independent reduced-domain oracle: enumerate complete keys and pull a full
// forward deck. No partial-site cache, binding, or subtree-weight accounting.
extern "C" int brute968(const int*ct,const unsigned char*motion,const int*dom,int capacity,int*out,uint64_t*stats,int*depth){
 int off[9]={};for(int b=1;b<9;b++)off[b]=off[b-1]+lengths[b-1];fill(depth,depth+9,0);int key[7]={},legal=0;uint64_t tested=0;
 function<void(int)> visit=[&](int j){
  if(j<7){for(int v=0;v<dom[j];v++){key[j]=v;visit(j+1);}return;}
  tested++;bool joint=true;
  for(int b=0;b<9;b++){
   int deck[83];for(int p=0;p<83;p++){int g=p<28?0:p<56?1:2,base=28*g,n=g<2?28:27;deck[p]=base+(p-base+key[g])%n;}
   for(int t=0;t<lengths[b];t++){
    int y=ct[off[b]+t],p=0;while(deck[p]!=y)p++;
    if(p%3||p>78){joint=false;break;}
    depth[b]=max(depth[b],t+1);int a=p/3;const unsigned char*P=motion+(a*27+key[3+a%4])*83;
    int next[83];for(int old=0;old<83;old++)next[P[old]]=deck[old];copy(next,next+83,deck);
   }
  }
  if(joint){if(legal<capacity)copy(key,key+7,out+7*legal);legal++;}
 };
 visit(0);stats[0]=tested;stats[1]=tested;stats[2]=legal;stats[3]=legal>capacity;return legal;
}
