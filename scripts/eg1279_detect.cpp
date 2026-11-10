#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <functional>
#include <numeric>
#include <vector>
using namespace std;
struct Hit {int i,j,s,t,u,v,d,n,rich,literal; int f[83];};
static int L[9]={98,102,117,101,136,123,118,119,113};
static int B[9]={0,98,200,317,418,554,677,795,914};
static bool ae(const Hit& h){int a[5][5]={{6,7,67,70,34},{7,8,33,32,33},{7,8,67,65,33},{1,2,28,33,28},{6,8,67,68,30}};for(auto& z:a)if(h.i==z[0]&&h.j==z[1]&&h.s==z[2]&&h.u==z[3]&&h.n==z[4])return true;return false;}
extern "C" int discover(const int* S,Hit* out,int cap){
 int cut[9]={};for(int j=1;j<9;j++)for(int i=0;i<j;i++){int c=0;while(c<min(L[i],L[j])&&S[B[i]+c]==S[B[j]+c])c++;cut[j]=max(cut[j],c);}
 int count=0;
 for(int i=0;i<9;i++)for(int j=i+1;j<9;j++)for(int d=1-L[i];d<L[j];d++){
  int begin=max(cut[i],cut[j]-d),end=min(L[i],L[j]-d);
  for(int s=begin;s+24<=end;s++){
   Hit h{};fill(h.f,h.f+83,-1);int inv[83];fill(inv,inv+83,-1);int t=s,distinct=0,lit=0;
   for(;t<end;t++){int x=S[B[i]+t],y=S[B[j]+t+d];if((h.f[x]>=0&&h.f[x]!=y)||(inv[y]>=0&&inv[y]!=x))break;if(h.f[x]<0){distinct++;h.f[x]=y;inv[y]=x;}lit+=x==y;}
   int n=t-s;if(n<24||n-distinct<3||4*lit>n)continue;
   if(s>begin){int x=S[B[i]+s-1],y=S[B[j]+s-1+d];if((h.f[x]<0||h.f[x]==y)&&(inv[y]<0||inv[y]==x))continue;}
   h.i=i;h.j=j;h.s=s;h.t=t;h.u=s+d;h.v=t+d;h.d=d;h.n=n;h.rich=n-distinct;h.literal=lit;
   if(count>=cap)return -1;out[count++]=h;
  }
 }
 return count;
}
