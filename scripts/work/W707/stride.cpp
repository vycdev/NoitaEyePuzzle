// Difference paths for a clock that may consume 1..m PM draws per event.
// Count (signed nonzero displacement, schedule) pairs by largest stride.
#include <cstdint>
#include <cassert>
#include <iostream>
#include <algorithm>
#include <array>
#include <vector>
using namespace std;
using I=int64_t;
I inv(I a,I p) {return a==1?1:p-p/a*inv(p%a,p)%p;}
template<I M> struct Tree {
    I p,g,ratio,bound,scale;
    int n,m;
    I step[11][8], back[11][8],factor[11];
    array<I,12> track;
    I forward[9]={},reverse[9]={},passed[9]={},again[9]={};
    I canonical(I x) const {
        x%=M?M:p;
        return min(x,p-x);
    }
    void down(int i,I x,int used) {
        track[i]=x;
        if(i==n) {
            forward[used]+=2;
            if(ratio) {
                for(int j=0;j<=n;j++) {
                    I y=track[j]*scale%p;
                    I u=y*inv(ratio-1,p)%p, v=(u+y)%p;
                    if(scale==1 ? (81*u+p/2)/p!=(81*v+p/2)/p : u%82!=v%82) return;
                }
                passed[used]+=2;
            }
            return;
        }
        for(int k=0;k<m;k++) {
            I y=canonical(step[i][k]*x);
            if(y<=bound) down(i+1,y,max(used,k+1));
        }
    }
    void up(int i,I x,int used) {
        track[i]=x;
        if(i==0) {
            reverse[used]+=2;
            if(ratio) {
                for(int j=n;j>=0;j--) {
                    I u=track[j]*(scale*inv(ratio-1,p)%p)%p;
                    I v=ratio*u%p;
                    if(scale==1 ? (162*u/p+1)/2!=(162*v/p+1)/2 : (u-v)%82!=0) return;
                }
                again[used]+=2;
            }
            return;
        }
        // Uncentered residues propagated with iterated inverse PM steps.
        for(int k=m-1;k>=0;k--) {
            I y=x*back[i-1][k]%(M?M:p);
            if(y<=bound || y>=p-bound) up(i-1,y,max(used,k+1));
        }
    }
    void count() {
        assert(n>0 && n<=11 && m>0 && m<=8 && ratio!=1);
        for(int i=0;i<n;++i) {
            cin>>factor[i];
            I x=factor[i],y=inv(x,p);
            for(int j=0;j<m;j++) {
                step[i][j]=x=x*g%p;
                back[i][j]=y=y*inv(g,p)%p;
                assert(x*y%p==1);
            }
        }
        bound=scale==1?(p-1)/81:(p-2)/82;
        for(I x=1;x<=bound;++x) down(0,x,0);
        for(I x=1;x<=bound;++x) up(n,x,0);
        I total=0,exact=0;
        for(int k=1;k<=m;k++) {
            assert(forward[k]==reverse[k] && passed[k]==again[k]);
            total+=forward[k]; exact+=passed[k];
            cout<<total<<' '<<exact<<' ';
        }
        cout<<'\n';
    }
};
template<I M> void batch(I p,I g,I ratio,I scale,int n,int m) {
    Tree<M> tree;
    tree.p=p; tree.g=g; tree.ratio=ratio; tree.scale=scale; tree.n=n; tree.m=m;
    tree.count();
}
int main() {
    I p,g,r,s; int n,m;
    while(cin>>p>>g>>r>>s>>n>>m) {
        if(p==2147483647) batch<2147483647>(p,g,r,s,n,m);
        else batch<0>(p,g,r,s,n,m);
    }
}
