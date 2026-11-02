#include <vector>
#include <algorithm>
// Maximal literal runs, nonzero offsets, independently of any cipher/detector.
extern "C" int census781(const int* a,int settle,int* out,int cap){
 const int L[]={98,102,117,101,136,123,118,119,113},O[]={0,98,200,317,418,554,677,795,914};int n=0;
 for(int i=0;i<9;i++)for(int j=i+1;j<9;j++)for(int d=1-L[i];d<L[j];d++){
  if(!d)continue;int lo=std::max(0,-d),hi=std::min(L[i],L[j]-d),start=-1;
  for(int t=lo;t<=hi;t++){bool eq=t<hi&&a[O[i]+t]==a[O[j]+t+d];if(eq&&start<0)start=t;
   if(!eq&&start>=0){if(t-start>=24+settle){if(n==cap)return -1;int q=n++*5;out[q]=i;out[q+1]=j;out[q+2]=d;out[q+3]=start+settle;out[q+4]=t;}start=-1;}
  }
 }return n;
}
