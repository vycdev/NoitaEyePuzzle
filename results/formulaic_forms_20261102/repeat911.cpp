#include <algorithm>
using namespace std;
// Report-only maximal shifted literal runs, including the true longest <24.
extern "C" void repeat911(const int*a,const int*l,int*out){
 int off[10]={};for(int i=0;i<9;i++)off[i+1]=off[i]+l[i];fill(out,out+138,0);
 for(int i=0;i<9;i++)for(int j=i+1;j<9;j++)for(int d=1-l[i];d<l[j];d++){
  if(!d)continue;int k=max(0,-d),end=min(l[i],l[j]-d);
  while(k<end){if(a[off[i]+k]!=a[off[j]+k+d]){k++;continue;}int begin=k;while(k<end&&a[off[i]+k]==a[off[j]+k+d])k++;
   int n=k-begin;out[137]=max(out[137],n);if(n>=24)out[n]++;
  }
 }
}
