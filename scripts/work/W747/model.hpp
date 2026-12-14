#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using Mask=__uint128_t;
using Word=uint64_t;
constexpr int N=82, P=2147483647;
inline Mask bit(int y){return Mask(1)<<y;}
inline int countbits(Mask x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
inline int low(Mask x){assert(x);return Word(x)?__builtin_ctzll(x):64+__builtin_ctzll(x>>64);}
inline string digits(Mask x){return x<10?to_string(int(x)):digits(x/10)+to_string(int(x%10));}

struct Packet {
    int n,origin,mode,local;
    vector<vector<int>> rows;
};
struct Proof {
    // events i and j (flat offsets), or a branch on rank i, or a full pool.
    enum Kind {Remove,Conflict,Split,Legal} kind;
    int i,j;
};
struct Answer {
    vector<Mask> pools;
    Mask volume=0;
    int removed=0, splits=0, gaps=0,cross=0,collisions=0;
};
Answer verify(const Packet&,int,const vector<Proof>&);
bool supplied(const Packet&,Mask);
