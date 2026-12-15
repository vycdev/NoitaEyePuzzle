#pragma once
#include "../W714/deck.hpp"
#include <cstring>
#include <ctime>
#include <iomanip>
#include <stdexcept>
#ifdef __aarch64__
#include <arm_neon.h>
#endif
#ifdef NDEBUG
#error Enable assertions
#endif

// The binary records here are local to the same regeneration.
using Word = uint32_t;
struct Bits {
    int length;
    Word word;
    int operator()(int r) const { return word>>((r-1)%length)&1; }
};
struct Keyword {
    Bits bits;
    array<Text,4> slots;
};
using Keywords = array<Keyword,8>;

U read_byte(istream &f) {
    int x=f.get();
    assert(0<=x && x<=255);
    return U(x);
}
Bits readbits(istream &f) {
    Bits b{read_byte(f),0};
    assert(b.length>0 && b.length<=31);
    for(int i=0;i<b.length;i++) b.word|=Word(read_byte(f))<<i;
    return b;
}
Keywords keywords() {
    Keywords a;
    ifstream f("keywords",ios::binary);
    for(auto &k:a) {
        k.bits=readbits(f);
        for(auto &v:k.slots) {
            v.resize(read_byte(f));
            for(U &r:v) r=read_byte(f);
        }
    }
    assert(f.get()==-1);
    return a;
}
struct Packet {
    Deck initial[2];
    vector<Text> panels;
    int n=83;
    void read(istream &f) {
        for(auto &b:initial) for(U &c:b) c=read_byte(f);
        panels.resize(9);
        for(auto &t:panels) {
            t.resize(read_byte(f));
            for(U &c:t) c=read_byte(f);
        }
    }
    Deck start(int b,int frame,int panel=0) const {
        Deck d=initial[b];
        if(frame==3) iter_swap(d.begin(),find(d.begin(),d.end(),panels[panel][2]));
        return d;
    }
};
using Table = array<array<U,82>,82>;
vector<Table> tables() {
    ifstream f("tables",ios::binary);
    vector<Table> v(167);
    f.read((char*)v.data(),sizeof(Table)*v.size());
    assert(f && f.get()==-1);
    return v;
}

// Padded so that full lists fit in six vector registers.
struct alignas(16) State {
    U v[96]{};
    bool operator==(const State &b) const {return !memcmp(v,b.v,83);}
};

inline void index_list(State &dest,const State &lut,const State &indices) {
#ifdef __aarch64__
    uint8x16x4_t a=vld1q_u8_x4(lut.v);
    uint8x16x2_t b=vld1q_u8_x2(lut.v+64);
    for(int i=0;i<96;i+=16) {
        auto z=vld1q_u8(indices.v+i);
        auto u=vqtbl4q_u8(a,z);
        vst1q_u8(dest.v+i,vqtbx2q_u8(u,b,vsubq_u8(z,vdupq_n_u8(64))));
    }
#else
    for(int i=0;i<83;i++) dest.v[i]=lut.v[indices.v[i]];
#endif
}

// All times one-based in the concatenation of the separately reset bodies.
// Zero = reached the end without exceeding the corresponding width.
// Stops on a bar are also recorded for widths not previously exceeded.
struct Result {
    uint16_t over27=0,over30=0,end=0,slot=0;
    bool operator==(const Result &x) const {
        return over27==x.over27 && over30==x.over30 && end==x.end && slot==x.slot;
    }
};
static_assert(sizeof(Result)==8);
struct Literal {
    U t=0,r=0; // t = number read, r = offending slot (255 on completion)
    bool operator==(const Literal &b) const { return t==b.t && r==b.r; }
};

double now(){return double(clock())/CLOCKS_PER_SEC;}
struct Timer {
    double cpu=0,begin=0,cap;
    explicit Timer(double seconds):cap(seconds){}
    void start(){begin=now();}
    void stop(){
        cpu+=now()-begin;
        if(cpu>=cap) throw runtime_error("UNKNOWN: CPU cap");
    }
};
