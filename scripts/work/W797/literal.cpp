// Independent single-phase audit. No shared tables, no phase lanes, no
// W783 arithmetic helpers. Output all forced slots, preserving tie holes.
#include <cstdint>
#include <cassert>
#include <algorithm>
#include <numeric>
using namespace std;
using Byte=uint8_t;
constexpr int prime=2147483647;
static int advance_state(int x) {
    // Schrage's remainder formula, without a 64-bit product.
    int v=16807*(x%127773)-2836*(x/127773);
    return v>0 ? v : v+prime;
}
static int slot[83][82],rankof[83][83],inverse[83];
extern "C" void init(const Byte* deck) {
    for(int x=0;x<83;++x) {
        inverse[deck[x]]=x;
        int k=0;
        for(int i=0;i<83;++i)if(i!=x) {
            slot[x][k]=i;
            rankof[x][i]=k;
            ++k;
        }
        assert(k==82);
    }
}
extern "C" int audit(int state,int typ,const Byte *wire,Byte *out) {
    int prev[9]={};
    for(int c=32;c<=104;++c) {
        int q[82],inv[82];
        iota(q,q+82,0);
        for(int k=81;k>0;--k) {
            state=advance_state(state);
            int j=int((2LL*state*k+prime)/(2LL*prime));
            swap(q[j],q[k]);
        }
        for(int k=0;k<82;++k)inv[q[k]]=k;
        for(int p=0;p<9;++p) {
            int u=p*160+c;
            if(wire[u]==255)continue;
            int a=inverse[wire[u-1]],b=inverse[wire[u]];
            assert(a!=b);
            int y=rankof[a][b];
            int r=typ==0 ? inv[y] : q[y];
            if(c!=32) {
                // All 83 possible old bars. Their two possible successors
                // occur at the extremes, since removal shifts by at most 1.
                int i=slot[slot[0][prev[p]]][r];
                int j=slot[slot[82][prev[p]]][r];
                out[u]=i==j ? i : 255;
            }
            prev[p]=r;
        }
    }
    return state;
}
