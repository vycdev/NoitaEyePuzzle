// Dictionary-bounded compatibility. No search outside the finite edit balls.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <cstring>
#include <iostream>
#include <map>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using U = unsigned char;
using Mask = uint32_t;
using Deck = array<U,83>;
using Cuts = array<int8_t,30>;
using Count = uint64_t;

// A singleton suffix is represented by -(1 + position of its next letter).
// Multi-offset prefixes share a node. Stop at the greatest length requested.
struct Index {
    struct Node { int start, end; };
    struct Edge { int child, c; };
    string text;
    vector<Node> nodes;
    vector<Edge> edges;
    vector<int> order;
    int N, depth, root;

    int build(int lo, int hi, int t) {
        if (hi-lo==1) return -1-order[lo]-t;
        int id = int(nodes.size());
        int first = int(edges.size());
        nodes.push_back({first,first});
        if (t==depth) return id;
        int split[32], labels[31], count=0;
        for (int i=lo; i<hi;) {
            int c = U(text[order[i]+t]);
            if (c==255) break;
            labels[count]=c;
            split[count++]=i;
            do ++i; while (i<hi && U(text[order[i]+t])==c);
            split[count]=i;
        }
        edges.resize(first+count);
        nodes[id].end=first+count;
        for (int j=0;j<count;++j) {
            int child = build(split[j],split[j+1],t+1);
            edges[first+j]={child,labels[j]};
        }
        return id;
    }
    Index(string s, int depth): text(s), N(int(s.size())), depth(depth) {
        text.append(depth+1,char(255));
        order.resize(N);
        iota(order.begin(),order.end(),0);
        sort(order.begin(),order.end(),[&](int a,int b) {
            return memcmp(text.data()+a,text.data()+b,depth)<0;
        });
        root = build(0,N,0);
    }
    struct Range {
        const Edge *a,*b;
        const Edge* begin() const { return a; }
        const Edge* end() const { return b; }
    };
    Range children(int id, Edge &tmp) const {
        if (id < 0) {
            int i=-1-id;
            tmp={id-1,U(text[i])};
            return {&tmp,&tmp+(i<N)};
        }
        auto k=nodes[id];
        return {edges.data()+k.start,edges.data()+k.end};
    }
};

struct Solution {
    Cuts binding;
    int cost;
    bool operator==(const Solution& y) const {return binding==y.binding && cost==y.cost;}
};
using Hits = map<string,Solution>;
struct Trace {
    Hits hits;
    Count nodes=0;
    int best=0;
    string word;
    Cuts bound;
    int length, budget;
    Trace(int n,int d):word(n,0),length(n),budget(d){bound.fill(-1);}
    bool visit(int t,int e) {
        nodes++;
        best=max(best,t);
        if(t!=length) return false;
        auto r=hits.emplace(word,Solution{bound,budget-e});
        auto &v=r.first->second;
        assert(v.binding==bound);
        v.cost=min(v.cost,budget-e);
        return true;
    }
};

struct Table {
    int m,n,M,safe;
    Deck deck,Q,iq,site;
    int byslot[83];
    Deck action[83], backward[83];
    int k_of[83],id_of[83];
    bool dom[31][83]{};
    Mask mask[31][83]{}, fixed[83][83]{};
    void init() {
        fill(byslot,byslot+m,-1);
        fill(id_of,id_of+m,-1);
        for(int i=0;i<n;++i) byslot[site[i]]=i;
        for(int j=0;j<m;++j) iq[Q[j]]=j;
        for(int h=0;h<M;h++) {
            int k=iq[action[h][0]];
            assert(id_of[k]==-1);
            k_of[h]=k;
            id_of[k]=h;
            for(int j=0;j<m;++j) {
                assert(action[h][j]==Q[(j+k)%m]);
                backward[h][action[h][j]]=j;
            }
            for(int p=0;p<n;++p) {
                bool ok=true;
                for(int r=0;r<n;r++) if(action[h][site[r]]==site[p]) ok=false;
                dom[p][h] = ok || !safe;
            }
        }
        for(int s=0;s<m;++s) for(int a=0;a<n;++a) {
            int k=(s-site[a]+m)%m;
            if(id_of[k]<0) continue;
            fixed[s][k]=1u<<a;
            for(int p=0;p<n;++p) {
                int test=(iq[site[p]]+m-k)%m;
                bool ok=(!safe || byslot[test]<0);
                assert(ok==dom[p][id_of[k]]);
                if(ok) mask[p][s]|=1u<<a;
            }
        }
    }
};

// Traverse dictionary edit scripts first. Carry only the old positions
// of the as-yet-unseen wire. Each prescribed next letter forces a rotation.
struct Forced : Trace {
    const Index& book;
    const Table& b;
    Deck positions[49]{};
    Forced(const Index& x,const Table& b,const string& ct,int e)
        :Trace(int(ct.size()),e),book(x),b(b) {
        for(int i=0;i<length;++i) positions[0][i]=find(b.deck.begin(),b.deck.begin()+b.m,U(ct[i]))-b.deck.begin();
        walk(book.root,0,e,b.n);
    }
    void go(int child,int a,int t,int e,int p,int s) {
        word[t]=char(a);
        if (!t) {
            positions[1]=positions[0];
            walk(child,1,e,a);
            return;
        }
        int k=s-b.site[a];
        if(k<0) k+=b.m;
        auto prev=bound[p];
        bound[p]=k;
        for(int j=t+1;j<length;++j) {
            int u=b.iq[positions[t][j]]-k;
            positions[t+1][j]=u<0?u+b.m:u;
        }
        walk(child,t+1,e,a);
        bound[p]=prev;
    }
    void walk(int v,int t,int e,int p) {
        if(visit(t,e)) return;
        int s=b.iq[positions[t][t]];
        Mask valid;
        if(!t) {
            int a=b.byslot[positions[t][t]];
            if(a<0) return;
            valid=1u<<a;
        } else valid=bound[p]<0?b.mask[p][s]:b.fixed[s][bound[p]];
        if(!valid) return;
        Index::Edge tmp;
        for(auto edge:book.children(v,tmp)) {
            Mask same=1u<<edge.c;
            if(valid & same) go(edge.child,edge.c,t,e,p,s);
            if(e) {
                walk(edge.child,t,e-1,p);
                for(Mask h=valid&~same;h;h&=h-1)
                    go(edge.child,__builtin_ctz(h),t,e-1,p,s);
            }
        }
        if(e) for(Mask h=valid;h;h&=h-1)
            go(v,__builtin_ctz(h),t,e-1,p,s);
    }
};

// Replay via the physical deck. Try every action on the menu at a
// transition, then test the resulting letter against the source index.
// A run of deletions can occur before any emitted letter.
struct Physical : Trace {
    const Index& book;
    const Table& b;
    const string& ct;
    Deck decks[49]{};
    Physical(const Index& x,const Table& b,const string& y,int e)
        :Trace(int(y.size()),e),book(x),b(b),ct(y) {
        decks[0]=b.deck;
        decks[1]=b.deck;
        walk(book.root,0,e);
    }
    void consume(int v,int t,int e,int a) {
        if(e) walk(v,t+1,e-1);
        Index::Edge tmp;
        for(auto [child,c]:book.children(v,tmp)) {
            if(c==a) walk(child,t+1,e);
            else if(e) walk(child,t+1,e-1);
            if(e) consume(child,t,e-1,a);
        }
    }
    void walk(int v,int t,int e) {
        if(visit(t,e)) return;
        int slot=0;
        while(decks[t][slot]!=U(ct[t])) ++slot;
        if(!t) {
            for(int a=0;a<b.n;++a) if(b.site[a]==slot) {
                word[0]=a;
                consume(v,t,e,a);
            }
            return;
        }
        int p=word[t-1];
        int old=bound[p];
        for(int h=0;h<b.M;++h) {
            if(!b.dom[p][h] || (old>=0 && old!=b.k_of[h])) continue;
            int a=b.byslot[b.backward[h][slot]];
            if(a<0) continue;
            if(!e) {
                // In the exact tail discard absent letters before gathering.
                Index::Edge tmp;
                bool ok=false;
                for(auto edge:book.children(v,tmp)) if(edge.c==a){ok=true;break;}
                if(!ok) continue;
            }
            for(int j=0;j<b.m;++j) decks[t+1][j]=decks[t][b.action[h][j]];
            word[t]=a;
            bound[p]=b.k_of[h];
            consume(v,t,e,a);
            bound[p]=old;
        }
    }
};

bool agree(const Solution& x, const Solution& y, int n) {
    for(int a=0;a<n;++a) if(x.binding[a]>=0 && y.binding[a]>=0 &&
                            x.binding[a]!=y.binding[a]) return false;
    return true;
}
string unpack() {
    string s;
    cin>>s;
    for(char &c:s) c-=33;
    return s;
}
void read(Deck &d,int n) {
    auto s=unpack();
    assert(s.size()==size_t(n));
    copy(s.begin(),s.end(),d.begin());
}
Count fingerprint(const Hits& hits) {
    Count total=0;
    for(auto &[w,o]:hits) {
        Count v=1;
        for(int c:w) v=131*v+c+1;
        total+=v*7+o.cost;
    }
    return total;
}
#ifndef W696_LIBRARY
int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int m,n,L,packets;
    while(cin>>m>>n>>L>>packets) {
        Index index(unpack(),L);
        for(int i=0;i<packets;++i) {
            Table b{};
            b.m=m; b.n=n;
            int e;
            cin>>e>>b.safe>>b.M;
            read(b.deck,m);
            read(b.site,n);
            read(b.Q,m);
            for(int h=0;h<b.M;++h) read(b.action[h],m);
            Hits pool[2];
            for(int side=0;side<2;++side) {
                auto ct=unpack();
                assert(int(ct.size())+e<=L && ct.size()<=48);
                if(!side) b.init();
                Forced f(index,b,ct,e);
                Physical p(index,b,ct,e);
                assert(f.hits==p.hits && f.best==p.best);
                string expected=unpack();
                if(U(expected[0])!=90) assert(f.hits.count(expected));
                cout<<f.best<<' '<<f.nodes<<' '<<p.nodes<<' '<<f.hits.size()<<' '<<fingerprint(f.hits)<<' ';
                pool[side].swap(f.hits);
            }
            Count checks=0, pairs=0;
            int best=999;
            bool cap=false;
            for(auto &[u,x]:pool[0]) {
                for(auto &[v,y]:pool[1]) {
                    if(checks==2000000){cap=true;break;}
                    ++checks;
                    bool allowed=agree(x,y,n);
                    map<int,int> merged;
                    bool ok=true;
                    for(auto z:{x,y}) for(int r=0;r<n;++r) if(z.binding[r]>=0) {
                        auto w=merged.emplace(r,z.binding[r]);
                        if(w.first->second!=z.binding[r]) ok=false;
                    }
                    assert(ok==allowed);
                    if(allowed) {
                        ++pairs;
                        best=min(best,x.cost+y.cost);
                    }
                }
                if(cap) break;
            }
            cout<<checks<<' '<<pairs<<' '<<best<<' '<<cap<<'\n'<<flush;
        }
    }
}
#endif
