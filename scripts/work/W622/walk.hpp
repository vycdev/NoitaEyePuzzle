#pragma once
#include <iostream>
#include <vector>
#include <array>
#include <cassert>
#include <algorithm>
#ifdef __aarch64__
#include <arm_neon.h>
#endif
using namespace std;
using byte_t=unsigned char;
using Panel=array<vector<int>,9>;
using State=array<byte_t,96>;
using Table=array<State,83>;
int p;
int mod(int x){return (x%p+p)%p;}
int power(int x,int k){
    int z=1;
    for(;k;k>>=1,x=x*x%p)if(k&1)z=z*x%p;
    return z;
}
void walk(State &s,const vector<int>&r,const Table&tab){
    for(int i=0;i<p;i++)s[i]=i;
#ifdef __aarch64__
    if(p==83){
        auto a=vld1q_u8_x4(s.data());
        auto b=vld1q_u8_x2(s.data()+64);
        for(int x:r){
            const auto *v=tab[x].data();
            auto t=vld1q_u8_x4(v);
            auto u=vld1q_u8_x2(v+64);
            const auto d=vdupq_n_u8(64);
            for(int j=0;j<4;j++)a.val[j]=vqtbx2q_u8(vqtbl4q_u8(t,a.val[j]),u,vsubq_u8(a.val[j],d));
            for(int j=0;j<2;j++)b.val[j]=vqtbx2q_u8(vqtbl4q_u8(t,b.val[j]),u,vsubq_u8(b.val[j],d));
        }
        vst1q_u8_x4(s.data(),a);
        vst1q_u8_x2(s.data()+64,b);
        return;
    }
#endif
    for(int x:r)for(int j=0;j<p;j++)s[j]=tab[x][s[j]];
}
