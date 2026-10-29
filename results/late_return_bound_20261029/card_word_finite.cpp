// Exhaust every legal binary key and every length6 binary source, N4..6.
// Verify the source-aware return-word endpoint consistency identity.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <vector>
using P=std::array<int,6>;
int main(){
 std::cout<<"{\"status\":\"PASS\",\"disagreements\":0,\"sizes\":[";
 for(int N=4;N<=6;N++){
  P id{};std::iota(id.begin(),id.end(),0);P p=id;std::vector<P> ps;
  do{ps.push_back(p);}while(std::next_permutation(p.begin(),p.begin()+N));
  uint64_t keys=0,words=0,returns=0;
  for(P u:ps)if(u[0]!=0&&u[1]!=0)for(P v:ps)if(v[0]!=1&&v[1]!=1){
   keys++;P U[2]={u,v};std::array<int,64> endpoint;endpoint.fill(-1);
   for(int mask=0;mask<64;mask++){
    words++;int a[6],out[6];P deck=id;
    for(int t=0;t<6;t++){
     a[t]=(mask>>t)&1;out[t]=deck[a[t]];
     P next{};for(int i=0;i<N;i++)next[i]=deck[U[a[t]][i]];deck=next;
    }
    for(int s=0;s<6;s++){
     int word=1;
     for(int t=s+1;t<6;t++){
      word=word*2+a[t-1];
      if(out[s]!=out[t])continue;
      returns++;
      if(endpoint[word]<0)endpoint[word]=a[t];
      if(endpoint[word]!=a[t])throw std::runtime_error("return-word disagreement");
     }
    }
   }
  }
  if(N>4)std::cout<<',';
  std::cout<<"{\"N\":"<<N<<",\"legal_keys\":"<<keys<<",\"source_words\":"<<words<<",\"returns_checked\":"<<returns<<"}";
 }
 std::cout<<"]}\n";
}
