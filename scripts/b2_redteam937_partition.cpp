// Independent route multiplicities: brute integer digits, sort each word.
#include <algorithm>
#include <cstdint>
extern "C" void routecounts937(int first,int second,uint64_t* out){
 for(int r=0;r<720;r++)out[r]=0;
 const int factorial[6]={120,24,6,2,1,1};
 int w[6]={first,second,0,0,0,0};
 for(int a=0;a<27;a++)for(int b=0;b<27;b++)for(int c=0;c<27;c++)for(int d=0;d<27;d++){
  w[2]=a;w[3]=b;w[4]=c;w[5]=d;int order[6]={0,1,2,3,4,5};
  std::stable_sort(order,order+6,[&](int i,int j){return w[i]<w[j];});
  int r=0;for(int i=0;i<6;i++){int n=0;for(int j=i+1;j<6;j++)n+=order[j]<order[i];r+=n*factorial[i];}out[r]++;
 }
}
