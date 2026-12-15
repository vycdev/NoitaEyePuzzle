// SD arithmetic by slot. A clock consumes exactly 81 draws.
#include <cstdint>
#include <cassert>
#include <algorithm>
#include <numeric>
using B = uint8_t;
constexpr int64_t M = 2147483647;
extern "C" void orders(int64_t start, int delay, int length, B* result) {
    for (int j=0;j<delay;j++) start=start*16807%M;
    for (int t=0;t<length;t++,result+=82) {
        std::iota(result,result+82,0);
        for (int i=81;i>0;i--) {
            start=start*16807%M;
            int k=(i*start+M/2)/M;
            std::swap(result[i],result[k]);
        }
    }
}
extern "C" int convert(const B* d, const B* orders, int backwards,
                       const B* lengths, const B* src, B* dst) {
    int pos[83];
    for(int i=0;i<83;i++) pos[d[i]]=i;
    B inv[150*82];
    const int n=*std::max_element(lengths,lengths+9);
    assert(n<=150);
    if(backwards) {
        for(int t=0;t<n;t++) for(int z=0;z<82;z++)
            inv[82*t+orders[82*t+z]]=z;
        orders=inv;
    }
    for(int p=0;p<9;p++) {
        int from=0,to=0;
        for(int t=0;t<lengths[p];t++) {
            int k=pos[*src++];
            if(k==from) return 0;
            int z=k-(k>from);
            int y=orders[t*82+z];
            to=y+(y>=to);
            *dst++=d[to];
            from=k;
        }
    }
    return 1;
}
