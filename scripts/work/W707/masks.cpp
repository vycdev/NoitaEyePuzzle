// W707 follow-up 2. Split-state mask census, with unreachable columns pruned.
// Negating both nonzero draws preserves equality of R (p odd) and mod.
#include <cstdint>
#include <cassert>
#include <iostream>
#include <vector>
#include <set>
#include <algorithm>
using namespace std;
using U=uint64_t;
struct Form { U a,b; };
struct Site { U a,b,x,y,bit; };
U inverse(U x,U p) {
    U y=1;
    for(U k=p-2;k;k>>=1,x=x*x%p) if(k&1) y=y*x%p;
    return y;
}
template<U M> void count(U prime,U g,int f,int h,int n) {
    const U p=M?M:prime;
    vector<vector<Form>> rows(2);
    set<U> bad;
    for(auto &r:rows) {
        U a=1,b=0;
        for(int t=0;t<h+n;++t) {
            U z; cin>>z;
            a=a*g%p; b=b*g%p;
            r.push_back({a,b});
            if(f==2) a=a*z%p;
            else b=(b+(f?g:1)*z)%p;
            if(b) bad.insert((p-b)*inverse(a,p)%p);
        }
    }
    vector<Site> sites;
    int k; cin>>k;
    for(int j=0;j<k;j++) {
        int i; cin>>i;
        Form l=rows[0][i], r=rows[1][i];
        U diff=(r.b+p-l.b)%p;
        if(l.a==r.a && min(diff,p-diff)>(p-1)/81 && diff%82 && (p-diff)%82) continue;
        sites.push_back({l.a,r.a,l.b,r.b,1ULL<<j});
    }
    int size=1<<k;
    vector<int64_t> hist(2*size);
    auto mask=[&](U x,U y,U bit,U &r,U &m) {
        if((81*x+p/2)/p==(81*y+p/2)/p) r|=bit;
        if(x%82==y%82) m|=bit;
    };
    U mult=f==2?2:1;
    if(sites.empty()) hist[0]=hist[size]=p-1;
    else {
        for(U s=1;s<=(p-1)/mult;s++) {
            U r=0,m=0;
            for(auto &v:sites) {
                v.x+=v.a; if(v.x>=p) v.x-=p;
                v.y+=v.b; if(v.y>=p) v.y-=p;
                mask(v.x,v.y,v.bit,r,m);
            }
            hist[r]+=mult; hist[size+m]+=mult;
        }
    }
    for(U s:bad) {
        U r=0,m=0;
        // Only retained columns can ever contribute, even on continued faults.
        // Restore intercepts from their final, incremented values.
        for(auto v:sites) {
            U d=s+1;  // additive loop ended at s=p-1
            mask((v.x+v.a*d)%p,(v.y+v.b*d)%p,v.bit,r,m);
        }
        --hist[r]; --hist[size+m];
    }
    for(int j=0;j<2*size;j++) {
        assert(hist[j]>=0);
        if(hist[j]) cout<<j<<' '<<hist[j]<<' ';
    }
    cout<<'\n';
}
int main() {
    U p,g; int f,h,n;
    while(cin>>p>>g>>f>>h>>n) {
        if(p==2147483647) count<2147483647>(p,g,f,h,n);
        else count<0>(p,g,f,h,n);
    }
}
