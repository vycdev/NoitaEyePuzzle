#pragma once
#include "model.hpp"

// Track each physical card's location. Combine exchange and scatter
// in a map from old slot to new slot. Never construct a live deck.
struct Positions {
    State scatter[83][2];
    Positions(const Table &q,int rev,int n=83) {
        for(int i=0;i<n-1;i++) {
            int r=rev?n-1-i:i+1;
            for(int old=0;old<n;old++) {
                if(old==r) continue;  // the read card is now at 0
                int tail=(old?old:r)-1;
                auto it=find(q[i].begin(),q[i].begin()+n-1,tail);
                assert(it!=q[i].begin()+n-1);
                scatter[r][0].v[old]=1+(it-q[i].begin());
                scatter[r][1].v[old]=1+q[i][tail];
            }
        }
    }
    State reset(const Packet &p,int b,int frame,int panel=0) const {
        State pos;
        for(int j=0;j<p.n;j++) pos.v[p.initial[b][j]]=j;
        if(frame==3) swap(pos.v[p.initial[b][0]],pos.v[p.panels[panel][2]]);
        return pos;
    }
    State advance(const State &pos,int slot,int bit) const {
        State out;
        index_list(out,scatter[slot][bit],pos);
        return out;
    }
    Literal literal(const Packet &p,int b,int frame,int panel,Bits bits,const Text &slots) const {
        bool allow[83]{};
        for(int r:slots) allow[r]=true;
        State pos=reset(p,b,frame,panel);
        int t=0;
        for(auto it=p.panels[panel].begin()+frame;it!=p.panels[panel].end();++it) {
            U r=pos.v[*it];
            if(!allow[r]) return {U(t),r};
            pos=advance(pos,r,bits(r));
            t++;
        }
        return {U(t),255};
    }
    Result check(const Packet &p,int b,int frame,Bits bits,int width,Text *reads=nullptr) const {
        int count=0,t=0;
        bool used[83]{};
        Result z;
        for(int panel=0;panel<(int)p.panels.size();panel++) {
            State pos=reset(p,b,frame,panel);
            for(auto it=p.panels[panel].begin()+frame;it!=p.panels[panel].end();++it) {
                ++t;
                U r=pos.v[*it];
                if(!r) {
                    if(!z.over27) z.over27=t;
                    if(!z.over30) z.over30=t;
                    z.end=t;
                    return z;
                }
                if(!used[r]) {
                    used[r]=true;
                    ++count;
                    if(count==28) z.over27=t;
                    if(count==31) z.over30=t;
                    if(count>width) {
                        z.end=t;
                        z.slot=r;
                        return z;
                    }
                }
                if(reads) reads->push_back(r);
                pos=advance(pos,r,bits(r));
            }
        }
        return z;
    }
};

// Forward witness check. W714 Setting::move with the two rows for this slot.
// Passing prefixes of length zero need no card moves.
void replay(const Table &q,int rev,const Packet &p,int b,int frame,Bits bits,
            const Text &reads,int startPanel=0) {
    auto it=reads.begin();
    for(int panel=startPanel;panel<(int)p.panels.size() && it!=reads.end();panel++) {
        Deck d=p.start(b,frame,panel);
        const auto &v=p.panels[panel];
        Text rebuilt(v.begin(),v.begin()+frame);
        for(int j=frame;j<(int)v.size() && it!=reads.end();j++) {
            int r=*it++;
            assert(r && r<p.n);
            rebuilt.push_back(d[r]);
            const auto &row=q[rev?p.n-1-r:r-1];
            Setting s{};
            for(int k=1;k<p.n;k++) {
                s.q[0][k]=row[k-1]+1;
                s.q[1][row[k-1]+1]=k;
            }
            d=s.move(d,r,bits(r));
        }
        assert(equal(rebuilt.begin(),rebuilt.end(),v.begin()));
    }
    assert(it==reads.end());
}
