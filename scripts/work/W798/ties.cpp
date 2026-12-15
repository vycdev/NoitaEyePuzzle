// Follow-up 2. A repeated glyph is a material card path from one read
// slot to another. The initial naming of all 83 cards cancels.
#include "banks.hpp"
#include <cstring>
#include <ctime>
#include <utility>
#include <algorithm>
using namespace std;

using Bits = uint64_t;
struct Edge { int u,v; };
struct Repeats {
    Edge edges[128];
    int n=0;
    Repeats(const Byte *x,const Byte *y,int length) {
        int last[83];
        memset(last,-1,sizeof last);
        for (int h=0; h<1+bool(y); ++h)
            for (int j=0; j<length; ++j) {
                int t=64*h+j, c=(h?y:x)[j];
                if (last[c]>=0) edges[n++]={last[c],t};
                last[c]=t;
            }
    }
};

struct Machine {
    int n,a;
    const Byte *s,*x,*y;
    Byte back[83], up[65][83], down[65][83];
    Wide exclude[83];
    int entry[64][30], exit[64][30];
    Machine(const Byte *m):n(m[0]),a(m[1]),s(m+2+n),x(s+n),y(x+a) {
        for(int i=0;i<n;++i) {
            back[s[i]]=i;
            up[0][i]=down[0][i]=i;
        }
        for(int i=0;i<n;++i) exclude[i]=bit(i)|bit(back[i])|bit(s[i]);
        for(int t=0;t<64;++t) {
            for(int i=0;i<n;++i) {
                up[t+1][i]=s[up[t][i]];
                down[t+1][i]=back[down[t][i]];
            }
            for(int c=0;c<a;++c) {
                entry[t][c]=up[t+1][x[c]];
                exit[t][c]=up[t+1][y[c]];
            }
        }
    }
};

struct Group {
    const Machine &m;
    const Byte *text[2];
    Edge g[128];
    int size=0;
    int at(int u) const { return text[u>>6][u&63]; }
    static int span(Edge e) {
        return (e.u>>6)==(e.v>>6)?abs(e.u-e.v):(e.u&63)+(e.v&63);
    }
    Group(const Machine &machine,const Repeats &rows,const Byte *x,const Byte *y):
            m(machine),text{x,y} {
        // Select by most edges minus vertices, then most edges, then
        // smallest letter id. Only positive necessary constraints are used.
        unsigned group[30], named=0;
        int nedge[30]{};
        for(int i=0;i<m.a;++i) group[i]=1u<<i;
        for(int i=0;i<rows.n;++i) {
            Edge e=rows.edges[i];
            unsigned a=group[at(e.u)], b=group[at(e.v)];
            named|=a|b;
            if (a!=b)
                for(unsigned q=a|b;q;q&=q-1) group[__builtin_ctz(q)]=a|b;
        }
        for(int i=0;i<rows.n;++i) ++nedge[__builtin_ctz(group[at(rows.edges[i].u)])];
        int top=-1;
        auto rank=[&](int i){return make_pair(nedge[i]-__builtin_popcount(group[i]),nedge[i]);};
        for(unsigned q=named;q;q&=q-1) {
            int c=__builtin_ctz(q);
            if (top<0 || rank(top)<rank(c)) top=c;
        }
        if (top<0) return;
        for(int i=0;i<rows.n;++i)
            if (group[at(rows.edges[i].u)]==group[top]) g[size++]=rows.edges[i];
        assert(size==nedge[top]);
    }
    // Prefer a self loop, then a short path, then close constraints
    // between assigned readers before branching on a new one.
    void order(bool reverse) {
        unsigned known=0;
        int freq[30]{};
        for(int j=0;j<size;++j) ++freq[at(g[j].u)],++freq[at(g[j].v)];
        for(int i=0;i<size;++i) {
            int best=-100000,idx=-1;
            for(int j=i;j<size;++j) {
                int a=at(g[j].u),b=at(g[j].v);
                int seen=((known>>a)&1)+((known>>b)&1);
                if (i && !seen) continue;
                int score=10000*seen + 2000*(a==b) + 6*(freq[a]+freq[b])-span(g[j]);
                if (score>best) idx=j,best=score;
            }
            assert(idx>=0);
            swap(g[i],g[idx]);
            Edge &e=g[i];
            int a=at(e.u),b=at(e.v);
            if ((i && !(known>>a&1)) || (reverse && (!i || (known>>b&1)))) swap(e.u,e.v);
            assert(!i || (known>>at(e.u)&1));
            known|=(1u<<a)|(1u<<b);
        }
    }
    // Reconstruct all required equalities directly by sending each
    // endpoint back to the reset. This does not assign a starting deck.
    void audit(const int8_t *r,unsigned on) const {
        auto origin=[&](int t) {
            int slot=r[at(t)];
            assert(slot>=0);
            while (t&63) {
                int c=at(--t);
                if (on>>c&1) {
                    if(slot==m.x[c]) slot=m.y[c];
                    else if(slot==m.y[c]) slot=m.x[c];
                }
                slot=m.s[slot];
            }
            return slot;
        };
        for(int i=0;i<size;++i) assert(origin(g[i].u)==origin(g[i].v));
        for(int a=0;a<m.a;++a) if (r[a]>=0)
            for(int b=0;b<m.a;++b) if (r[b]>=0) {
                assert((a==b)==(r[a]==r[b]) && m.s[r[b]]!=r[a]);
                if ((on>>a)&1) {
                    int u=r[b];
                    if (u==m.x[a]) u=m.y[a];
                    else if(u==m.y[a]) u=m.x[a];
                    assert(m.s[u]!=r[a]);
                }
            }
    }
};

struct Coordinate {
    Group &g;
    const Machine &m;
    Bits times[2][83]{};
    struct State {
        unsigned bound=0, on=0;
        Wide occupied=0, banned=0;
        int8_t r[30];
        State() { memset(r,-1,sizeof r); }
    };
    Coordinate(Group &q):g(q),m(q.m) {
        for (int h=0;h<1+bool(g.text[1]);++h)
            for (int t=0;t<64;++t) {
                int a=g.text[h][t];
                times[h][m.entry[t][a]]|=Bits(1)<<t;
                times[h][m.exit[t][a]]|=Bits(1)<<t;
            }
    }
    bool ban(State &st,int a) const {
        if (st.r[a]<0) return true;
        int d=m.back[st.r[a]];
        if (d==m.x[a]) d=m.y[a];
        else if (d==m.y[a]) d=m.x[a];
        st.banned |= bit(d);
        return !(bit(d) & st.occupied);
    }
    bool place(State &st,int a,int r) const {
        if (st.r[a]>=0) return st.r[a]==r;
        if (m.s[r]==r || (st.banned & bit(r))) return false;
        st.occupied|=bit(r);
        st.banned|=m.exclude[r];
        st.r[a]=r;
        return !(st.on>>a&1) || ban(st,a);
    }
    // Only visit exchange endpoints met in the moving reference frame.
    static Bits below(int t) { return (Bits(1)<<t)-1; }
    bool path(int i,int h,int from,int end,int z,State st) {
        while (true) {
            bool rev=from>end;
            Bits mask=below(from)^below(end);
            Bits pending=times[h][z]&mask;
            if (!pending) {
                int v=g.g[i].v;
                if (h!=(v>>6)) {
                    h=v>>6;
                    from=0;
                    end=v&63;
                    continue;
                }
                if (!place(st,g.at(v),m.down[end][z])) return false;
                if (++i==g.size) {
                    g.audit(st.r,st.on);
                    return true;
                }
                int u=g.g[i].u;
                v=g.g[i].v;
                from=u&63; h=u>>6;
                end=h==(v>>6)?v&63:0;
                z=m.up[from][st.r[g.at(u)]];
                continue;
            }
            int t=rev?63-__builtin_clzll(pending):__builtin_ctzll(pending);
            int c=g.text[h][t];
            from=t+!rev;
            unsigned key=1u<<c;
            if (!(st.bound&key)) {
                st.bound|=key;
                if (path(i,h,from,end,z,st)) return true;
                st.on|=key;
                if (!ban(st,c)) return false;
            }
            if (st.on&key) z=m.entry[t][c]+m.exit[t][c]-z;
        }
    }
    bool solve() {
        if (!g.size) return true;
        g.order(false);
        int u=g.g[0].u,v=g.g[0].v;
        for(int r=0;r<m.n;++r) {
            State st;
            if (place(st,g.at(u),r) &&
                path(0,u>>6,u&63,(u>>6)==(v>>6)?v&63:0,m.up[u&63][r],st)) return true;
        }
        return false;
    }
};

// Reference implementation. A signed list of literal moves goes from
// the earlier endpoint to the later one or vice versa, via reset for
// cross-panel paths. Reverse moves swap before moving along S.
struct Literal {
    Group &g;
    const Machine &m;
    int8_t moves[128][128];
    int len[128]{};
    struct Binding {
        int8_t slot[30],mode[30];
        Binding() {memset(slot,-1,sizeof slot);memset(mode,-1,sizeof mode);}
    };
    Literal(Group &q):g(q),m(q.m) {}
    bool allowed(const Binding &b,int c,int d) const {
        int p=b.slot[d];
        if (p<0 || b.slot[c]<0) return true;
        if (m.s[p]==b.slot[c]) return false;
        if (b.mode[c]!=1) return true;
        if (p==m.x[c]) p=m.y[c];
        else if (p==m.y[c]) p=m.x[c];
        return m.s[p]!=b.slot[c];
    }
    bool place(Binding &b,int a,int r) {
        if (b.slot[a]>=0) return b.slot[a]==r;
        b.slot[a]=r;
        for(int d=0;d<m.a;++d) if (b.slot[d]>=0) {
            if (d!=a && b.slot[d]==r) return false;
            if (!allowed(b,d,a) || !allowed(b,a,d)) return false;
        }
        return true;
    }
    bool go(int i,int j,int r,Binding b) {
        for (;i<g.size;++i) {
            if (!j) r=b.slot[g.at(g.g[i].u)];
            while(j<len[i]) {
                int code=moves[i][j++], a=abs(code)-1;
                if (code>0) r=m.back[r];
                if (r==m.x[a] || r==m.y[a]) {
                    if (b.mode[a]<0) {
                        Binding on=b;
                        on.mode[a]=1;
                        bool valid=true;
                        if(on.slot[a]>=0)
                            for (int d=0;d<m.a;++d) if (!allowed(on,a,d)) { valid=false; break; }
                        int other=m.x[a]+m.y[a]-r;
                        if (valid && go(i,j,code<0?m.s[other]:other,on)) return true;
                        b.mode[a]=0;
                    } else if (b.mode[a]) r=m.x[a]+m.y[a]-r;
                }
                if (code<0) r=m.s[r];
            }
            if (!place(b,g.at(g.g[i].v),r)) return false;
            j=0;
        }
        unsigned set=0;
        for(int a=0;a<m.a;++a) if (b.mode[a]==1) set|=1u<<a;
        g.audit(b.slot,set);
        return true;
    }
    bool solve() {
        if (!g.size) return true;
        g.order(true);
        for(int i=0;i<g.size;++i) {
            auto [u,v]=g.g[i];
            if (u/64!=v/64) {
                while(u%64) moves[i][len[i]++]=-1-g.at(--u);
                u=v-v%64;
            }
            while (u>v) moves[i][len[i]++]=-1-g.at(--u);
            while (u<v) moves[i][len[i]++]=1+g.at(u++);
        }
        for(int r=m.n-1;r>=0;--r) {
            Binding b;
            if (place(b,g.at(g.g[0].u),r) && go(0,0,r,b)) return true;
        }
        return false;
    }
};

extern "C" int ties(const Byte *spec, const Byte *wire, const Byte *other,
                    const Byte *text,const int *starts,const int *right,int cnt,
                    int length,int second,Byte *out,double budget) {
    auto before=clock();
    Machine m(spec);
    Repeats e(wire,other,length);
    for(int k=0;k<cnt;++k) {
        if (k%128==0 && double(clock()-before)/CLOCKS_PER_SEC>=budget) return k;
        Group g(m,e,text+starts[k],right?text+right[k]:nullptr);
        out[k]=second?Literal(g).solve():Coordinate(g).solve();
    }
    return cnt;
}
