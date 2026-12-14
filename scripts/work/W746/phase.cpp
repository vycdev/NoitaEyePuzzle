// All phases of the same PM schedule. Compile twice with -DREVERSE=0,1.
// Only aggregate counts go to disk. Pass local survivors to the parent for decisions.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <utility>
using namespace std;
using u = uint32_t;
using wide = uint64_t;
using byte_t = uint8_t;
using mask = __uint128_t;
constexpr u P = 2147483647;
constexpr u orbit = (P-1)/9;
constexpr int size_ring = 128;
#ifdef SUFFIX
constexpr int span = 87; // c26..112
constexpr int NG = 46;
#else
constexpr int span = 110; // c3..112 inclusive
constexpr int NG = 55;
#endif
constexpr int A[] = {27,27,30,30};
struct Group {int offset, n, y[2][5];} groups[NG];
struct Maps {byte_t row[2][82];}; // W uses inverse permutation, I uses written
alignas(64) Maps ringbuf[size_ring];
u mul(u a,u b){return wide(a)*b%P;}
u power(u a,u e){
    u t=1;
    while(e){if(e&1)t=mul(t,a); a=mul(a,a); e>>=1;}
    return t;
}
u rowstep, coeff[82];
byte_t id[82];
#if REVERSE
// Before the row the state is s. Generate each swap directly from s.
// Undo swaps from the bottom. The resulting deck is the inverse permutation.
inline u generate(u s, Maps& r){
    auto *v=r.row[0];
    copy(id,id+82,v);
    for(int i=1;i<=81;i++){
        wide raw=wide(s)*coeff[i];
        wide x=(raw>>31)+(raw&P);
        if(x>=P)x-=P;
        // The odd denominator makes a half tie impossible.
        u j=(2*i*x+P)/(2*wide(P));
        swap(v[j],v[i]);
    }
    for(int i=81;i>=0;i--)r.row[1][v[i]]=i;
    return mul(s,rowstep);
}
mask shifts[82][4];
void init(){
    rowstep=power(power(16807,81),P-2);
    for(int i=1;i<82;i++)coeff[i]=power(16807,82-i);
    for(int z=0;z<82;z++)for(int k=0;k<4;k++)for(int d=0;d<82;d++)
        for(int j=0;j<A[k];j++)
            if(((k%2?82*j/A[k]:j)+d)%82==z) shifts[z][k]|=mask(1)<<d;
}
template<int N> inline int filter(const byte_t *v,const int *y,int live){
    int ok=0;
    for(int k=0;k<4;k++) if(live&(1<<k)){
        mask s=shifts[v[y[0]]][k];
        for(int i=1;i<N;i++)s&=shifts[v[y[i]]][k];
        if(s)ok|=1<<k;
    }
    return ok;
}
#else
inline u generate(u s, Maps& r){
    auto *v=r.row[1];
    copy(id,id+82,v);
    for(int i=81;i>0;i--){
        s=mul(s,16807);
        u j=(wide(i)*s+P/2)/P;
        swap(v[i],v[j]);
    }
    for(u i=0;i<82;i++)r.row[0][v[i]]=i;
    return s;
}
// For each z_i - z_0, bit j says C(j) at position 0 could work.
// Use four disjoint 32-bit fields, one per alphabet.
mask diff[163];
void init(){
    rowstep=power(16807,81);
    for(int k=0;k<4;k++)for(int i=0;i<A[k];i++)for(int j=0;j<A[k];j++){
        int d=(k%2 ? 82*i/A[k]-82*j/A[k] : i-j);
        for(int x=-81;x<=81;x++)if((x-d)%82==0)
            diff[x+81]|=mask(1)<<(k*32+j);
    }
}
template<int N> inline int filter(const byte_t *v,const int *y,int live){
    const mask *base=diff+81-v[y[0]];
    mask s=base[v[y[1]]];
    for(int i=2;i<N;i++)s&=base[v[y[i]]];
    int ok=0;
    for(int i=0;i<4;i++)ok|=int(u(s>>(32*i))!=0)<<i;
    return ok&live;
}
#endif
#ifdef JOINT
#include "joint.h"
#elif defined(SUFFIX)
#include "suffix.h"
#else
// Counts at the two five-way forks, then after all triples, then all pairs.
wide counts[4][16];
inline void tally(int stage,unsigned alive){
    for(;alive;alive&=alive-1)counts[stage][__builtin_ctz(alive)]++;
}
template<int N> inline unsigned apply(int head,int index,unsigned alive){
    const auto &g=groups[index];
    const auto &r=ringbuf[(head+g.offset)&127];
    unsigned next=0;
    for(int b=0;b<2;b++)for(int o=0;o<2;o++){
        int k=b*8+o*4;
        int live=alive>>k & 15;
        if(index==0||live)
            next |= unsigned(filter<N>(r.row[o],g.y[b],live))<<k;
    }
    return next;
}
#endif
int main(int argc,char **argv){
    assert(argc==4);
    u first=strtoul(argv[1],nullptr,10), n=strtoul(argv[2],nullptr,10);
    const double limit=atof(argv[3]);
    assert(first<orbit && n<=orbit-first);
    for(int i=0;i<82;i++)id[i]=i;
    init();
#if defined(JOINT) || defined(SUFFIX)
    prep();
#endif
    for(int i=0;i<NG;i++){
        auto &g=groups[i];
        if(scanf("%d%d",&g.offset,&g.n)!=2)return 2;
#ifdef SUFFIX
        assert(0<=g.offset && g.offset<span && g.n==(i<2?3:2));
#else
        assert(0<=g.offset && g.offset<span && g.n==(i<2?5:i<6?3:2));
#endif
        for(auto &b:g.y)for(int j=0;j<g.n;j++){
            if(scanf("%d",b+j)!=1)return 2;
            assert(b[j]>=0&&b[j]<82);
        }
    }
    u stride=power(16807,81);
    for(u a=0;a<9;a++){
        // Each traversal sees the same set of windows, in opposite order.
        u s=mul(power(16807,a),power(stride,first+(REVERSE?n-1:0)));
        u initial=s;
        if(REVERSE)s=mul(s,power(stride,span-1));
        u head=0;
        for(int i=0;i<span-1;i++){
            int idx=REVERSE?span-1-i:i;
            s=generate(s,ringbuf[idx]);
        }
        for(u step=0;step<n;step++){
            if(!(step&262143) && double(clock())/CLOCKS_PER_SEC>=limit)return 3;
            s=generate(s,ringbuf[(head+(REVERSE?0:span-1))&127]);
#ifdef JOINT
            joint(head,initial,step);
#elif defined(SUFFIX)
            suffix(head,initial,step);
#else
            unsigned alive=apply<5>(head,0,65535);
            if(alive){
                tally(0,alive);
                alive=apply<5>(head,1,alive);
                if(alive){
                    tally(1,alive);
                    for(int i=2;i<6&&alive;i++)alive=apply<3>(head,i,alive);
                    if(alive){
                        tally(2,alive);
                        for(int i=6;i<NG&&alive;i++)alive=apply<2>(head,i,alive);
                        if(alive){
                            tally(3,alive);
                            printf("check %u %u\n",mul(initial,power(rowstep,step)),alive);
                        }
                    }
                }
            }
#endif
            head=(head+(REVERSE?-1:1))&127;
        }
        assert(s==mul(initial,power(rowstep,n+(REVERSE?0:span-1))));
        fprintf(stderr,"%d/9 %.3f CPU seconds\n",int(a+1),double(clock())/CLOCKS_PER_SEC);
    }
    for(auto &stage:counts){
        printf("count");
        for(auto v:stage)printf(" %llu",(unsigned long long)v);
        puts("");
    }
}
