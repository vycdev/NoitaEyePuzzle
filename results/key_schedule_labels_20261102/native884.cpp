#include <algorithm>
extern "C" int encode884(const int* text,int len,int A,const int* deck,const int* bank,const int* T,int rotating,int* out){
 int d[83],next[83];std::copy(deck,deck+83,d);
 for(int t=0;t<len;t++){
  int shift=0;if(rotating)for(int j=std::max(0,t-3);j<t;j++)shift+=text[j]+1;
  out[t]=d[bank[(text[t]+shift)%A]];
  for(int p=0;p<83;p++)next[p]=d[((t>=3?T[text[t-3]*83+p]:p)+1)%83];
  std::copy(next,next+83,d);
 }return 0;
}
