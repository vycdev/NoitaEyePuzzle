#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <numeric>
#include <random>
#include <vector>
#include <cassert>
using namespace std;
using S=int16_t;
using Cell=array<double,4>;
constexpr int K=83,W=136;
struct Words{
 vector<Cell> f;
 int stride[4],n,root;
 double r,start;
 Words(const int *tot,int length,const int *link,double ratio):n(length),r(ratio){
  int size=1;
  for(int j=0;j<4;j++){stride[j]=size; size*=tot[j]+1;}
  root=size-1;
  f.resize(size);
  f[0]={1,1,1,1};
  int l=0;
  for(int a=0;a<=tot[3];a++)for(int b=0;b<=tot[2];b++)
   for(int c=0;c<=tot[1];c++)for(int d=0;d<=tot[0];d++,l++){
    if(!l)continue;
    int pos=n-a-b-c-d;
    double x=d?f[l-1][0]:0,y=c?f[l-stride[1]][1]:0,
           z=b?f[l-stride[2]][2]:0,w=a?f[l-stride[3]][3]:0;
    double sum=x+y+z+w;
    double bonus=link[pos]?r-1:0;
    f[l]={sum+bonus*x,sum+bonus*y,sum+bonus*z,sum+bonus*w};
    if(!pos)start=sum;
   }
 }
 int choose(int state,int prev,bool link,const int *left,double u)const{
  double cut=u*f[state][prev];
  int last=-1;
  for(int j=0;j<4;j++)if(left[j]){
   last=j;
   cut-=f[state-stride[j]][j]*(link && j==prev?r:1);
   if(cut<=0)return j;
  }
  return last;
 }
};
extern "C" double tiny(int n,const int *tot,const int *link,double r,const int *seq){
 Words w(tot,n,link,r);
 int left[4];copy_n(tot,4,left);
 int a=w.root,prev=0;
 double p=1;
 for(int k=0;k<n;k++){
  int j=seq[k];
  assert(left[j]-- >0);
  int b=a-w.stride[j];
  p*=w.f[b][j]*(link[k] && prev==j?r:1)/w.f[a][prev];
  a=b;prev=j;
 }
 return p;
}
extern "C" int tilt(int num,double ratio,const S *orig,const S *mask,const uint64_t *seed,
                     S *z,S *labels,int *attempts){
 for(int i=0;i<num;i++,z+=9*W,labels+=K){
  mt19937_64 g(seed[i]);
  for(int k=0;k<K;k++)labels[k]=k/21;
  shuffle(labels,labels+K,g);
  for(int j=0;j<9;j++){
   int pos[W],link[W],tot[4]={},n=0;
   S bank[4][W];
   S *v=z+j*W;
   copy_n(orig+j*W,W,v);
   for(int t=0;t<W;t++)if(mask[j*W+t]){
    int h=labels[v[t]];
    bank[h][tot[h]++]=v[t];
    pos[n]=t;link[n]=n && pos[n-1]+1==t;n++;
   }
   Words w(tot,n,link,ratio);
   int rounds=0;
   while(true){
    if(++rounds>100000)return i*9+j;
    for(int h=0;h<4;h++)shuffle(bank[h],bank[h]+tot[h],g);
    int left[4];copy_n(tot,4,left);
    int a=w.root,prev=0;
    bool ok=true;
    for(int k=0;k<n;k++){
     int h=w.choose(a,prev,link[k],left,(g()>>11)*0x1.0p-53);
     int t=pos[k];
     v[t]=bank[h][--left[h]];
     if((t && v[t-1]==v[t]) || (t+1<W && !mask[j*W+t+1] && v[t]==v[t+1])){
      ok=false;break;
     }
     prev=h;a-=w.stride[h];
    }
    if(ok)break;
   }
   *attempts++=rounds;
  }
 }
 return -1;
}
