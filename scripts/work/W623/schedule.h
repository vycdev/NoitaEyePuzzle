#include <algorithm>
#include <array>
using Mask=__uint128_t;
constexpr Mask all=(Mask(1)<<83)-1;
constexpr int L[]={98,102,117,101,136,123,118,119,113};
struct Choice{
    int start;
    Mask wire;
};
struct Scheduler {
    vector<Choice> starts[9];
    int order[9],used[9],nodes;
    Mask possible[10];
    bool initial(){
        // Exact earliest completion over subsets of distinct required lengths.
        int dp[512]={};
        fill(dp+1,dp+512,100000000);
        for(int subset=0;subset<511;subset++){
            if(dp[subset]==100000000) continue;
            for(int j=0;j<9;j++)if(!(subset>>j&1)){
                auto &v=starts[j];
                auto it=lower_bound(v.begin(),v.end(),dp[subset],[](Choice a,int b){return a.start<b;});
                if(it!=v.end()){
                    int &x=dp[subset|(1<<j)];
                    x=min(x,it->start+L[j]);
                }
            }
        }
        return dp[511]!=100000000;
    }
    bool search(int d,Mask seen){
        if(++nodes>1000000) throw 1;
        if((seen|possible[d])!=all) return false;
        if(d==9)return true;
        int j=order[d];
        for(auto c:starts[j]){
            bool ok=true;
            for(int i=0;i<d;i++){
                int k=order[i];
                if(c.start<used[k]+L[k] && used[k]<c.start+L[j]) {ok=false;break;}
            }
            if(!ok)continue;
            used[j]=c.start;
            if(search(d+1,seen|c.wire))return true;
        }
        return false;
    }
    int solve(){
        nodes=0;
        for(int j=0;j<9;j++){
            if(starts[j].empty())return 0;
            order[j]=j;
        }
        if(!initial())return 1;
        stable_sort(order,order+9,[&](int a,int b){return starts[a].size()<starts[b].size();});
        possible[9]=0;
        for(int d=8;d>=0;--d){
            possible[d]=possible[d+1];
            for(auto c:starts[order[d]]) possible[d]|=c.wire;
        }
        try{return search(0,0)?3:2;}catch(int){return 4;}
    }
};
