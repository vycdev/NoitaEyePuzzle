#include <algorithm>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
// Step292 route A. No historical engine code is used.
// Inputs: id N copied-prefix k old(0/1) target-unequal-bitset mask-output-path.
int main() {
  std::string id,path; int n,p,k,old; uint64_t target;
  while(std::cin>>id>>n>>p>>k>>old>>target>>path) {
    if(n<0||n>55||p<0||p>n||n-p>25||k<1||k>8||old<0||old>1) return 2;
    int m=n-p; uint64_t horizon=(uint64_t(1)<<n)-1;
    std::vector<uint64_t> influence(m); uint64_t allowed_union=0,forbidden=0;
    for(int j=0;j<m;j++) {
      int start=p+j+old;
      influence[j]=((((uint64_t(1)<<k)-1)<<start)&horizon);
      if(influence[j]&~target) forbidden|=uint64_t(1)<<j;
      else allowed_union|=influence[j];
    }
    uint64_t missing=target&~allowed_union;
    std::vector<uint64_t> poly(m+1),inc(m),degree_inc(m*(m+1));
    uint64_t accepted=0,tested=0; std::ofstream masks(path,std::ios::binary);
    if(!masks) return 3;
    if(!missing) {
      // Enumerate every candidate, including forbidden ones. Dilation is the
      // union of the k shifted disturbance intervals; no window clauses here.
      for(uint32_t x=0;x<(uint64_t(1)<<m);x++) {
        ++tested;
        uint64_t y=uint64_t(x)<<(p+old),u=y;
        for(int d=1;d<k;d++) u|=y<<d;
        u&=horizon;
        if(u!=target) continue;
        int e=__builtin_popcount(x); ++poly[e]; ++accepted;
        for(int j=0;j<m;j++) if((x>>j)&1) {++inc[j];++degree_inc[j*(m+1)+e];}
        masks.write(reinterpret_cast<const char*>(&x),sizeof(x));
      }
    }
    std::cout<<"{\"id\":\""<<id<<"\",\"n\":"<<n<<",\"prefix\":"<<p
      <<",\"k\":"<<k<<",\"timing\":\""<<(old?"OLD":"UPDATED")
      <<"\",\"target\":"<<target<<",\"candidates\":"<<(uint64_t(1)<<m)
      <<",\"tested\":"<<tested<<",\"analytic_rejected\":"<<(missing?(uint64_t(1)<<m):0)
      <<",\"missing_output_bits\":"<<missing<<",\"forbidden_bits\":"<<forbidden
      <<",\"count\":"<<accepted<<",\"poly\":[";
    for(int e=0;e<=m;e++) std::cout<<(e?",":"")<<poly[e];
    std::cout<<"],\"incidence\":[";
    for(int j=0;j<m;j++) std::cout<<(j?",":"")<<inc[j];
    std::cout<<"],\"degree_incidence\":[";
    for(int j=0;j<m;j++) {std::cout<<(j?",":"")<<"[";for(int e=0;e<=m;e++)std::cout<<(e?",":"")<<degree_inc[j*(m+1)+e];std::cout<<"]";}
    std::cout<<"]}"<<std::endl;
  }
}
