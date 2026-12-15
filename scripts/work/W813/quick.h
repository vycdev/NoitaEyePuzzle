#pragma once
#if defined(__aarch64__) && defined(__ARM_NEON)
#include <arm_neon.h>
#endif
// Bits 0..14 keep sizes 1..15. Bit 15 allows *any* bigger size.
// Collapsing before intersection gives a superset of the collapsed
// intersection. Thus even a disagreement above 15 gives credit for 82.
inline uint16_t packSizes(U z){
    return uint16_t(z&32767) | (z>=32768?32768:0);
}
inline int quickSum(const uint16_t *old,const uint16_t *const *p,int n){
    int sum=0,e=0;
#if defined(__aarch64__) && defined(__ARM_NEON)
    // Index is leading zero count. The first entry is floor(240/82).
    static const uint8_t lut[16]={2,16,17,18,20,21,24,26,30,34,40,48,60,80,120,240};
    auto table=vld1q_u8(lut);
    uint16x8_t accum=vdupq_n_u16(0);
    for(;e+16<=n;e+=16){
        auto one=[&](int i){
            auto a=vandq_u16(vld1q_u16(old+i),vld1q_u16(p[0]+i));
            auto b=vandq_u16(vld1q_u16(p[1]+i),vld1q_u16(p[2]+i));
            return vmovn_u16(vclzq_u16(vandq_u16(a,b)));
        };
        auto idx=vcombine_u8(one(e),one(e+8));
        accum=vpadalq_u8(accum,vqtbl1q_u8(table,idx));
    }
    sum=vaddlvq_u16(accum);
#endif
    for(;e<n;e++){
        int m=32-__builtin_clz(unsigned(old[e]&p[0][e]&p[1][e]&p[2][e]));
        sum+=240/(m==16?82:m);
    }
    return sum;
}
