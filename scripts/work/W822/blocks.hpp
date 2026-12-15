#pragma once
#include "prefix.hpp"
#include "positions.hpp"

// Bits refer to points in the *transformed* circle.
using Ring=__uint128_t;
inline Ring bit(int i){return Ring(1)<<i;}
inline int low(Ring m) {
    return uint64_t(m)?__builtin_ctzll(m):64+__builtin_ctzll(m>>64);
}
inline int high(Ring m) {
    return uint64_t(m>>64)?127-__builtin_clzll(m>>64):63-__builtin_clzll(m);
}
struct Shape {
    int length=82,wide=37,narrow=30;
    int mask(int two,int three) const {return int(two<=wide)+2*(three<=narrow);}
};

// Physical route. Splitting a gap changes only two distances. Store one
// distance per left endpoint, counted by length for fast top-three queries.
struct Gaps {
    Shape s;
    Ring occupied=0,present=0;
    int freq[83]{};
    explicit Gaps(Shape shape):s(shape) {}
    void add(int v) { freq[v]++; present|=bit(v); }
    void remove(int v) { if(!--freq[v]) present^=bit(v); }
    struct Delta {int x,l,r;};
    Delta insert(int x) {
        if(!occupied) {
            occupied=bit(x);
            add(s.length-1);
            return {x,-1,-1};
        }
        Ring left=occupied&(bit(x)-1),right=occupied^left;
        int previous=left?high(left):high(right)-s.length;
        int next=right?low(right):low(left)+s.length;
        int a=x-previous-1,b=next-x-1;
        remove(a+b+1);
        add(a);add(b);
        occupied|=bit(x);
        return {x,a,b};
    }
    void undo(Delta d) {
        occupied^=bit(d.x);
        if(d.l<0) remove(s.length-1);
        else { remove(d.l);remove(d.r);add(d.l+d.r+1); }
    }
    int classify() const {
        Ring p=present;
        int i=high(p);
        if(freq[i]==1) p^=bit(i);
        int j=p?high(p):0;
        if(p && freq[j]==1+(i==j)) p^=bit(j);
        int k=p?high(p):0;
        return s.mask(s.length-i-j,s.length-i-j-k);
    }
};

// Position route. Some optimal cover can cut at a longest empty arc
// (exchange it for a shorter omitted arc). On the line, either extend
// the last interval or start another one. The DP costs include both ends.
int linear(Ring occupied,Shape s) {
    int first=low(occupied),last=high(occupied);
    int gap=first+s.length-last,cut=first,previous=first;
    for(Ring rest=occupied&(occupied-1);rest;rest&=rest-1) {
        int x=low(rest);
        if(x-previous>gap) {gap=x-previous;cut=x;}
        previous=x;
    }
    Ring sorted=(occupied>>cut)|((occupied&(bit(cut)-1))<<(s.length-cut));
    int one=1,two=1,three=1,prior=0;
    for(sorted&=sorted-1;sorted;sorted&=sorted-1) {
        int x=low(sorted);
        int delta=x-prior;
        three=min(three+delta,two+1);
        two=min(two+delta,one+1);
        one+=delta;
        prior=x;
    }
    return s.mask(two,three);
}

struct Outcomes {
    int e1=0,joint=0;
    int deepest[2]={},debut[2]={}; // deepest legal prefix, latest first contradiction
    bool operator==(const Outcomes &v) const {
        return e1==v.e1 && joint==v.joint
               && equal(debut,debut+2,v.debut);
    }
};
struct Work {
    I calls=0,decisions=0,checked=0;
    int bars=0,peak=0;
    I e1[2]{},joint[2]{},last[2]{};
    void add(Outcomes z) {
        for(int i=0;i<2;++i) {
            e1[i]+=z.e1>>i&1;
            joint[i]+=z.joint>>i&1;
            last[i]=max<I>(last[i],z.debut[i]);
        }
    }
    void write() const {
        cout<<" "<<calls<<" "<<decisions<<" "<<checked<<" "<<bars<<" "<<peak;
        for(int i=0;i<2;i++) cout<<" "<<e1[i]<<" "<<joint[i]<<" "<<last[i];
    }
};

struct Problem {
    const Packet &p;
    const Table &q;
    int rev,b,frame,slope;
    Shape shape;
    int e1() const {return p.panels[0].size()-frame;}
    void check(const U *bits,bool first,int mask,Work &cost) const {
        Ring seen=0;
        for(int panel=0;panel<(first?1:int(p.panels.size()));panel++) {
            Deck d=p.start(b,frame,panel);
            const auto &v=p.panels[panel];
            Text wire(v.begin(),v.begin()+frame);
            for(int j=frame;j<(int)v.size();j++) {
                int r=find(d.begin(),d.begin()+p.n,v[j])-d.begin();
                assert(r && r<p.n);
                seen|=bit(((r-1)*slope)%shape.length);
                wire.push_back(d[r]);
                swap(d[0],d[r]);
                auto prev=d;
                for(int k=1;k<p.n;k++) {
                    int x=k,y=q[rev?p.n-1-r:r-1][k-1]+1;
                    if(bits[r]) swap(x,y);
                    d[x]=prev[y];
                }
            }
            assert(wire==v);
        }
        assert((linear(seen,shape)&mask)==mask);
        ++cost.checked;
    }
};

struct BlockLists {
    const Problem &problem;
    const Lists &m;
    Work &cost;
    Tree &tree;
    Gaps gaps;
    Outcomes z;
    U bitval[83]{},point[83]{};
    int first;
    BlockLists(const Problem &p,const Lists &moves,Work &c,Tree &t):
        problem(p),m(moves),cost(c),tree(t),gaps(p.shape),first(p.e1()) {
        for(int r=1;r<p.p.n;r++) point[r]=(r-1)*p.slope%p.shape.length;
    }
    void walk(int edge,int allowed) {
        ++cost.calls;
        auto e=tree.edges[edge];
        auto &d=tree.after[e.parent];
        int r=(const U*)memchr(d.v,e.glyph,83)-d.v;
        if(!r) {++cost.bars;return;}
        int x=point[r];
        bool fresh=!(gaps.occupied&bit(x));
        Gaps::Delta delta{};
        if(fresh) {
            delta=gaps.insert(x);
            int next=allowed&gaps.classify();
            if((allowed^next)&1) z.debut[0]=max(z.debut[0],e.when);
            if((allowed^next)&2) z.debut[1]=max(z.debut[1],e.when);
            allowed=next;
        }
        if(allowed) {
            if(allowed&1) z.deepest[0]=max(z.deepest[0],e.when);
            if(allowed&2) z.deepest[1]=max(z.deepest[1],e.when);
            if(e.when==first && (allowed&~z.e1)) {
                problem.check(bitval,true,allowed,cost);
                z.e1|=allowed;
            }
            if(edge+1==tree.size) {
                if(allowed&~z.joint) problem.check(bitval,false,allowed,cost);
                z.joint|=allowed;
            } else {
                if(fresh) {++cost.decisions;bitval[r]=0;}
                tree.after[edge]=m.move(d,r,bitval[r]);
                walk(edge+1,allowed);
                if(fresh) {
                    bitval[r]=1;
                    tree.after[edge]=m.move(d,r,1);
                    walk(edge+1,allowed);
                }
            }
        }
        if(fresh) gaps.undo(delta);
    }
    Outcomes solve() {
        tree.after[0]=aslist(problem.p.start(problem.b,problem.frame));
        auto initial=cost.calls;
        walk(1,3);
        assert(!gaps.present && !gaps.occupied);
        cost.peak=max(cost.peak,int(cost.calls-initial));
        cost.add(z);
        return z;
    }
};

struct BlockPos {
    const Problem &problem;
    const Positions &m;
    Work &cost;
    State initial;
    Outcomes z;
    U direction[83]{};
    Ring value[83]{};
    BlockPos(const Problem &p,const Positions &moves,Work &c):
        problem(p),m(moves),cost(c),initial(m.reset(p.p,p.b,p.frame)) {
        int residue=0;
        for(int r=1;r<p.p.n;r++) {
            value[r]=bit(residue);
            residue=(residue+p.slope)%p.shape.length;
        }
    }
    void step(const State &pos,int panel,int at,int when,Ring used,int live) {
        ++cost.calls;
        int r=pos.v[problem.p.panels[panel][at]];
        if(!r) {++cost.bars;return;}
        bool unset=!(used&value[r]);
        if(unset) {
            used|=value[r];
            int fits=linear(used,problem.shape);
            for(int i=0;i<2;i++) if((live&~fits)>>i&1) z.debut[i]=max(z.debut[i],when);
            live&=fits;
            if(!live) return;
        }
        for(int i=0;i<2;i++) if(live>>i&1) z.deepest[i]=max(z.deepest[i],when);
        if(++at==(int)problem.p.panels[panel].size()) {
            if(!panel && (live&~z.e1)) {
                problem.check(direction,true,live,cost);
                z.e1|=live;
            }
            ++panel;
            at=problem.frame;
            if(panel==(int)problem.p.panels.size()) {
                if(live&~z.joint) problem.check(direction,false,live,cost);
                z.joint|=live;
                return;
            }
        }
        if(unset) ++cost.decisions;
        for(int a=unset?1:direction[r];a>=0;--a) {
            direction[r]=a;
            auto next=at==problem.frame?initial:m.advance(pos,r,a);
            step(next,panel,at,when+1,used,live);
            if(!unset) break;
        }
    }
    Outcomes solve() {
        auto initial_calls=cost.calls;
        step(initial,0,problem.frame,1,0,3);
        cost.peak=max(cost.peak,int(cost.calls-initial_calls));
        cost.add(z);
        return z;
    }
};
