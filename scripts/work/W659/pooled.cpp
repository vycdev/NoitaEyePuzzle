#include <cstdint>
// 256 signed key means. Individual scaled means fit int64, aggregate uses int128.
extern "C" int pooled(const uint64_t *bits, const int64_t *x) {
    __int128 lut[32][256]={};
    for (int j=0;j<256;j++) {
        auto row=lut[j/8];
        int b=1<<(j%8);
        for (int i=0;i<b;i++) row[i+b]=row[i]+x[j];
    }
    int out=0;
    for (int i=0;i<9999;i++){
        __int128 sum=0;
        for(int w=0;w<4;w++){
            uint64_t m=~*bits++;
            for(int j=0;j<8;j++,m>>=8) sum+=lut[8*w+j][m&255];
        }
        out+=sum<=0;
    }
    return out;
}
