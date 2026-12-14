// Enumerate four disjoint submasks and evaluate an upper bound on the number
// of equal ordered pairs under independent renaming at every phase.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
static int freq[4096][27];
static vector<int> moves[4096];
int best=0,tail;
long long visits=0;
void walk(int mask,const int *counts) {
    if(!mask) {
        visits++;
        int val=tail*(tail-1+2*counts[26]);
        for(int i=0;i<27;i++)val+=counts[i]*(counts[i]-1);
        best=max(best,val);
        return;
    }
    for(int t:moves[mask]){
        int h[27];
        for(int i=0;i<27;i++)h[i]=counts[i]+freq[t][i];
        walk(mask^t,h);
    }
}
int main(){
    vector<array<int,3>> groups;
    int a,b,c;
    cin>>tail;
    while(cin>>a>>b>>c)groups.push_back({a,b,c});
    for(int s=1;s<4096;s++){
        int r=s&(s-1);
        for(int u=r;u;u=(u-1)&r)if(__builtin_popcount(u)==2)
            moves[s].push_back((s^r)|u);
    }
    for(int v=0;v<=80;v++){
        vector<array<int,12>> input;
        for(auto g:groups){
            int z=0;
            for(int i:g)z=81*z+(i==81?v:i);
            array<int,12> d;
            for(int &x:d){x=z%3;z/=3;}
            input.push_back(d);
        }
        for(int m=0;m<4096;m++)if(__builtin_popcount(m)==3) {
            int i=__builtin_ctz(m),k=31-__builtin_clz(m),j=__builtin_ctz(m^(1<<i)^(1<<k));
            auto &h=freq[m];
            fill(h,h+27,0);
            for(auto &d:input)h[d[i]+3*d[j]+9*d[k]]++;
            sort(h,h+27);
        }
        best=0;visits=0;
        int init[27]{};
        walk(4095,init);
        assert(visits==15400);
        cout<<best<<"\n";
    }
}
