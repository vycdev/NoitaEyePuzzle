// Separately written diagonal scanner: no gram table or production counter.
#include <algorithm>
extern "C" int recount892(const int* chars,const int* len,const int* forks,
                           int original_domain,int* out,int capacity){
 int off[9]={};for(int b=1;b<9;b++)off[b]=off[b-1]+len[b-1];int count=0;
 for(int a=0;a<8;a++)for(int b=a+1;b<9;b++){
  const int cut=original_domain?0:forks[a*9+b];
  for(int delta=1-len[a];delta<len[b];delta++){
   if(original_domain&&delta==0)continue;
   const int begin=std::max(cut,cut-delta),end=std::min(len[a],len[b]-delta);
   int start=-1;
   for(int p=begin;p<=end;p++){
    const bool equal=p<end&&chars[off[a]+p]==chars[off[b]+p+delta];
    if(equal&&start<0)start=p;
    if(!equal&&start>=0){
     if(p-start>=24){
      if(count>=capacity)return -1;
      int* row=out+5*count++;row[0]=a;row[1]=b;row[2]=start;row[3]=start+delta;row[4]=p-start;
     }
     start=-1;
    }
   }
  }
 }
 return count;
}
