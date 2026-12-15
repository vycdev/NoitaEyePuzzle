#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <map>
#include <numeric>
#include <vector>
using namespace std;
using Bits=__uint128_t;
inline Bits bit(int x){return Bits(1)<<x;}
inline int weight(Bits x){
    return __builtin_popcountll(x)+__builtin_popcountll(x>>64);
}
inline vector<int> elems(Bits m){
    vector<int> v;
    for(int i=0;i<82;i++) if(m&bit(i)) v.push_back(i);
    return v;
}
inline vector<int> units(){
    vector<int> u;
    for(int i=1;i<82;i++) if(gcd(i,82)==1) u.push_back(i);
    return u;
}
const auto U=units();

struct Candidate {
    int a,b,c,d;
    Bits holes;
    vector<int> points;
};
struct Lift {
    int k=-1,i=-1,j=-1;
    int relative=1,shift=0,common=1,offset=0;
};

// A. Align a source hole with a target hole. For k matched holes
// a source set of n points can skip at most n-k initial anchors.
inline bool fit(Bits hit,Bits tail,Lift& w){
    if(weight(hit)<w.k) return false;
    auto xs=elems(hit);
    for(int u:U) for(int s=0;s<82;s++){
        int n=0;
        for(int x:xs) n+=!(tail&bit((u*x+s)%82));
        if(n>=w.k){
            w.common=u; w.offset=s;
            return true;
        }
    }
    return false;
}
inline Lift relative(const vector<Candidate>& bank,Bits tail,int stop){
    Lift w;
    int maxsize=0;
    for(auto &x:bank) maxsize=max(maxsize,int(x.points.size()));
    for(int k=maxsize;k>=stop;k--){
        w.k=k;
        vector<int> ids;
        for(int i=0;i<int(bank.size());i++) if(int(bank[i].points.size())>=k) ids.push_back(i);
        for(int a=0;a<int(ids.size());a++) for(int b=0;b<a;b++){
            w.i=ids[a]; w.j=ids[b];
            if(bank[w.i].points.size()<bank[w.j].points.size()) swap(w.i,w.j);
            auto &dst=bank[w.i],&src=bank[w.j];
            if(gcd(dst.a*src.b-dst.b*src.a,82)!=1) continue;
            for(int u:U){
                int y[82];
                int n=0;
                for(int x:src.points) y[n++]=u*x%82;
                for(int r=0;r<=n-k;r++) for(int v:dst.points){
                    int t=(82+v-y[r])%82;
                    Bits hit=0;
                    for(int i=0;i<n;i++) hit|=bit((y[i]+t)%82);
                    if(fit(hit&dst.holes,tail,w)){
                        w.relative=u; w.shift=t;
                        return w;
                    }
                }
            }
        }
    }
    return Lift{};
}

// B. Every k-subset has an affine orbit. Translate a member to
// zero then multiply by a unit. The least resulting mask is invariant.
inline Bits canonical(const vector<int>& sub){
    Bits best=~Bits(0);
    for(int x:sub) for(int u:U){
        Bits rep=0;
        for(int v:sub) rep|=bit(((v-x+82)*u)%82);
        if(rep<best) best=rep;
    }
    return best;
}
inline bool available(const vector<int>& sub,Bits singles){
    if(int(sub.size())*weight(singles)<82) return true;
    // A placement exists if not all shifts are forbidden.
    for(int u:U){
        Bits bad=0;
        for(int x:sub) for(int s:elems(singles)) bad|=bit((s+(82-u)*x)%82);
        if(weight(bad)<82) return true;
    }
    return false;
}
inline bool subsets(const Candidate& s,int idx,int need,vector<int>& sub,
                    map<Bits,vector<pair<int,int>>>& registry,Bits tail){
    if(need==0){
        Bits key=canonical(sub);
        auto &seen=registry[key];
        if(seen.empty() && !available(sub,tail)) return false;
        for(auto [a,b]:seen){
            int d=a*s.b-b*s.a;
            if(d%2 && d%41) return true;
        }
        seen.emplace_back(s.a,s.b);
        return false;
    }
    for(int i=idx;i+need<=int(s.points.size());i++){
        sub.push_back(s.points[i]);
        if(subsets(s,i+1,need-1,sub,registry,tail)) return true;
        sub.pop_back();
    }
    return false;
}
inline int classes(const vector<Candidate>& bank,Bits tail,int stop){
    int maxsize=0;
    for(auto &x:bank) maxsize=max(maxsize,weight(x.holes));
    for(int k=maxsize;k>=stop;k--){
        map<Bits,vector<pair<int,int>>> registry;
        vector<int> sub;
        for(auto &x:bank) if(weight(x.holes)>=k)
            if(subsets(x,0,k,sub,registry,tail)) return k;
    }
    return -1;
}
