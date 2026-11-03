// Diagnostic only: complete unchanged M62 K1/K2/R1/R2 domain, independent bodies.
#include <algorithm>
#include <cstdint>
using namespace std;
extern "C" int depth966(const int*ct,const int*P,const int*I,int*depth,uint64_t*st){
 const int L[9]={98,102,117,101,136,123,118,119,113};int off[9]={};
 for(int b=1;b<9;b++)off[b]=off[b-1]+L[b-1];fill(depth,depth+9,0);fill(st,st+3,0);st[0]=729*83;
 for(int kw=0;kw<729;kw++)for(int q=0;q<83;q++){
  st[1]++;bool joint=true;
  for(int b=0;b<9;b++){
   int prev=q,t=0;
   while(t<L[b]){int x=P[kw*83+ct[off[b]+t]],delta=(x-prev+83)%83;if(I[kw*83+delta]<0)break;prev=x;t++;}
   depth[b]=max(depth[b],t);joint&=t==L[b];
  }
  if(joint)st[2]++;
 }
 return 0;
}
