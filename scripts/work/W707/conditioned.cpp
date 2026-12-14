// Condition multiplicative histories on a common c38 draw. The opening
// and short copy separately have identical feedback on both panels.
#include <cstdint>
#include <vector>
#include <algorithm>
#include <cassert>
#include <iostream>
using namespace std;
using I=int64_t;
using Hist=vector<I>;
I inv(I x,I p) { return x==1?1:p-p/x*inv(p%x,p)%p; }

int longest(unsigned word) {
    int k=0;
    while(word) {k++; word&=word>>1;}
    return k;
}

template<I M> void trial(I prime,I g) {
    const I p=M?M:prime;
    I z[2][38]={}, coef[2][39]={};
    for(int w=0;w<2;w++) {
        for(int i=2;i<38;i++) cin>>z[w][i];
        coef[w][38]=1;
        for(int i=37;i>=2;i--)
            coef[w][i]=coef[w][i+1]*inv(g*z[w][i]%p,p)%p;
    }
    for(int rule=0;rule<2;rule++) {
        I bound=rule?(p-2)/82:(p-1)/81;
        auto hit=[=](I x,I y) {
            if(rule) return x%82==y%82;
            return (81*x+p/2)/p==(81*y+p/2)/p;
        };
        // One trigger per possible four-run, plus the 3-site short test.
        Hist h[2]={Hist(96),Hist(96)};
        for(int rev=0;rev<2;rev++) {
            for(int t=2;t<=30;t++) {
                if(t>21 && t<30) continue;
                int width=t==30?3:4;
                int anchor=rev?t+width-1:t;
                I diff=(coef[1][anchor]+p-coef[0][anchor])%p;
                assert(diff!=0); // unique signed difference parameter
                I factor=(rule?82:1)*inv(diff,p)%p;
                I links[3];
                for(int j=1;j<width;j++) {
                    int i=anchor+(rev?-j:j);
                    assert(z[0][i]==z[1][i]);
                    links[j-1]=rev?(coef[1][i]+p-coef[0][i])%p*inv(diff,p)%p:g*z[0][i-1]%p;
                }
                for(I d=1;d<=bound;d++) {
                    I v=d;
                    bool pass=true;
                    for(int j=0;j<width-1;j++) {
                        v=links[j]*(rev?d:v)%p;
                        if(v>bound && v<p-bound) {pass=false; break;}
                    }
                    if(!pass) continue;
                    I x=d*factor%p; // common draw c38, internal only
                    unsigned mask=0;
                    if(!rev) {
                        for(int i=t;i<t+width;i++) {
                            if(!hit(coef[0][i]*x%p,coef[1][i]*x%p)) {pass=false; break;}
                        }
                        if(!pass) continue;
                        for(int i=2;i<=24;i++) {
                            if(hit(coef[0][i]*x%p,coef[1][i]*x%p)) mask|=1u<<(i-2);
                        }
                    } else {
                        // Second approach steps the whole relevant pair from
                        // the beginning and uses different quantizer formulas.
                        I a=x*coef[0][2]%p,b=x*coef[1][2]%p;
                        for(int i=2;i<38;i++) {
                            bool match=rule?(a-b)%82==0:(162*a/p+1)/2==(162*b/p+1)/2;
                            if(match && i<=24) mask|=1u<<(i-2);
                            if(!match && t<=i && i<t+width) pass=false;
                            a=(a*g%p)*z[0][i]%p;
                            b=(b*g%p)*z[1][i]%p;
                        }
                        assert(a==x && b==x);
                        if(!pass) continue;
                    }
                    if(t==30) {
                        h[rev][48+__builtin_popcount(mask)]+=2;
                        h[rev][72+__builtin_popcount(mask>>1)]+=2;
                    } else {
                        unsigned groups=mask&(mask>>1)&(mask>>2)&(mask>>3);
                        assert(groups);
                        int idx=rev?31-__builtin_clz(groups):__builtin_ctz(groups);
                        if(t!=idx+2) continue;
                        h[rev][longest(mask)]+=2;
                        h[rev][24+longest(mask>>1)]+=2;
                    }
                }
            }
        }
        assert(h[0]==h[1]);
        // Only report lengths >=4 for the second frame too.
        fill(h[0].begin()+24,h[0].begin()+28,0);
        for(I x:h[0]) cout<<x<<' ';
    }
    cout<<'\n';
}
int main() {
    I p,g;
    while(cin>>p>>g) {
        if(p==2147483647) trial<2147483647>(p,g);
        else trial<0>(p,g);
    }
}
