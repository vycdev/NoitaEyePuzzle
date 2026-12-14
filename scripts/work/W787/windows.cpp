// Follow-up 3. Two ways to cover every pair of 64-character intervals.
// Input: panel lengths and a concatenation of the per-position 82-bit sets.
#include <cstdint>
#include <vector>
#include <cassert>
#include <algorithm>
using U=unsigned char;
using Set=__uint128_t;
using W=uint64_t;
struct Group { W a[8]; };
constexpr int choose3(int k) {return k*(k-1)*(k-2)/6;}
inline int rank3(int i,int j,int k) {return choose3(k)+j*(j-1)/2+i;}

// A: pack 512 observed windows per triple of supplied positions.
extern "C" uint64_t triples(const U *book,int n,const int *length,int panels,
                            const U *allow,W *out) {
    std::vector<Set> domain;
    struct Window {int panel,base;};
    std::vector<Window> ids;
    for (int p=0;p<panels;++p) {
        int base=int(domain.size());
        for (int t=0;t<length[p];++t) {
            Set m=0;
            for (int z=0;z<82;++z) m|=Set(*allow++)<<z;
            domain.push_back(m);
            if (t>=63) ids.push_back({p,base+t-63});
        }
    }
    int w=int(ids.size());
    assert(w<=512);
    std::vector<Group> index(choose3(64));
    Group all={};
    for (int l=0;l<w;++l) {
        W b=W(1)<<(l%64);
        all.a[l/64]|=b;
        auto d=&domain[ids[l].base];
        for (int k=2;k<64;++k) for (int j=1;j<k;++j) {
            Set both=d[k]&d[j];
            if (!both) continue;
            Group *ptr=&index[rank3(0,j,k)];
            for (int i=0;i<j;++i)
                if (both&d[i]) ptr[i].a[l/64]|=b;
        }
    }
    // Link each source position to its next equal character. A triple
    // filter may skip constraints, but only full intersections score.
    int seen[30];
    std::fill_n(seen,30,n);
    std::vector<int> next(n+1,n);
    for (int j=n-1;j>=0;--j) {
        next[j]=seen[book[j]];
        seen[book[j]]=j;
    }
    W full=0;
    for (int j=0;j+64<=n;++j) {
        Group g=all;
        for (int i=j;i<j+62;++i) {
            int u=next[i],v=next[u];
            if (v>=j+64) continue;
            const auto &m=index[rank3(i-j,u-j,v-j)];
            W any=0;
            for (int h=0;h<8;++h) any|=(g.a[h]&=m.a[h]);
            if (!any) break;
        }
        for (int h=0;h<8;++h) for (W b=g.a[h];b;b&=b-1) {
            ++full;
            auto id=ids[h*64+__builtin_ctzll(b)];
            Set current[30];
            unsigned used=0;
            bool ok=true;
            for (int i=0;i<64;i++) {
                int c=book[j+i];
                Set z=domain[id.base+i];
                if (used&(1u<<c)) z&=current[c];
                if (!z) {ok=false;break;}
                used|=1u<<c;
                current[c]=z;
            }
            if (ok) ++out[id.panel];
        }
    }
    return full;
}

// B: a block of up to 16 adjacent text starts shares at least 49
// characters. Check that interior once for each possible observed
// alignment. It is necessary for every extension in the block.
extern "C" uint64_t interiors(const U *book,int n,const int *length,int panels,
                              const U *allow,W *out) {
    uint64_t expanded=0;
    for (int p=0;p<panels;++p) {
        int L=length[p];
        std::vector<Set> d(L);
        for (int i=0;i<L;++i) {
            Set v=0;
            for (int z=81;z>=0;--z) v=(v<<1)+allow[z];
            d[i]=v;
            allow+=82;
        }
        if (L<64) continue;
        for (int start=0;start<=n-64;start+=16) {
            int last=std::min(start+15,n-64),width=start+64-last;
            // Group equal letters by their list of interior positions,
            // check the most frequent first.
            U list[30][64],count[30]={},order[30];
            int m=0;
            for (int i=0;i<width;++i) {
                int x=book[last+i];
                list[x][count[x]++]=i;
                if (count[x]==2) order[m++]=x;
            }
            std::sort(order,order+m,[&](U a,U b){return count[a]>count[b];});
            for (int t=0;t<=L-width;++t) {
                bool live=true;
                for (int j=0;j<m;++j) {
                    int x=order[j];
                    Set v=d[t+list[x][0]];
                    for (int i=1;i<count[x] && v;++i) v&=d[t+list[x][i]];
                    if (!v) {live=false;break;}
                }
                if (!live) continue;
                ++expanded;
                for (int b=start;b<=last;++b) {
                    int y=t-(last-b);
                    if (y<0 || y+64>L) continue;
                    Set columns[30];
                    std::fill_n(columns,30,~Set(0));
                    int j=63;
                    for (;j>=0;--j)
                        if (!(columns[book[b+j]]&=d[y+j])) break;
                    if (j<0) out[p]++;
                }
            }
        }
    }
    return expanded;
}
