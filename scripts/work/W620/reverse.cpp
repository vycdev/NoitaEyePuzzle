// Backward verification from wire end, consuming an entire equal-weight run.
// Input: n, n ranks, then four k's. Output: attainable starts at k and k+1.
#include <algorithm>
#include <array>
#include <bitset>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using Starts=bitset<136>;
constexpr int M=15, ALL=(1<<M)-1;
const int len[]={5,10,10,9,10,15,7,11,11,10,9,9,16,16,15};
const int sum26[]={39,108,108,89,104,177,59,144,114,110,94,120,184,184,181};
int n,w[136],h[M],span[ALL+1];
Starts allowed[M][136],reach[ALL+1];

void check(int k,int arm) {
    vector<pair<int,int>> keys;
    for(int j=0;j<M;++j)
        keys.emplace_back(arm>=2?sum26[j]:len[j],len[j]);
    sort(keys.begin(),keys.end());
    fill(reach,reach+ALL+1,Starts());
    reach[ALL].set();
    int top=M;
    while(top){
        auto [v,l]=keys[top-1];
        int low=top-1;
        while(low>0 && keys[low-1].first==v)--low;
        for(int j=0;j<M;++j)for(int e=h[j];e<=n;++e){
            Starts ok;
            for(int s=0;s+k<=n;++s){
                // Which source rows sit in the proposed window?
                int rows=0;
                for(int r=0;r<h[j];++r)
                    if(s<=r*M+j && r*M+j<s+k)rows|=1<<r;
                for(int b=0;b<(arm%2?h[j]:1);++b){
                    int clean=0;
                    for(int r=0;r<h[j];++r){
                        int idx=(r+h[j]*200-v-b)%h[j];
                        int p=(w[e-h[j]+idx]+83-l)%83;
                        if(p<30 || p>=68)clean|=1<<r;
                    }
                    if((rows&clean)==rows){ok.set(s);break;}
                }
            }
            allowed[j][e]=ok;
        }
        // Traverse subsets of remaining physical columns. Remove the largest
        // assigned index first, so ties have their original left-to-right order.
        auto drop=[&](auto &self,int mask,int maxcol,int left,Starts good)->void{
            if(!left){reach[mask]|=good;return;}
            for(int j=maxcol;j>=left-1;--j)if(mask&(1<<j)){
                Starts x=good&allowed[j][span[mask]];
                if(x.any())self(self,mask^(1<<j),j-1,left-1,x);
            }
        };
        for(int mask=ALL;mask>=0;--mask)
            if(__builtin_popcount(mask)==top && reach[mask].any())
                drop(drop,mask,M-1,top-low,reach[mask]);
        top=low;
    }
    cout<<reach[0]<<'\n';
}
int main(){
    while(cin>>n){
        assert(n>=15 && n<=135);
        for(int i=0;i<n;++i)cin>>w[i];
        for(int j=0;j<M;++j)h[j]=(n+M-1-j)/M;
        for(int mask=1;mask<=ALL;++mask)
            span[mask]=span[mask&(mask-1)]+h[__builtin_ctz(mask)];
        for(int arm=0;arm<4;++arm){
            int k;cin>>k;
            check(k,arm);check(k+1,arm);
        }
    }
}
