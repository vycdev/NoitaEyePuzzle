// Census of tag-only randomization scores, no candidate selection or storage.
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <numeric>
using namespace std;

using Int=uint64_t;
constexpr Int P=2147483647;
Int weights[9][83], marginal[9][83], hist[4][256];

// The nine full rows can be added in packed form. power.py uses separate
// scores. Here the fork count bounds every column sum well below 256.
inline void record(Int value){
    for(int k=0;k<4;k++) ++hist[k][(value>>(8*k))&255];
}

void physical(){
    // Adapted from W671 independent.cpp. Only nine swaps affect final tags.
    for(Int seed=1;seed<P;seed++){
        uint8_t d[83];
        iota(d,d+83,0);
        Int s=seed, sum=0;
        for(int i=82;i>=74;--i){
            s=s*16807%P;
            int j=((2*i*s)/P+1)/2;
            int card=d[j];
            swap(d[i],d[j]);
            ++marginal[i-74][card];
            sum+=weights[i-74][card];
            if(seed<=32 || seed==234899046 || seed==P-1) cout<<' '<<card;
        }
        record(sum);
    }
}

// r traverses first-draw state, a permutation of all nonzero seeds since
// gcd(16807,P)=1. Advance the nine draw coordinates by fixed modular strides.
void backward(){
    Int stride[9], s[9];
    stride[0]=1;
    for(int t=1;t<9;t++) stride[t]=16807*stride[t-1]%P;
    for(int t=0;t<9;t++) s[t]=stride[t];
    for(Int r=1;r<P;r++){
        Int sum=0;
        int idx[9];
        for(int t=0;t<9;t++){
            idx[t]=((82-t)*s[t]+P/2)/P;
            s[t]+=stride[t];
            if(s[t]>=P) s[t]-=P;
        }
        for(int t=8;t>=0;t--){
            int origin=idx[t];
            // Before reversing swap h the position is strictly below 82-h.
            for(int h=t-1;h>=0;--h) if(origin==idx[h]) origin=82-h;
            ++marginal[8-t][origin];
            sum+=weights[8-t][origin];
        }
        record(sum);
    }
}

int main(int argc,char** argv){
    assert(argc==2);
    int which=stoi(argv[1]);
    for(auto& row:weights) for(Int& w:row) cin>>w;
    assert(cin);
    auto t0=chrono::steady_clock::now();
    if(which==0) physical(); else backward();
    cout<<'\n';
    for(auto& row:marginal){
        for(Int x:row) cout<<x<<' ';
        cout<<'\n';
    }
    for(auto& row:hist){
        for(Int x:row) cout<<x<<' ';
        cout<<'\n';
    }
    cout<<chrono::duration<double>(chrono::steady_clock::now()-t0).count()<<'\n';
}
