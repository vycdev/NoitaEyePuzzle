#include <algorithm>
#include <array>
#include <vector>
using namespace std;
struct H {int i,j,s,t,u,v,d,n,rich,literal;int f[83];};
// Task-local generalized two-body sliding observer, following observer790 words.
extern "C" int scan792(const int* A,int na,const int* B,int nb,int minimum,int repeats,H*out,int cap){
 int cut=0;while(cut<min(na,nb)&&A[cut]==B[cut])cut++;int count=0;
 for(int d=1-na;d<nb;d++){
  int begin=max(0,cut-d),end=min(na,nb-d),left=begin;
  array<int,83>f,inv,occ{};f.fill(-1);inv.fill(-1);int distinct=0,lit=0;
  auto emit=[&](int right){int n=right-left;if(n<minimum||n-distinct<repeats||4*lit>n)return true;if(count>=cap)return false;H h{0,1,left,right,left+d,right+d,d,n,n-distinct,lit,{}};copy(f.begin(),f.end(),h.f);out[count++]=h;return true;};
  for(int r=begin;r<end;r++){
   int x=A[r],y=B[r+d];auto conflict=[&](){return(f[x]>=0&&f[x]!=y)||(inv[y]>=0&&inv[y]!=x);};
   if(conflict()){
    if(!emit(r))return -1;
    do{int a=A[left],b=B[left+d];lit-=a==b;if(--occ[a]==0){f[a]=-1;inv[b]=-1;distinct--;}left++;}while(conflict());
   }
   if(!occ[x]){f[x]=y;inv[y]=x;distinct++;}occ[x]++;lit+=x==y;
  }
  if(!emit(end))return -1;
 }
 return count;
}
