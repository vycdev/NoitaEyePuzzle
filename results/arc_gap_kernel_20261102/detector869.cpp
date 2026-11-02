#include <algorithm>
#include <array>
#include <vector>
#include <cstring>
using namespace std;
struct Hit { int i,j,s,t,u,v,d,n,rich,literal;int f[83];};
// Every inclusion-maximal bijective alignment; no borrowed detector code.
extern "C" int discover784(const int* input,Hit* out,int cap){
 const int L[]={98,102,117,101,136,123,118,119,113};
 const int O[]={0,98,200,317,418,554,677,795,914};
 int n=0;int cut[9]={};
 for(int j=1;j<9;j++)for(int i=0;i<j;i++){
  int f=0;while(f<min(L[i],L[j])&&input[O[i]+f]==input[O[j]+f])f++;cut[j]=max(cut[j],f);
 }
 for(int i=0;i<9;i++)for(int j=i+1;j<9;j++)for(int d=1-L[i];d<L[j];d++){
  int first=max(cut[i],cut[j]-d),last=min(L[i],L[j]-d),previousEnd=-1;
  for(int a=first;a<last;a++){
   int f[83],inv[83];fill(f,f+83,-1);fill(inv,inv+83,-1);int b=a,rich=0,literal=0;
   for(;b<last;b++){
    int x=input[O[i]+b],y=input[O[j]+b+d];
    if((f[x]>=0&&f[x]!=y)||(inv[y]>=0&&inv[y]!=x))break;
    if(f[x]<0)rich++;f[x]=y;inv[y]=x;literal+=x==y;
   }
   if(b<=previousEnd)continue;previousEnd=b;
   if(b-a<24||b-a-rich<3||4*literal>b-a)continue;
   if(n>=cap)return -1;Hit h{i,j,a,b,a+d,b+d,d,b-a,b-a-rich,literal,{}};copy(f,f+83,h.f);out[n++]=h;
  }
 }
 sort(out,out+n,[](const Hit&a,const Hit&b){return array<int,5>{a.i,a.j,a.s,a.u,a.t}<array<int,5>{b.i,b.j,b.s,b.u,b.t};});
 return n;
}
