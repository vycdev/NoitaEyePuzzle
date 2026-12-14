// Index each unordered target set by one bit. Stop as soon as no target
// contains the whole prefix in deal order. Reinitialise touched slots only.
#include <cstdint>
#include <cassert>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using u64=uint64_t;
constexpr u64 p=2147483647;
int main(){
    vector<int> ks;
    u64 possible[83]={};
    int k;
    while(cin>>k){
        assert(ks.size()<64);
        for(int i=0,v;i<9;i++){
            cin>>v;
            possible[v]|=1ULL<<ks.size();
        }
        ks.push_back(k);
    }
    int d[83],js[9];
    iota(d,d+83,0);
    for(u64 seed=1;seed<p;seed++){
        u64 s=seed, live=~0ULL;
        int n=0;
        while(n<9 && live){
            int i=82-n;
            s=s*16807%p;
            int j=(i*s+p/2)/p;
            live&=possible[d[j]];
            // No need to restore a failed draw. Earlier swaps still unwind.
            if(!live) break;
            js[n++]=j;
            swap(d[i],d[j]);
        }
        for(;live;live&=live-1){
            cout<<ks[__builtin_ctzll(live)]<<" "<<seed;
            for(int i=74;i<83;i++) cout<<" "<<d[i];
            cout<<"\n";
        }
        while(n){
            --n;
            swap(d[82-n],d[js[n]]);
        }
    }
}
