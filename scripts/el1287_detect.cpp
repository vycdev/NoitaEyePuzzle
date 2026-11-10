// Edit-tolerant copied-run detector for Noita practice puzzle packets.
#include <algorithm>
#include <cmath>
#include <vector>
using namespace std;
struct Candidate {int i,j,s,e,t,u,gap,k0,k1,added,common,agree,drift,rich0,rich1;double repeat_llr;};
extern "C" int links(const int*S,const int*L,int B,int N,int minside,int maxgap,int minagree,int unused,Candidate*out,int cap){
 vector<int>off(B+1,0),cut(B,0);for(int i=0;i<B;i++)off[i+1]=off[i]+L[i];
 if(!unused)for(int i=0;i<B;i++)for(int j=i+1;j<B;j++){int c=0;while(c<min(L[i],L[j])&&S[off[i]+c]==S[off[j]+c])c++;cut[j]=max(cut[j],c);}
 double fall[84]={};for(int k=1;k<=N;k++)fall[k]=fall[k-1]+log(N-k+1.0);
 int count=0;
 for(int i=0;i<B;i++)for(int j=i+1;j<B;j++)for(int d=1-L[i];d<L[j];d++){
  int begin=max(cut[i],cut[j]-d),end=min(L[i],L[j]-d);
  for(int s=begin;s+2*minside+1<=end;s++){
   int f[83],fi[83];fill(f,f+N,-1);fill(fi,fi+N,-1);int k0=0;
   for(int e=s+1;e+minside+1<=end;e++){
    int x=S[off[i]+e-1],y=S[off[j]+e-1+d];if((f[x]>=0&&f[x]!=y)||(fi[y]>=0&&fi[y]!=x))break;
    if(f[x]<0)k0++;f[x]=y;fi[y]=x;
    if(e-s<minside)continue;
    for(int gap=1;gap<=maxgap;gap++){
     int b=e+gap;if(b+minside>end)break;
     int g[83],gi[83];fill(g,g+N,-1);fill(gi,gi+N,-1);int k1=0,added=0,common=0,agree=0;
     for(int u=b+1;u<=end;u++){
      int a=S[off[i]+u-1],v=S[off[j]+u-1+d];if((g[a]>=0&&g[a]!=v)||(gi[v]>=0&&gi[v]!=a))break;
      if(g[a]<0){k1++;if(f[a]<0)added++;else{common++;if(f[a]==v)agree++;}}g[a]=v;gi[v]=a;
      if(u-b<minside||agree<minagree)continue;
      bool dom[83]={},tar[83]={};
      for(int z=0;z<N;z++){
       if(f[z]>=0&&((g[z]>=0&&g[z]!=f[z])||(gi[f[z]]>=0&&gi[f[z]]!=z))){dom[z]=true;tar[f[z]]=true;}
       if(g[z]>=0&&((f[z]>=0&&f[z]!=g[z])||(fi[g[z]]>=0&&fi[g[z]]!=z))){dom[z]=true;tar[g[z]]=true;}
      }
      int nd=0,nt=0;for(int z=0;z<N;z++){nd+=dom[z];nt+=tar[z];}
      // Score every endpoint, including an edit whose first contradiction is
      // observed later. No maximal-run shortcut may erase the true boundary.
      double ll=(e-s+u-b-2)*log(N-1.0)+2*log(double(N))-fall[k0]-fall[k1];
      if(count>=cap)return -1;
      out[count++]={i,j,s,e,s+d,u+d,gap,k0,k1,added,common,agree,max(nd,nt),e-s-k0,u-b-k1,ll};
     }
    }
   }
  }
 }
 return count;
}
