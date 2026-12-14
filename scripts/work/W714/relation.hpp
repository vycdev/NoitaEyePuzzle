#pragma once
#include "deck.hpp"
#include <functional>
using Code = array<U,30>;
using Keys = vector<Code>;
using Group = vector<const Code *>;
// Divide the relation by a common letter, grouping by its reader and action.
// Absence on either side places no constraint. Remaining conflicts are tested
// with small blocks of bit-sliced records, separately for both endpoints.
struct Divide {
    Budget &budget;
    I blocks=0;
    std::function<bool(const Code*,const Code*)> extra{};
    using Bits=uint64_t;
    bool leaf(const Group &x,const Group &y){
        if(x.size()<y.size()) return leaf(y,x);
        for(int i=0;i<(int)y.size();i+=64) {
            int m=min(64,int(y.size())-i);
            Bits full=m==64?~Bits(0):(Bits(1)<<m)-1;
            Bits seen[30]={}, slot[83]={}, digits[30][8]={};
            for(int j=0;j<m;++j) {
                Bits bit=Bits(1)<<j;
                for(int c=0;c<30;++c) if(int v=(*y[i+j])[c]) {
                    seen[c]|=bit;
                    slot[v/2]|=bit;
                    while(v){digits[c][__builtin_ctz(v)]|=bit; v&=v-1;}
                }
            }
            ++blocks;
            for(auto p:x){
                Bits ok=full;
                for(int c=0;c<30 && ok;++c) if(int v=(*p)[c]) {
                    ok&=seen[c]|~slot[v/2];
                    Bits check=ok&seen[c];
                    for(int b=0;b<8 && check;++b) {
                        auto mismatch=(v>>b)&1?~digits[c][b]:digits[c][b];
                        ok&=~(mismatch&check);
                        check&=~mismatch;
                    }
                }
                while(ok){
                    budget.join();
                    auto q=y[i+__builtin_ctzll(ok)];
                    ok&=ok-1;
                    if(extra && !extra(p,q)) continue;
                    int used[83]={};
                    for(int c=0;c<30;++c){
                        int a=(*p)[c], b=(*q)[c];
                        assert(!a || !b || a==b);
                        if(a || b) ++used[max(a,b)/2];
                    }
                    assert(*max_element(used,used+83)==1);
                    return true;
                }
            }
        }
        return false;
    }
    bool cross(const Group &x,const Group &y,uint32_t done=0){
        if(x.empty() || y.empty()) return false;
        if(x.size()*y.size()<8192 || min(x.size(),y.size())<8) return leaf(x,y);
        int a[30]={}, b[30]={};
        for(auto p:x) for(int c=0;c<30;++c) a[c]+=(*p)[c]!=0;
        for(auto p:y) for(int c=0;c<30;++c) b[c]+=(*p)[c]!=0;
        int s=-1;
        I best=0;
        for(int c=0;c<30;++c) if(!(done>>c&1) && I(a[c])*b[c]>best) {
            s=c;
            best=I(a[c])*b[c];
        }
        if(s<0) return leaf(x,y);
        done|=1u<<s;
        Group xx[166],yy[166],bound;
        for(auto p:x) {
            xx[(*p)[s]].push_back(p);
            if((*p)[s]) bound.push_back(p);
        }
        for(auto p:y) yy[(*p)[s]].push_back(p);
        if(cross(xx[0],y,done) || cross(bound,yy[0],done)) return true;
        for(int v=2;v<166;++v) if(cross(xx[v],yy[v],done)) return true;
        return false;
    }
    bool check(const Keys &xs,const Keys &ys){
        Group x,y;
        for(auto &p:xs) x.push_back(&p);
        for(auto &p:ys) y.push_back(&p);
        return cross(x,y);
    }
};

