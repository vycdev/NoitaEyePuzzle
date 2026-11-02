// Generic exact finite-transducer census. One thread, arrays only, no source/crib.
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <vector>
static int rem(int a,int n){int r=a%n;return r<0?r+n:r;}
static int inverse(int a){for(int b=1;b<83;b++)if(a*b%83==1)return b;return -1;}
static uint64_t fingerprint(const int *key,const int *p,int n){
 uint64_t h=1469598103934665603ULL;
 for(int i=0;i<4;i++){uint32_t v=key[i];for(int j=0;j<4;j++){h^=(v>>(8*j))&255;h*=1099511628211ULL;}}
 for(int i=0;i<n;i++){h^=p[i];h*=1099511628211ULL;}return h;
}
extern "C" int census60(const int *ct,const int *len,int nb,
 int states,int shifts,const int16_t *iv,const int32_t *nx,const int *map_spans,int map_count,
 const double *lp,double floor,int naming_begin,int naming_end,int state_begin,int state_end,
 int *keys,int *pts,double *scores,int capacity,double seconds,uint64_t *stats){
 using Clock=std::chrono::steady_clock;auto start=Clock::now();std::fill(stats,stats+12,0);
 int n=0;for(int b=0;b<nb;b++)n+=len[b];if(n>2048||states<state_end)return -2;
 std::vector<int> ys(n),steps(n),bs(n),pt(n),offs(nb);int off=0;for(int b=0;b<nb;b++){offs[b]=off;off+=len[b];}
 int found=0;uint64_t probes=0;
 for(int naming=naming_begin;naming<naming_end;naming++){
  int m=naming/83+1,h=naming%83,mi=inverse(m);
  for(int t=0;t<n;t++)ys[t]=rem((ct[t]-h)*mi,83);
  for(int b=0;b<nb;b++){int prev=82;for(int t=offs[b];t<offs[b]+len[b];t++){steps[t]=rem(ys[t]-prev,83);prev=ys[t];}}
  stats[0]+=uint64_t(state_end-state_begin)*shifts;
  for(int initial=state_begin;initial<state_end;initial++){
   if((probes++&2047)==0&&std::chrono::duration<double>(Clock::now()-start).count()>seconds){stats[5]=1;return found;}
   stats[1]++;bool ok=true;
   for(int b=0;b<nb&&ok;b++){int s=initial;for(int t=offs[b];t<offs[b]+len[b];t++){
    int a=iv[s*83+steps[t]];if(a<0){ok=false;break;}bs[t]=a;s=nx[s*27+a];
   }}
   if(!ok)continue;
   if(nb==9)for(int i=0;i<9&&ok;i++)for(int j=i+1;j<9&&ok;j++){
    int f=i<3&&j<3?24:i<3?2:i>=6?20:((i==4||i>=6)&&(j==4||j>=6))?9:5;
    for(int t=0;t<f;t++)if(bs[offs[i]+t]!=bs[offs[j]+t]){ok=false;break;}
    if(bs[offs[i]+f]==bs[offs[j]+f])ok=false;
   }
   if(!ok)continue;
   stats[9]++; // Full legal internal b streams; each naming/initial includes all shifts.
   for(int k=0;k<shifts;k++){
    int key[4]={initial,k,m,h};for(int t=0;t<n;t++)pt[t]=rem(bs[t]-k,27);
    stats[2]++;auto fh=fingerprint(key,pt.data(),n);stats[7]^=fh;stats[8]+=fh;
    // Report-only map plaintext agreement is NOT used to prune or select keys.
    bool equal=true;
    if(nb==9&&map_count>0){
     for(int j=0;j<map_count&&equal;j++){
      const int *q=map_spans+5*j;
      for(int t=0;t<q[4];t++)if(pt[offs[q[0]]+q[1]+t]!=pt[offs[q[2]]+q[3]+t]){equal=false;break;}
     }
    }else equal=false;
    if(equal)stats[10]++;
    double score=0;for(int b=0;b<nb;b++)for(int t=offs[b];t<offs[b]+len[b]-3;t++){
     int ix=((pt[t]*27+pt[t+1])*27+pt[t+2])*27+pt[t+3];score+=lp[ix];
    }
    if(score<floor){stats[3]++;continue;}stats[4]++;
    if(found==capacity){stats[6]=1;return found;}
    std::copy(key,key+4,keys+4*found);std::copy(pt.begin(),pt.end(),pts+n*found);scores[found]=score;found++;
   }
  }
 }
 return found;
}
