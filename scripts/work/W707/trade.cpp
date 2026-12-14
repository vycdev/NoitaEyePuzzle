// Final conditional census. Both panels are indexed by their common c38
// draw. Recover coefficients backwards for all 26 earlier comparison sites.
#include <cstdint>
#include <iostream>
#include <array>
#include <cassert>
using namespace std;
using I=int64_t;
I inv(I x,I p) {return x==1?1:p-p/x*inv(p%x,p)%p;}
struct Hist {
    I joint[2][4][24]={}, longest[2][24]={};
    void add(unsigned u) {
        int extra=__builtin_popcount(u>>23);
        u&=(1u<<23)-1;
        for(int j=0;j<2;j++,u>>=1) {
            joint[j][extra][__builtin_popcount(u)]+=2;
            if((u&(u>>1)&(u>>2)&(u>>3))) {
                int n=0;
                for(unsigned q=u;q;q&=q>>1) ++n;
                longest[j][n]+=2;
            }
        }
    }
    void dump() {
        for(auto &frame:joint) for(auto &row:frame) for(I v:row) cout<<v<<' ';
        for(auto &row:longest) for(I v:row) cout<<v<<' ';
    }
};
template<I M> void trial(I prime,I g) {
    const I p=M?M:prime;
    I coef[2][39]={},z[2][38]={};
    for(int w=0;w<2;w++) {
        for(int i=2;i<38;i++) cin>>z[w][i];
        coef[w][38]=1;
        for(int i=37;i>=2;i--)
            coef[w][i]=coef[w][i+1]*inv(g*z[w][i]%p,p)%p;
    }
    Hist r,m;
    struct Site {I a,b,x,y;};
    array<Site,26> v{};
    for(int j=0;j<26;j++) {
        int i=j<23?2+j:30+j-23;
        v[j]={coef[0][i],coef[1][i],0,0};
    }
    for(I i=1;i<=p/2;i++) {
        unsigned a=0,b=0;
        for(int j=0;j<26;j++) {
            auto &t=v[j];
            t.x+=t.a; if(t.x>=p) t.x-=p;
            t.y+=t.b; if(t.y>=p) t.y-=p;
            if((81*t.x+p/2)/p==(81*t.y+p/2)/p) a|=1u<<j;
            if(t.x%82==t.y%82) b|=1u<<j;
        }
        r.add(a); m.add(b);
    }
    r.dump(); m.dump(); cout<<'\n';
}
int main() {
    I p,g;
    while(cin>>p>>g) {
        if(p==2147483647) trial<2147483647>(p,g);
        else trial<0>(p,g);
    }
}
