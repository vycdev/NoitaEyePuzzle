// Free reset tapes. Build with C++17. Slots are zero based, -1 means no bar.
#pragma once
#define PHASES
#include "../W704/relax.cpp"
#include <cstdint>
#include <functional>
#include <numeric>
#include <map>
#include <utility>
#include <limits>

using Pos=array<unsigned short,9>;
using Packet=vector<Row>;
using Group=Big;
inline Group bit(int x) {return Group(1)<<x;}
inline bool has(Group g,int x) {return x>=0 && (g&bit(x));}
inline int pop(Group g) {return __builtin_popcountll(g)+__builtin_popcountll(g>>64);}
inline int least(Group g) {
    assert(g);
    return uint64_t(g)?__builtin_ctzll(g):64+__builtin_ctzll(g>>64);
}

struct Event {int card,bar;};
struct Product {
    array<vector<Event>,9> events;
    int m;
    set<Pos> dead;
    // Once a panel finishes it imposes no constraints, even on a prefix.
    // Rejection consumes the proposal but keeps that panel at the same event.
    bool dfs(Pos pos) {
        Group allowed=~Group(0);
        bool finished=true;
        for(int i=0;i<m;i++) if(pos[i]<events[i].size()) {
            auto [x,b]=events[i][pos[i]];
            if(x==b) return false;
            allowed &= bit(x) | (b<0?0:bit(b));
            if(!allowed) return false;
            finished=false;
        }
        if(finished) return true;
        if(dead.count(pos)) return false;
        while(allowed) {
            int z=least(allowed);
            allowed &= allowed-1;
            Pos next=pos;
            for(int i=0;i<m;i++)
                if(pos[i]<events[i].size() && events[i][pos[i]].card==z) ++next[i];
            if(next!=pos && dfs(next)) return true;
        }
        dead.insert(pos);
        return false;
    }
    bool check() {
        dead.clear();
        return dfs({});
    }
    void project(const Packet& rows,int prev,Group g,Group unknown=0) {
        m=int(rows.size());
        for(int i=0;i<m;i++) {
            events[i].clear();
            int b=has(g,prev)?prev:-1;
            for(int x:rows[i]) {
                if(has(unknown,x)) break;
                if(has(g,x)) {
                    events[i].push_back({x,b});
                    b=x;
                } else b=-1;
            }
        }
    }
};

// A second method. Before a required x the language permits b* if b was
// the previous wire card and is in the subset. Then b must also be the
// last emitted member (or a virtual common frame card). Intersect the
// languages run by run. A final run may always extend.
struct Run {
    int face=-1, lo=0, hi=1000000;
};
struct Languages {
    vector<Run> joint;
    bool add(int j,int x,int length,bool flexible) {
        if(j==int(joint.size())) joint.emplace_back();
        Run& r=joint[j];
        if(r.face<0) r.face=x;
        if(x!=r.face) return false;
        r.lo=max(length,r.lo);
        if(!flexible) r.hi=min(length,r.hi);
        return r.lo<=r.hi;
    }
    bool test(const Packet& rows,int prev,Group members,Group decided) {
        joint.clear();
        for(const Row& wire:rows) {
            int last=has(members,prev)?prev:-1;
            int len=last>=0, run=0, p=prev;
            for(int y:wire) {
                if(!has(decided,y)) break;
                if(has(members,y)) {
                    if(y==p) return false;
                    if(y!=last) {
                        if(len && !add(run++,last,len,p==last)) return false;
                        len=0;
                        last=y;
                    }
                    ++len;
                }
                p=y;
            }
            if(len && !add(run,last,len,true)) return false;
        }
        return true;
    }
};

struct Totals {
    long nodes=0,prunes=0,limit;
    Group mass=0;
    int high;
    array<long,84> sizes{};
    bool limited=false;
    function<void(Group)> accept;
    bool enter() {
        if(nodes==limit) return !(limited=true);
        ++nodes;
        return true;
    }
    void reject(int left) {
        ++prunes;
        mass+=bit(left);
    }
    void emit(Group g) {
        ++mass;
        ++sizes[pop(g)];
        if(g && accept) accept(g);
    }
    void show(int n) const {
        if(!limited) assert(mass==bit(n));
        cout<<limited<<" "<<nodes<<" "<<prunes<<" "<<decimal(mass);
        for(int i=0;i<=n;++i) cout<<" "<<sizes[i];
        cout<<'\n';
    }
};

// W704/relax.cpp first-appearance branching. At the shortest determined
// local projection take the first unassigned wire label, breaking ties by
// wire index. Prefixes stop BEFORE the first undecided membership.
struct Prefix:Search {
    Product prod;
    Totals out;
    void walk(int left,Group g) {
        if(!out.enter()) return;
        if(pop(g)>out.high) return out.reject(left);
        int next=-1;
        if(prev>=0 && !status[prev]) next=prev;
        else {
            pair<int,int> best{1000000,1000000};
            prod.m=m;
            for(int i=0;i<m;i++) {
                auto& v=prod.events[i];
                v.clear();
                int b=has(g,prev)?prev:-1;
                int t=0;
                for(int x:panels[i]) {
                    if(!status[x]) {
                        pair<int,int> key{int(v.size()),t};
                        if(key<best) {next=x;best=key;}
                        break;
                    }
                    if(status[x]>0) {
                        v.push_back({x,b});
                        b=x;
                    } else b=-1;
                    ++t;
                }
            }
            if(!prod.check()) return out.reject(left);
        }
        if(!left) return out.emit(g);
        if(next<0) next=least((bit(n)-1)&~decided);
        decided|=bit(next);
        for(int v:{-1,1}) {
            status[next]=v;
            walk(left-1,v>0?g|bit(next):g);
            if(out.limited) return;
        }
        decided^=bit(next);
        status[next]=0;
    }
    Group decided=0;
};

// Independent enumeration by the earliest wire time over all panels,
// reversing panel ties. No knowledge of cursor tuples.
struct Ordered {
    Packet rows;
    Row order;
    int prev,n;
    Languages lang;
    Totals out;
    void walk(int d,Group members,Group known) {
        if(!out.enter()) return;
        if(pop(members)>out.high || !lang.test(rows,prev,members,known))
            return out.reject(n-d);
        if(d==n) return out.emit(members);
        Group b=bit(order[d]);
        walk(d+1,members|b,known|b);
        if(!out.limited) walk(d+1,members,known|b);
    }
    void solve() {
        Group used=0;
        auto add=[&](int x){
            if(!has(used,x)) {
                order.push_back(x);
                used|=bit(x);
            }
        };
        if(prev>=0) add(prev);
        reverse(rows.begin(),rows.end());
        size_t length=0;
        for(const auto& r:rows) length=max(length,r.size());
        for(size_t t=0;t<length;t++) for(const auto& r:rows) if(t<r.size()) add(r[t]);
        for(int x=n-1;x>=0;--x) add(x);
        walk(0,0,0);
    }
};
