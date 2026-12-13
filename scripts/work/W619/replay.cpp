// Alternate M generator. Track permutations of positions, not shuffled labels.
#include <cstdint>
#include <random>
#include <numeric>
#include <algorithm>
#include <vector>
#include <limits>
#include <cassert>
extern "C" void regenerate(const uint32_t *s,const uint8_t *input,
                           const int *spans,uint8_t *output) {
    std::seed_seq init(s,s+8);
    std::mt19937_64 gen(init);
    std::vector<std::vector<int>> cells,order;
    for(int p=0;p<9;++p) {
        std::vector<int> free;
        while(*spans>=0) {
            for(int j=spans[0];j<spans[1];j++) free.push_back(j);
            spans+=2;
        }
        spans++;
        cells.push_back(free); order.push_back(free);
    }
    const int lens[]={98,102,117,101,136,123,118,119,113};
    for(int j=0;j<199;++j) {
        auto src=input;
        for(int p=0;p<9;++p) {
            auto &o=order[p];
            std::copy(src,src+lens[p],output);
            bool good=false;
            while(!good) {
                for(int k=int(o.size())-1;k>=1;k--) {
                    uint64_t rem=((UINT64_MAX%(k+1))+1)%(k+1);
                    auto raw=gen();
                    while(raw<rem) raw=gen();
                    int choice=raw%(k+1);
                    int tmp=o[choice]; o[choice]=o[k]; o[k]=tmp;
                }
                for(unsigned q=0;q<o.size();q++) output[cells[p][q]]=src[o[q]];
                good=true;
                for(int k=1;k<lens[p];k++) good&=output[k]!=output[k-1];
            }
            output+=lens[p]; src+=lens[p];
        }
    }
}
