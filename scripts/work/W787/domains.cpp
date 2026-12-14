// W787 implementation B. No implication graph. One side reduces exactly to
// bipartite matching. For a pair enforce a common bit by restricting domains.
#include <algorithm>
#include <cstdint>
#include <cstring>
using U = unsigned char;
using Set = __uint128_t;
inline Set bit(int i) {return Set(1)<<i;}
inline int least(Set a) {
    if (uint64_t(a)) return __builtin_ctzll(uint64_t(a));
    return 64+__builtin_ctzll(uint64_t(a>>64));
}
struct Match {
    Set dom[30];
    int owner[82],col[30];
    Set seen;
    bool augment(int x) {
        for (Set m=dom[x];m;m&=m-1) {
            const int z=least(m);
            if (seen&bit(z)) continue;
            seen|=bit(z);
            if (owner[z]<0 || augment(owner[z])) {
                col[x]=z; owner[z]=x;
                return true;
            }
        }
        return false;
    }
    void reset() {
        std::fill_n(owner,82,-1);
        std::fill_n(col,30,-1);
    }
    bool constrain(int x,Set pair) {
        if (col[x]<0) dom[x]=pair;
        else {
            dom[x]&=pair;
            if (dom[x]&bit(col[x])) return true;
            if (!dom[x]) return false;
            owner[col[x]]=-1;
        }
        seen=0;
        return augment(x);
    }
};

// Alternate history convention: low 3 bits, most recent at bit 2.
// Lookup includes the actual length for early clocks in its clock index.
extern "C" void scan(const U *book,const int *starts,int count,const U *member,
                     const U *lookup,const U *fixed,U *out) {
    Match m;
    for (int i=0;i<count;++i) {
        m.reset();
        Set used=0;
        int pos[30];
        std::fill_n(pos,30,-1);
        int f=64, t=0;
        const U *s=book+starts[i];
        for (;t<64;++t) {
            int past=(t>0?4*member[s[t-1]]:0)+(t>1?2*member[s[t-2]]:0)+(t>2?member[s[t-3]]:0);
            const U *p=lookup+16*t+2*past;
            int x=s[t];
            if (!m.constrain(x,bit(p[0])|bit(p[1]))) break;
            if (t<f) {
                int z=p[fixed[t]];
                if (pos[x]<0 && !(used&bit(z))) {pos[x]=z; used|=bit(z);}
                else if (pos[x]!=z) f=t;
            }
        }
        out[2*i]=std::min(t,f);
        out[2*i+1]=t;
    }
}

struct Event {U x,t,z[2];};
struct Join {
    Set d[30],present;
    uint64_t need0[30][2],need1[30][2];
    int choice[30][2];
    uint64_t solution;
    bool search(Set todo, Set used, uint64_t zeros, uint64_t ones) {
        if (!todo) {solution=ones; return true;}
        int next=-1;
        for (Set p=todo;p;p&=p-1) {
            int x=least(p);
            Set a=d[x]&~used;
            if (!a) return false;
            next=x;
            if (!(a&(a-1))) break;
        }
        for (int i=0;i<2;++i) {
            int z=choice[next][i];
            if (z<0 || (used&bit(z))) continue;
            auto a=zeros|need0[next][i], b=ones|need1[next][i];
            if (!(a&b) && search(todo^bit(next),used|bit(z),a,b)) return true;
        }
        return false;
    }
    bool solve(const Event *e,int n) {
        present=0;
        std::fill_n(d,30,~Set(0));
        for (int i=0;i<n;++i) {
            int x=e[i].x;
            d[x]&=bit(e[i].z[0])|bit(e[i].z[1]);
            if (!d[x]) return false;
            present|=bit(x);
        }
        for (Set m=present;m;m&=m-1) {
            int x=least(m);
            Set q=d[x];
            for (int j=0;j<2;++j) {
                choice[x][j]=q?least(q):-1;
                q&=q-1;
                need0[x][j]=need1[x][j]=0;
            }
        }
        for (int i=0;i<n;++i) {
            int x=e[i].x;
            for (int j=0;j<2;++j) {
                if (choice[x][j]!=e[i].z[1]) need0[x][j]|=uint64_t(1)<<e[i].t;
                if (choice[x][j]!=e[i].z[0]) need1[x][j]|=uint64_t(1)<<e[i].t;
            }
        }
        return search(present,0,0,0);
    }
};
extern "C" int decide(const Event *e,int n,int clocks,uint64_t *bits) {
    Join j;
    if (!j.solve(e,n)) return 0;
    *bits=j.solution;
    return 1;
}
