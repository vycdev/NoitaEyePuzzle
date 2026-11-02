#include <algorithm>
#include <vector>
#include <cstring>
extern "C" int detect(const int* ct,int* out){
 const int L[9]={98,102,117,101,136,123,118,119,113},CUT[9]={0,24,24,2,5,5,9,20,20};int off[9]={0};for(int i=1;i<9;i++)off[i]=off[i-1]+L[i-1];int n=0;
 for(int i=0;i<9;i++)for(int j=i+1;j<9;j++)for(int delta=-L[i]+1;delta<L[j];delta++){
 int lo=std::max({CUT[i],CUT[j]-delta,0,-delta}),hi=std::min(L[i],L[j]-delta);if(hi-lo<24)continue;
 int ab[83],ba[83],count[83]={0};std::fill(ab,ab+83,-1);std::fill(ba,ba+83,-1);int left=lo;
 auto emit=[&](int s,int t){if(t-s<24)return;int seen[83]={0},unique=0,literal=0;for(int z=s;z<t;z++){int a=ct[off[i]+z],b=ct[off[j]+z+delta];if(!seen[a]++)unique++;literal+=a==b;}if(t-s-unique<3||4*literal>t-s)return;int v[5]={i,j,delta,s,t};if(out)std::copy(v,v+5,out+5*n);n++;};
 for(int t=lo;t<hi;t++){
 int a=ct[off[i]+t],b=ct[off[j]+t+delta];bool clash=(ab[a]>=0&&ab[a]!=b)||(ba[b]>=0&&ba[b]!=a);
 if(clash){emit(left,t);while((ab[a]>=0&&ab[a]!=b)||(ba[b]>=0&&ba[b]!=a)){int x=ct[off[i]+left],y=ct[off[j]+left+delta];if(!--count[x]){ab[x]=-1;ba[y]=-1;}left++;}}
 ab[a]=b;ba[b]=a;count[a]++;
 }emit(left,hi);
 }return n;
}
