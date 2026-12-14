// Scatter by first hit. For multiplication the draw pair at a site is
// (a*s,b*s). Choose the unique sign with positive short displacement at
// the first hit. Test others using an independently derived draw table.
#include <iostream>
#include <vector>
#include <cassert>
#include <cstdint>
using namespace std;
using I=int64_t;
I inv(I a,I m) {
    if(a==1) return 1;
    return (m-(m/a)*inv(m%a,m)%m)%m;
}
template<I M> void solve(I prime,I g,int h,int n) {
    const I p=M?M:prime;
    vector<vector<I>> slope(2,vector<I>(h+n,g));
    for(auto &line:slope) {
        I factor=1,power=g;
        for(int i=0;i<h+n;i++) {
            I v; cin>>v;
            line[i]=power*factor%p;
            factor=factor*v%p;
            power=power*g%p;
        }
    }
    int k; cin>>k;
    int bins=1<<k, universal=0;
    vector<pair<I,I>> coef;
    for(int i=0;i<k;i++) {
        int j; cin>>j;
        I a=slope[0][j],b=slope[1][j];
        coef.emplace_back(a,b);
        if(a==b) universal|=1<<i;
    }
    for(int rule=0;rule<2;rule++) {
        vector<I> freq(bins);
        I left=p-1;
        auto hit=[=](I x,I y) {
            if(rule) return (x-y)%82==0;
            return (162*x/p+1)/2==(162*y/p+1)/2;
        };
        for(int i=0;i<k;i++) {
            if(universal>>i&1) continue;
            I step=(rule?82:1)*inv((p+coef[i].second-coef[i].first)%p,p)%p;
            I A=step*coef[i].first%p,B=step*coef[i].second%p;
            I u=0,v=0;
            for(I t=1;t<=(rule?(p-2)/82:(p-1)/81);++t) {
                u+=A; if(u>=p) u-=p;
                v+=B; if(v>=p) v-=p;
                if(!hit(u,v)) continue;
                I s=step*t%p;
                int mask=universal|1<<i;
                for(int j=0;j<k;j++) {
                    if(mask>>j&1) continue;
                    if(hit(coef[j].first*s%p,coef[j].second*s%p)) {
                        if(j<i) {mask=0; break;}
                        mask|=1<<j;
                    }
                }
                if(mask) {freq[mask]+=2; left-=2;}
            }
        }
        assert(left>=0);
        freq[universal]=left;
        for(int j=0;j<bins;j++) if(freq[j]) cout<<rule*bins+j<<' '<<freq[j]<<' ';
    }
    cout<<'\n';
}
int main() {
    I p,g; int f,h,n;
    while(cin>>p>>g>>f>>h>>n) {
        assert(f==2);
        if(p==2147483647) solve<2147483647>(p,g,h,n);
        else solve<0>(p,g,h,n);
    }
}
