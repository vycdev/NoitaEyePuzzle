#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using Row=array<int,9>;
using Mask=unsigned __int128;
struct Q{Mask mask; Row count; int sum;};
int main(){
    vector<int> f[9],h[9];
    Row hist[83]{};
    for(int j=0;j<9;j++){
        for(auto p:{&f[j],&h[j]}){
            int n;cin>>n;p->resize(n);
            for(auto &x:*p)cin>>x;
        }
        int n;cin>>n;
        for(int i=0;i<n;i++){int x;cin>>x;hist[x][j]++;}
    }
    vector<Q> groups;
    for(int a=0;a<80;a++)for(int b=a+1;b<81;b++)for(int c=b+1;c<82;c++)for(int d=c+1;d<83;d++){
        Mask mask=0;Row r{};
        for(int x:{a,b,c,d}){
            mask|=Mask(1)<<x;
            for(int j=0;j<9;j++)r[j]+=hist[x][j];
        }
        groups.push_back({mask,r,accumulate(r.begin(),r.end(),0)});
    }
    sort(groups.begin(),groups.end(),[](auto &a,auto &b){return a.sum<b.sum;});
    for(int budget=0;budget<=9;budget++){
        array<long long,512> fast{},slow{};
        for(auto &g:groups){
            // Mask of mandatory breaks, then enumerate Ö a sign at a time.
            Row base{},more{};
            bool stop=false;
            for(int j=0;j<9;j++){
                if(g.count[j]>=int(h[j].size())) {stop=true;break;}
                base[j]=g.count[j]<int(f[j].size())?f[j][g.count[j]]:-1;
                more[j]=h[j][g.count[j]];
            }
            if(stop)continue;
            auto dfs=[&](auto &&self,int i,int left,Row t)->void{
                int need=0;
                for(int j=0;j<9;j++){
                    if(t[j]>more[j])return;
                    if(t[j]>base[j])need|=1<<j;
                }
                if(__builtin_popcount(need)>budget)return;
                if(left==0){fast[need]++;return;}
                for(int x=i;x<=83-left;x++) if(!(g.mask>>x&1)){
                    Row w=t;for(int j=0;j<9;j++)w[j]+=hist[x][j];
                    self(self,x+1,left-1,w);
                }
            };
            dfs(dfs,0,4,{});
            // Independently enumerate complete groups up to a total Ö ceiling.
            int cap=0,k=budget;
            Row gains{};
            for(int j=0;j<9;j++){
                if(base[j]<0){cap+=more[j];k--;}
                else {cap+=base[j]; gains[j]=more[j]-base[j];}
            }
            if(k<0)continue;
            sort(gains.rbegin(),gains.rend());
            cap+=accumulate(gains.begin(),gains.begin()+k,0);
            for(auto &o:groups){
                if(o.sum>cap)break;
                if(o.mask&g.mask)continue;
                int req=0,d=0;
                for(int j=8;j>=0;j--){
                    int x=g.count[j],y=o.count[j];
                    if(x>=int(f[j].size())||y>f[j][x]){
                        if(y>h[j][x]){d=10;break;}
                        req+=1<<j;
                        if(++d>budget)break;
                    }
                }
                if(d<=budget)slow[req]++;
            }
        }
        assert(fast==slow);
        cout<<budget<<" "<<accumulate(fast.begin(),fast.end(),0LL)<<endl;
        if(accumulate(fast.begin(),fast.end(),0LL)){
            for(int i=0;i<512;i++)if(fast[i])cout<<i<<" "<<fast[i]<<endl;
            break;
        }
    }
}
