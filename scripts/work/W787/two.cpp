// Follow-up 5. At most two columns per character, independent of the bit.
#include <cstdint>
#include <algorithm>
#include <vector>
#include <cassert>
using U=unsigned char;
using W=uint64_t;
struct Options {
    U a,b;
    bool contains(U x) const {return a==x || b==x;}
    bool disjoint(Options q) const {return !contains(q.a) && !contains(q.b);}
};
struct Quick {
    const U *steps,*y,*member,*x,*suffix;
    Options (*tab)[2048];
    Options at(int t,int m) const {
        int d=std::min(t,m);
        if (d<=10) {
            unsigned key=(suffix[2*t]|(unsigned(suffix[2*t+1])<<8));
            return tab[t][(1<<d)+(key&((1<<d)-1))];
        }
        Options p={y[t],y[t]};
        for (int j=t-d;j<t;++j) {
            int b=member[x[j]];
            p.a=steps[b*82+p.a];
            p.b=steps[(1-b)*82+p.b];
        }
        return p;
    }
    // For a new edge disjoint from the first edge, a cover must
    // pick one endpoint of each. Test all four possibilities.
    int full(int n,int width) const {
        Options p[64],first[30],second[30];
        unsigned seen=0,paired=0;
        U live[30];
        for (int t=0;t<n;++t) {
            int c=x[t];
            auto bit=1u<<c;
            p[t]=at(t,width);
            if (!(seen&bit)) {seen|=bit;first[c]=p[t];continue;}
            if (!(paired&bit) && !p[t].disjoint(first[c])) continue;
            int k=t;
            if (!(paired&bit)) {
                second[c]=p[t];
                paired|=bit;
                live[c]=15;
                k=0;
            }
            for (;k<=t;++k) if (x[k]==c) {
                unsigned mask=(p[k].contains(first[c].a)?3:0) |
                    (p[k].contains(first[c].b)?12:0) |
                    (p[k].contains(second[c].a)?5:0) |
                    (p[k].contains(second[c].b)?10:0);
                live[c]&=mask;
                if (!live[c]) return t;
            }
        }
        // When no edge disjoint from the first occurs, the first edge
        // itself meets the entire family.
        return n;
    }
};

extern "C" void disjoint(const U *book,int size,const int *starts,int count,const U *member,
                        const U *y,int n,const U *step,W *answer) {
    Options tab[64][2048];
    for (int t=0;t<n;++t) {
        tab[t][1]={y[t],y[t]};
        for (int h=2;h<2048;++h) {
            Options p=tab[t][h/2];
            tab[t][h]={step[82*(h&1)+p.a],step[82*(1-(h&1))+p.b]};
        }
    }
    std::vector<U> rolling(size*2);
    unsigned h=0;
    for (int t=0;t<size;++t) {
        rolling[2*t]=U(h);
        rolling[2*t+1]=U(h>>8);
        h=h*2+member[book[t]];
    }
    for (int i=0;i<count;++i) {
        int start=starts[i];
        Quick Q{step,y,member,book+start,rolling.data()+2*start,tab};
        unsigned once=0,twice=0;
        int t=0;
        for (;t<n;++t) {
            auto b=1u<<Q.x[t];
            if (twice&b) break;
            twice|=once&b;
            once|=b;
        }
        if (t==n) {answer[i]=~W(0)>>(64-n);continue;}
        int u=0;
        while (Q.x[u]!=Q.x[t]) ++u;
        int v=u+1;
        while (Q.x[v]!=Q.x[t]) ++v;
        W valid=0;
        for (int m=0;m<n;++m) {
            auto a=Q.at(u,m),b=Q.at(v,m),c=Q.at(t,m);
            if (a.disjoint(b)&&b.disjoint(c)&&c.disjoint(a)) {
                if (m>=t) break;
                continue;
            }
            int fail=Q.full(n,m);
            if (fail==n) valid|=W(1)<<m;
            if (fail<=m) break;
        }
        answer[i]=valid;
    }
}

// B. Order the groups by third occurrence. For either first choice,
// every uncovered occurrence must admit the same second column.
using Set=__uint128_t;
inline Set bit(int i) {return Set(1)<<i;}
struct Group {
    U list[64],length;
};
extern "C" void condition(const U *book,int,const int *starts,int count,const U *member,
                          const U *y,int n,const U *step,W *answer) {
    for (int j=0;j<count;++j) {
        const U *x=book+starts[j];
        Group g[30];
        int order[30],groups=0;
        for (auto &z:g) z.length=0;
        for (int t=0;t<n;++t) {
            Group &z=g[x[t]];
            z.list[z.length++]=t;
            if (z.length==3) order[groups++]=x[t];
        }
        W valid=0;
        for (int m=0;m<n;++m) {
            int last=0;
            bool live=true;
            for (int l=0;l<groups && live;++l) {
                const auto &z=g[order[l]];
                Set a=0,b=0,A=~Set(0),B=~Set(0);
                for (int i=0;i<z.length;++i) {
                    int t=z.list[i];
                    int p=y[t],q=p;
                    for (int r=std::max(0,t-m);r<t;++r) {
                        if (member[x[r]]) {p=step[82+p];q=step[q];}
                        else {p=step[p];q=step[82+q];}
                    }
                    if (!i) {a=bit(p);b=bit(q);continue;}
                    Set cur=bit(p)|bit(q);
                    if (!(cur&a)) A&=cur;
                    if (!(cur&b)) B&=cur;
                    if (!(A|B)) {live=false;last=t;break;}
                }
            }
            if (live) valid|=W(1)<<m;
            else if (last<=m) break;
        }
        answer[j]=valid;
    }
}
