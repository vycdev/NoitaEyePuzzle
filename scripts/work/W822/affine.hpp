#pragma once
#include "prefix.hpp"
#include "positions.hpp"

// Families are indexed by interval starts in three different coordinates.
// Empty bits and barred slots have no starts.
using Mask=__uint128_t;
inline Mask flag(int i) {return Mask(1)<<i;}
inline int count(Mask x) {return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
struct Origins {
    Mask compact=0,spread27=0,spread30=0;
    bool empty() const {return !(compact|spread27|spread30);}
    bool operator==(const Origins &b) const {
        return compact==b.compact && spread27==b.spread27 && spread30==b.spread30;
    }
    Origins operator&(const Origins &b) const {
        return {compact&b.compact,spread27&b.spread27,spread30&b.spread30};
    }
    Origins operator|(const Origins &b) const {
        return {compact|b.compact,spread27|b.spread27,spread30|b.spread30};
    }
    Origins operator^(const Origins &b) const {
        return {compact^b.compact,spread27^b.spread27,spread30^b.spread30};
    }
    int size() const {return count(compact)+count(spread27)+count(spread30);}
    Mask &at(int k) {return k==0?compact:k==1?spread27:spread30;}
};
struct Layouts {
    Origins all,bySlot[83]{},reconstructed[83]{};
    int mod[3],width[3],mult[3];
    Layouts(bool tiny=false) {
        set<Mask> sets;
        for(int k=0;k<3;k++) {
            int m=tiny?(k==2?3:6):(k==2?41:82);
            int a=tiny?(k?5:1):(k==0?1:k==1?27:15);
            int w=tiny?(k==2?1:3):(k==2?18:37);
            mod[k]=m;width[k]=w;mult[k]=a;
            all.at(k)=flag(m)-1;
            for(int start=0;start<m;start++) {
                Mask mask=0;
                for(int r=1;r<=(tiny?6:82);r++) if((m+(r-1)*a-start)%m<w) {
                    bySlot[r].at(k)|=flag(start);
                    mask|=flag(r);
                }
                sets.insert(mask);
            }
            // Invert the multiplier, then step along the included interval.
            int step=1;
            while((a*step)%m!=1) ++step;
            for(int origin=0;origin<m;origin++) for(int j=0;j<w;j++) {
                int r=1+step*((origin+j)%m)%m;
                reconstructed[r].at(k)|=flag(origin);
                if(k==2) reconstructed[r+m].at(k)|=flag(origin);
            }
        }
        for(int r=0;r<83;r++) assert(bySlot[r]==reconstructed[r]);
        if(tiny) return;
        assert(sets.size()==205);
        for(int n:{27,30}) for(int type:{0,1}) for(int shift=0;shift<82;shift++) {
            Mask desired=0;
            for(int j=0;j<n;j++) desired|=flag(1+(shift+(type?82*j/n:j))%82);
            assert(any_of(sets.begin(),sets.end(),[desired](Mask x){return !(desired&~x);}));
        }
    }
};

struct Activity {
    I repeats=0;
    I calls=0,spelled=0,passes[9]{},types[3]{},by_stride[4]{};
    int longest=0;
    void print() const {
        cout<<" "<<calls<<" "<<spelled<<" "<<longest;
        for(auto n:passes) cout<<" "<<n;
        for(auto n:types) cout<<" "<<n;
        for(auto n:by_stride) cout<<" "<<n;
    }
};
// It is safe to skip a repeated (clock, full state, origin) in a
// depth-first OR search: the earlier visit has already supplied every hit.
struct Cache {
    map<pair<int,Deck>,Origins> seen;
    I repeats=0;
    Origins unseen(const State &d,int t,Origins live) {
        Deck key;
        copy_n(d.v,83,key.begin());
        auto &prior=seen[{t,key}];
        Origins overlap=prior&live;
        if(!overlap.empty()) ++repeats;
        prior=prior|live;
        return live^overlap;
    }
};
struct ListsFree {
    const Lists &m;
    const Layouts &h;
    const Packet &p;
    Activity &c;
    int a,b;
    Cache *cache=nullptr;
    Origins visit(State d,Origins live,const Text &v,int i,int depth) {
        ++c.calls;
        int r=(const U*)memchr(d.v,v[i],83)-d.v;
        live=live&h.bySlot[r];
        if(cache && depth>=6 && !live.empty()) live=cache->unseen(d,i,live);
        if(live.empty()) return {};
        c.longest=max(c.longest,depth);
        if(i+1==(int)v.size()) return live;
        int row=(a*(r-1)+b)%(p.n-1)+1;
        swap(d.v[0],d.v[r]);
        State z;
        index_list(z,d,m.gather[row][0]);
        auto direct=visit(z,live,v,i+1,depth+1);
        if(direct==live) return direct;
        index_list(z,d,m.gather[row][1]);
        auto inverse=visit(z,live^direct,v,i+1,depth+1);
        return direct|inverse;
    }
};

struct Scatter {
    State row[82][2];
    explicit Scatter(const Table &q,int n=83) {
        for(int j=0;j<n-1;j++) for(int x=1;x<n;x++) {
            auto source=q[j][x-1]+1;
            row[j][1].v[x]=source;
            row[j][0].v[source]=x;
        }
    }
};
struct PositionFree {
    const Scatter &m;
    const Layouts &h;
    Activity &c;
    const U *index;
    Cache *cache=nullptr;
    Origins visit(State pos,Origins live,const Text &v,int t,int previous,int length) {
        ++c.calls;
        U glyph=v[t];
        int slot=pos.v[glyph];
        live=h.reconstructed[slot]&live;
        if(cache && length>=6 && !live.empty()) live=cache->unseen(pos,t,live);
        if(live.empty()) return {};
        c.longest=max(c.longest,length);
        if(++t==(int)v.size()) return live;
        assert(!pos.v[previous]);
        pos.v[glyph]=0;
        pos.v[previous]=slot;
        int row=index[slot];
        State next;
        index_list(next,m.row[row][1],pos);
        auto inverse=visit(next,live,v,t,glyph,length+1);
        if(inverse==live) return inverse;
        index_list(next,m.row[row][0],pos);
        return inverse|visit(next,live^inverse,v,t,glyph,length+1);
    }
};

// For each surviving origin spell back a full successful panel with physical
// swaps. Short-circuit only when a spelling reaches the end.
bool verify(Deck d,const Table &q,const Packet &p,int a,int b,const Layouts &h,
            int k,int origin,const Text &v,int i,set<pair<int,Deck>> &seen) {
    if(!seen.insert({i,d}).second) return false;
    auto it=find(d.begin(),d.begin()+p.n,v[i]);
    int r=it-d.begin();
    if(!r || (h.mod[k]+h.mult[k]*(r-1)-origin)%h.mod[k]>=h.width[k]) return false;
    assert(d[r]==v[i]);
    if(++i==(int)v.size()) return true;
    iter_swap(d.begin(),it);
    auto &perm=q[(a*(r-1)+b)%(p.n-1)];
    for(int dir:{0,1}) {
        Deck next=d;
        for(int j=1;j<p.n;j++) {
            int x=j,y=1+perm[j-1];
            if(dir) swap(x,y);
            next[x]=d[y];
        }
        if(verify(next,q,p,a,b,h,k,origin,v,i,seen)) return true;
    }
    return false;
}

struct Affine {
    const Table &q;
    const Layouts &h;
    const Packet &p;
    int deck,frame;
    State d,init;
    int top;
    vector<vector<U>> indices;
    Affine(const Table &table,const Layouts &layout,const Packet &packet,int b,int f):
           q(table),h(layout),p(packet),deck(b),frame(f) {
        d=aslist(p.start(deck,frame));
        for(int i=0;i<p.n;i++) init.v[p.initial[deck][i]]=i;
        top=p.initial[deck][0];
        if(frame==3) {
            int t=p.panels[0][2];
            swap(init.v[t],init.v[top]);
            top=t;
        }
        int n=p.n-1;
        indices.resize(n*n,vector<U>(p.n));
        for(int a=0;a<n;a++) for(int offset=0;offset<n;offset++) {
            int value=offset;
            for(int r=1;r<=n;r++) {
                indices[offset*n+a][r]=value;
                value+=a;
                if(value>=n) value-=n;
            }
        }
    }
    Origins run(const Lists &lists,const Scatter &scatter,int a,int b,Activity &l,Activity &r,
                Timer *left=nullptr,Timer *right=nullptr) const {
        ListsFree x{lists,h,p,l,a,b};
        PositionFree y{scatter,h,r,indices[b*(p.n-1)+a].data()};
        auto live=h.all;
        for(int j=0;j<(int)p.panels.size() && !live.empty();j++) {
            Cache first,second;
            x.cache=&first;
            y.cache=&second;
            if(left) left->start();
            auto out=x.visit(d,live,p.panels[j],frame,1);
            if(left) left->stop();
            if(right) right->start();
            auto check=y.visit(init,live,p.panels[j],frame,top,1);
            assert(out==check);
            if(!out.empty()) {
                l.passes[j]+=out.size();
                if(!j) l.by_stride[a==0?0:a==41?1:a%2==0?2:3]+=out.size();
                for(int k=0;k<3;k++) {
                    if(!j) l.types[k]+=count(out.at(k));
                    for(int i=0;i<h.mod[k];i++) if(out.at(k)&flag(i)) {
                        set<pair<int,Deck>> seen;
                        assert(verify(p.start(deck,frame,j),q,p,a,b,h,k,i,p.panels[j],frame,seen));
                        ++r.spelled;
                    }
                }
            }
            if(right) right->stop();
            l.repeats+=first.repeats; r.repeats+=second.repeats;
            live=out;
        }
        return live;
    }
};
