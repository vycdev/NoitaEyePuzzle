// Minimum Hamming distance to an all-letter encoding with fixed coefficients.
#include <iostream>
#include <vector>
#include <array>
#include <cassert>
#include <algorithm>
using namespace std;
using Row=array<int,83>;
struct Arc { int prev,first; };
int chart[83][82];

pair<int,vector<int>> forward(const vector<int>& w,int a,int b){
    int n=w.size();
    vector<array<Arc,83>> trace(n);
    Row cost;
    cost.fill(10000);cost[66]=0;
    for(int t=1;t<n;t+=2){
        bool single=t+1==n;
        Row prev,succ,next;
        next.fill(10000);
        prev[0]=0;
        for(int i=1;i<=82;i++)prev[i]=cost[i]<cost[prev[i-1]]?i:prev[i-1];
        succ[82]=82;
        for(int i=81;i>=0;i--)succ[i]=cost[i]<cost[succ[i+1]]?i:succ[i+1];
        for(int x=0;x<29;x++)for(int y=0;y<(single?1:29);y++){
            int u=(x+a*y)%82, v=(y+b*u)%82;
            int r=(u+17*t)%82,s=(v+17*(t+1))%82;
            for(int p:{prev[r],succ[r+1]}){
                int first=r+(p<=r),last=single?first:s+(first<=s);
                int cand=cost[p]+(w[t]!=first)+(!single&&w[t+1]!=last);
                if(cand<next[last]){
                    next[last]=cand;
                    trace[t][last]={p,first};
                }
            }
        }
        cost=next;
    }
    vector<int> ans(n);
    int end=min_element(cost.begin(),cost.end())-cost.begin(),value=cost[end];
    for(int t=(n%2?n-2:n-1);t>=1;t-=2){
        auto arc=trace[t][end];
        if(t+1<n)ans[t+1]=end;
        ans[t]=arc.first; end=arc.prev;
    }
    ans[0]=end;assert(end==66);
    return {value,ans};
}

int backward(const vector<int>& w,int a,int b,const vector<pair<int,int>>& ranks){
    int n=w.size(),j=n-1;
    Row remaining{};
    if(j%2){
        remaining.fill(10000);
        for(int p=0;p<=82;p++)for(int z=0;z<82;z++)
            if((z-17*j+8200)%82<29)
                remaining[p]=min(remaining[p],int(chart[p][z]!=w[j]));
        j--;
    }
    for(;j>=2;j-=2){
        Row next;next.fill(10000);
        for(auto uv:ranks){
            int r=(uv.first+17*(j-1))%82,s=(uv.second+17*j)%82;
            // Directly try every previous wire symbol.
            for(int p=0;p<=82;p++){
                int f=chart[p][r],z=chart[f][s];
                next[p]=min(next[p],remaining[z]+(z!=w[j])+(f!=w[j-1]));
            }
        }
        remaining=next;
    }
    return remaining[66];
}
int main(){
    for(int p=0;p<=82;p++){
        int r=0;
        for(int z=0;z<=82;z++)if(z!=p)chart[p][r++]=z;
    }
    int n;
    while(cin>>n){
        vector<int>w(n);for(int& x:w)cin>>x;
        for(int a=1;a<=8;a++)for(int b=1;b<=8;b++){
            vector<pair<int,int>> legal;
            for(int u=0;u<82;u++)for(int v=0;v<82;v++){
                int x=((1+a*b)*u-a*v+820)%82,y=(v-b*u+820)%82;
                if(x<29&&y<29)legal.emplace_back(u,v);
            }
            assert(legal.size()==841);
            auto ans=forward(w,a,b);
            assert(ans.first==backward(w,a,b,legal));
            cout<<a<<" "<<b<<" "<<ans.first;
            for(int z:ans.second)cout<<" "<<z;
            cout<<"\n";
        }
    }
}
