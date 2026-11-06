// One-thread exact first-two-body plaintext-primer puzzle adapter.
#include <array>
#include <bitset>
#include <algorithm>
using namespace std;
static int mod(int x,int n){x%=n;return x<0?x+n:x;}
extern "C" int ck_pt_death(int n,int A,int P,int kind,int sw,const int*bank,const int*ph0,const int*ph1,const int*inv1,const int*raw,int l0,int l1){
 array<bitset<83>,64>initial;array<array<int,83>,64>sum{};array<int,83>index;index.fill(-1);for(int a=0;a<A;a++)index[bank[a]]=a;
 for(int p=0;p<P;p++)for(int k=0;k<n;k++)initial[p].set(k);
 for(int t=0;t<l0;t++){
  int p=ph0[t];for(int k=0;k<n;k++){
   int a=index[mod(raw[t]-k,n)];if(a<0)initial[p].reset(k);
   else if(kind==2||(kind==0&&t==l0-1)||(kind==1&&t>=max(0,l0-4)))sum[p][k]=mod(sum[p][k]+a,n);
  }if(initial[p].none())return t+1;
 }
 auto residue=[&](const array<bitset<83>,64>&D,int target){
  bitset<83>mask;for(int i=0;i<n;i++)mask.set(i);bitset<83>r;r.set(0);
  for(int p=0;p<P;p++){
   bitset<83>vals;for(int k=0;k<n;k++)if(D[p][k])vals.set(sum[p][k]);if(vals.none())return false;
   bitset<83>next;
   for(int v=0;v<n;v++)if(vals[v])next|=((r<<v)|(r>>(n-v)))&mask;
   r=next;if(r==mask)return true;
  }return bool(r[target]);
 };
 int longest=-1;bool survivor=false;
 for(int q=0;q<(kind==0?A:n);q++){
  auto D=initial;if(!residue(D,q))continue;int t=0;
  for(;t<l1;t++){
   int face=mod(raw[l0+t]-q,n),z=t<sw?face:inv1[face],p=ph1[t];bitset<83>allow;
   for(int a=0;a<A;a++)allow.set(mod(z-bank[a],n));D[p]&=allow;
   if(D[p].none()||!residue(D,q))break;
  }
  longest=max(longest,t);if(t==l1)survivor=true;
 }
 if(survivor)return 0;return l0+longest+1;
}
