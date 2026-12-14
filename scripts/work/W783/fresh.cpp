// Fresh SD. The two adjacent unmasked ranks determine the later physical
// slot unless equal. Omit ambiguous columns on either side.
#include <cstdint>
#include <array>
#include <algorithm>
#include <cassert>
#include <numeric>
#include <cstring>
using namespace std;
using U=uint8_t;
using I=int64_t;
using Row=array<U,82>;
constexpr int P=2147483647, origin=234899046, block=8192, halo=80;
static Row table[2][block+halo];
static int state[block+81*(halo+1)];
struct Range {int t,u,n; U x[32],y[32];};
static Range sets[34][15];
static int num;
extern "C" int load(const U *data,const U *lens,const U *spans,int n) {
    int o[10]={};
    for(int p=0;p<9;++p)o[p+1]=o[p]+lens[p];
    assert(n<=34);
    num=n;
    for(int h=0;h<n;++h,data+=o[9])for(int j=0;j<15;++j) {
        auto r=spans+5*j;
        auto &z=sets[h][j];
        z.t=r[1]-33; z.u=r[3]-33; z.n=r[4];
        assert(min(z.t,z.u)>=0 && max(z.t,z.u)+z.n<=halo && z.n<32);
        copy_n(data+o[r[0]]+r[1]-1,z.n+1,z.x);
        copy_n(data+o[r[2]]+r[3]-1,z.n+1,z.y);
    }
    return num;
}
static void build(I start,int n) {
    I s=origin;
    int end=n+81*(halo+1)-1;
    I power=start;
#ifdef VERIFY
    power+=end;
#endif
    for(I g=16807;power;power>>=1,g=g*g%P) if(power&1)s=s*g%P;
#ifdef VERIFY
    for(int i=end;i>=0;--i) {state[i]=int(s); s=s*1407677000%P;}
#else
    for(int i=0;i<=end;++i){state[i]=int(s);s=s*16807%P;}
#endif
    Row id;
    iota(id.begin(),id.end(),0);
    for(int lane=0;lane<81 && lane<n;++lane) {
        int nrow=(n-1-lane)/81+1+halo;
        for(int j=0;j<nrow;++j){
            int k=lane+81*j;
            auto &q=table[1][j],&inv=table[0][j];
#ifdef VERIFY
            inv=id;
            for(int i=1;i<=81;++i){
                I v=I(i)*state[k+82-i];
                int x=int(v/P)+(2*(v%P)>P);
                swap(inv[i],inv[x]);
            }
            for(int i=0;i<82;i++)q[inv[i]]=i;
#else
            q=id;
            for(int i=81;i;--i) {
                int x=int((I(i)*state[k+82-i]+P/2)/P);
                swap(q[i],q[x]);
            }
            for(int i=0;i<82;i++)inv[q[i]]=i;
#endif
        }
        // Keep consecutive clock rows together. Overwrite this lane only
        // after every packet has finished its comparison.
        extern void check_lane(I,int,int);
        check_lane(start,lane,nrow-halo);
    }
}
#ifndef VERIFY
static int a[83],b[83];
#endif
inline bool matches(const Row *rows,const Range &r,int stamp){
    const auto *p=rows+r.t,*q=rows+r.u;
#ifdef VERIFY
    (void)stamp;
    U first[83]={},other[83]={};
    int x=p[r.n][r.x[r.n]],y=q[r.n][r.y[r.n]];
    for(int j=r.n;j>0;--j) {
        int u=p[j-1][r.x[j-1]],v=q[j-1][r.y[j-1]];
        // Both candidate bars must give the same physical index.
        int i=x+(x>=u),k=y+(y>=v);
        if(i==x+(x>=u+1) && k==y+(y>=v+1)) {
            if(first[i]!=other[k])return false;
            if(!first[i])first[i]=other[k]=j;
        }
        x=u;y=v;
    }
#else
    int u=p[0][r.x[0]],v=q[0][r.y[0]];
    for(int j=1;j<=r.n;++j){
        int x=p[j][r.x[j]],y=q[j][r.y[j]];
        if(x!=u && y!=v){
            auto &l=a[x+(x>u)],&m=b[y+(y>v)];
            if(l!=m && max(l,m)>=stamp)return false;
            l=m=stamp+j;
        }
        u=x;v=y;
    }
#endif
    return true;
}
static uint64_t *totals;
void check_lane(I start,int lane,int n) {
    for(int mode=0;mode<2;++mode)for(int h=0;h<num;++h){
#ifndef VERIFY
        memset(a,0,sizeof a);memset(b,0,sizeof b);
#endif
        auto *out=totals+18*(h*2+mode);
        out[0]+=n;
        for(int j=0;j<n;j++){
            auto *deck=table[mode]+j;
            for(int i=0;i<15;++i){
                if(!matches(deck,sets[h][i],1+(j*15+i)*32))break;
                ++out[1+i];
                if(i<2)out[16+i]+=start+lane+81*j;
            }
        }
    }
}
extern "C" int scan_block(I start,int n,uint64_t *out) {
    assert(n>0 && n<=block);
    totals=out;
    build(start,n);
    return n;
}
