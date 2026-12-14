// Merge at c38 under mul fixes the draw ratio at c32. Count through
// c32 backwards using the possible signed differences at the last site.
#include <cstdint>
#include <cassert>
#include <iostream>
using namespace std;
using I=int64_t;
I power(I a,I e,I p) {
    I out=1;
    while(e) { if(e&1) out=out*a%p; a=a*a%p; e/=2; }
    return out;
}
template<I M> void test(I prime,I g) {
    const I p=M?M:prime;
    I e[8],w[8],x=1,y=1;
    for(I &a:e) cin>>a;
    for(I &a:w) cin>>a;
    for(int j=7;j>=2;j--) {
        x=x*power(g*e[j]%p,p-2,p)%p;
        y=y*power(g*w[j]%p,p-2,p)%p;
    }
    assert(e[0]==w[0] && e[1]==w[1] && e[2]==w[2]);
    I ratio=y*power(x,p-2,p)%p;
    I l=power(g*e[1]%p,p-2,p);
    I k=power(g*e[0]%p,p-2,p);
    cout<<ratio<<' ';
    for(int rule=0;rule<2;rule++) {
        if(ratio==1) { cout<<p-1<<' '; continue; }
        I r=power((p+ratio-1)%p,p-2,p);
        I hits=0;
        auto hit=[=](I a,I b) {
            if(rule) return a%82==b%82;
            return (81*a+p/2)/p==(81*b+p/2)/p;
        };
        for(I d=rule?82:1;d<=(rule?p-2:(p-1)/81);d+=rule?82:1) {
            I u=r*d%p,v=(u+d)%p;
            if(!hit(u,v)) continue;
            u=u*l%p; v=v*l%p;
            if(!hit(u,v)) continue;
            if(hit(u*k%p,v*k%p)) hits+=2;
        }
        cout<<hits<<' ';
    }
    cout<<'\n';
}
int main() {
    I p,g;
    while(cin>>p>>g) {
        if(p==2147483647) test<2147483647>(p,g);
        else test<0>(p,g);
    }
}
