#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstring>
using namespace std;
static int nextvoice(int mode,int h,int a){if(a==26)return 0;if(mode==1)return(h+1)%2;if(mode==2)return(h+a%3+1)%3;if(mode==3)return a%3;if(mode==4)return(2*h+a/3+1)%3;return 0;}
extern "C" int census963(const int*ct,const int*positions,const int*actions,const int*bank,const int*letters,int nv,int mode,int cap,double seconds,int*keys,uint64_t*stats,int*depth){
 int L[]={98,102,117,101,136,123,118,119,113},off[9]={},read[83];fill(read,read+83,-1);for(int r=0;r<27;r++)read[bank[r]]=r;for(int b=1;b<9;b++)off[b]=off[b-1]+L[b-1];fill(stats,stats+4,0);fill(depth,depth+9,0);stats[0]=729*3*83;int found=0;auto start=chrono::steady_clock::now();
 for(int kw=0;kw<729;kw++)for(int d=0;d<3;d++){
  if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>seconds){stats[3]=1;return found;}
  for(int q=0;q<83;q++){
   stats[1]++;bool joint=true;
   for(int b=0;b<9;b++){
    int pos[83],next[83],h=d%nv;for(int y=0;y<83;y++)pos[y]=(positions[kw*83+y]-q+83)%83;
    int t=0;for(;t<L[b];t++){
     int r=read[pos[ct[off[b]+t]]];if(r<0)break;const int*ai=actions+((d*nv+h)*27+r)*83;
     for(int y=0;y<83;y++)next[y]=ai[pos[y]];memcpy(pos,next,sizeof(pos));h=nextvoice(mode,h,letters[kw*27+r]);
    }
    depth[b]=max(depth[b],t);joint&=t==L[b];
   }
   if(joint){stats[2]++;if(found==cap){stats[3]=2;return found;}keys[4*found]=kw/27;keys[4*found+1]=kw%27;keys[4*found+2]=d;keys[4*found+3]=q;found++;}
  }
 }
 return found;
}
// Independent reversed enumeration with a forward deck, distinct lookup/update.
extern "C" int recount963(const int*ct,const int*positions,const int*actions,const int*bank,const int*letters,int nv,int mode,int cap,double seconds,int*keys,uint64_t*stats,int*depth){
 int L[]={98,102,117,101,136,123,118,119,113},off[9]={};for(int b=1;b<9;b++)off[b]=off[b-1]+L[b-1];fill(stats,stats+4,0);fill(depth,depth+9,0);stats[0]=729*3*83;int found=0;auto start=chrono::steady_clock::now();
 for(int kw=728;kw>=0;kw--)for(int d=2;d>=0;d--){
  if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>seconds){stats[3]=1;return found;}
  for(int q=82;q>=0;q--){
   stats[1]++;bool joint=true;
   for(int b=8;b>=0;b--){
    int D[83],z[83],h=d%nv;for(int y=82;y>=0;y--)D[(positions[kw*83+y]+83-q)%83]=y;int t=0;
    while(t<L[b]){
     int r=0;while(r<27&&D[bank[r]]!=ct[off[b]+t])r++;if(r==27)break;
     const int*p=actions+((d*nv+h)*27+r)*83;for(int x=82;x>=0;x--)z[x]=D[p[x]];for(int x=0;x<83;x++)D[x]=z[x];int a=letters[kw*27+r];
     if(a==26)h=0;else if(mode==1)h=1-h;else if(mode==2)h=(h+1+a%3)%3;else if(mode==3)h=a%3;else if(mode==4)h=(2*h+a/3+1)%3;else h=0;t++;
    }
    if(t>depth[b])depth[b]=t;if(t!=L[b])joint=false;
   }
   if(joint){stats[2]++;if(found==cap){stats[3]=2;return found;}int*k=keys+4*found++;k[0]=kw/27;k[1]=kw%27;k[2]=d;k[3]=q;}
  }
 }
 return found;
}
