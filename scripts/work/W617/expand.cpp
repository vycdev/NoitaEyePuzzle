#include <cassert>
#include <algorithm>
#include <iostream>
#include <array>
#include <unordered_map>
using namespace std;
using B=__uint128_t;
struct Hash{
    size_t operator()(B x) const {
        return size_t(x)^(size_t(x>>64)*0x9e3779b97f4a7c15ULL);
    }
};
int bits(B x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
int main(int argc,char** argv){
    bool partition=argc>1;
    int n,w;
    while(cin>>n>>w){
        array<B,83> link{},away{};
        B full=(B(1)<<n)-1;
        int root=0;
        for(int i=0;i<n;i++){
            string line;cin>>line;
            for(int j=0;j<n;j++)
                if(line[j]=='1')link[i]|=B(1)<<j;
                else away[i]|=B(1)<<j;
            if(bits(link[i])>bits(link[root]))root=i;
        }
        cout<<root<<" "<<bits(link[root]);
        unordered_map<B,B,Hash> prev;
        if(bits(link[root])<=2*w-1)prev[B(1)<<root]=link[root];
        int attempts=0;
        cout<<" "<<prev.size();
        bool cap=false;
        for(int k=2;k<=n-2*w+1&&!prev.empty()&&!cap;k++){
            unordered_map<B,B,Hash> next;
            for(auto [mask,u]:prev){
                B complement=full;
                for(int i=0;i<n;i++)if((mask>>i)&1)complement&=away[i];
                assert(complement==(full^u));
                for(int j=0;j<n;j++)if(!((mask>>j)&1)){
                    if(++attempts>(partition?5000000:100000000)){cap=true;break;}
                    auto s=u|link[j];
                    // At least n-(k+2w-2) common non-neighbors required.
                    bool ok=bits(s)<=k+2*w-2;
                    assert(ok==(bits(complement&away[j])>=n-(k+2*w-2)));
                    if(ok)next[mask|(B(1)<<j)]=s;
                    if(next.size()>(partition?100000:2000000)){cap=true;break;}
                }
                if(cap)break;
            }
            if(partition&&!cap&&next.size()&&next.size()<2000&&2*k-1<=n-2*w+1){
                bool pair=false;
                for(auto& left:next){
                    for(auto& right:next){
                        if((left.first&right.first)==(B(1)<<root) &&
                           bits(left.second|right.second)<=2*k-1+2*w-2){pair=true;break;}
                    }
                    if(pair)break;
                }
                if(!pair){cout<<" "<<next.size()<<" -2";break;}
            }
            if(cap)cout<<" -1";
            else cout<<" "<<next.size();
            prev.swap(next);
        }
        cout<<endl;
    }
}
