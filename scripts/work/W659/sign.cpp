#include <cstdint>
// Sum on the subset whose sign is negative. Ties count against rejection.
extern "C" int tail(const uint64_t *bits, const int64_t *x) {
    int64_t sums[8][256]={};
    for (int j=0;j<64;j++){
        auto v=sums[j/8];
        int add=1<<(j%8);
        for(int i=0;i<add;i++) v[i+add]=v[i]+x[j];
    }
    int out=0;
    for (int i=0;i<9999;i++){
        uint64_t m=~bits[i];
        int64_t sum=0;
        for(int j=0;j<8;j++,m>>=8) sum+=sums[j][m&255];
        out+=sum<=0;
    }
    return out;
}
