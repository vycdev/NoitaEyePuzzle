#include <algorithm>
#include <numeric>
using namespace std;
extern "C" int odd764(const int* input,int n,const int* deck,const int* X,int M,const int* C,const int* Ps,int A,int N,int mode,int* output){
 int D[83],pos[83],q[3]={-1,-1,-1},prev=-1,Pinv[30][83];copy(deck,deck+N,D);for(int p=0;p<N;p++)pos[D[p]]=p;
 for(int a=0;a<A;a++)for(int p=0;p<N;p++)Pinv[a][Ps[a*N+p]]=p;
 bool physical=mode>=2,dipole=mode%2;
 for(int t=0;t<n;t++){
  int shift=0;for(int a:q)if(a>=0)shift+=a+1;
  int a=input[t];if(physical){a=-1;for(int z=0;z<A;z++)if(pos[input[t]]==X[(z+shift)%M]){a=z;break;}}
  if(a<0||a>=A)return t+1;output[t]=physical?a:D[X[(a+shift)%M]];
  int U[83],next[83],old=q[0];for(int p=0;p<N;p++){int z=dipole&&prev>=0?Pinv[prev][p]:p;z=old>=0?Ps[old*N+z]:z;U[p]=C[z];}
  if(physical){int inv[83];for(int p=0;p<N;p++)inv[U[p]]=p;for(int c=0;c<N;c++)pos[c]=inv[pos[c]];}
  else{for(int p=0;p<N;p++)next[p]=D[U[p]];copy(next,next+N,D);}
  prev=old;q[0]=q[1];q[1]=q[2];q[2]=a;
 }return 0;
}
