// Integer cover for rounded mask streams. Floating point only proposes
// short relations. All uses for rejection have integer certificates.
#pragma once
#include <array>
#include <cassert>
#include <cmath>
#include <algorithm>
#include <cstdint>
using namespace std;
namespace cover {
using I=int64_t;
using Wide=__int128;
constexpr I P0=2147483647;
constexpr int K=9;
using Vec=array<I,K>;
using Mat=array<Vec,K>;
inline I mod(I n,I p){n%=p;return n<0?n+p:n;}
inline I inverse(I a,I p){
    I t=a,r=1;
    for(int k=p-2;k>0;k>>=1,t=t*t%p)if(k&1)r=r*t%p;
    assert(a*r%p==1);
    return r;
}
inline I floor_div(I n,I p){return n/p-(n%p<0);}
inline I ceil_div(I n,I p){return -floor_div(-n,p);}
struct Box {Vec lo,hi;}; // components of u are in [lo/denom,hi/denom]
struct Lattice {
    Mat b{};
    Vec lambda{},map{};
    I p;
    // Initial basis: p e0 and ei - (ai/a0) e0. Integral row operations
    // preserve every modular relation. The tracked coefficients express
    // p e0 modulo p times the lattice.
    Lattice(const Vec& a,I prime,bool replay):p(prime){
        double mu[K][K]{},norm[K]{};
        I inv=inverse(a[0],p);
        b[0][0]=p;lambda[0]=1;norm[0]=double(p)*p;
        for(int i=1;i<K;i++){
            I v=mod(-a[i]*inv,p);if(v>p/2)v-=p;
            b[i][0]=v;b[i][i]=1;
            norm[i]=1;mu[i][0]=double(v)/p;
        }
        int k=1,steps=0;
        while(k<K){
            ++steps;assert(steps<5000);
            for(int j=k-1;j>=0;j--){
                double v=mu[k][j];
                if(abs(v)<=0.50000001)continue;
                assert(abs(v)<1e10);
                I q=llround(v);
                for(int l=0;l<K;l++){
                    Wide cell=Wide(b[k][l])-Wide(q)*b[j][l];
                    assert(cell>-I(1e14) && cell<I(1e14));
                    b[k][l]=I(cell);
                }
                lambda[j]=mod(lambda[j]+(q%p)*lambda[k],p);
                for(int i=0;i<j;i++)mu[k][i]-=q*mu[j][i];
                mu[k][j]-=q;
            }
            int j=k-1;
            double m=mu[k][j],sum=norm[k]+m*m*norm[j];
            if(sum>=(replay?0.98:0.94)*norm[j]){k++;continue;}
            swap(b[k],b[j]);swap(lambda[k],lambda[j]);
            for(int i=0;i<j;i++)swap(mu[k][i],mu[j][i]);
            double r=m*norm[j]/sum;
            norm[k]*=norm[j]/sum;norm[j]=sum;mu[k][j]=r;
            for(int i=k+1;i<K;i++){
                double v=mu[i][k];mu[i][k]=mu[i][j]-m*v;
                mu[i][j]=v+r*mu[i][k];
            }
            k=max(1,j);
        }
        if(replay)left_kernel();
        certify(a);
    }
    // Replay finds a relation anew by reducing B^T modulo p. This does
    // not use or trust the coefficient updates of the first traversal.
    void left_kernel(){
        Mat r;
        for(int i=0;i<K;i++)for(int j=0;j<K;j++)r[i][j]=mod(b[j][i],p);
        int rank=0,free=-1;
        for(int j=0;j<K;j++){
            int i=rank;while(i<K && !r[i][j])i++;
            if(i==K){assert(free<0);free=j;continue;}
            swap(r[rank],r[i]);I t=inverse(r[rank][j],p);
            for(int h=0;h<K;h++)r[rank][h]=r[rank][h]*t%p;
            for(int h=0;h<K;h++)if(h!=rank && r[h][j]){
                I scale=p-r[h][j];
                for(int l=0;l<K;l++)r[h][l]=(r[h][l]+scale*r[rank][l])%p;
            }
            rank++;
        }
        assert(rank==K-1 && free>=0);
        for(int i=0;i<K;i++)lambda[i]=i==free?1:mod(-r[i-(i>free)][free],p);
    }
    // For all feasible s, u = a*s/p + z, z integral. Verify B*a/p
    // integral and lambda*B/p integral. Then n=B*u is integral and
    // lambda*n = (lambda*B/p)*a*s mod p. Its multiplier must be a unit.
    void certify(const Vec& a){
        I mult=0;
        for(int i=0;i<K;i++){
            Wide x=0,y=0;
            for(int j=0;j<K;j++){
                assert(abs(b[i][j])<=1000000);
                x+=Wide(b[i][j])*a[j];y+=Wide(lambda[j])*b[j][i];
            }
            assert(x%p==0 && y%p==0);
            mult=mod(mult+I(y/p%p)*a[i],p);
        }
        I t=inverse(mult,p);
        for(int i=0;i<K;i++)map[i]=t*lambda[i]%p;
    }
    Box project(const Box& box,bool replay,I denom=162) const{
        Box n;
        for(int i=0;i<K;i++){
            I l=0,h=0;
            if(replay){
                // Center plus/minus radius, denominator doubled.
                I mid=0,radius=0;
                for(int j=0;j<K;j++){
                    mid+=b[i][j]*(box.lo[j]+box.hi[j]);
                    radius+=abs(b[i][j])*(box.hi[j]-box.lo[j]);
                }
                l=(mid-radius)/(2*denom)+((mid-radius)%(2*denom)>0);
                h=(mid+radius)/(2*denom)-((mid+radius)%(2*denom)<0);
            }else{
                for(int j=0;j<K;j++){
                    I u=b[i][j]*box.lo[j],v=b[i][j]*box.hi[j];
                    l+=min(u,v);h+=max(u,v);
                }
                l=ceil_div(l,denom);h=floor_div(h,denom);
            }
            n.lo[i]=l;n.hi[i]=h;
        }
        return n;
    }
    template<class Emit> void walk(const Box& n,int i,I s,Emit& emit)const{
        if(i==K){if(s)emit(s);return;}
        s=mod(s+(n.lo[i]%p)*map[i],p);
        for(I j=n.lo[i];j<=n.hi[i];j++){
            walk(n,i+1,s,emit);
            s+=map[i];if(s>=p)s-=p;
        }
    }
    template<class Emit> void odometer(const Box& n,Emit& emit)const{
        Vec pos=n.lo;
        I s=0;Vec undo{};
        for(int i=0;i<K;i++){
            if(n.lo[i]>n.hi[i])return;
            s=mod(s+(pos[i]%p)*map[i],p);
            undo[i]=mod((n.lo[i]-n.hi[i])%p*map[i],p);
        }
        for(;;){
            if(s)emit(s);
            int i=0;
            while(i<K && pos[i]==n.hi[i]){
                s=(s+undo[i])%p;
                pos[i]=n.lo[i];++i;
            }
            if(i==K)return;
            pos[i]++;s+=map[i];if(s>=p)s-=p;
        }
    }
};
}
