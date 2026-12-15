// Two implementations on individual prefixes. All coordinates are B slots.
// Input candidate texts have already passed free-choice screening.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <vector>
using namespace std;
using u8 = unsigned char;
using i64 = int64_t;
constexpr int P=2147483647;
struct Gap {int left, right, count;};

namespace leftward {
bool valid(const int *m, int n, const u8 *wire, const u8 *txt, int g, int who,
           i64 seed, bool always) {
    // Impose a sequence of strict constraints (letter, ordinal, slot).
    int place[30][10] = {};
    int owner[84] = {}, order[84] = {};
    if(g>=0) owner[g]=who+1;
    int last=g, y=who;
    for(int i=0;i<n;++i) {
        int x=txt[i], v=wire[i];
        if(v==last || (owner[v] && owner[v]!=x+1)) return false;
        int k=m[x]-(y==x);
        if(k<1) return false;
        if(k>1 || always) seed=16807*seed%P;
        int rank=((k-1)*seed+P/2)/P + (y==x && last<v);
        if(order[v] && order[v]!=rank+1) return false;
        if(place[x][rank] && place[x][rank]!=v+1) return false;
        if(rank>=v+1 || m[x]-rank>83-v) return false;
        place[x][rank]=v+1;
        order[v]=rank+1;
        owner[v]=x+1;
        last=v; y=x;
    }
    // Sweep right endpoints in ascending order, assigning earliest free positions.
    bool used[83]; int start[30]={}, prior[30]={};
    for(int v=0;v<83;v++) used[v]=owner[v];
    for(int v=0;v<113;v++) {
        int x,b,end;
        if(v<83) {
            if(!owner[v]) continue;
            x=owner[v]-1;
            if(!order[v]) {prior[x]++; continue;}
            b=order[v]-1;
            end=v;
        } else {
            x=v-83;
            if(!start[x]) continue; // no fixed ranks: unrestricted after fixed owners
            b=m[x]; end=83;
        }
        if(b<prior[x]) return false;
        int u=start[x];
        for(int r=prior[x];r<b;r++) {
            while(u<end && used[u]) u++;
            if(u==end) return false;
            used[u++]=true;
        }
        start[x]=v+1; prior[x]=b+1;
    }
    return true;
}
bool fit(const int *m,int n,const u8 *w,const u8 *t,int g,int seed,bool always) {
    if(g<0) return valid(m,n,w,t,g,-1,seed,always);
    for(int j=0;j<n;++j)
        if(w[j]==g) return valid(m,n,w,t,g,t[j],seed,always);
    for(int a=0;a<30;++a)
        if(valid(m,n,w,t,g,a,seed,always)) return true;
    return false;
}
}

namespace rightward {
// Build obligations from the opposite end, materialize missing list
// positions, then use augmenting paths. No deadline sweep.
bool move(int u,Gap *domains,int *assigned,bool *tried) {
    for(int v=domains[u].right;v>=domains[u].left;--v) {
        if(tried[v]||assigned[v]==-2) continue;
        tried[v]=true;
        if(assigned[v]<0 || move(assigned[v],domains,assigned,tried)) {
            assigned[v]=u;
            return true;
        }
    }
    return false;
}
bool list_check(const int *m,int n,const u8 *w,const u8 *t,int g,int h,
                int state,bool always) {
    // Rows of slots in descending order. Track visits by ordinal from the
    // high end, with the old card explicitly excluded on doubles.
    int rows[30][10]={};
    int by[83]={}, prev_rank=-1;
    for(int i=0;i<n;i++) {
        int x=t[i], v=w[i], before=i?w[i-1]:g;
        int del=x==(i?t[i-1]:h);
        int k=m[x]-del;
        if(!k || v==before) return false;
        if(always||k!=1) {
            int z=16807*(state%127773)-2836*(state/127773);
            state=z<=0?z+P:z;
        }
        // The odd denominator has no half ties.
        int r=(2LL*(k-1)*(P-state)+P)/(2LL*P);
        if(del && (i? r>=prev_rank : g>v)) ++r;
        if(by[v] && by[v]!=1+x*10+r) return false;
        by[v]=1+x*10+r;
        if(rows[x][r] && rows[x][r]!=v+1) return false;
        rows[x][r]=v+1;
        prev_rank=r;
    }
    int assigned[83];
    for(int v=0;v<83;v++) assigned[v]=(by[v]||v==g)? -2:-1;
    Gap tasks[83]; int total=0;
    for(int x=0;x<30;x++) {
        int upper=83, count=0;
        for(int i=0;i<=m[x];i++) {
            int lower=i==m[x]?-1:rows[x][i]-1;
            if(lower==-1 && i<m[x]) {count++;continue;}
            if(upper<=lower) return false;
            if(x==h && !by[g] && lower<g && g<upper) count--;
            if(count<0 || count>=upper-lower) return false;
            if(lower!=-1||upper!=83)
                while(count-->0) tasks[total++]={lower+1,upper-1,1};
            count=0; upper=lower;
        }
    }
    for(int u=0;u<total;u++) {
        bool tried[83]={};
        if(!move(u,tasks,assigned,tried)) return false;
    }
    return true;
}
bool fit(const int *m,int n,const u8 *w,const u8 *t,int g,int s,bool always) {
    int a=-1;
    for(int i=n-1;i>=0;i--) if(w[i]==g) a=t[i];
    if(a>=0 || g<0) return list_check(m,n,w,t,g,a,s,always);
    for(int x=29;x>=0;--x) if(list_check(m,n,w,t,g,x,s,always)) return true;
    return false;
}
}

extern "C" void run(int route, const int *m, int n, int nw, int nt, const u8 *wires,
                    const u8 *texts,int seed, u8 *out) {
    for(int j=0;j<nw;j++) {
        auto w=wires+j*(n+1);
        int g=w[n]==255?-1:w[n];
        for(int i=0;i<nt;i++) {
            auto t=texts+i*n;
            int bits=0;
            for(int k=0;k<2;k++) {
                bool hit=route?rightward::fit(m,n,w,t,g,seed,k):leftward::fit(m,n,w,t,g,seed,k);
                bits|=hit<<k;
            }
            out[j*nt+i]=bits;
        }
    }
}
