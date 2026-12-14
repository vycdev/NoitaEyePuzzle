// Aligned positions on distinct panels. Emit (p, raw c, q, raw c, length, repeats).
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstring>

namespace {
constexpr int N = 83, MAX = 150;
using Byte = uint8_t;
struct Output {
    int *data;
    int count, cap;
    void put(int p,int a,int q,int b,int len,int reps) {
        assert(count < cap);
        for(int x : {p,a+1,q,b+1,len,reps}) *data++ = x;
        ++count;
    }
};

inline void test(const Byte *x,const Byte *y,int left,int right,
                 int p,int a,int q,int b,Output &out) {
    if(right-left < 25) return;
    uint64_t bits[2] = {};
    int distinct = 0;
    bool different = false;
    for(int i=left;i<right;i++) {
        const auto g=x[i];
        auto &word=bits[g>>6];
        const uint64_t bit = 1ULL<<(g&63);
        distinct += !(word&bit);
        word |= bit;
        different |= g!=y[i];
    }
    const int reps=right-left-distinct;
    if(reps>=3 && different) out.put(p,a+left,q,b+left,right-left,reps);
}

// If previous-occurrence distances differ at r, at least the more recent
// predecessor must leave. If they agree neither forces the start to move.
// Emit exactly before a forced move or the diagonal end.
void sliding(const Byte *x,const Byte *y,const int *dx,const int *dy,int n,
             int p,int a,int q,int b,Output &out) {
    int left=0;
    for(int r=0;r<n;r++){
        if(dx[r]==dy[r]) continue;
        int k = r-std::min(dx[r],dy[r]);
        if(k>=left){
            test(x,y,left,r,p,a,q,b,out);
            left=k+1;
        }
    }
    test(x,y,left,n,p,a,q,b,out);
}

// Independent exhaustive extension. Build two label dictionaries from
// scratch for each start. Check whether the preceding cell can also fit.
void exhaustive(const Byte *x,const Byte *y,int n,int p,int a,int q,int b,Output &out) {
    for(int start=0;start+25<=n;start++){
        Byte f[N],g[N];
        std::memset(f,255,N);
        std::memset(g,255,N);
        int r=start, reps=0, mismatch=0;
        for(;r<n;r++){
            int u=x[r],v=y[r];
            if(f[u]!=255 && f[u]!=v) break;
            if(g[v]!=255 && g[v]!=u) break;
            reps += f[u]!=255;
            mismatch += u!=v;
            f[u]=v;
            g[v]=u;
        }
        if(r-start<25 || reps<3 || !mismatch) continue;
        if(start>0) {
            int u=x[start-1],v=y[start-1];
            if((f[u]==255 || f[u]==v) && (g[v]==255 || g[v]==u)) continue;
        }
        out.put(p,a+start,q,b+start,r-start,reps);
    }
}
}

extern "C" int scan(const Byte *packet,const int *sizes,int panels,int mode,int *data,int cap){
    Output out{data,0,cap};
    assert(panels<=9);
    const Byte *row[9];
    int d[9][MAX];
    for(int p=0;p<panels;p++){
        row[p]=packet;
        int last[N];
        std::fill(last,last+N,-MAX);
        assert(sizes[p]<=MAX);
        for(int i=0;i<sizes[p];i++){
            int g=packet[i];
            assert(g<N);
            d[p][i]=i-last[g];
            last[g]=i;
        }
        packet+=sizes[p];
    }
    for(int p=0;p<panels;p++) for(int q=p+1;q<panels;q++) {
        for(int offset=25-sizes[p];offset<=sizes[q]-25;offset++){
            if(!offset) continue;
            const int a=std::max(-offset,0),b=std::max(offset,0);
            const int n=std::min(sizes[p]-a,sizes[q]-b);
            if(mode==0)
                sliding(row[p]+a,row[q]+b,d[p]+a,d[q]+b,n,p,a,q,b,out);
            else
                exhaustive(row[p]+a,row[q]+b,n,p,a,q,b,out);
        }
    }
    return out.count;
}
