// W787 Follow-up 2. Axis t is observed, s is supplied. Up to K edits,
// any supplied length n-K..n+K. Only unchanged positions bind a column.
#include <cstdint>
#include <algorithm>
#include <cstring>
#include <cassert>
using Set=__uint128_t;
using U=unsigned char;

struct Problem {
    int n,k,len;
    const U *x;
    Set d[64];
    uint64_t nodes=0;

    // Overestimate by resetting columns at each edit and, for the last
    // few starts of a book, padding the unavailable suffix with fresh
    // distinct symbols. At displacement j=s-t, maximize t.
    bool forward() const {
        int f[2][13];
        std::fill_n(f[1],13,-100);
        std::fill_n(f[0],13,-100);
        Set prior[34];
        for (int e=0;e<=k;++e) {
            int *dst=f[e&1]+6,*src=f[1-(e&1)]+6;
            dst[-e-1]=dst[e+1]=-100;
            for (int j=-e;j<=e;++j) {
                int t=e?std::max({src[j]+1,src[j-1],src[j+1]+1}):0;
                uint64_t seen=0;
                for (;t<n;++t) {
                    int c=x[t+j];
                    uint64_t b=uint64_t(1)<<c;
                    if (seen&b) {
                        prior[c]&=d[t];
                        if (!prior[c]) break;
                    } else {prior[c]=d[t];seen|=b;}
                }
                if (t==n) return true;
                dst[j]=t;
            }
        }
        return false;
    }

    // Opposite frontier: all n+k..n-k endpoints at depth zero. Minimize
    // t for each remaining displacement. Scan from the end of each run.
    bool backward() const {
        int old[9],now[9];
        Set active[34];
        for (int left=k;left>=0;--left) {
            for (int j=4-left;j<=4+left;++j) {
                int t=n;
                if (left<k) {
                    t=old[j+1];                        // consume supplied
                    t=std::min(t,old[j-1]-1);          // consume observed
                    t=std::min(t,old[j]-1);            // replace
                }
                int s=t+j-4;
                uint64_t fresh=~uint64_t(0);
                while (t && s) {
                    int c=x[s-1];
                    if (fresh>>c&1) {
                        active[c]=d[t-1];
                        fresh^=uint64_t(1)<<c;
                    } else {
                        active[c]&=d[t-1];
                        if (!active[c]) break;
                    }
                    --t;--s;
                }
                if (!t || !s) return true;  // leftover <= left
                now[j]=t;
            }
            std::copy(now+4-left,now+5+left,old+4-left);
        }
        return false;
    }

    // A: exact recursion over all three edit types. Intersections persist.
    Set domain[30];
    bool exact(int t,int s,int left) {
        ++nodes;
        if (t==n) return true;
        if (n-t>len-s+left) return false;
        if (s==len) return n-t<=left;
        int c=x[s];
        Set save=domain[c];
        domain[c]&=d[t];
        if (domain[c] && exact(t+1,s+1,left)) return true;
        domain[c]=save;
        if (!left) return false;
        return exact(t+1,s+1,left-1) || exact(t,s+1,left-1) || exact(t+1,s,left-1);
    }

    // B: enumerate gaps only. For each letter keep the columns possible
    // with <= j mismatches among its diagonal positions and charge just
    // the increase in that letter's minimum mismatch count.
    struct Cost {
        Set allowed[5];
        int paid;
    } state[30];
    bool gaps(int t,int s,int budget) {
        ++nodes;
        if (t==n) return true;
        if (s==len) return t+budget>=n;
        Cost &v=state[x[s]];
        Cost old=v;
        int last=std::min(k,v.paid+budget);
        for (int j=last;j>=v.paid;--j) {
            v.allowed[j]&=d[t];
            if (j>v.paid) v.allowed[j]|=v.allowed[j-1];
        }
        if (!v.allowed[v.paid]) ++v.paid;
        if (v.paid<=last && gaps(t+1,s+1,budget+old.paid-v.paid)) return true;
        v=old;
        if (budget==0) return false;
        return gaps(t+1,s,budget-1) || gaps(t,s+1,budget-1);
    }

    U solve(bool other) {
        if (!(other?backward():forward())) return 0;
        if (other) {
            for (auto &v:state) {
                std::fill_n(v.allowed,5,~Set(0));
                v.paid=0;
            }
            return 1+gaps(0,0,k);
        }
        std::fill_n(domain,30,~Set(0));
        return 1+exact(0,0,k);
    }
};

extern "C" uint64_t alignments(int other,const U *book,int size,const int *idx,
                               int count,const U *tab,int n,int k,U *results) {
    assert(k>=0 && k<=4 && n>=k && n<=64);
    Problem p;
    p.n=n;p.k=k;
    for (int t=0;t<n;t++) {
        p.d[t]=0;
        for (int z=0;z<82;++z) p.d[t]|=Set(tab[82*t+z])<<z;
    }
    for (int j=0;j<count;++j) {
        U local[68];
        p.len=std::min(n+k,size-idx[j]);
        assert(p.len>=n);
        p.x=book+idx[j];
        if (p.len<n+k) {
            std::copy_n(p.x,p.len,local);
            for (int i=p.len;i<n+k;++i) local[i]=30+i-n;
            p.x=local;
        }
        results[j]=p.solve(other);
    }
    return p.nodes;
}
