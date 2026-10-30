// Synthetic-only bijective-window discovery. Caller supplies nine token arrays.
#include <algorithm>
#include <array>
#include <cstdint>
#include <vector>
extern "C" {
struct Passage {int i,j,start,end,other_start,other_end,distinct,equal;};
int discover(const int *data,const int *len,Passage *out,int capacity) {
 int base[10]={0};for(int i=0;i<9;i++)base[i+1]=base[i]+len[i];
 int cut[9]={0};for(int i=0;i<9;i++)for(int j=0;j<i;j++){int t=0;while(t<len[i]&&t<len[j]&&data[base[i]+t]==data[base[j]+t])++t;cut[i]=std::max(cut[i],t);}
 int count=0;
 for(int i=0;i<9;i++)for(int j=i+1;j<9;j++)for(int delta=1-len[i];delta<len[j];delta++){
  int begin=std::max({cut[i],cut[j]-delta,0,-delta}),end=std::min(len[i],len[j]-delta);
  if(end-begin<24)continue;
  int ab[83],ba[83],multiplicity[83]={0};std::fill(ab,ab+83,-1);std::fill(ba,ba+83,-1);
  int right=begin,previous=-1,kinds=0,equal=0;
  for(int left=begin;left<end;left++){
   while(right<end){int x=data[base[i]+right],y=data[base[j]+right+delta];if((ab[x]>=0&&ab[x]!=y)||(ba[y]>=0&&ba[y]!=x))break;
    if(!multiplicity[x]){ab[x]=y;ba[y]=x;kinds++;}multiplicity[x]++;equal+=x==y;right++;
   }
   int size=right-left;
   if(right!=previous&&size>=24&&equal*4<=size&&size-kinds>=3){
    if(count>=capacity)return -1;
    out[count++]={i,j,left,right,left+delta,right+delta,kinds,equal};
   }
   previous=right;
   int x=data[base[i]+left],y=data[base[j]+left+delta];
   if(--multiplicity[x]==0){ab[x]=-1;ba[y]=-1;kinds--;}equal-=x==y;
  }
 }
 return count;
}
}
