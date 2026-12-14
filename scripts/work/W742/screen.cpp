// W742. Exact local pool-size domains. Bits 1..n+1-A represent legal sizes.
// In mode 0 use compressed binary prefixes. Mode 1 is a cyclic-gap replay.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstring>
#include <ctime>
#include <vector>
using namespace std;
using U = unsigned __int128;
using Byte = unsigned char;
constexpr int N=82, T=128;
inline U bit(int i){return U(1)<<i;}
inline int count1(U z){return __builtin_popcountll(z)+__builtin_popcountll(z>>64);}
inline int first(U z){return uint64_t(z)?__builtin_ctzll(z):64+__builtin_ctzll(z>>64);}
inline U range(int a,int b,int n){
    U r=(bit(a)-1)^(bit(b)-1);
    return a>b ? (bit(n)-1)^r : r;
}

struct Table {
    U lower[T][2][N+2]; // q >= threshold; m-q >= threshold
    void build(int len,int lim,const Byte *q,int n){
        for(int i=0;i<len;i++){
            for(int j=0;j<2;j++){
                auto p=lower[i][j];
                fill(p,p+n+2,0);
                for(int m=1;m<=lim;m++){
                    int k=q[i*(n+1)+m];
                    p[j?m-k:k]|=bit(m);
                }
                for(int d=n-1;d>=0;--d)p[d]|=p[d+1];
            }
        }
    }
};

struct Row { int a,b,i; };
struct Edge { int u,v,c; };
// Eliminate the known steps. Coordinates are numbers of free positions
// before each endpoint. Between two coordinates any 0..gap sum is possible.
struct Binary {
    Edge e[2*T+2];
    int nv, ne, fixed[T], adj[T];
    void setup(const Row *r,int h,U own,U free){
        U cuts=1 | bit(count1(free));
        ne=0;
        for(int j=0;j<h;++j){
            int a=r[j].a,b=r[j].b;
            int fa=count1((bit(a)-1)&free), fb=count1((bit(b)-1)&free);
            cuts|=bit(fa)|bit(fb);
            e[ne++]={fa,fb,0};
            fixed[j]=count1((bit(b)-1)&own)-count1((bit(a)-1)&own);
            adj[j]=(a>b);
        }
        nv=count1(cuts);
        for(int i=0;i<h;++i){
            e[i].u=count1(cuts&(bit(e[i].u)-1));
            e[i].v=count1(cuts&(bit(e[i].v)-1));
        }
        int last=first(cuts),z=0;
        for(cuts&=cuts-1;cuts;cuts&=cuts-1){
            int d=first(cuts);
            e[ne++]={z,z+1,d-last}; ++z; last=d;
        }
    }
    bool check(int m,int extra,const Row *r,int h,const Byte *q,int n){
        for(int j=0;j<h;++j)
            e[j].c=q[r[j].i*(n+1)+m]-fixed[j]-adj[j]*m;
        int d[N+1]={};
        // Every equality contributes both edges. Gaps contribute 0..length.
        for(int rep=0;rep<nv;++rep){
            bool changed=false;
            auto eq=[&](int a,int b,int c){
                if(d[b]>d[a]+c) d[b]=d[a]+c,changed=true;
                else if(d[a]>d[b]-c) d[a]=d[b]-c,changed=true;
            };
            eq(0,nv-1,extra);
            for(int j=0;j<h;++j)eq(e[j].u,e[j].v,e[j].c);
            for(int j=h;j<ne;++j){
                auto [a,b,c]=e[j];
                if(d[b]>d[a]+c)d[b]=d[a]+c,changed=true;
                if(d[a]>d[b])d[a]=d[b],changed=true;
            }
            if(!changed)return true;
        }
        return false;
    }
};

U sizes(const Row *r,int h,U own,U free,int n,int lim,const Byte *q,const Table &tab){
    int lo=count1(own),hi=min(lim,lo+count1(free));
    if(lo>hi)return 0;
    U possible=bit(hi+1)-bit(lo);
    for(int j=0;j<h && possible;++j){
        auto [a,b,i]=r[j];
        U inside=range(a,b,n);
        int f=count1(own&inside),u=count1(free&inside);
        auto p=tab.lower[i];
        possible&=p[0][f]&~p[0][f+u+1]&p[1][lo-f]&~p[1][lo-f+count1(free)-u+1];
    }
    if(!possible||h==1)return possible;
    // At m=lo there are no optional copies and the bounds are sufficient.
    U ok=possible&bit(lo);
    possible&=~ok;
    if(possible){
        Binary b; b.setup(r,h,own,free);
        for(;possible;possible&=possible-1){
            int m=first(possible);
            if(b.check(m,m-lo,r,h,q,n))ok|=bit(m);
        }
    }
    return ok;
}

// Independent route implemented separately.
#include "gaps.hpp"

static U add(U sums,U opts,int n){
    U out=0;
    for(;opts;opts&=opts-1)out|=sums<<first(opts);
    return out&(bit(n+1)-1);
}

// status 0 owner collision, 1 empty letter, 2 impossible total, 3 compatible.
// May short-circuit a contradiction unless domains are requested.
int local(int n,int A,int len,int reset,const Byte *s,const Byte *k,const Byte *y,
          const Byte *q,const Table &tab,int mode,Byte &bad,Byte *domains){
    U own[N]={},filled=0;
    Row rows[T]; int hist[N]={},idx[T],order[N],seen=0;
    bad=0;
    for(int i=0;i<len;++i){
        int a=k[i]+(i==0||i==reset?0:s[i-1]);
        if(a>=n)a-=n;
        int b=a+y[i]; if(b>=n)b-=n;
        int x=s[i];
        if((filled&bit(b)) && !(own[x]&bit(b))){bad=i+1;return 0;}
        filled|=bit(b); own[x]|=bit(b);
        rows[i]={a,b,i};
        if(!hist[x]++)order[seen++]=x;
    }
    int lim=n+1-A;
    U free=(bit(n)-1)^filled;
    int start[N],end[N],z=0;
    for(int j=0;j<seen;j++){
        int x=order[j];
        start[x]=end[x]=z;
        z+=hist[x];
    }
    for(int i=0;i<len;i++)idx[end[s[i]]++]=i;
    int p=0;
    for(int j=1;j<seen;j++)if(hist[order[j]]>hist[order[p]])p=j;
    swap(order[0],order[p]);
    U sums=1;bool empty=false;
    Row r[T];
    for(int j=0;j<seen;j++){
        int x=order[j];
        for(int t=0;t<hist[x];t++)r[t]=rows[idx[start[x]+t]];
        U opts=mode?gaps(r,hist[x],own[x],free,n,lim,q,false):
                    sizes(r,hist[x],own[x],free,n,lim,q,tab);
        if(!opts){
            if(!domains)return 1;
            empty=true;
        }
        if(domains)for(int m=1;m<=lim;m++)domains[x*(n+1)+m]=bool(opts&bit(m));
        sums=add(sums,opts,n);
    }
    // Individual free positions are available to each unseen name. They
    // must also fit simultaneously, so at least A-seen holes are needed.
    int upper=min(lim,count1(free));
    if(seen<A && !upper)empty=true;
    if(domains)for(int x=0;x<A;x++)if(!hist[x])
        for(int m=1;m<=upper;m++)domains[x*(n+1)+m]=1;
    if(empty)return 1;
    int rem=A-seen;
    U compatible=bit(n-rem+1)-bit(max(0,n-rem*upper));
    return (sums&compatible)?3:2;
}

extern "C" int screen(int n,int A,int len,int reset,const Byte *s,int num,
        const int *offsets,const Byte *k,const Byte *y,const Byte *q,int mode,
        Byte *status,Byte *bad,Byte *domains,double budget){
    assert(n<=N&&A<=n&&len>0&&len<=T);
    auto t=clock();
    Table tab;
    if(!mode)tab.build(len,n+1-A,q,n);
    for(int j=0;j<num;++j){
        if(!(j&2047) && (clock()-t)>budget*CLOCKS_PER_SEC)return j;
        auto d=domains?domains+j*A*(n+1):nullptr;
        status[j]=mode?gap_screen(n,A,len,reset,s+offsets[j],k,y,q,bad[j],d):
                       local(n,A,len,reset,s+offsets[j],k,y,q,tab,mode,bad[j],d);
    }
    return num;
}
