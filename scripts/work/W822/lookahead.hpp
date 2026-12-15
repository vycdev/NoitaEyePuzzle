#pragma once
#include "affine.hpp"

// Reject impossible children by looking up only the next required position
// before materializing the whole list. This avoids most unsuccessful gathers.
inline int locate(const State &d,U glyph) {
#ifdef __aarch64__
    // Compare all slots at once. Exactly one is equal. Padding contributes 0.
    alignas(16) static constexpr auto indices=[](){
        array<U,96> a{};
        for(int i=1;i<83;i++) a[i]=i;
        return a;
    }();
    auto x=vdupq_n_u8(glyph);
    auto acc=vdupq_n_u8(0);
    for(int k=0;k<96;k+=16) {
        auto eq=vceqq_u8(vld1q_u8(d.v+k),x);
        acc=vorrq_u8(acc,vandq_u8(eq,vld1q_u8(indices.data()+k)));
    }
    return vmaxvq_u8(acc);
#else
    return (const U*)memchr(d.v,glyph,83)-d.v;
#endif
}
struct LookList {
    const Lists &m;
    const Layouts &h;
    const Text &v;
    Activity &c;
    int a,b,start,mod;
    Origins hits{};
    void walk(State &d,const Origins &live,int t,int slot) {
        ++c.calls;
        c.longest=max(c.longest,t-start+1);
        if(t+1==(int)v.size()) {hits=hits|live;return;}
        int x=a*(slot-1)+b;
        int row=1+(mod==82?x%82:x%mod);
        swap(d.v[0],d.v[slot]);
        int old=mod==82?locate(d,v[t+1]):int((const U*)memchr(d.v,v[t+1],mod+1)-d.v);
        const auto &pair=m.gather[row];
        for(int direction=0;direction<2;direction++) {
            int r=pair[1-direction].v[old];
            Origins allowed=live&h.bySlot[r];
            if(allowed.empty()) continue;
            State z;
            index_list(z,d,pair[direction]);
            walk(z,allowed,t+1,r);
        }
    }
    Origins test(State d,Origins initial) {
        int r=(const U*)memchr(d.v,v[start],83)-d.v;
        Origins possible=initial&h.bySlot[r];
        if(!possible.empty()) walk(d,possible,start,r);
        return hits;
    }
};

// Replacement of the printed card by the top happens at its own position.
// Therefore the list of reads in a deck without gathers can be computed
// before choosing any direction. Maintain the live position of each of
// these original slot identities under the successive scatter operations.
struct NoGather {
    Text raw;
    State identity;
    NoGather(const Packet &p,int deck,int frame,int panel=0) {
        auto d=p.start(deck,frame,panel);
        for(int i=0;i<p.n;i++) identity.v[i]=i;
        for(int j=frame;j<(int)p.panels[panel].size();j++) {
            auto it=find(d.begin(),d.end(),p.panels[panel][j]);
            raw.push_back(it-d.begin());
            iter_swap(d.begin(),it);
        }
    }
};
struct LookPos {
    const Scatter &m;
    const Layouts &h;
    const NoGather &ranks;
    Activity &c;
    const U *index;
    Origins hits{};
    void walk(const State &pos,const Origins &live,int i,int slot) {
        ++c.calls;
        c.longest=max(c.longest,i+1);
        if(i+1==(int)ranks.raw.size()) {hits=hits|live;return;}
        int old=pos.v[ranks.raw[i+1]];
        const auto &map=m.row[index[slot]];
        for(int dir=1;dir>=0;--dir) {
            int r=map[dir].v[old];
            auto possible=live&h.reconstructed[r];
            if(possible.empty()) continue;
            State next;
            index_list(next,map[dir],pos);
            walk(next,possible,i+1,r);
        }
    }
    Origins test(Origins initial) {
        auto r=ranks.raw[0];
        auto live=initial&h.reconstructed[r];
        if(!live.empty()) walk(ranks.identity,live,0,r);
        return hits;
    }
};

// Keep memoization for zero stride and the two-row stride.
Origins list_trial(const Lists &m,const Affine &s,int a,int b,Activity &c) {
    auto &v=s.p.panels[0];
    if(!a || a==41) {
        Cache cache;
        ListsFree x{m,s.h,s.p,c,a,b,&cache};
        return x.visit(s.d,s.h.all,v,s.frame,1);
    }
    LookList trial{m,s.h,v,c,a,b,s.frame,s.p.n-1};
    return trial.test(s.d,s.h.all);
}
Origins pos_trial(const Scatter &m,const Affine &s,int a,int b,Activity &c,const NoGather &ranks) {
    const auto *index=s.indices[(s.p.n-1)*b+a].data();
    if(!a || a==41) {
        Cache cache;
        PositionFree x{m,s.h,c,index,&cache};
        return x.visit(s.init,s.h.all,s.p.panels[0],s.frame,s.top,1);
    }
    LookPos trial{m,s.h,ranks,c,index};
    return trial.test(s.h.all);
}
