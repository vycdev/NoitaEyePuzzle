#include <algorithm>
#include <numeric>
using namespace std;
// All readers stay in X; every right action maps X into its complement.
extern "C" int machine769(const int* input,int n,const int* deck,const int* actions,const int* common,int A,int N,int law,int physical,int* output){
 int D[83],loc[83],q[3]={-1,-1,-1},M=N/2;copy(deck,deck+N,D);for(int p=0;p<N;p++)loc[D[p]]=p;
 for(int t=0;t<n;t++){
  int shift=0,perm[41];iota(perm,perm+M,0);bool repeated=false;
  for(int j=0;j<3;j++)for(int k=j+1;k<3;k++)if(q[j]>=0&&q[j]==q[k])repeated=true;
  if(law==0&&repeated)for(int x:q)if(x>=0)shift+=x+1;
  if(law==1){for(int a=0;a<A;a++){int count=0;for(int x:q)count+=x==a;if(count>=2)swap(perm[a%M],perm[(a+1)%M]);}}
  if(law==2)for(int j=1;j<3;j++)if(q[j]>=0)shift+=q[j]+1;
  int sites[30];for(int a=0;a<A;a++)sites[a]=2*((perm[a]+shift)%M);
  int a=input[t];if(physical){a=-1;for(int b=0;b<A;b++)if(loc[input[t]]==sites[b]){a=b;break;}}
  if(a<0||a>=A)return t+1;output[t]=physical?a:D[sites[a]];
  int selected=(law==0&&repeated)?q[0]:a;const int* U=selected>=0?actions+N*selected:common;
  if(physical){int inv[83];for(int p=0;p<N;p++)inv[U[p]]=p;for(int c=0;c<N;c++)loc[c]=inv[loc[c]];}
  else{int next[83];for(int p=0;p<N;p++)next[p]=D[U[p]];copy(next,next+N,D);}
  q[0]=q[1];q[1]=q[2];q[2]=a;
 }return 0;
}
