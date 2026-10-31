#include <algorithm>
#include <cstdio>
using namespace std;
struct H782 {int i,j,s,t,u,v,d,n,rich,literal;int f[83];};
static const int lengths[9]={98,102,117,101,136,123,118,119,113};
static const int starts[9]={0,98,200,317,418,554,677,795,914};
extern "C" int physical782(const int* deck,const int* reads,const int* actions,const int* shuffle,int A,int delay,int rail,const int* pt,const int* ct,int n){
 int location[83],inverses[31][83],history[16];fill(history,history+16,-1);
 for(int card=0;card<83;card++)location[deck[card]]=card;
 for(int a=0;a<=A;a++)for(int x=0;x<83;x++)inverses[a][a==A?shuffle[x]:actions[83*a+x]]=x;
 for(int t=0;t<n;t++){
  int offset=0;for(int j=0;j<delay;j++)if(history[j]>=0)offset+=history[j]+1;
  int decoded=-1,emitted=-1;
  for(int a=0;a<A;a++){
   int site=rail==1?2*((a+offset)%41):reads[rail==2?(a+offset)%A:a];
   if(site==location[ct[t]]){if(decoded>=0)return-1;decoded=a;}
   if(a==pt[t])for(int c=0;c<83;c++)if(location[c]==site){if(emitted>=0)return-2;emitted=c;}
  }
  if(decoded!=pt[t]||emitted!=ct[t])return t+1;
  int applied=delay?history[0]:decoded;if(applied<0)applied=A;
  for(int c=0;c<83;c++)location[c]=inverses[applied][location[c]];
  if(delay){for(int j=0;j<delay-1;j++)history[j]=history[j+1];history[delay-1]=decoded;}
 }
 return 0;
}
extern "C" int discover782(const int* data,H782* output,int cap){
 // Independent two-pointer window. Pair counts maintain a bijection while the
 // right endpoint advances monotonically; the production detector rebuilds
 // each candidate's map from scratch.
 int cuts[9]={};
 for(int j=1;j<9;j++)for(int i=0;i<j;i++){int t=0;while(t<min(lengths[i],lengths[j])&&data[starts[i]+t]==data[starts[j]+t])t++;cuts[j]=max(cuts[j],t);}
 int nh=0;
 for(int i=0;i<9;i++)for(int j=i+1;j<9;j++)for(int d=1-lengths[i];d<lengths[j];d++){
  int begin=max(cuts[i],cuts[j]-d),bound=min(lengths[i],lengths[j]-d),right=begin;
  int f[83],inv[83],count[83]={};fill(f,f+83,-1);fill(inv,inv+83,-1);int distinct=0,literals=0;
  for(int left=begin;left+24<=bound;left++){
   while(right<bound){int x=data[starts[i]+right],y=data[starts[j]+right+d];if((f[x]>=0&&f[x]!=y)||(inv[y]>=0&&inv[y]!=x))break;if(!count[x]){distinct++;f[x]=y;inv[y]=x;}count[x]++;literals+=x==y;right++;}
   int n=right-left;bool previous=false;
   if(left>begin){int x=data[starts[i]+left-1],y=data[starts[j]+left-1+d];previous=(f[x]<0||f[x]==y)&&(inv[y]<0||inv[y]==x);}
   if(n>=24&&n-distinct>=3&&4*literals<=n&&!previous){
    if(nh>=cap)return-1;H782 h{};h.i=i;h.j=j;h.s=left;h.t=right;h.u=left+d;h.v=right+d;h.d=d;h.n=n;h.rich=n-distinct;h.literal=literals;copy(f,f+83,h.f);output[nh++]=h;
   }
   int x=data[starts[i]+left],y=data[starts[j]+left+d];literals-=x==y;
   if(--count[x]==0){distinct--;f[x]=-1;inv[y]=-1;}
  }
 }
 return nh;
}
