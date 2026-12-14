// Minimum radius giving a nonzero difference path. First minimize forwards
// with a decreasing cutoff, then certify counts <= B and < B in reverse.
#include <vector>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <algorithm>
using namespace std;
using I=int64_t;

template<I M> void trial(I prime,int n,I imod) {
    const I p=M?M:prime;
    vector<I> a(n),b(n);
    a[0]=b[0]=1;
    for(int i=1;i<n;i++) cin>>a[i];
    for(int i=1;i<n;i++) cin>>b[i];
    auto dist=[=](I x){return min(x,p-x);};
    for(int adapt=0;adapt<=1;adapt++) {
        I radius=p/2, ties=0;
        auto inspect=[&](I x) {
            I high=0;
            for(int j=0;j<n;j++) {
                if(j) x=a[j]*x%p;
                I d=dist(x);
                if(adapt && ((x<p-1 && x%82==0) || (x>1 && (p-x)%82==0))) continue;
                if(d>radius) return;
                high=max(d,high);
            }
            if(high<radius) {ties=0; radius=high;}
            ++ties;
        };
        // Orient on the positive displacement. Treat every possible
        // mod hit first, then skip that set when visiting the interval.
        if(adapt) for(I t=82;t<=p-2;t+=82) inspect(dist(t));
        for(I x=1;x<=radius;x++) {
            if(adapt && (x%82==0 || (x>1 && (p-x)%82==0))) continue;
            inspect(x);
        }
        // Verify by direct cumulative inverse products at the far end.
        I equal=0,less=0;
        auto test=[&](I y) {
            I high=0;
            for(I mult:b) {
                I x=mult*y%p;
                if(adapt && dist(x*imod%p)<=(p-2)/82) continue;
                high=max(high,dist(x));
                if(high>radius) return;
            }
            if(high==radius) equal++; else less++;
        };
        for(I y=1;y<=radius;y++) test(y);
        if(adapt) for(I j=1;j<=(p-2)/82;j++) if(dist(j*82)>radius) test(j*82);
        assert(ties==equal && equal>0 && !less);
        cout<<radius<<' '<<2*ties<<' ';
    }
    cout<<'\n';
}
int main() {
    I p,imod; int n;
    while(cin>>p>>n>>imod) {
        if(p==2147483647) trial<2147483647>(p,n,imod);
        else trial<0>(p,n,imod);
    }
}
