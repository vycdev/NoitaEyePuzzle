// All phases for direct masks. The phase labels the state BEFORE the
// shuffle at raw c=33. A block includes its own right overlap and can
// begin or end with any common outer permutation for C.
#include <cstdint>
#include <array>
#include <algorithm>
#include <cassert>
#include <numeric>
#include <cstring>
using namespace std;
using U=uint8_t;
using I=int64_t;
using Row=array<U,83>;
constexpr int P=2147483647, period=P-1, origin=234899046;
constexpr int L=1024, W=82, anchor=33, halo=80;
static Row table[3][L+halo];
static int state[(L+halo+1)*W+1];
static Row identity;
static I powmod(I a,I k) {
    I b=1;
    for(;k;k>>=1,a=a*a%P) if(k&1)b=b*a%P;
    return b;
}
struct Range {int t,u,n; U x[32],y[32];};
struct Input {Range rows[15];};
static Input pack[17];
static int nsets=0;
extern "C" int load(const U *data,const U *lens,const U *spans,int num) {
    iota(identity.begin(),identity.end(),0);
    nsets=num;
    int o[10]={};
    for(int p=0;p<9;++p)o[p+1]=o[p]+lens[p];
    for(int h=0;h<num;++h,data+=o[9])for(int j=0;j<15;++j) {
        auto r=spans+5*j;
        auto &z=pack[h].rows[j];
        z.t=r[1]-anchor; z.u=r[3]-anchor; z.n=r[4];
        assert(min(z.t,z.u)>=0 && max(z.t,z.u)+z.n<=halo && z.n<=32);
        copy_n(data+o[r[0]]+r[1],z.n,z.x);
        copy_n(data+o[r[2]]+r[3],z.n,z.y);
    }
    return nsets;
}

#ifdef VERIFY
// First use codes, visiting the two passages from the right.
inline bool matches(const Row *deck,const Range &r,int) {
    Row a={},b={};
    const auto *p=deck+r.t,*q=deck+r.u;
    for(int j=r.n-1;j>=0;--j) {
        auto &x=a[p[j][r.x[j]]], &y=b[q[j][r.y[j]]];
        if(x!=y)return false;
        if(!x)x=y=j+1;
    }
    return true;
}
#else
// The last visits to these two cards must point back to the same column.
// Epoch tags permit O(1) start per stretch.
static int lefts[83],rights[83];
inline bool matches(const Row *deck,const Range &r,int tag) {
    const auto *p=deck+r.t,*q=deck+r.u;
    for(int j=0;j<r.n;++j) {
        auto &x=lefts[p[j][r.x[j]]],&y=rights[q[j][r.y[j]]];
        if(x!=y && max(x,y)>=tag) return false;
        x=y=tag+j;
    }
    return true;
}
#endif

static void fill_states(I start,int n) {
#ifdef VERIFY
    I s=origin*powmod(16807,(start+n)%period)%P;
    for(int i=n;i>=0;--i) {
        state[i]=int(s);
        s=s*1407677000%P;
    }
    assert(state[0]==origin*powmod(16807,start)%P);
#else
    I s=origin*powmod(16807,start)%P;
    for(int i=0;i<=n;++i){
        state[i]=int(s);
        s=s*16807%P;
    }
    assert(state[n]==origin*powmod(16807,(start+n)%period)%P);
#endif
}
static void masks(int lane,int n,int modes) {
    for(int j=0,k=lane;j<n;++j,k+=W) {
        auto &q=table[1][j],&inv=table[0][j];
#ifdef VERIFY
        inv=identity;
        for(int i=1;i<=82;++i){
            I t=I(state[k+83-i])*i;
            int v=int((2*t+P)/(I(P)*2));
            swap(inv[i],inv[v]);
        }
        for(int i=0;i<83;++i)q[inv[i]]=i;
#else
        q=identity;
        for(int i=82;i;--i){
            int v=int((I(state[k+83-i])*i+P/2)/P);
            swap(q[i],q[v]);
        }
        for(int i=0;i<83;++i)inv[q[i]]=i;
#endif
    }
    if(modes&4){
#ifdef VERIFY
        table[2][n-1]=identity;
        for(int j=n-1;j>0;--j)
            for(int i=0;i<83;i++)table[2][j-1][i]=table[2][j][table[1][j][i]];
#else
        table[2][0]=table[0][0];
        for(int j=1;j<n;++j)
            for(int i=0;i<83;i++)table[2][j][i]=table[2][j-1][table[0][j][i]];
#endif
    }
}
// Keep phase sums modulo 2^64 at the first two layers, as well as counts.
extern "C" int scan_block(I start,int length,int modes,uint64_t *totals) {
    assert(length>0 && length<=L*W && start>=0 && start<period);
    fill_states(start,length+halo*W);
    for(int lane=0;lane<W && lane<length;++lane) {
        int n=(length-1-lane)/W+1;
        masks(lane,n+halo-1,modes);
        for(int type=0;type<3;++type) if((modes>>type)&1) {
            for(int h=0;h<nsets;++h) {
                auto out=totals+18*(h*3+type);
                auto &ss=pack[h].rows;
                out[0]+=n;
#ifndef VERIFY
                memset(lefts,0,sizeof lefts);
                memset(rights,0,sizeof rights);
#endif
                for(int j=0;j<n;++j) {
                    auto *a=table[type]+j;
                    int epoch=1+j*512;
                    if(!matches(a,ss[0],epoch))continue;
                    ++out[1];
                    out[16]+=(start+lane+W*j)%period;
                    for(int i=1;i<15;++i){
                        if(!matches(a,ss[i],epoch+32*i)) break;
                        ++out[i+1];
                        if(i==1)out[17]+=(start+lane+W*j)%period;
                    }
                }
            }
        }
    }
    return length;
}
