// Independent traversal in E1 draw order. No affine event table.
// First find W's corresponding draw by a constant shift/scale. On hits,
// undo every early update for each panel, then walk both streams literally.
#include <iostream>
#include <cassert>
#include <vector>
#include <algorithm>
using namespace std;
using I = long long;
I reciprocal(I a,I m) {
    I b=m,x=1,y=0;
    while(b) {
        I q=a/b;
        a-=q*b; swap(a,b);
        x-=q*y; swap(x,y);
    }
    assert(a==1);
    return (x%m+m)%m;
}
struct Record {
    I raw=0; vector<I> alive, complete;
    Record(int n):alive(n),complete(n){}
    void print() {
        cout<<raw;
        for(auto c:alive) cout<<' '<<c;
        for(auto c:complete) cout<<' '<<c;
    }
};
template<I M> void replay(I input,I g,int fb,int h,int n) {
    const I p=M?M:input;
    vector<vector<I>> z(2,vector<I>(h+n)), undo(2,vector<I>(h));
    I ig=reciprocal(g,p), trial[2];
    auto apply=[=](I u,I k) {
        if(fb==2) return (u*k)%p;
        if(fb==1) return (u+g*k)%p;
        return (u+k)%p;
    };
    for(int i=0;i<2;++i) {
        for(auto &k:z[i]) cin>>k;
        I s=1;
        for(int j=0;j<h;++j) {
            I k=z[i][j];
            undo[i][j]=fb==2 ? reciprocal(k,p) : p-(fb==1?g*k%p:k);
            s=apply(s*g%p,k);
        }
        trial[i]=s*g%p;
    }
    I scale=fb==2?trial[1]*reciprocal(trial[0],p)%p:1;
    I shift=fb==2?0:(trial[1]+p-trial[0])%p;
    // R bins are half-open [ceil((2k-1)p/162),ceil((2k+1)p/162)).
    I edge[83]={0};
    for(int k=1;k<82;++k) edge[k]=((2*k-1)*p+161)/162;
    edge[82]=p;
    auto bin=[=](I u){return (162*u/p+1)/2;};
    Record round(n), mod(n);
    int ix=0;
    for(I x=1;x<p;++x) {
        while(x>=edge[ix+1]) ++ix;
        I y=(x*scale+shift)%p;
        bool a=(edge[ix]<=y && y<edge[ix+1]);
        bool b=(x-y)%82==0;
        if((!a && !b) || !y) continue;
        I before[2]={x,y};
        bool valid=true;
        for(int i=0;i<2;++i) {
            I v=before[i];
            for(int j=h-1;j>=0;--j) {
                v=v*ig%p;
                v=(fb==2?v*undo[i][j]:v+undo[i][j])%p;
                if(!v) {valid=false; break;}
            }
            before[i]=v*ig%p;
        }
        if(!valid) continue;
        assert(before[0]==before[1] && before[0]);
        round.raw+=a; mod.raw+=b;
        I u=x,v=y;
        int nr=0,nm=0;
        for(int j=0;j<n;++j) {
            if(j) {
                a=a && bin(u)==bin(v);
                b=b && (u-v)%82==0;
            }
            if(fb==2 && !a && !b) break; // zero is unreachable
            I l=apply(u,z[0][h+j]), r=apply(v,z[1][h+j]);
            if(!l || !r) {valid=false; break;}
            if(a) ++round.alive[nr++];
            if(b) ++mod.alive[nm++];
            u=l*g%p; v=r*g%p;
        }
        if(valid) {
            while(nr) ++round.complete[--nr];
            while(nm) ++mod.complete[--nm];
        }
    }
    round.print(); cout<<' '; mod.print(); cout<<'\n';
}
int main() {
    I p,g; int f,h,n;
    while(cin>>p>>g>>f>>h>>n) {
        if(p==2147483647) replay<2147483647>(p,g,f,h,n);
        else replay<0>(p,g,f,h,n);
    }
}
