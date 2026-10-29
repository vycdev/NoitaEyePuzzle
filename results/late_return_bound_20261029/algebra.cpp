// All three-message histograms of lengths1..4 at N4..6, exact integers.
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>
using H=std::array<int,6>;
void all(std::vector<H>&out,H h,int at,int remain,int N){
 if(at==N-1){h[at]=remain;out.push_back(h);return;}
 for(int c=0;c<=remain;c++){h[at]=c;all(out,h,at+1,remain-c,N);}
}
int main(){
 std::cout<<"{\"status\":\"PASS\",\"disagreements\":0,\"sizes\":[";
 for(int N=4;N<=6;N++){
  std::vector<H> hs;for(int n=1;n<=4;n++)all(hs,H{},0,n,N);
  uint64_t checks=0;
  for(H a:hs)for(H b:hs)for(H c:hs){
   H rows[3]={a,b,c};int ns[3]={};int total[6]={};
   for(int i=0;i<3;i++)for(int x=0;x<N;x++){ns[i]+=rows[i][x];total[x]+=rows[i][x];}
   int M=ns[0]+ns[1]+ns[2],sq=0,diagonal_ordered=0,cross=0,ncross=0;
   for(int x=0;x<N;x++)sq+=total[x]*total[x];
   // Materialize every output word in histogram order and count all
   // ordered equality events independently of the squared-count formula.
   std::vector<int> words[3];
   for(int i=0;i<3;i++)for(int x=0;x<N;x++)for(int k=0;k<rows[i][x];k++)words[i].push_back(x);
   for(int i=0;i<3;i++)for(int j=0;j<3;j++)for(int x:words[i])for(int y:words[j])diagonal_ordered+=x==y;
   int covariance_numerator=0;
   for(int i=0;i<3;i++)for(int j=i+1;j<3;j++){
    ncross+=ns[i]*ns[j];for(int x:words[i])for(int y:words[j])cross+=x==y;
    for(int x=0;x<N;x++)covariance_numerator+=(N*rows[i][x]-ns[i])*(N*rows[j][x]-ns[j]);
   }
   if(N*sq-M*M!=N*diagonal_ordered-M*M || covariance_numerator!=N*(N*cross-ncross))throw std::runtime_error("algebra disagreement");
   checks++;
  }
  if(N>4)std::cout<<',';
  std::cout<<"{\"N\":"<<N<<",\"histograms\":"<<hs.size()<<",\"three_message_cases\":"<<checks<<"}";
 }
 std::cout<<"]}\n";
}
