#include "lattice.h"
#include <numeric>
#include <random>
#include <set>
#include <string>
using namespace std;

int plants(){
    // Positive controls constructed directly by full shuffle / sequential emission.
    mt19937 gen(67304);
    int ok=0;
    for(int i=0;i<2000;i++){
        I seed=(i==0?234899046:i==1?1:i==2?p-1:1+gen()%(p-1));
        for(int law=0;law<3;law++)for(int deal=0;deal<=1;deal++){
            int n=deal?83:39+gen()%218;
            Word v;
            I s=seed;
            if(deal){
                int deck[83];iota(deck,deck+83,0);
                for(int j=82;j;j--){
                    s=s*a%p;
                    swap(deck[j],deck[draw(law,s,j+1)]);
                }
                copy(deck+74,deck+83,v.begin());
            }else{
                for(auto &x:v){
                    s=s*a%p;
                    x=draw(law,s,n);
                }
            }
            int count=0;
            test(v,law,0,n-1,deal,[&](I x){count+=x==seed;});
            assert(count==1);ok++;
        }
    }
    return ok;
}

int main(){
    load();init();
    cout<<"plants "<<plants()<<"\n";
    string kind;
    int trial,k,l,h;
    Word v;
    while(cin>>kind>>trial>>k>>l>>h){
        for(int& x:v)cin>>x;
        auto hit=[&](I x,int d,int law,int rev){
            cout<<kind<<" "<<trial<<" "<<k<<" "<<l<<" "<<h<<" "<<d<<" "<<law<<" "<<rev<<" "<<x<<"\n";
        };
        bool distinct=set<int>(v.begin(),v.end()).size()==9;
        if(kind=="replay"){
            assert(distinct);
            sort(v.begin(),v.end());
            do{
                test(v,1,0,82,true,[&](I x){hit(x,1,1,0);});
            }while(next_permutation(v.begin(),v.end()));
        }else{
            for(int rev=0;rev<2;rev++){
                for(int d=0;d<=(distinct && kind!="length");d++){
                    for(int law=0;law<3-d;law++){
                        test(v,law,l,h,d,[&](I x){hit(x,d,law,rev);});
                    }
                }
                reverse(v.begin(),v.end());
            }
        }
    }
}
