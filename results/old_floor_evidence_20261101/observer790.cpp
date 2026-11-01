// Independently authored sliding-interval observer, from the detector's words.
#include <algorithm>
#include <array>
#include <vector>
using namespace std;
struct Hit790 {int i,j,s,t,u,v,d,n,rich,literal;int f[83];};
extern "C" int observe790(const int* input,Hit790* out,int cap){
 const int lens[]={98,102,117,101,136,123,118,119,113};
 const int off[]={0,98,200,317,418,554,677,795,914};int cut[9]={},count=0;
 for(int j=1;j<9;j++)for(int i=0;i<j;i++){
  int p=0;while(p<min(lens[i],lens[j])&&input[off[i]+p]==input[off[j]+p])p++;
  cut[j]=max(cut[j],p);
 }
 for(int i=0;i<9;i++)for(int j=i+1;j<9;j++)for(int d=1-lens[i];d<lens[j];d++){
  int first=max(cut[i],cut[j]-d),last=min(lens[i],lens[j]-d),left=first;
  int f[83],inv[83],occ[83]={};fill(f,f+83,-1);fill(inv,inv+83,-1);int distinct=0,literal=0;
  auto emit=[&](int right){int len=right-left;if(len<24||len-distinct<3||literal*4>len)return true;
   if(count==cap)return false;Hit790 h{i,j,left,right,left+d,right+d,d,len,len-distinct,literal,{}};
   copy(f,f+83,h.f);out[count++]=h;return true;};
  for(int r=first;r<last;r++){
   int x=input[off[i]+r],y=input[off[j]+r+d];
   auto conflict=[&](){return(f[x]>=0&&f[x]!=y)||(inv[y]>=0&&inv[y]!=x);};
   if(conflict()){
    if(!emit(r))return -1;
    do{int a=input[off[i]+left],b=input[off[j]+left+d];literal-=a==b;
     if(--occ[a]==0){f[a]=-1;inv[b]=-1;distinct--;}left++;
    }while(conflict());
   }
   if(!occ[x]){f[x]=y;inv[y]=x;distinct++;}occ[x]++;literal+=x==y;
  }
  if(!emit(last))return -1;
 }
 return count;
}
