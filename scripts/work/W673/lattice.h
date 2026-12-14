#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>

// Exact consecutive-state box enumeration, independent of the order of
// the precomputed basis. If x = z*B is inside the box, then z = x*C/p.
// Extrema of each coordinate on the full box contain every such integer z.
using I=int64_t;
constexpr I p=2147483647, a=16807, inv=1407677000;
constexpr int dim=6;
using Vec=std::array<I,dim>;
Vec B[dim],C[dim];
#ifdef W673_SPACED
std::array<I,9> jumps;
#endif
void load(){
    for(auto M:{B,C})for(int i=0;i<dim;i++)for(auto& x:M[i])std::cin>>x;
    for(int i=0;i<dim;i++)for(int j=0;j<dim;j++){
        I v=0;
        for(int k=0;k<dim;k++)v+=B[i][k]*C[k][j];
        assert(v==p*(i==j));
        assert(std::abs(B[i][j])<500000000 && std::abs(C[i][j])<500);
    }
}
I floorp(I v){return v/p-(v%p<0);}
struct Window{I l,h;};
int draw(int law,I s,int n){
    if(law==0)return n*s/p;
    if(law==1)return ((n-1)*s+p/2)/p;
    return int(double(n)*(double(s)*4.656612875e-10));
}
// Inclusive monotone preimages, including the repository's double rule.
Window bins[3][257][256];
int boundary(int law,int n,int v){
    I lo=1,hi=p;
    while(lo<hi){
        I x=(lo+hi)/2;
        if(draw(law,x,n)<v)lo=x+1;else hi=x;
    }
    return lo;
}
void init(){
    for(int law=0;law<3;law++)for(int n=1;n<=256;n++){
        int prev=1;
        for(int j=0;j<n;j++){
            I next=boundary(law,n,j+1);
            bins[law][n][j]={prev,next-1};
            assert(draw(law,prev,n)==j && draw(law,next-1,n)==j);
            prev=next;
        }
        assert(prev==p);
    }
}
struct Box{
    Window w[9];
    Vec l,h;
    template<class Emit> void enumerate(Emit emit){
        for(int i=0;i<dim;i++){
            I lb=0,ub=0;
            for(int j=0;j<dim;j++){
                I c=C[j][i];
                lb+=c*(c<0?w[j].h:w[j].l);
                ub+=c*(c<0?w[j].l:w[j].h);
            }
            l[i]=-floorp(-lb);
            h[i]=floorp(ub);
            if(l[i]>h[i])return;
        }
        next<0>(0,emit);
    }
    template<int i,class Emit> void next(I x,Emit& emit){
        if constexpr(i==dim){
            if(w[0].l>x || x>w[0].h)return;
            // Multiplying x by a reproduces all subsequent canonical states
            // even if the enumerated lattice vector uses a different lift.
            // Check the full lift to avoid duplicates in the callback.
            I y=x;
            for(int j=1;j<9;j++){
#ifdef W673_SPACED
                y=x*jumps[j]%p;
#else
                y=y*a%p;
#endif
                if(y<w[j].l||y>w[j].h)return;
                if(j<dim){
                    I lift=0;
                    for(int u=0;u<dim;u++)lift+=z[u]*B[u][j];
                    if(lift!=y)return;
                }
            }
            emit(x*inv%p);
        }else{
            for(I m=l[i];m<=h[i];m++){
                z[i]=m;
                next<i+1>(x+m*B[i][0],emit);
            }
        }
    }
    Vec z;
};
using Word=std::array<int,9>;
template<class Emit>void test(const Word &v,int law,int low,int high,bool deal,Emit emit){
    Box b; int js[9];
    for(int t=0;t<9;t++){
        int j=v[t]-low,n=high-low+1;
        if(deal){
            j=v[8-t]-low;
            n-=t;
            for(int q=0;q<t;q++)if(j==high-low-q)j=js[q];
            js[t]=j;
        }
        if(j<0||j>=n)return;
        b.w[t]=bins[law][n][j];
    }
    b.enumerate(emit);
}
