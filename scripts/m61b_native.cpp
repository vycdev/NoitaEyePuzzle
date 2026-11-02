// Two exact deck censuses: inverse-position production and forward-deck recount.
// Shared frozen action tables are model definitions, not inferred from data.
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <vector>
static int mod(int a,int n=83){int z=a%n;return z<0?z+n:z;}
static int inv(int a){static int cache[83]={0};if(cache[a])return cache[a];for(int b=1;b<83;b++)if(a*b%83==1)return cache[a]=b;return -1;}
static uint64_t fp(const int*k,const int*p,int n){uint64_t h=1469598103934665603ULL;for(int i=0;i<4;i++)for(int j=0;j<4;j++){h^=(k[i]>>(8*j))&255;h*=1099511628211ULL;}for(int i=0;i<n;i++){h^=p[i];h*=1099511628211ULL;}return h;}
static int forklen(int i,int j){return i<3&&j<3?24:i<3?2:i>=6?20:((i==4||i>=6)&&(j==4||j>=6))?9:5;}
extern "C" int census943(const int*ct,const int*len,int nb,int ns,const uint8_t*A,const uint8_t*Ai,const int32_t*nx,int affine,const double*lp,double floor,int reverse,int *keys,int*pts,double*scores,int cap,double seconds,uint64_t*st){
 using Clock=std::chrono::steady_clock;auto begin=Clock::now();std::fill(st,st+12,0);
 int n=0;std::vector<int> off(nb);for(int b=0;b<nb;b++){off[b]=n;n+=len[b];}std::vector<int> ys(n),bs(n),pt(n);int found=0;uint64_t probes=0;
 for(int jj=0;jj<6806;jj++){int naming=reverse?6805-jj:jj,m=naming/83+1,h=naming%83,mi=inv(m);for(int t=0;t<n;t++)ys[t]=mod((ct[t]-h)*mi);st[0]+=uint64_t(ns)*27;
 for(int rr=0;rr<ns;rr++){int r=reverse?ns-1-rr:rr;if((probes++&2047)==0&&std::chrono::duration<double>(Clock::now()-begin).count()>seconds){st[5]=1;return found;}st[1]++;bool ok=true;
  for(int body=0;body<nb&&ok;body++){int D[83],temp[83];for(int i=0;i<83;i++)D[i]=i;int s=r,u=1,v=0;
   for(int t=off[body];t<off[body]+len[body];t++){
    int pos=-1;if(affine){pos=reverse?mod((ys[t]-v)*inv(u)):mod(u*ys[t]+v);}else if(reverse){for(int b=0;b<27;b++)if(D[2*b]==ys[t]){pos=2*b;break;}}else pos=D[ys[t]];
    if(pos<0||pos>52||pos%2){ok=false;break;}int b=pos/2;bs[t]=b;const uint8_t*a=A+(s*27+b)*83;const uint8_t*ai=Ai+(s*27+b)*83;
    if(affine){if(reverse){int q=mod(a[1]-a[0]);v=mod(u*a[0]+v);u=mod(u*q);}else{int q=mod(ai[1]-ai[0]);u=mod(q*u);v=mod(q*v+ai[0]);}}
    else{if(reverse)for(int i=0;i<83;i++)temp[i]=D[a[i]];else for(int i=0;i<83;i++)temp[i]=ai[D[i]];std::copy(temp,temp+83,D);}s=nx[s*27+b];
   }
  }
  if(!ok)continue;
  if(nb==9)for(int i=0;i<9&&ok;i++)for(int j=i+1;j<9&&ok;j++){int f=forklen(i,j);for(int t=0;t<f;t++)if(bs[off[i]+t]!=bs[off[j]+t])ok=false;if(bs[off[i]+f]==bs[off[j]+f])ok=false;}
  if(!ok)continue;st[9]++;
  for(int kk=0;kk<27;kk++){int k=reverse?26-kk:kk,key[4]={r,k,m,h};for(int t=0;t<n;t++)pt[t]=mod(bs[t]-k,27);st[2]++;auto z=fp(key,pt.data(),n);st[7]^=z;st[8]+=z;double sc=0;
   for(int b=0;b<nb;b++)for(int t=off[b];t<off[b]+len[b]-3;t++)sc+=lp[((pt[t]*27+pt[t+1])*27+pt[t+2])*27+pt[t+3]];
   if(sc<floor){st[3]++;continue;}st[4]++;if(found==cap){st[6]=1;return found;}std::copy(key,key+4,keys+4*found);std::copy(pt.begin(),pt.end(),pts+n*found);scores[found++]=sc;
  }
 }}return found;
}
// Prefix-only diagnostics: each body independently reset, all keys and namings.
// Emits maxima and failure-clause counts, never text, keys, scores or candidates.
extern "C" int profile943(const int*ct,const int*len,int nb,int ns,const uint8_t*Ai,const int32_t*nx,int affine,int legacy,const int16_t*iv,double seconds,uint64_t*out){
 using Clock=std::chrono::steady_clock;auto begin=Clock::now();std::fill(out,out+nb*8,0);int off=0;uint64_t probes=0;
 for(int body=0;body<nb;body++){int best=-1;for(int m=1;m<83;m++)for(int h=0;h<83;h++){int mi=inv(m);std::vector<int> ys(len[body]);for(int t=0;t<len[body];t++)ys[t]=mod((ct[off+t]-h)*mi);
 for(int r=0;r<ns;r++){if((probes++&4095)==0&&std::chrono::duration<double>(Clock::now()-begin).count()>seconds)return 1;int D[83],tmp[83];for(int i=0;i<83;i++)D[i]=i;int s=r,u=1,v=0,t=0,clause=2,prev=82;
 for(;t<len[body];t++){if(t&&ct[off+t]==ct[off+t-1]){clause=3;break;}int b;
 if(legacy){int d=mod(ys[t]-prev);prev=ys[t];b=iv[s*83+d];}
 else{int pos=affine?mod(u*ys[t]+v):D[ys[t]];b=(pos<=52&&pos%2==0)?pos/2:-1;}
 if(b<0){clause=t==0?1:2;break;}
 if(!legacy){const uint8_t*ai=Ai+(s*27+b)*83;if(affine){int q=mod(ai[1]-ai[0]);u=mod(q*u);v=mod(q*v+ai[0]);}else{for(int i=0;i<83;i++)tmp[i]=ai[D[i]];std::copy(tmp,tmp+83,D);}}
 s=nx[s*27+b];}
 uint64_t*q=out+body*8;if(t>best){best=t;q[0]=t;q[1]=0;for(int j=2;j<8;j++)q[j]=0;}if(t==best){q[1]++;q[2+(t==len[body]?4:clause)]++;}
 }}off+=len[body];}return 0;
}
extern "C" int namings943(const int*ct,const int*len,int nb,int ns,const uint8_t*A,const uint8_t*Ai,const int32_t*nx,double seconds,uint64_t*out){
 using Clock=std::chrono::steady_clock;auto start=Clock::now();out[0]=out[1]=0;int n=0;std::vector<int> off(nb);for(int b=0;b<nb;b++){off[b]=n;n+=len[b];}std::vector<int> y(n),bs(n);uint64_t probes=0;
 for(int naming=6805;naming>=0;naming--){int m=naming/83+1,h=naming%83,mi=inv(m);for(int i=0;i<n;i++)y[i]=mod((ct[i]-h)*mi);bool admitted=false;
 for(int r=ns-1;r>=0;r--){if((probes++&2047)==0&&std::chrono::duration<double>(Clock::now()-start).count()>seconds)return 1;bool ok=true;
 for(int body=0;body<nb&&ok;body++){int D[83],tmp[83];for(int j=0;j<83;j++)D[j]=j;int s=r;
 for(int t=off[body];t<off[body]+len[body];t++){int b=-1;for(int j=0;j<27;j++)if(D[2*j]==y[t]){b=j;break;}if(b<0){ok=false;break;}bs[t]=b;const uint8_t*a=A+(s*27+b)*83;for(int j=0;j<83;j++)tmp[j]=D[a[j]];std::copy(tmp,tmp+83,D);s=nx[s*27+b];}}
 if(ok&&nb==9)for(int i=0;i<9&&ok;i++)for(int j=i+1;j<9&&ok;j++){int f=forklen(i,j);for(int t=0;t<f;t++)if(bs[off[i]+t]!=bs[off[j]+t])ok=false;if(bs[off[i]+f]==bs[off[j]+f])ok=false;}
 if(ok){out[1]++;admitted=true;}}
 out[0]+=admitted;}return 0;
}
