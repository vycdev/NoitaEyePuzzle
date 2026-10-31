#include <algorithm>
#include <array>
#include <vector>
using namespace std;
// A run preserves equality patterns iff the previous-occurrence distances of
// the two symbol sequences agree, with previous occurrences outside the run ignored.
extern "C" int pattern778(const int*flat,int*out){
 int len[9]={98,102,117,101,136,123,118,119,113},off[9]={0,98,200,317,418,554,677,795,914};
 int cut[9]={},count=0;
 for(int j=0;j<9;j++)for(int i=0;i<j;i++){
  int k=0;while(k<min(len[i],len[j])&&flat[off[i]+k]==flat[off[j]+k])k++;cut[j]=max(cut[j],k);
 }
 for(int i=0;i<9;i++)for(int j=i+1;j<9;j++)for(int d=1-len[i];d<len[j];d++){
  int lo=max(cut[i],cut[j]-d),hi=min(len[i],len[j]-d);
  for(int start=lo;start+24<=hi;start++){
   array<int,83> prevx,prevy;prevx.fill(-1);prevy.fill(-1);int end=start,distinct=0,literal=0;
   for(;end<hi;end++){
    int x=flat[off[i]+end],y=flat[off[j]+end+d];
    if(prevx[x]!=prevy[y])break;
    distinct+=prevx[x]<0;prevx[x]=prevy[y]=end;literal+=x==y;
   }
   if(end-start<24||end-start-distinct<3||literal*4>end-start)continue;
   if(start>lo){
    int x=flat[off[i]+start-1],y=flat[off[j]+start-1+d];bool compatible=true;
    for(int t=start;t<end;t++)if((flat[off[i]+t]==x)!=(flat[off[j]+t+d]==y)){compatible=false;break;}
    if(compatible)continue;
   }
   if(count==4096)return -1;
   int row[6]={i,j,d,start,end,distinct};copy(row,row+6,out+6*count++);
  }
 }
 return count;
}
