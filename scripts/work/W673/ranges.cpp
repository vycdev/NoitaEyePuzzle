#include "lattice.h"
#include <numeric>
#include <random>
using namespace std;

void verify(){
    mt19937 gen(67307);
    for(int width=39;width<=256;width++)for(int law=0;law<2;law++)for(int i=0;i<32;i++){
        I seed=1+gen()%(p-1);
        I s=seed;
        int cards[256],low=gen()%(258-width);
        iota(cards,cards+width,low);
        for(int j=width-1;j;j--){
            s=s*a%p;
            swap(cards[j],cards[draw(law,s,j+1)]);
        }
        Word v;
        copy(cards+width-9,cards+width,v.begin());
        int count=0;
        test(v,law,low,low+width-1,true,[&](I x){count+=x==seed;});
        assert(count==1);
    }
}
int main(){
    load();init();verify();
    int trial;
    while(cin>>trial){
        Word v;
        for(auto& x:v)cin>>x;
        int lo=*min_element(v.begin(),v.end()),hi=*max_element(v.begin(),v.end());
        for(int rev=0;rev<2;rev++){
            for(int l=0;l<=lo;l++)for(int h=hi;h<=255+(l!=0);h++){
                for(int d=0;d<2;d++)for(int law=0;law<3-d;law++){
                    test(v,law,l,h,d,[&](I x){
                        cout<<trial<<" "<<rev<<" "<<l<<" "<<h<<" "<<d<<" "<<law<<" "<<x<<"\n";
                    });
                }
            }
            reverse(v.begin(),v.end());
        }
    }
}
