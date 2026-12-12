// Paired word only. Scan from L forward, advancing each occurrence
// greedily once the next equivalence class is fixed.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <vector>
using namespace std;
using Clock=chrono::steady_clock;
using Bits=__uint128_t;
struct Timeout{};
struct Pair{
    int n,left,gap,right,same;
    vector<int> v;
    vector<array<int,83>> after;
    int pos[2][8],end[2];
    int back[8]={-1,-1,-1,-1,-1,1,3,-1};
    long long nodes=0;
    Clock::time_point start=Clock::now();
    bool both(int b,int r,Bits used){
        if(++nodes%65536==0 && Clock::now()-start>chrono::seconds(300))throw Timeout();
        if(r==8){
            if(same || b)return true;
            return both(1,1,used);
        }
        int p=pos[b][r-1]+1;
        if(p+8-r>end[b])return false;
        int ref=back[r];
        int last=end[b]-(8-r);
        for(int i=p;i<=last;++i){
            int x=v[i];
            if(ref>=0){
                if(x!=v[pos[b][ref]])continue;
            }else if(used&(Bits(1)<<x))continue;
            // A later position with the same label can only lose space.
            if(after[p][x]!=i)continue;
            pos[b][r]=i;
            if(same){
                int j=after[pos[1][r-1]+1][x];
                if(j+8-r>end[1])continue;
                pos[1][r]=j;
            }
            if(r==1 || r==3){
                int delta=r==1?4:3;
                bool ok=true;
                for(int u=b;u<=(same?1:b);u++){
                    int z=pos[u][r]+delta;
                    if(z>=end[u] || after[z][x]+8-r-delta>end[u])ok=false;
                }
                if(!ok)continue;
            }
            if(both(b,r+1,used|(Bits(1)<<x)))return true;
        }
        return false;
    }
    bool fits(int k){
        if(k<0)return false;
        for(int i=left;i+16+gap+right<=n;++i){
            for(int j=i+8+gap;j+8+right<=n;++j){
                if((v[i]==v[j])!=same)continue;
                pos[0][0]=i;pos[1][0]=j;
                end[0]=min(j-gap,i+8+k);end[1]=min(n-right,j+8+k);
                if(both(0,1,(Bits(1)<<v[i])|(Bits(1)<<v[j])))return true;
            }
        }
        return false;
    }
    void run(){
        v.resize(n);
        for(auto &x:v)cin>>x;
        after.resize(n+1);after[n].fill(n);
        for(int i=n-1;i>=0;--i){after[i]=after[i+1];after[i][v[i]]=i;}
        int ans=-1;
        try{
            int lo=-1,hi=0;
            while(hi<=80 && !fits(hi)){
                lo=hi;
                if(hi==80)break;
                hi=min(80,2*hi+1);
            }
            if(lo==80)ans=81;
            else{
                while(hi-lo>1){
                    int mid=(hi+lo)/2;
                    if(fits(mid))hi=mid;else lo=mid;
                }
                assert(fits(hi));ans=hi;
            }
        }catch(Timeout&){}
        cout<<ans<<" "<<nodes<<" "<<chrono::duration<double>(Clock::now()-start).count();
        if(ans>=0 && ans<=80)for(auto &row:pos)for(int p:row)cout<<" "<<p;
        cout<<endl;
    }
};
int main(){
    while(true){
        Pair q;
        if(!(cin>>q.n>>q.left>>q.gap>>q.right>>q.same))break;
        q.run();
    }
}
