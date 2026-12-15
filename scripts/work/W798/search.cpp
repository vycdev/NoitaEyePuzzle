// W798. The two solvers share the input format and the final witness audit.
// Build via the command in WORK_W798.md. Assertions must stay enabled.
#include "banks.hpp"
#include "../W714/join.hpp"
#include <cstring>

struct Problem {
    int n,a;
    const Byte *b,*s,*lo,*hi,*w[2];
    Byte start[83],dest[83];
    Problem(const Byte *x):n(x[0]),a(x[1]),b(x+2),s(b+n),lo(s+n),hi(lo+a),
                           w{hi+a,hi+a+64} {
        assert(a<=30 && n<=83);
        for (int j=0; j<n; ++j) start[b[j]]=j, dest[s[j]]=j;
    }
    int exchange(int c,int i) const {
        return i==lo[c] ? hi[c] : i==hi[c] ? lo[c] : i;
    }
};

struct Job {
    const Problem &p;
    const Byte *text[2];
    int len[2];
    // No witnesses leave the process. Reconstruct the entire observed prefix
    // including the last update and independently check the final bank conditions.
    void check(const int8_t *r, unsigned active, Wide readers, Wide forbid) const {
        Wide used=0, blocked=0;
        for (int c=0; c<p.a; ++c) if (r[c]>=0) {
            assert(!(used & bit(r[c])));
            used |= bit(r[c]);
            if (active>>c & 1) blocked |= bit(p.exchange(c,p.dest[r[c]]));
        }
        assert(used==readers && blocked==forbid && !(used&blocked));
        assert(transfer(p.n,p.a,p.s,used,blocked)==components(p.n,p.a,p.s,used,blocked));
        for (int h=0; h<2; ++h) {
            Deck d{};
            copy_n(p.b,p.n,d.begin());
            for (int t=0; t<len[h]; ++t) {
                int c=text[h][t];
                assert(r[c]>=0 && d[r[c]]==p.w[h][t]);
                Deck old=d;
                for (int j=0; j<p.n; ++j) d[j]=old[p.s[j]];
                if (active>>c & 1) swap(d[p.lo[c]],d[p.hi[c]]);
                assert(!(used & bit(find(d.begin(),d.begin()+p.n,p.w[h][t])-d.begin())));
            }
        }
    }
};

// Physical traversal. Only an exchange of cards still needed in THIS
// panel can change the remaining reads. Unbound bits can be bound later.
struct Forward : Job {
    struct Table {
        int8_t slot[30];
        Wide readers=0, forbidden=0;
        unsigned bound=0, on=0;
        Table() { memset(slot,-1,sizeof slot); }
    };
    int last[2][83], best=0;
    Forward(const Job &j):Job(j) {
        memset(last,-1,sizeof last);
        for (int h=0; h<2; ++h)
            for (int t=0; t<len[h]; ++t) last[h][p.w[h][t]]=t;
    }
    bool visit(int h, int t, Deck deck, Table table) {
        for (; t<len[h]; ++t) {
            int c=text[h][t], card=p.w[h][t];
            int r=find(deck.begin(),deck.begin()+p.n,card)-deck.begin();
            best=max(best,(h?len[0]:0)+t);
            if (table.slot[c]>=0) {
                if (table.slot[c]!=r) return false;
            } else {
                if (r==p.s[r] || (table.forbidden & bit(r)) ||
                    (table.readers & (bit(r)|bit(p.s[r])|bit(p.dest[r])))) return false;
                table.slot[c]=r;
                table.readers |= bit(r);
            }
            if (t+1==len[h]) break;
            Deck prev=deck;
            for (int i=0; i<p.n; ++i) deck[i]=prev[p.s[i]];
            unsigned mark=1u<<c;
            int x=p.lo[c], y=p.hi[c];
            if (!(table.bound & mark) &&
                (last[h][deck[x]]>t || last[h][deck[y]]>t)) {
                table.bound |= mark;
                int landing=p.exchange(c,p.dest[r]);
                if (!(table.readers & bit(landing))) {
                    if (visit(h,t+1,deck,table)) return true;
                    table.on |= mark;
                    table.forbidden |= bit(landing);
                }
            }
            if (table.on & mark) swap(deck[x],deck[y]);
        }
        if (!h && len[1]) return start(1,table);
        best=len[0]+len[1];
        if (!transfer(p.n,p.a,p.s,table.readers,table.forbidden)) return false;
        check(table.slot,table.on,table.readers,table.forbidden);
        return true;
    }
    bool start(int h, Table table) {
        Deck d{};
        copy_n(p.b,p.n,d.begin());
        return visit(h,0,d,table);
    }
    int solve(bool off) {
        Table initial;
        if (off) initial.bound=~0u;
        return start(len[0]?0:1,initial) ? len[0]+len[1]+1 : best;
    }
};

// Inverse traversal. Never materialize the changing deck. Trace one
// observed card from its initial slot each time. Resolve the first
// undecided earlier switch actually encountered on that path.
struct Inverse : Job {
    struct State {
        int8_t who[83], read[30];
        unsigned yes=0, no=0;
        State() { memset(who,-1,sizeof who); memset(read,-1,sizeof read); }
    };
    int deepest=0;
    Inverse(const Job &j):Job(j) {}
    bool walk(int u, int j, int r, State st) {
        while (u<len[0]+len[1]) {
            int h=u>=len[0], t=u-h*len[0];
            if (!j) r=p.start[p.w[h][t]];
            deepest=max(deepest,u);
            for (; j<t; ++j) {
                int c=text[h][j], k=1u<<c;
                r=p.dest[r];
                if (st.no & k) continue;
                if (r!=p.lo[c] && r!=p.hi[c]) continue;
                if (!(st.yes & k)) {
                    // Try enabled first. This also covers earlier, irrelevant
                    // occurrences including those before a panel reset.
                    int z=p.dest[st.read[c]];
                    if (z==p.lo[c] || z==p.hi[c]) z=p.lo[c]+p.hi[c]-z;
                    if (st.who[z]<0) {
                        State child=st;
                        child.yes |= k;
                        if (walk(u,j+1,p.lo[c]+p.hi[c]-r,child)) return true;
                    }
                    st.no |= k;
                } else r=p.lo[c]+p.hi[c]-r;
            }
            int a=text[h][t];
            if (st.read[a]<0) {
                if (st.who[r]>=0 || p.s[r]==r || st.who[p.s[r]]>=0 ||
                    st.who[p.dest[r]]>=0) return false;
                for (unsigned m=st.yes; m; m&=m-1) {
                    int c=__builtin_ctz(m);
                    // Which source would be gathered into r by action c?
                    int k=r==p.lo[c]?p.hi[c]:r==p.hi[c]?p.lo[c]:r;
                    if (p.s[k]==st.read[c]) return false;
                }
                st.who[r]=a;
                st.read[a]=r;
            } else if (st.who[r]!=a) return false;
            ++u;
            j=0;
        }
        Wide fixed=0, blocked=0;
        for (int k=0; k<p.n; ++k) if (st.who[k]>=0) {
            int a=st.who[k];
            fixed |= bit(k);
            if (st.yes>>a & 1) {
                int d=p.dest[k];
                if (d==p.lo[a] || d==p.hi[a]) d=p.lo[a]+p.hi[a]-d;
                blocked |= bit(d);
            }
        }
        deepest=u;
        if (!components(p.n,p.a,p.s,fixed,blocked)) return false;
        check(st.read,st.yes,fixed,blocked);
        return true;
    }
    int solve(bool off) {
        State st;
        if (off) st.no=~0u;
        return walk(0,0,0,st) ? len[0]+len[1]+1 : deepest;
    }
};

extern "C" int trial(const Byte *spec, const Byte *x, const Byte *y,
                     int u, int v, int engine, int off) {
    Problem p(spec);
    Job j{p,{x,y},{u,v}};
    return engine ? Inverse(j).solve(off) : Forward(j).solve(off);
}

extern "C" void local(const Byte *spec, const Byte *book, const int *offsets, int m,
                      int side, int len, int engine, Byte *out) {
    Problem p(spec);
    for (int i=0; i<m; ++i) {
        const Byte *t=book+offsets[i];
        Job j{p,{t,t},{side?0:len,side?len:0}};
        out[i]=engine ? Inverse(j).solve(false) : Forward(j).solve(false);
    }
}

extern "C" bool split(const Byte *a,const Byte *b,int n,int m,int shared) {
    Text book(a,a+n);
    book.insert(book.end(),b,b+m);
    return split_ok(book,0,n,n,m,shared);
}

extern "C" void count_bank(const Byte *s,int n,int a,const Byte *status,uint64_t *out) {
    Wide f=0, x=0;
    for (int i=0;i<n;++i) {
        if (status[i]==1) f|=bit(i);
        if (status[i]==2) x|=bit(i);
    }
    Wide t=transfer(n,a,s,f,x);
    assert(t==components(n,a,s,f,x));
    out[0]=uint64_t(t); out[1]=uint64_t(t>>64);
}
