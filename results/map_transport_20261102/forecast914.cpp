#include <algorithm>
extern "C" int runs914(const int*a,int minimum,int*out,int cap){
 const int L[]={98,102,117,101,136,123,118,119,113},O[]={0,98,200,317,418,554,677,795,914};int n=0;
 for(int i=0;i<9;i++)for(int j=i+1;j<9;j++)for(int d=1-L[i];d<L[j];d++){
  int t=std::max(0,-d),end=std::min(L[i],L[j]-d);
  while(t<end){if(a[O[i]+t]!=a[O[j]+t+d]){t++;continue;}int s=t;while(t<end&&a[O[i]+t]==a[O[j]+t+d])t++;
   if(t-s>=minimum){if(n==cap)return -1;int*q=out+5*n++;q[0]=i;q[1]=j;q[2]=s;q[3]=t;q[4]=d;}}
 }return n;
}
