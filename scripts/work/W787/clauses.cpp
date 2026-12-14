// W787 implementation A. A vertex 2*t+b means k[t]=b.
// Tarjan numbers components in reverse topological order.
#include <algorithm>
#include <cstdint>
#include <cstring>

using U = unsigned char;
using Mask = __uint128_t;
inline int first(Mask a) {
    return uint64_t(a) ? __builtin_ctzll(uint64_t(a)) : 64+__builtin_ctzll(uint64_t(a>>64));
}
struct Event { U x,t,r[2]; };

struct Implications {
    Mask edge[128];
    int seq[128], component[128], stack[128], number, size, groups;
    int visit(int v) {
        int low=seq[v]=++number;
        stack[size++]=v;
        for (Mask m=edge[v]; m; m&=m-1) {
            int w=first(m);
            if (!seq[w]) low=std::min(low,visit(w));
            else if (!component[w]) low=std::min(low,seq[w]);
        }
        if (low==seq[v]) {
            ++groups;
            do {component[stack[--size]]=groups;} while (stack[size]!=v);
        }
        return low;
    }
    bool solve(const Event *e,int n,int clocks,uint64_t &tape) {
        size=number=groups=0;
        std::fill_n(edge,2*clocks,0);
        std::fill_n(seq,2*clocks,0);
        std::fill_n(component,2*clocks,0);
        for (int i=0;i<n;++i) for (int j=0;j<i;++j) {
            bool same=e[i].x==e[j].x;
            for (int a=0;a<2;++a) for (int b=0;b<2;++b) {
                if ((e[i].r[a]==e[j].r[b])==same) continue;
                int u=2*e[i].t+a, v=2*e[j].t+b;
                edge[u]|=Mask(1)<<(v^1);
                edge[v]|=Mask(1)<<(u^1);
            }
        }
        tape=0;
        for (int t=0;t<clocks;++t) {
            int a=t*2;
            if (!seq[a]) visit(a);
            if (!seq[a+1]) visit(a+1);
            if (component[a]==component[a+1]) return false;
            if (component[a+1]<component[a]) tape|=uint64_t(1)<<t;
        }
        return true;
    }
};

// Exposed also for direct, deliberately adversarial small tests.
extern "C" int decide(const Event *e, int n, int clocks, uint64_t *bits) {
    Implications graph;
    return graph.solve(e,n,clocks,*bits);
}

// Each start is a contiguous slice in a book. inv[t,h,b] gives the required
// column. h holds a leading 1 and at most three retained bits.
extern "C" void scan(const U *book,const int *starts,int count,const U *member,
                     const U *inv,const U *fixed,U *out) {
    Implications graph;
    Event e[64];
    for (int j=0;j<count;++j) {
        const U *s=book+starts[j];
        int h=1, prescribed=64, upper=64;
        U prev[30], col[30], owner[82];
        memset(prev,255,sizeof prev);
        memset(owner,255,sizeof owner);
        for (int t=0;t<64;++t) {
            U x=s[t];
            const U *r=inv+32*t+2*h;
            e[t]={x,U(t),{r[0],r[1]}};
            if (prev[x]!=255) {
                const U *p=e[prev[x]].r;
                if (r[0]!=p[0] && r[0]!=p[1] && r[1]!=p[0] && r[1]!=p[1]) {
                    upper=t;
                    break; // all four bit pairs forbidden
                }
            }
            if (prescribed==64) {
                U z=r[fixed[t]];
                if (prev[x]!=255 ? col[x]!=z : owner[z]!=255) prescribed=t;
                else {col[x]=z; owner[z]=x;}
            }
            prev[x]=t;
            h=((h&7)*2+member[x])|(t>=2?8:0);
        }
        int lo=std::min(prescribed,upper);
        out[2*j]=lo;
        // The fixed prefix certifies lo. Check any gap by exact 2-SAT.
        int hi=upper+1;
        uint64_t bits;
        while (lo+1<hi) {
            int mid=(lo+hi)/2;
            if (graph.solve(e,mid,mid,bits)) lo=mid;
            else hi=mid;
        }
        out[2*j+1]=lo;
    }
}
