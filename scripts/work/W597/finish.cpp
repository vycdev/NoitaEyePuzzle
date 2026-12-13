// Final variable in the bivariate elimination. Sum the remaining
// run's path weights into a histogram for each viable event set.
#include <array>
#include <cstdint>
#include <iostream>
#include <limits>
#include <vector>
#include <stdexcept>
using namespace std;
using U=uint64_t;
struct Mask{
    U a,b,c;
    void read(){cin>>a>>b>>c;}
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    Mask special;special.read();
    int n,m;cin>>n>>m;
    vector<Mask> ways(n);
    vector<U> weight(n);
    U total=0;
    for(int i=0;i<n;++i){
        ways[i].read();
        cin>>weight[i];
        if(numeric_limits<U>::max()-total<weight[i])throw runtime_error("overflow");
        total+=weight[i];
    }
    vector<U> hist(193*193);
    vector<int> used;
    for(int j=0;j<m;++j){
        Mask v;v.read();
        for(int i=0;i<n;++i){
            U a=v.a&ways[i].a,b=v.b&ways[i].b,c=v.c&ways[i].c;
            int k=193*(__builtin_popcountll(a)+__builtin_popcountll(b)+__builtin_popcountll(c))
                +__builtin_popcountll(a&special.a)+__builtin_popcountll(b&special.b)+__builtin_popcountll(c&special.c);
            if(!hist[k])used.push_back(k);
            hist[k]+=weight[i];
        }
        for(int k:used){cout<<k<<' '<<hist[k]<<' ';hist[k]=0;}
        cout<<'\n';
        used.clear();
    }
}
