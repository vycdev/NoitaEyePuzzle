// Second sign proof: use relative address permutation and four-bit mask.
// For each start compare a bound on ALL true costs to just the first 97 rival ticks.
#include <iostream>
#include <numeric>
#include <array>
#include <vector>
#include <ctime>
#include <algorithm>
#include <cassert>
using namespace std;
using P=array<unsigned char,82>;
int main(){
    clock_t start=clock();
    P id;
    iota(id.begin(),id.end(),0);
    vector<P> keys;
    for(int a:{17,13,11,9,7,5,3,2}) for(int b=8;b>0;--b){
        P p;
        for(int i=0,v=b;i<82;i++,v=(v+a)%82) p[i]=v;
        keys.push_back(p);
    }
    int r,n;
    long long total=0,steps=0,exceptions=0;
    while(cin>>r>>n){
        vector<int> t(n),need(n-97);
        for(auto &x:t) cin>>x;
        for(auto &x:need) cin>>x;
        for(int s=n-98;s>=0;--s){
            for(int i=0;i<64;i++) for(int j=0;j<64;j++) if(i!=j){
                ++total;
                P p=id,inv=id;
                unsigned mask=0;
                int count=0,tick=1;
                for(;tick<=97;tick++){
                    int x=t[s+tick],v=p[x];
                    mask=((mask<<1)|(v>28))&15;
                    count+=(tick>3 && mask);
                    if(count>=need[s]) break;
                    int y=keys[i][x],w=keys[j][v];
                    // Right-compose first, then left-compose.
                    swap(inv[v],inv[p[y]]);
                    swap(p[x],p[y]);
                    swap(p[inv[v]],p[inv[w]]);
                    swap(inv[v],inv[w]);
                }
                steps+=min(tick,97);
                if(tick>97){
                    ++exceptions;
                    cout<<r<<" "<<s<<" "<<63-i<<" "<<63-j<<" "<<count<<"\n";
                }
            }
        }
        cerr<<r<<" "<<total<<" "<<exceptions<<" "<<double(clock()-start)/CLOCKS_PER_SEC<<"\n";
    }
    cout<<"end "<<total<<" "<<steps<<" "<<exceptions<<" "<<double(clock()-start)/CLOCKS_PER_SEC<<"\n";
}
