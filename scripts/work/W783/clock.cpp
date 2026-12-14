// W783. Fast recursive inversion and independent forward replay.
// All positions in the input are raw, including c0.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstring>
#include <vector>
using namespace std;
using U = uint8_t;
using H = uint16_t;
using Row = array<U,83>;
constexpr int T=160, A=4096+83+82*T, P=2147483647;
constexpr int64_t G=16807, S=234899046;
struct Range {int p,a,q,b,n;};
static vector<Range> ranges;
struct Shuffle { Row q, qi; };
static Shuffle cache[2][A];
static Row eye;
static int64_t jump(int k) {
    int64_t a=G,z=S;
    for (; k; k>>=1,a=a*a%P) if(k&1) z=z*a%P;
    return z;
}
extern "C" int init(const U *data,int nr,int nf) {
    assert(nf==48);
    ranges.clear();
    for(int i=0;i<nr;++i,data+=5) ranges.push_back({data[0],data[1],data[2],data[3],data[4]});
    for(int i=0;i<83;++i) eye[i]=i;
    int64_t s=S;
    vector<int64_t> states;
    for(int i=0;i<A+83;++i){
        states.push_back(jump(i));
        assert(s==states.back());
        s=s*G%P;
    }
    for(int w:{82,83}) for(int k=0;k<A;++k) {
        auto &c=cache[w-82][k];
        c.q=c.qi=eye;
        // Descending swaps versus a reverse walk using jump-ahead and
        // a separate remainder comparison. The latter builds the inverse.
        auto z=states[k];
        for(int i=w-1;i;--i){
            z=z*G%P;
            swap(c.q[i],c.q[(i*z+P/2)/P]);
        }
        for(int i=1;i<w;++i){
            int64_t t=states[k+w-i]*i;
            int j=int(t/P)+(2*(t%P)>P);
            swap(c.qi[i],c.qi[j]);
        }
        for(int i=0;i<w;++i) assert(c.qi[c.q[i]]==i);
    }
    return A;
}

struct Pair { Row invert, forward; };
using Table=array<Pair,T>;
#ifdef EXTRA
#include "orders.hpp"
#endif
static void generate(int k,int w,int typ,int n,Table &f) {
#ifdef EXTRA
    if(typ>=4) { additional(k,w,typ,n,f);return; }
#endif
    assert((w==82 || w==83) && k>=0 && n<=T && k+(n-1)*(w-1)<A);
    for(int t=0;t<n;++t,k+=w-1) {
        auto &c=cache[w-82][k];
        auto &q=f[t].forward;
        auto &qi=f[t].invert;
        if(t==0 || typ<2) { q=c.q; qi=c.qi; }
        else {
            // Forward by applying Q, inverse by pulling back through Q^-1.
            auto &a=f[t-1];
            for(int i=0;i<w;++i) {
                q[i]=c.q[a.forward[i]];
                qi[i]=a.invert[c.qi[i]];
            }
        }
    }
    if(typ&1) for(int t=0;t<n;++t) swap(f[t].forward,f[t].invert);
}
struct Deck {
    Row B,pos;
    Row rank[83], card[83];
    int bar;
    Deck(const U *d,int start){
        for(int i=0;i<83;++i) {B[i]=d[i]; pos[d[i]]=i;}
        bar=start==1 ? d[0] : 5;
        for(int g=0;g<83;++g) {
            int i=0;
            for(U x:B) if(x!=g) {rank[g][x]=i; card[g][i++]=x;}
            assert(i==82);
        }
    }
};

extern "C" int fork(int stop,int start,int width,int typ,int delay,const U *d,const U *cards,U *out) {
    Deck D(d,start);
    Table f;
    generate(stop+delay,width,typ,80,f);
    for(int p=0;p<2;++p) {
        int a=D.bar,b=a;
        for(int t=0;t<80;++t){
            int x=*cards++;
            assert(x!=a);
            int y=width==83 ? f[t].forward[x] : D.card[b][f[t].forward[D.rank[a][x]]];
            *out++=y; a=x; b=y;
        }
    }
    return 0;
}

// A map fails at j if either card appeared at i<j without its partner.
// Count all conflicting pairs, not only the first inconsistent binding.
// Check against canonical first-occurrence codes and multiplicity differences.
static void compare(const U *x,const U *y,int n,H *counts,H *first,int r){
    int nx[83]={},ny[83]={},fx[83]={},fy[83]={};
    int a=0,b=0,c=0,d=0;
    int firstcode=0,firstpair=0;
    for(int j=0;j<n;++j) {
        int u=x[j],v=y[j];
        if(!fx[u]) fx[u]=j+1;
        if(!fy[v]) fy[v]=j+1;
        if(!firstcode && fx[u]!=fy[v]) firstcode=j+1;
        c+=nx[u]; d+=ny[v];
        if(nx[u] || ny[v]) {
            for(int i=0;i<j;++i) {
                bool L=x[i]==u, R=y[i]==v;
                if(L && R) {--c; --d;}
                if(L!=R) {
                    a+=L; b+=R;
                    if(!firstpair) {
                        firstpair=j+1;
                        if(!first[0]) {first[0]=r+1; first[1]=j+1; first[2]=i+1; first[3]=L ? 1:2;}
                    }
                }
            }
        }
        ++nx[u]; ++ny[v];
    }
    assert(firstcode==firstpair && c==a && d==b);
    counts[0]=a; counts[1]=b;
}

extern "C" int scan(int stop,int start,int w,int typ,int delay,int count,
                    const U *deck,const U *lens,const U *prints,H *out,U *save) {
    Deck D(deck,start);
    const int nr=int(ranges.size());
    const int size=6+2*nr;
    int height=0,N=0,base[9];
    U y[9*T]={},z[9*T]={};
    for(int p=0;p<9;++p){
        base[p]=N; N+=lens[p];
        assert(lens[p]<=T && lens[p]>start);
        height=max(height,lens[p]-start);
        int b=D.pos[D.bar];
        for(int j=base[p];j<base[p]+start;++j) z[j]=prints[j];
        for(int j=base[p]+start;j<N;++j){
            int i=D.pos[prints[j]];
            if(w==82 && b==i) return -(j+1);
            y[j]=w==82 ? i-(b<i) : prints[j];
            b=i;
        }
    }
    Table f;
    for(int h=0;h<count;++h,out+=size) {
        generate(stop+delay+h,w,typ,height,f);
        fill_n(out,size,0);
        for(int p=0;p<9;++p){
            int prev=D.pos[D.bar],end=base[p]+lens[p];
            int lo=base[p]+start;
            for(int j=lo;j<end;++j){
                int i=f[j-lo].invert[y[j]];
                if(w==82) { prev=i+(i>=prev); z[j]=D.B[prev]; }
                else z[j]=i;
            }
            // Independent physical deletion lists on the forward pass.
            int a=D.bar,b=D.bar;
            for(int j=lo;j<end;++j){
                int x=z[j];
                if(x==a) {
                    assert(w==83);
                    ++out[0];
                    if(!out[1]) out[1]=j+1;
                }
                const auto &m=f[j-lo].forward;
                b=w==82 ? D.card[b][m[D.rank[a][x]]] : m[x];
                assert(b==prints[j]);
                a=x;
            }
        }
        if(save) {assert(count==1); memcpy(save,z,N);}
        for(int i=0;i<nr;++i) {
            auto r=ranges[i];
            assert(r.a>=start && r.b>=start && r.a+r.n<=lens[r.p] && r.b+r.n<=lens[r.q]);
            compare(z+base[r.p]+r.a,z+base[r.q]+r.b,r.n,out+6+2*i,out+2,i);
        }
    }
    return count;
}
