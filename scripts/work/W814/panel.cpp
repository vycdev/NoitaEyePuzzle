// Maximum legal prefix for one panel with fresh, independent marks.
// An impossible (t+1)st read on all branches returns t. No size premise.
#include "../W798/banks.hpp"
#include <cstring>
#include <utility>
using namespace std;
namespace{
constexpr int N=83;
using Deck=array<Byte,N>;
struct Data {
    int n;
    const Byte *b,*s,*q;
    Deck pos{},where{},rot[144]{};
    Data(int n,const Byte *b,const Byte *s,const Byte *q):n(n),b(b),s(s),q(q){
        for(int r=0;r<n;r++){
            pos[s[r]]=r;
            where[b[r]]=r;
            rot[0][r]=r;
        }
        for(int i=1;i<144;i++) for(int j=0;j<n;j++)
            rot[i][j]=rot[i-1][s[j]];
    }
};
struct Model {
    const Data &p;
    Deck other{},z{};
    Model(const Data&p,int a,int c):p(p){
        for(int r=0;r<p.n;r++){
            int i=p.q[r],j=p.q[(r*a+c)%p.n];
            other[r]=j;
            int k=p.pos[r];
            z[r]=(k==i || k==j)?i^j^k:k;
        }
    }
};
struct Cap{};
struct Solve {
    const Model&m;
    const Data&p;
    const Byte*w;
    int L,cap;
    int used=0;
    const Byte *guide=nullptr;
    int8_t assignment[144];
    Solve(const Model&m,const Byte*w,int L,int cap):m(m),p(m.p),w(w),L(L),cap(cap){
        fill(assignment,assignment+L,-1);
    }
    void check(int *r,int *on){
        Deck live{};
        copy(p.b,p.b+p.n,live.begin());
        Wide bank=0;
        for(int t=0;t<L;t++) bank|=bit(r[t]);
        for(int t=0;t<L;t++){
            int x=r[t];
            assert(live[x]==w[t]);
            auto old=live;
            for(int j=0;j<p.n;j++) live[j]=old[p.s[j]];
            if(on[t]) swap(live[p.q[x]],live[m.other[x]]);
            for(int j=0;j<p.n;j++) if(bank&bit(j)) assert(live[j]!=w[t]);
        }
    }
    template<bool direct> int fork(int j){
        if(used>=cap) throw Cap{};
        used++;
        assignment[j]=guide?guide[j]:0;
        int ret=direct?positions():rotated();
        if(ret<L){
            assignment[j]^=1;
            ret=max(ret,direct?positions():rotated());
        }
        assignment[j]=-1;
        return ret;
    }
    int positions(){
        int r[144],on[144];
        Wide bank=0;
        for(int t=0;t<L;t++){
            int x=p.where[w[t]];
            for(int j=0;j<t;j++){
                int a=p.q[r[j]],b=m.other[r[j]];
                x=p.pos[x];
                if(a==b || (x!=a && x!=b)) continue;
                if(on[j]<0) return fork<true>(j);
                if(on[j]) x^=a^b;
            }
            bool add=!(bank&bit(x));
            bank|=bit(x);
            r[t]=x;on[t]=assignment[t];
            for(int i=add?0:t;i<=t;i++){
                bool off=!(bank&bit(p.pos[r[i]]));
                bool marked=!(bank&bit(m.z[r[i]]));
                if(!off && on[i]!=1) {
                    if(on[i]==0 || !marked) return t;
                    on[i]=1;
                }
                if(!marked && on[i]!=0){
                    if(on[i]==1 || !off) return t;
                    on[i]=0;
                }
            }
        }
        for(int j=0;j<L;j++) if(on[j]<0) on[j]=0;
        check(r,on);
        return L;
    }
    int rotated(){
        // Hold card names at coordinates S^t[j]. If a mark isn't bound
        // both affected occupants are erased until one is requested.
        Deck deck{};
        copy(p.b,p.b+p.n,deck.begin());
        int lost[N],r[144],on[144],dest[144][2];
        for(int t=0;t<L;t++){
            int g=w[t];
            auto it=find(deck.begin(),deck.begin()+p.n,g);
            if(it==deck.begin()+p.n) return fork<false>(lost[g]);
            int x=find(p.rot[t].begin(),p.rot[t].begin()+p.n,it-deck.begin())-p.rot[t].begin();
            assert(x<p.n);
            r[t]=x;
            // Direct gather row inverse by reading S. Do not rely on
            // the first route's cached destination or safety domains.
            int a=p.q[x],b=m.other[x];
            int z=find(p.s,p.s+p.n,x)-p.s;
            dest[t][0]=z;
            dest[t][1]=a==z?b:b==z?a:z;
            int flags=assignment[t]<0?3:1<<assignment[t];
            on[t]=flags;
            for(int j=0;j<=t;j++){
                if(dest[j][0]==x) on[j]&=2;
                if(dest[j][1]==x) on[j]&=1;
                if(dest[t][0]==r[j]) on[t]&=2;
                if(dest[t][1]==r[j]) on[t]&=1;
                if(!on[j] || !on[t]) return t;
            }
            if(a!=b){
                int left=p.rot[t+1][a],right=p.rot[t+1][b];
                if(assignment[t]==1) swap(deck[left],deck[right]);
                else if(assignment[t]<0){
                    for(int j:{left,right}) if(deck[j]!=255){
                        lost[deck[j]]=t;
                        deck[j]=255;
                    }
                }
            }
        }
        for(int t=0;t<L;t++) on[t]=(on[t]==2);
        check(r,on);
        return L;
    }
};
}
extern "C" void panels(int n,int H,int f,const Byte*b,const Byte*s,const Byte*q,const Byte*obs,
                      int variant,int cap,int *out){
    Data p(n,b,s,q);
    for(int a=0;a<n;a++) for(int c=0;c<n;c++){
        if(variant==0 && (a!=1 || !c)) continue;
        if(variant==1 && a==1 && c) continue;
        Model m(p,a,c);
        for(int j=0;j<H;j++){
            int len=obs[j*143]-f;
            auto w=obs+143*j+1+f;
            Solve left(m,w,len,cap),right(m,w,len,cap);
            int i=-1,k=-1;
            try{i=left.positions();}catch(Cap&){}
            try{k=right.rotated();}catch(Cap&){}
            assert(i<0||k<0||i==k);
            out[0]=min(i,k);out[1]=left.used;out[2]=right.used;
            out+=3;
        }
    }
}
extern "C" void single(int n,int H,int f,const Byte*b,const Byte*s,const Byte*q,const Byte*obs,
                      int a,int c,int cap,int *out,const Byte *guide){
    Data p(n,b,s,q);
    Model m(p,a,c);
    for(int j=0;j<H;j++){
        int len=obs[j*143]-f;
        auto w=obs+143*j+1+f;
        Solve left(m,w,len,cap),right(m,w,len,cap);
        if(guide) left.guide=right.guide=guide+j*143;
        int i=-1,k=-1;
        try{i=left.positions();}catch(Cap&){}
        try{k=right.rotated();}catch(Cap&){}
        assert(i<0||k<0||i==k);
        out[0]=min(i,k);out[1]=left.used;out[2]=right.used;
        out+=3;
    }
}
