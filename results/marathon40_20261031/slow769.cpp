#include <algorithm>
#include <array>
#include <set>
#include <tuple>
#include <vector>
using namespace std;
static int L[9]={98,102,117,101,136,123,118,119,113},B[9]={0,98,200,317,418,554,677,795,914};
// Independent seed-and-bidirectional-extension detector; no core751 calls.
extern "C" int slow769(const int* S,int* output,int capacity){
 int cut[9]={};for(int j=1;j<9;j++)for(int i=0;i<j;i++){int k=0;while(k<min(L[i],L[j])&&S[B[i]+k]==S[B[j]+k])k++;cut[j]=max(cut[j],k);}
 set<array<int,6>> hits;
 for(int i=0;i<9;i++)for(int j=i+1;j<9;j++)for(int delta=1-L[i];delta<L[j];delta++){
  int first=max(cut[i],cut[j]-delta),last=min(L[i],L[j]-delta);
  for(int seed=first;seed+24<=last;seed++){
   int forward[83],reverse[83];fill(forward,forward+83,-1);fill(reverse,reverse+83,-1);
   auto insert=[&](int t){int x=S[B[i]+t],y=S[B[j]+t+delta];if((forward[x]!=-1&&forward[x]!=y)||(reverse[y]!=-1&&reverse[y]!=x))return false;forward[x]=y;reverse[y]=x;return true;};
   bool okay=true;for(int p=seed;p<seed+24;p++)if(!insert(p)){okay=false;break;}if(!okay)continue;
   int lo=seed,hi=seed+24;while(hi<last&&insert(hi))hi++;while(lo>first&&insert(lo-1))lo--;
   int unique=0,literal=0;bool seen[83]={};for(int t=lo;t<hi;t++){int x=S[B[i]+t];if(!seen[x]){seen[x]=true;unique++;}literal+=x==S[B[j]+t+delta];}
   if(hi-lo-unique>=3&&4*literal<=hi-lo)hits.insert({i,j,lo,hi,lo+delta,hi+delta});
  }
 }
 if((int)hits.size()>capacity)return -1;int n=0;for(auto h:hits){for(int k=0;k<6;k++)output[6*n+k]=h[k];n++;}return n;
}
