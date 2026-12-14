// Verify interleaving bounds by subset DP. Base-convert each three-code
// block as a single number to 12 digits. No rank order is inferred.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using Values=array<int,11>;
static Values best[4096],weights[4096];
static bool marked[4096];
static vector<int> options[4096];
const Values& solve(int s){
    if(marked[s] || s==0)return best[s];
    marked[s]=true;
    best[s].fill(0);
    for(int t:options[s]){
        const Values &q=solve(s^t);
        for(int i=0;i<11;i++)best[s][i]=max(best[s][i],q[i]+weights[t][i]);
    }
    return best[s];
}
int main(){
    vector<array<int,3>> groups;
    int a,b,c;
    while(cin>>a>>b>>c)groups.push_back({a,b,c});
    int mult[27];
    vector<int> patterns;
    for(int i=0;i<27;i++){
        int d[3]={i%3,i/3%3,i/9};
        sort(d,d+3);
        int k=d[0]*9+d[1]*3+d[2];
        if(find(patterns.begin(),patterns.end(),k)==patterns.end())patterns.push_back(k);
        mult[i]=find(patterns.begin(),patterns.end(),k)-patterns.begin();
    }
    assert(patterns.size()==10);
    vector<int> masks;
    for(int m=0;m<4096;m++)if(__builtin_popcount(m)==3){
        masks.push_back(m);
        for(int s=1;s<4096;s++)
            if((s&m)==m && (m&(s&-s)))options[s].push_back(m);
    }
    for(int dup=0;dup<81;dup++){
        vector<array<int,12>> digits;
        for(auto g:groups){
            int z=0;
            for(int x:g)z=81*z+(x==81?dup:x);
            array<int,12> d;
            for(int &v:d) {v=z%3; z/=3;}
            digits.push_back(d);
        }
        for(int m:masks){
            int i=__builtin_ctz(m),k=31-__builtin_clz(m);
            int j=__builtin_ctz(m^(1<<i)^(1<<k));
            int f[27]{};
            for(auto &d:digits)f[9*d[i]+3*d[j]+d[k]]++;
            auto &a=weights[m];
            a.fill(0);
            for(int x=0;x<27;x++){
                a[mult[x]]=max(a[mult[x]],f[x]);
                a[10]=max(a[10],f[x]);
            }
        }
        fill(marked,marked+4096,false);
        Values ans=solve(4095);
        // Emit only the two bounds.
        cout<<*max_element(ans.begin(),ans.begin()+10)<<" "<<ans[10]<<"\n";
    }
}
