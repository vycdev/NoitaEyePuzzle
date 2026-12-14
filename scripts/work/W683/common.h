#pragma once
#include <algorithm>
#include <array>
#include <bitset>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <vector>
using namespace std;
using Mask = __uint128_t;
using Bits = bitset<1640>;
using Groups = vector<vector<Mask>>;
using Family = array<Bits,83>;
using Packet = vector<vector<int>>;

int sizeOf(Mask v) {
    return __builtin_popcountll(v)+__builtin_popcountll(v>>64);
}
Mask one(int i) { return Mask(1)<<i; }

using Order = array<int,83>;
Order identity() {
    Order a;
    iota(a.begin(),a.end(),0);
    return a;
}
int step(int &s,int end,char sampler) {
    const int64_t p=2147483647;
    s=int(int64_t(s)*16807%p);
    return int(sampler=='R'?(s*int64_t(end)+p/2)/p:(int64_t(s)*(end+1))/p);
}
