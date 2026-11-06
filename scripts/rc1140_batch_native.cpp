// Batched affine-name puzzle census and independent ordered-card certificates.
#include "rc1140_batch_base.cpp"
#include <chrono>
#include <functional>
using Clock=chrono::steady_clock;
extern "C" int cy_batch(int family,int n,int A,const int*p,const int*bank,const int*lens,int nb,const int*charts,int sw,const int*ct,double cap,int*out,int*info){
 auto start=Clock::now();int tested=0,count=0;vector<int>text(accumulate(lens,lens+nb,0));
 for(int u=1;u<n;u++)if(gcd(u,n)==1)for(int v=0;v<n;v++){
  if((tested&127)==0&&chrono::duration<double>(Clock::now()-start).count()>cap){info[0]=tested;info[1]=count;return -1;}
  tested++;if(cy_decode(family,n,A,p,bank,lens,nb,charts,sw,u,v,ct,text.data())<0){out[2*count]=u;out[2*count+1]=v;count++;}
 }
 info[0]=tested;info[1]=count;return 0;
}
// A separate original-card-location push simulation, not the consumer's deck
// pull or its precomputed parity trie. Allmissingcells branch over both legal
// source-action classes. Arbitrary observed ordered cells share a single path.
extern "C" int cy_partial(int family,int n,int A,const int*p,const int*bank,const int*ct,int H,double cap,int*out,int64_t*info){
 auto start=Clock::now();array<array<int,83>,2>ip{};vector<int>letter(n,-1);for(int a=0;a<A;a++)letter[bank[a]]=a;
 for(int c=0;c<2;c++)for(int x=0;x<n;x++)ip[c][p[c*n+x]]=x;
 int64_t nodes=0;int tested=0;bool capped=false;vector<int>word(H),witness;vector<int>x(H);
 function<bool(int,const array<int,83>&,int)>dfs=[&](int t,const array<int,83>&pos,int q){
  nodes++;if((nodes&4095)==0&&chrono::duration<double>(Clock::now()-start).count()>cap){capped=true;return false;}
  if(t==H){witness=word;return true;}
  int a=-1;
  if(x[t]>=0){int site=family?pos[x[t]]:(x[t]-q+n)%n;a=letter[site];if(a<0)return false;}
  for(int c=0;c<(a<0?min(2,A):1);c++){
   int chosen=a<0?c:a;word[t]=chosen;array<int,83>next=pos;int nextq=q;
   if(family)for(int card=0;card<n;card++)next[card]=ip[chosen%2][pos[card]];else nextq=p[(chosen%2)*n+q];
   if(dfs(t+1,next,nextq))return true;if(capped)return false;
  }
  return false;
 };
 for(int u=1;u<n;u++)if(gcd(u,n)==1){int ui=1;while(ui*u%n!=1)ui++;
  for(int v=0;v<n;v++){
   tested++;for(int t=0;t<H;t++)x[t]=ct[t]<0?-1:ui*((ct[t]-v+n)%n)%n;array<int,83>pos{};iota(pos.begin(),pos.begin()+n,0);
   if(dfs(0,pos,0)){out[0]=u;out[1]=v;copy(witness.begin(),witness.end(),out+2);info[0]=nodes;info[1]=tested;return 1;}
   if(capped){info[0]=nodes;info[1]=tested;return -1;}
  }
 }
 info[0]=nodes;info[1]=tested;return 0;
}
