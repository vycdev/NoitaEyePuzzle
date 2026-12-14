#include "sum.hpp"
#include "audit.hpp"
#include <random>
using namespace sum752;
int main(){
    mt19937_64 rng(752);
    long long tested=0;
    for(int n:{4,5,6,7,8,83}){
        Orbit o({{1,1}},1,n-1);
        Blocks b;
        Packet empty;
        Problem q(o,empty,b);
        Add x(q,0,0,100);
        audit752::Audit y(n-1,0,0,100);
        auto test=[&](Wide a,Wide b){
            Wide expected=0,neg=0;
            for(int i=0;i<n;i++)if(a>>i&1){
                neg|=Wide(1)<<((n-i)%n);
                for(int j=0;j<n;j++)if(b>>j&1)expected|=Wide(1)<<((i+j)%n);
            }
            assert(neg==x.neg(a) && neg==y.reverse(a));
            assert(expected==x.plus(a,b) && expected==y.join(a,b));
            assert(expected==x.covered(a,b,x.all) && expected==y.supports(a,b,x.all));
            Wide m=((Wide(rng())<<64)|rng())&x.all;
            assert((expected&m)==(x.covered(a,b,m)&m) && (expected&m)==(y.supports(a,b,m)&m));
            tested++;
        };
        if(n<83){
            for(Wide a=1;a<=x.all;a++)for(Wide b=1;b<=x.all;b++)test(a,b);
        }else for(int i=0;i<100000;i++){
            auto randomSet=[&](){
                Wide v=x.rot(span(0,rng()%83),rng()%83);
                if(rng()%2)v&=(Wide(rng())<<64)|rng();
                return v?v:Wide(1);
            };
            auto a=randomSet(),b=randomSet();
            test(a,b);
        }
    }
    cout<<"mask_pairs "<<tested<<" cpu "<<cpu()<<endl;
}
