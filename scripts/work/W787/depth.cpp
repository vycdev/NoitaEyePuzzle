// Fixed-history extension: k acts on every retained bit. No injectivity
// between different characters, so each letter can be tested independently.
#include <cstdint>
#include <algorithm>
#include <vector>
#include <cassert>
using U=unsigned char;
using W=uint64_t;
struct Pair {
    U a,b;
    bool has(U v) const {return v==a || v==b;}
};

// Single-position inverse transition, oldest first. Table to depth eight,
// with explicit iteration for longer histories.
extern "C" void depths(const U *book,int size,const int *starts,int count,const U *member,
                       const U *y,int n,const U *step,W *answer) {
    std::vector<U> rolling(size);
    for (int i=1;i<size;++i) rolling[i]=2*rolling[i-1]+member[book[i-1]];
    Pair tab[64][512];
    for (int t=0;t<n;++t) {
        tab[t][1]={y[t],y[t]};
        for (int h=2;h<512;++h) {
            Pair p=tab[t][h/2];
            tab[t][h]={step[82*(h&1)+p.a],step[82*(1-(h&1))+p.b]};
        }
    }
    for (int i=0;i<count;++i) {
        int base=starts[i];
        W ok=0;
        Pair domain[30];
        for (int m=0;m<n;++m) {
            unsigned used=0;
            int t=0;
            for (;t<n;++t) {
                int d=std::min(t,m);
                Pair p;
                if (d<=8) {
                    int h=(1<<d)+(rolling[base+t]&((1<<d)-1));
                    p=tab[t][h];
                } else {
                    p={y[t],y[t]};
                    for (int j=t-d;j<t;++j) {
                        int b=member[book[base+j]];
                        p.a=step[82*b+p.a];
                        p.b=step[82*(1-b)+p.b];
                    }
                }
                int x=book[base+t];
                if (used&(1u<<x)) {
                    Pair q=domain[x];
                    if (!q.has(p.a)) {
                        if (!q.has(p.b)) break;
                        p.a=p.b;
                    } else if (!q.has(p.b)) p.b=p.a;
                }
                domain[x]=p;
                used|=1u<<x;
            }
            if (t==n) ok|=W(1)<<m;
            if (t<=m) break;
        }
        answer[i]=ok;
    }
}

// B: only evaluate repeated symbols. Form two position candidates by
// walking the row transitions separately, without a prefix table.
struct Reader {
    const U *s,*m,*r,*T;
    Pair read(int t,int depth) const {
        int a=r[t],b=a;
        for (int u=std::max(0,t-depth);u<t;++u) {
            if (m[s[u]]) {a=T[82+a];b=T[b];}
            else {a=T[a];b=T[82+b];}
        }
        return {U(a),U(b)};
    }
    int check(int width,int n,int first,int second,Pair p,Pair q) const {
        __uint128_t set[30];
        auto bits=[](Pair x) {return (__uint128_t(1)<<x.a)|(__uint128_t(1)<<x.b);};
        set[s[first]]=bits(p)&bits(q);
        int prev[30];
        unsigned seen=0, repeated=0;
        for (int t=0;t<second;++t) {
            seen|=1u<<s[t];
            prev[s[t]]=t;
        }
        repeated|=1u<<s[first];
        for (int t=second+1;t<n;++t) {
            int x=s[t];
            if (!(seen&(1u<<x))) {
                seen|=1u<<x;
                prev[x]=t;
                continue;
            }
            if (!(repeated&(1u<<x))) {
                repeated|=1u<<x;
                set[x]=bits(read(prev[x],width));
            }
            set[x]&=bits(read(t,width));
            if (!set[x]) return t;
        }
        return n;
    }
};
extern "C" void repeats(const U *book,int,const int *starts,int count,const U *member,
                        const U *y,int n,const U *step,W *answer) {
    for (int j=0;j<count;++j) {
        Reader R{book+starts[j],member,y,step};
        unsigned seen=0;
        int b=0;
        while (b<n && !(seen&(1u<<R.s[b]))) {
            seen|=1u<<R.s[b];++b;
        }
        if (b==n) {answer[j]=~W(0)>>(64-n);continue;}
        int a=0;
        while (R.s[a]!=R.s[b]) ++a;
        W candidates=0;
        for (int m=0;m<n;++m) {
            auto p=R.read(a,m),q=R.read(b,m);
            if (!p.has(q.a) && !p.has(q.b)) {
                if (m>=b) break;
                continue;
            }
            int failure=R.check(m,n,a,b,p,q);
            if (failure==n) candidates|=W(1)<<m;
            if (failure<=m) break;
        }
        answer[j]=candidates;
    }
}

// Practice forks. At t, map a column back to its rank for all depths at
// once, applying the most recent gather first. Track predecessor positions.
template<bool two>
void fork_scan(int count,int A,int initial,const U *x,const U *y,const U *cols,
                        const U *member,const U *tapes,const U *gather,U *out) {
    for (int j=0;j<count;++j,x+=64,y+=64,cols+=two?2*A:A,tapes+=64,out+=64) {
        U px[64],py[64],run[64]={};
        std::fill_n(px,64,initial);
        std::fill_n(py,64,initial);
        std::fill_n(out,64,40);
        for (int t=0;t<63;++t) {
            const U *pick=cols+(two?A*tapes[t]:0);
            U a=pick[x[t]],b=pick[y[t]];
            for (int m=0;m<64;++m) {
                if (m>0 && m<=t) {
                    a=gather[82*(member[x[t-m]]^tapes[t])+a];
                    b=gather[82*(member[y[t-m]]^tapes[t])+b];
                }
                px[m]=a+(a>=px[m]);
                py[m]=b+(b>=py[m]);
                if (t==20) assert(px[m]!=py[m]);
                if (t>=20) {
                    run[m]=px[m]==py[m]?run[m]+1:0;
                    if (run[m]==4 && out[m]==40) out[m]=t-23;
                }
            }
        }
    }
}

extern "C" void returns(int count,int A,int initial,const U *x,const U *y,const U *cols,
                        const U *member,const U *tapes,const U *gather,U *out) {
    fork_scan<false>(count,A,initial,x,y,cols,member,tapes,gather,out);
}

extern "C" void returns_two(int count,int A,int initial,const U *x,const U *y,const U *cols,
                            const U *member,const U *tapes,const U *gather,U *out) {
    fork_scan<true>(count,A,initial,x,y,cols,member,tapes,gather,out);
}
