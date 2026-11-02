#include <algorithm>
using namespace std;
extern "C" int windows901(const int* a,const int* len,int* out,int cap){
 int off[10]={};for(int i=0;i<9;i++)off[i+1]=off[i]+len[i];int count=0;
 for(int i=0;i<9;i++)for(int j=i+1;j<9;j++)for(int delta=1-len[i];delta<len[j];delta++){
  if(delta==0)continue;int end=min(len[i],len[j]-delta),p=max(0,-delta);
  while(p<end){if(a[off[i]+p]!=a[off[j]+p+delta]){p++;continue;}int first=p;
   while(p<end&&a[off[i]+p]==a[off[j]+p+delta])p++;
   if(p-first>=24){if(count==cap)return -1;int *o=out+5*count++;o[0]=i;o[1]=j;o[2]=first;o[3]=first+delta;o[4]=p-first;}
  }
 }
 return count;
}
