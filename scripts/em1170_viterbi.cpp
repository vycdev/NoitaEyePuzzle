// Single-thread max-product counterpart of the cyclic HMM factorization.
#include <vector>
#include <algorithm>
#include <cmath>
extern "C" void em_viterbi(int T,const int *ct,const double *q,const double *E,const double *lm,const double *pi,const int *crib,int *out){
 const int A=27,N=83,S=A*N;const double neg=-1e100;
 std::vector<double> v(S,neg),nv(S),cv(S);std::vector<int> origin(S),bp(T*S,-1);
 for(int a=0;a<A;a++)if(crib[0]<0||crib[0]==a)v[a*N+a]=pi[a]+E[a*N+ct[0]];
 for(int t=1;t<T;t++){
  for(int a=0;a<A;a++)for(int z=0;z<N;z++){
   double best=neg;int at=0;
   for(int r=1;r<=56;r++){int x=(z-r+N)%N;double s=v[a*N+x]+q[a*56+r-1];if(s>best){best=s;at=a*N+x;}}
   cv[a*N+z]=best;origin[a*N+z]=at;
  }
  for(int b=0;b<A;b++)for(int y=0;y<N;y++){
   double best=neg;int at=0;int z=(y-b+N)%N;
   if(crib[t]<0||crib[t]==b)for(int a=0;a<A;a++){double s=cv[a*N+z]+lm[a*A+b];if(s>best){best=s;at=origin[a*N+z];}}
   nv[b*N+y]=best+E[y*N+ct[t]];bp[t*S+b*N+y]=at;
  }
  v.swap(nv);
 }
 int at=std::max_element(v.begin(),v.end())-v.begin();
 for(int t=T-1;t>=0;t--){out[t]=at/N;if(t)at=bp[t*S+at];}
}
