// Follow-up 6. Every contiguous offset, arbitrary space insertion.
// Adapt W714's trie idea to actual names. A space consumes no source letter.
#include "banks.hpp"
#include <set>
#include <cstring>
#include <ctime>
using namespace std;

struct WordTree {
    struct Node { int child=0, next=0, count=0, letter=-1; };
    vector<Node> tree;
    int nread;
    WordTree(const Byte *text, int len, int starts, int n) : tree(1), nread(n) {
        tree.reserve(1+starts*n);
        for(int i=0;i<starts;++i) {
            int v=0;
            for(int j=i;j<min(i+n,len);++j) {
                int w=tree[v].child;
                while(w && tree[w].letter!=text[j]) w=tree[w].next;
                if(!w) {
                    w=tree.size();
                    tree.push_back(Node{0,tree[v].child,0,text[j]});
                    tree[v].child=w;
                }
                ++tree[w].count;
                v=w;
            }
        }
        tree[0].count=1; // all-space word
    }
};

struct Mission {
    const WordTree &tree;
    int n, space;
    const Byte *b,*s,*x,*y,*wire;
    int inv[83],orig[83],latest[83];
    set<pair<int,unsigned>> hits;
    long long visits=0;
    int best=0;
    double limit;
    clock_t start=clock();
    Mission(const WordTree &trie,const Byte *p,const Byte *w,double cap):
        tree(trie),n(p[0]),space(p[1]-1),b(p+2),s(b+n),x(s+n),y(x+space+1),wire(w),limit(cap) {
        for(int j=0;j<n;++j) inv[s[j]]=j,orig[b[j]]=j,latest[j]=-1;
        for(int j=0;j<tree.nread;++j) latest[w[j]]=j;
    }
    void enter(int t) {
        best=max(best,t);
        if((++visits&65535)==0 && double(clock()-start)/CLOCKS_PER_SEC>=limit) throw 1;
    }
};

struct ByDeck {
    Mission &m;
    struct Deck {Byte d[83];};
    int name[83]{};
    Wide occupied=0;
    unsigned seated=0;

    void step(Deck deck,int v,int t,unsigned spaces) {
        m.enter(t);
        if(t==m.tree.nread) {
            m.hits.emplace(v,spaces);
            return;
        }
        int r=find(deck.d,deck.d+m.n,m.wire[t])-deck.d;
        int old=name[r];
        if(old<0 && (m.s[r]==r || (occupied&(bit(m.s[r])|bit(m.inv[r]))))) return;
        Deck next{};
        for(int j=0;j<m.n;++j) next.d[j]=deck.d[m.s[j]];
        auto add=[&](int c,int u,unsigned z) {
            unsigned k=1u<<c;
            if(old<0) {
                if(seated&k) return;
                name[r]=c;
                occupied|=bit(r);
                seated|=k;
            } else if(old!=c) return;
            step(next,u,t+1,z);
            int i=m.x[c],j=m.y[c];
            if(m.latest[next.d[i]]>t || m.latest[next.d[j]]>t) {
                swap(next.d[i],next.d[j]);
                step(next,u,t+1,z);
                swap(next.d[i],next.d[j]);
            }
            if(old<0) {
                name[r]=-1;
                seated^=k;
                occupied^=bit(r);
            }
        };
        add(m.space,v,spaces|(1u<<t));
        for(int u=m.tree.tree[v].child;u;u=m.tree.tree[u].next) add(m.tree.tree[u].letter,u,spaces);
    }
    void go() {
        Deck d{};
        copy_n(m.b,m.n,d.d);
        memset(name,-1,sizeof name);
        step(d,0,0,0);
    }
};

// Resolve each earlier visit independently, only on the first card
// whose path encounters its two possible exchange sites.
struct ByCard {
    Mission &m;
    int letter[32]{}, mode[32]{}, previous[83]{};
    void next(int v,int t,int j,int pos,unsigned used,unsigned spaces) {
        m.enter(t);
        if(t==m.tree.nread) {
            m.hits.emplace(v,spaces);
            return;
        }
        if(!j) pos=m.orig[m.wire[t]];
        for(;j<t;++j) {
            pos=m.inv[pos];
            int a=letter[j];
            if(pos!=m.x[a] && pos!=m.y[a]) continue;
            int other=m.x[a]+m.y[a]-pos;
            if(mode[j]<0) {
                mode[j]=1;
                next(v,t,j+1,other,used,spaces);
                mode[j]=0;
                next(v,t,j+1,pos,used,spaces);
                mode[j]=-1;
                return;
            }
            if(mode[j]) pos=other;
        }
        if(m.s[pos]==pos || previous[m.s[pos]]!=-1 || previous[m.inv[pos]]!=-1) return;
        int old=previous[pos];
        previous[pos]=t;
        for(int u=m.tree.tree[v].child;;u=m.tree.tree[u].next) {
            int c=u?m.tree.tree[u].letter:m.space;
            if(old>=0?letter[old]==c:!(used&(1u<<c))) {
                letter[t]=c;
                next(u?u:v,t+1,0,0,used|(1u<<c),spaces|(!u<<t));
            }
            if(!u) break;
        }
        previous[pos]=old;
    }
    void go() {
        memset(previous,-1,sizeof previous);
        memset(mode,-1,sizeof mode);
        next(0,0,0,0,0,0);
    }
};

extern "C" WordTree *sp_index(const Byte *text,int len,int count,int n) {
    return new WordTree(text,len,count,n);
}
extern "C" void sp_free(WordTree *t) {delete t;}
extern "C" int space_compare(const WordTree *t,const Byte *spec,const Byte *wire,
                            long long *out,double *budget) {
    Mission a(*t,spec,wire,budget[0]),b(*t,spec,wire,budget[1]);
    try {
        ByDeck{a}.go();
        budget[0]-=double(clock()-a.start)/CLOCKS_PER_SEC;
        b.start=clock();
        ByCard{b}.go();
        budget[1]-=double(clock()-b.start)/CLOCKS_PER_SEC;
    } catch (int) {return 0;}
    assert(a.best==b.best && a.hits==b.hits);
    long long count=0;
    for(auto h:a.hits) count+=t->tree[h.first].count;
    out[0]=a.best;
    out[1]=a.hits.size();
    out[2]=count;
    out[3]=a.visits;
    out[4]=b.visits;
    return 1;
}
