// Exact pinned1054metrics; no approximate thresholds and one thread.
// Independent copy-pattern detector and partial-word certificates for the puzzle.
#include <algorithm>
#include <array>
#include <functional>
#include <vector>
using namespace std;
extern "C" int detect1065(const int* input,const int* lengths,int* records,int* tables,int cap){
 int offset[9]={0},prefix[9]={0};for(int i=1;i<9;i++)offset[i]=offset[i-1]+lengths[i-1];
 for(int b=0;b<9;b++)for(int a=0;a<b;a++){
  int n=0;while(n<min(lengths[a],lengths[b])&&input[offset[a]+n]==input[offset[b]+n])++n;prefix[b]=max(prefix[b],n);
 }
 int count=0;
 for(int a=0;a<9;a++)for(int b=a+1;b<9;b++)for(int delta=1-lengths[a];delta<lengths[b];delta++){
  int lo=max(prefix[a],prefix[b]-delta),hi=min(lengths[a],lengths[b]-delta);
  for(int start=lo;start+24<=hi;start++){
   array<int,83> f,rev;f.fill(-1);rev.fill(-1);int end=start,unique=0,literal=0;
   while(end<hi){int x=input[offset[a]+end],y=input[offset[b]+end+delta];if((f[x]!=-1&&f[x]!=y)||(rev[y]!=-1&&rev[y]!=x))break;
    if(f[x]==-1)++unique;f[x]=y;rev[y]=x;literal+=x==y;++end;
   }
   int width=end-start;if(width<24||width-unique<3||4*literal>width)continue;
   if(start>lo){int x=input[offset[a]+start-1],y=input[offset[b]+start-1+delta];if((f[x]==-1||f[x]==y)&&(rev[y]==-1||rev[y]==x))continue;}
   if(count>=cap)return -1;
   int r[]={a,b,start,end,start+delta,end+delta,delta,width,width-unique,literal};copy(r,r+10,records+10*count);copy(f.begin(),f.end(),tables+83*count);++count;
  }
 }
 return count;
}
