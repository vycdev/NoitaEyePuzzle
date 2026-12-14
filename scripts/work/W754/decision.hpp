// Existence only. The first n symbols of each supplied side give at most 2n edges.
// Packed residues are local to components. No absolute tables are emitted.
#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <numeric>
#include <vector>
namespace feedback {
using namespace std;
using Bits = unsigned __int128;
constexpr int MAXA=37, V=2*MAXA+1, MAXN=192;
enum Reason {PASS, CYCLE, EQUAL, PACK};
struct Edge { int x,h,z; }; // h indexes a second bank including a sentinel
struct System {
    int a, n=0;
    Edge edges[2*MAXN];
    void add(int x,int h,int z) {
        assert(x>=0 && x<a && h>=0 && h<=a && n<2*MAXN);
        edges[n++]={x,h,z};
    }
};

// A: fix the largest set. Try rotations in descending size order. A singleton
// always fits at the end. Every possible translate is considered on failure.
template<int M> bool placeA(Bits *s,int k,Bits taken) {
    if(!k) return true;
    Bits b=s[k-1];
    for(int i=0;i<M;i++){
        if(!(b&taken) && placeA<M>(s,k-1,taken|b)) return true;
        b=((b<<1)&((Bits(1)<<M)-1)) | (b>>(M-1));
    }
    return false;
}
template<int M> Reason graph(const System& g) {
    int head[V], next[4*MAXN], to[4*MAXN], weight[4*MAXN];
    int label[V], q[V], count=0, size=2*g.a+1;
    fill_n(head,size,-1); fill_n(label,size,-1);
    auto arc=[&](int a,int b,int w) {
        next[count]=head[a]; head[a]=count; to[count]=b; weight[count++]=w;
    };
    for(int i=0;i<g.n;i++){
        auto [x,h,z]=g.edges[i]; h+=g.a;
        arc(h,x,z); arc(x,h,M-z);
    }
    int k=0;
    Bits sets[MAXA];
    bool conflict=false;
    for(int root=0;root<g.a;root++){
        if(label[root]>=0 || head[root]<0) continue;
        q[0]=root; label[root]=0;
        Bits used=0;
        int n=1;
        for(int i=0;i<n;i++){
            int u=q[i];
            if(u<g.a) {
                Bits bit=Bits(1)<<label[u];
                conflict|=bool(bit&used); used|=bit;
            }
            for(int j=head[u];j>=0;j=next[j]){
                int v=to[j], value=(label[u]+weight[j])%M;
                if(label[v]<0){q[n++]=v;label[v]=value;}
                else if(label[v]!=value) return CYCLE;
            }
        }
        if(used&(used-1)) sets[k++]=used;
    }
    if(conflict) return EQUAL;
    if(k<2) return PASS;
    auto card=[](Bits b){ return __builtin_popcountll(b)+__builtin_popcountll(b>>64); };
    sort(sets,sets+k,[&](Bits b,Bits c){return card(b)<card(c);});
    return placeA<M>(sets,k-1,sets[k-1])?PASS:PACK;
}

// B: eliminate rows u - v = c with increasing pivots, H columns first.
// A pivot has exactly one other nonzero coefficient, -1. Subtracting
// a multiple of that row preserves this form, also in characteristic 2.
template<int P> bool eliminate(const System& g,int *freevar,int *rhs) {
    int bound=2*g.a+1;
    fill_n(freevar,bound,-1);
    for(int i=g.n-1;i>=0;i--){
        auto e=g.edges[i];
        int u=e.x+g.a+1,v=e.h,c=e.z%P;
        while(u!=v){
            if(u>v){swap(u,v); c=(P-c)%P;}
            if(freevar[u]==-1){freevar[u]=v;rhs[u]=c;break;}
            c=(c+P-rhs[u])%P;
            u=freevar[u];
        }
        if(u==v && c) return false;
    }
    for(int i=bound-1;i>=0;i--){
        int v=freevar[i];
        if(v<0) {freevar[i]=i;rhs[i]=0;}
        else {rhs[i]=(rhs[i]+rhs[v])%P; freevar[i]=freevar[v];}
    }
    return true;
}

// Enumerate possible positions of a component's anchor. A used slot
// forbids one anchor position per relative offset. Choose the most
// constrained remaining set; use an explicit occupied-position array.
template<int M> struct Placement {
    int n=0,lens[MAXA]{}, values[MAXA][MAXA], ids[MAXA], filled[MAXA], nf=0;
    bool solve(int pos) {
        if(pos==n) return true;
        int best=M+1,choice=-1;
        bool avail[M];
        for(int i=pos;i<n;i++){
            int id=ids[i],cnt=M;
            bool ban[M]{};
            for(int j=0;j<nf;j++) for(int b=0;b<lens[id];b++){
                int t=(M+filled[j]-values[id][b])%M;
                if(!ban[t]){ban[t]=true;--cnt;}
            }
            if(!cnt) return false;
            if(cnt<best){
                best=cnt; choice=i;
                for(int j=0;j<M;j++) avail[j]=!ban[j];
            }
        }
        swap(ids[pos],ids[choice]);
        int id=ids[pos],old=nf;
        for(int t=M-1;t>=0;t--) if(avail[t]){
            for(int b=0;b<lens[id];b++) filled[nf++]=(values[id][b]+t)%M;
            if(solve(pos+1)) return true;
            nf=old;
        }
        swap(ids[pos],ids[choice]);
        return false;
    }
};
template<int M> Reason linear(const System& g) {
    static_assert(M%2==0 && (M/2)%2==1);
    constexpr int P=M/2;
    int a[V],b[V],x[V],y[V];
    if(!eliminate<2>(g,a,x) || !eliminate<P>(g,b,y)) return CYCLE;
    Placement<M> p;
    for(int i=g.a+1;i<=2*g.a;i++){
        assert(a[i]==b[i] && b[i]>=i);
        int group=b[i]-g.a-1;
        int res=y[i]+P*((y[i]&1)!=x[i]);
        for(int j=0;j<p.lens[group];j++) if(p.values[group][j]==res) return EQUAL;
        p.values[group][p.lens[group]++]=res;
    }
    for(int i=0;i<g.a;i++) if(p.lens[i]>1) p.ids[p.n++]=i;
    if(p.n<=1) return PASS;
    int r=p.ids[0];
    copy_n(p.values[r],p.lens[r],p.filled); p.nf=p.lens[r];
    return p.solve(1)?PASS:PACK;
}
using Test=Reason(*)(const System&);
struct Trial {
    const uint8_t *letters,*z;
    int d;
    void append(System& s,int t) const {
        s.add(letters[t],t<d?s.a:letters[t-d],z[t]);
    }
};
inline System equations(int a,Trial u,int n,Trial v={}) {
    System s; s.a=a;
    for(int i=0;i<n;i++){
        u.append(s,i);
        if(v.letters) v.append(s,i);
    }
    return s;
}
}
