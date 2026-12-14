// W740. All tests are decisions. Carries neither word identities nor a solution.
#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <numeric>
#include <vector>

using Bits = unsigned __int128;
using Sets = std::vector<Bits>;
using u64 = uint64_t;
inline int weight(Bits x) {
    return __builtin_popcountll(u64(x))+__builtin_popcountll(u64(x>>64));
}
inline Bits bit(int j) { return Bits(1)<<j; }
inline int low(Bits x) {
    return u64(x)?__builtin_ctzll(u64(x)):64+__builtin_ctzll(u64(x>>64));
}
inline Bits shift(Bits x,int k,int n) {
    return ((x<<k)&(bit(n)-1)) | (x>>(n-k));
}
struct Timeout {};
struct Timer {
    clock_t base=clock();
    u64 calls=0;
    double used() const { return (clock()-base)/double(CLOCKS_PER_SEC); }
    void check() { if (used()>1498) throw Timeout{}; }
    inline void step() { if (!(++calls&65535)) check(); }
};

// Select the first few constraints by small pairwise intersections.
// Order affects running time only. Only reorder equal-size sets.
inline void balance(Sets &F,int n){
    if(F.empty())return;
    int m=0;
    while(m<int(F.size())&&weight(F[m])==weight(F.front()))++m;
    std::vector<int> scores(m);
    for(int i=1;i<std::min(m,6);++i){
        for(int j=i;j<m;++j){
            Bits w=F[j];
            for(int d=0;d<n;++d){
                int r=weight(w&F[i-1]);
                scores[j]+=r*r*r;
                w=shift(w,1,n);
            }
        }
        int best=std::min_element(scores.begin()+i,scores.end())-scores.begin();
        std::swap(scores[i],scores[best]);
        std::swap(F[i],F[best]);
    }
}

// DFS over whole translated columns. Sort by cardinality, breaking ties
// in favour of early clocks. Force the first translate to zero.
namespace join {
struct Orbit {
    Bits a[82];
    int count=0;
    int pos[82],s=0;
    explicit Orbit(int n,Bits x) {
        for(Bits y=x;y;y&=y-1)pos[s++]=low(y);

        do {
            a[count++]=x;
            x=shift(x,1,n);
        } while (x!=a[0]);
    }
};
struct Solver {
    std::vector<Orbit> choices;
    int n,limit;
    Timer &timer;
    Solver(int n,int limit,Timer &timer):n(n),limit(limit),timer(timer) {}
    // Bit-sliced binary counters of holes at each alignment. Once
    // K+1 misses have occurred that alignment is permanently forbidden.
    template<int K> bool possible(const Orbit &o,Bits U) {
        Bits ones=0,twos=0,bad=0;
        Bits holes=(bit(n)-1)^U;
        for(int j=0;j<o.s;++j){
            int d=o.pos[j];
            Bits m=(holes>>d)|(holes<<(n-d));
            if constexpr(K==0) bad|=m;
            if constexpr(K==1) {
                bad|=ones&m;
                ones^=m;
            }
            if constexpr(K==2){
                bad|=twos&m;
                twos^=ones&m;
                ones^=m;
            }
        }
        return (~bad)&(bit(n)-1);
    }
    bool search(int i,Bits current,int size) {
        timer.step();
        for (;i<int(choices.size());++i) {
            auto &o=choices[i];
            int rem=limit-size;
            if(rem==0){
                if(!possible<0>(o,current)) return false;
                continue;
            }
            if(rem==1 && !possible<1>(o,current))return false;
            if(rem==2 && !possible<2>(o,current))return false;
            for (int j=0;j<o.count;++j) {
                Bits u=current|o.a[j];
                int s=weight(u);
                if (s==size) return search(i+1,u,s);
                if (s<=limit && search(i+1,u,s)) return true;
            }
            return false;
        }
        return true;
    }
    bool run(Sets F) {
        std::stable_sort(F.begin(),F.end(),[](Bits x,Bits y){return weight(x)>weight(y);});
        if (F.empty()) return true;
        if (weight(F.front())>limit) return false;
        balance(F,n);
        choices.clear();
        choices.reserve(F.size());
        for (Bits x:F) choices.emplace_back(n,x);
        return search(1,F.front(),weight(F.front()));
    }
};
}

// Alternative. Represent the possible origin of a translated pattern by a
// bitset. Bit d of R_j says all but <=j of its visited labels already occur
// after adding d. Recurse on a constrained, still uncovered pattern.
namespace origins {
struct Pattern {
    int s=0,n;
    int pos[82];
    Bits base;
    Bits translated[82];
    Pattern(int n,Bits x):n(n),base(x) {
        for(;x;x&=x-1) pos[s++]=low(x);
        for(int j=0;j<n;++j)translated[j]=shift(base,j,n);
    }
    template<int m> Bits narrow(Bits U,bool &done) const {
        Bits r[m+1];
        for(auto &e:r)e=bit(n)-1;
        for(int j=0;j<s;++j){
            int k=pos[j];
            Bits h=(U>>k)|(U<<(n-k));
            for(int i=m;i>=1;--i) r[i]=(r[i]&h)|r[i-1];
            r[0]&=h;

        }
        done=bool(r[0]);
        return r[m];
    }
    Bits compatible(Bits U,int spare,bool &done) const {
        if(spare==0)return narrow<0>(U,done);
        if(spare==1)return narrow<1>(U,done);
        if(spare==2)return narrow<2>(U,done);
        if(spare==3)return narrow<3>(U,done);
        if(spare==4)return narrow<4>(U,done);
        if(spare==5)return narrow<5>(U,done);
        if(spare==6)return narrow<6>(U,done);
        Bits full=bit(n)-1;
        Bits r[83];
        int m=std::min(s,spare);
        std::fill(r,r+m+1,full);
        for(int j=0;j<s;++j){
            int k=pos[j];
            Bits have=((U>>k)|(U<<(n-k)))&full;
            for(int i=m;i>=1;--i) r[i]=(r[i]&have)|r[i-1];
            r[0]&=have;
            if (!r[m]) break;
        }
        done=bool(r[0]);
        return r[m];
    }
};
struct Solver {
    std::vector<Pattern> list;
    int n,limit;
    Timer &timer;
    Solver(int n,int limit,Timer &timer):n(n),limit(limit),timer(timer) {}
    bool search(Bits U,int spare,int depth) {
        timer.step();
        int ix=-1,best=1000;
        Bits starts=0;
        // A bounded scan determines branch order only. All other
        // constraints still have to be satisfied before accepting.
        for(int i=depth;i<int(list.size());++i){
            bool done;
            Bits candidates=list[i].compatible(U,spare,done);
            if(done) continue;
            if(!candidates) return false;
            if(weight(candidates)<best) {
                ix=i;
                starts=candidates;
                best=weight(candidates);
            }
            if(best==1 || i>=depth+2) break;
        }
        if(ix<0) return true;
        std::swap(list[depth],list[ix]);
        const auto &p=list[depth];
        for(;starts;starts&=starts-1){
            int d=low(starts);
            Bits extra=p.translated[d]&~U;
            int k=weight(extra);
            assert(k>0 && k<=spare);
            if(search(U|extra,spare-k,depth+1)) return true;
        }
        std::swap(list[depth],list[ix]);
        return false;
    }
    bool run(Sets F) {
        list.clear();
        std::reverse(F.begin(),F.end());
        std::stable_sort(F.begin(),F.end(),[](Bits x,Bits y){return weight(x)>weight(y);});
        balance(F,n);
        for(Bits x:F)list.emplace_back(n,x);
        if(list.empty()) return true;
        if(list[0].s>limit) return false;
        return search(list[0].base,limit-list[0].s,1);
    }
};
}
