#pragma once
#include "common.h"
int firstBit(Mask v) {
    assert(v);
    uint64_t lo=v;
    if(lo) return __builtin_ctzll(lo);
    return 64+__builtin_ctzll(v>>64);
}

using Graph=array<Mask,82>;
Mask certificate(const Graph &near) {
    Mask best=0;
    for(int reverse=0;reverse<2;reverse++) for(int start=-1;start<82;start++) {
        Mask free=one(82)-1, ans=0;
        if(start>=0) {
            ans=one(start);
            free &= ~(ans|near[start]);
        }
        while(free) {
            int bestdeg=83,pick=-1;
            for(Mask left=free;left;left&=left-1) {
                int i=firstBit(left);
                int deg=sizeOf(free&near[i]);
                if(deg<bestdeg || (reverse && deg==bestdeg)) {
                    pick=i;
                    bestdeg=deg;
                }
            }
            ans|=one(pick);
            free &= ~(one(pick)|near[pick]);
        }
        if(sizeOf(ans)>sizeOf(best)) best=ans;
    }
    for(int v=0;v<82;v++) if(best&one(v)) assert((near[v]&best)==0);
    return best;
}
