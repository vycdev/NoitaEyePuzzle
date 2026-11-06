#include <algorithm>
#include <array>
#include <cstdint>
extern "C" void count_all(const int* xs,const int* lens,int nb,const int* ps,int np,int* result){
 std::array<int,3> o={0,1,2};int oi=0;
 do {for(int j=0;j<np;j++){bool used[125]={};int at=0;
 for(int b=0;b<nb;b++){int p=ps[j]?ps[j]:lens[b];for(int s=0;s<lens[b];s+=p){int n=std::min(p,lens[b]-s);
 for(int i=0;i<n;i++){int v=0;for(int a=0;a<3;a++){int z=a*n+i;int digit=0;for(int k=0;k<3;k++)if(o[k]==z%3){int div=k==0?25:k==1?5:1;digit=(xs[at+s+z/3]/div)%5;}v=5*v+digit;}used[v]=true;}}
 at+=lens[b];}int c=0;for(bool v:used)c+=v;result[j*6+oi]=c;}oi++;}while(std::next_permutation(o.begin(),o.end()));
}
