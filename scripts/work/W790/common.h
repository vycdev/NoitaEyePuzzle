// W790. W756 S format with a CPU allowance and optional reset restriction prepended.
#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <ctime>
#include <iostream>
#include <map>
#include <set>
#include <string>
#include <vector>
using namespace std;
using Mask = uint32_t;
inline Mask bit(int x) { return Mask(1)<<x; }
inline int low(Mask m) { return __builtin_ctz(m); }
inline int countbits(Mask m) { return __builtin_popcount(m); }
inline bool single(Mask m) { return !(m & (m-1)); } // also true at zero
inline double cpu() { return double(clock()) / CLOCKS_PER_SEC; }
struct Timeout {};
struct Input {
    int A, N, first;
    string tag;
    vector<vector<int>> D, Y;
    vector<int> K;
    vector<pair<int,int>> fixed;
    double limit, begin;
    uint64_t nodes=0, branches=0, conflicts=0, extra=0;
    int depth=0, row=-1;
    vector<int> result;
    bool read() {
        int arm,np,n;
        if (!(cin>>limit>>first>>tag>>A>>N>>arm>>np)) return false;
        assert(arm==1 && A>=2 && A<=30 && np<=9);
        D.assign(A+1,vector<int>(N));
        for(auto& d:D) for(int& x:d) cin>>x;
        cin>>n; K.resize(n); for(int& k:K) cin>>k;
        Y.resize(np);
        for(auto& y:Y) { cin>>n; assert(n>0 && n<=int(K.size())); y.resize(n); for(int& v:y) cin>>v; }
        cin>>n; fixed.resize(n);
        for(auto& p:fixed) cin>>p.first>>p.second;
        assert(cin && first<=A);
        begin=cpu();
        return true;
    }
    void check() const {
        if (cpu()-begin >= limit - min(0.002,limit*.01)) throw Timeout{};
    }
    void output(const string &status) {
        printf("%s %s %.6f %llu %llu %llu %llu %d",tag.c_str(),status.c_str(),cpu()-begin,
              (unsigned long long)nodes,(unsigned long long)branches,(unsigned long long)conflicts,
              (unsigned long long)extra,depth);
        if(status=="YES"){
            assert(row>=0 && row<=A && (first<0 || row==first));
            vector<int> order=result;
            sort(order.begin(),order.end());
            for(int i=0;i<A;++i) assert(order.at(i)==i);
            for(auto p:fixed) assert(result.at(p.first)==p.second);
            for(const auto& y:Y) {
                int a=row;
                for(size_t t=0;t<y.size();++t){
                    int x=D.at(a).at(y[t]); assert(x>=0);
                    if(t+1<y.size()) a=(result[x]+K[t+1])%A;
                }
            }
            printf(" %d",row);
            for(int u:result) printf(" %d",u);
        }
        printf("\n"); fflush(stdout);
    }
};
template<class T> int run() {
    ios::sync_with_stdio(false); cin.tie(nullptr);
    for(;;) {
        Input in; if(!in.read()) break;
        try {
            in.check();
            T solver(in);
            bool ok=solver.solve();
            in.check();
            in.output(ok?"YES":"NO");
        } catch(Timeout&) {in.output("CAP");}
    }
    return 0;
}
