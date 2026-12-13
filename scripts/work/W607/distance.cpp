#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
#include <numeric>
using namespace std;
constexpr int inf=100000;
using Costs=array<int,16>;
int rankof(int x,int v,int layout){
    if(x>=20)return 60+x;
    return layout?x+20*v:4*x+v;
}
int forward(const vector<int>& y,int a,int b){
    Costs dp;dp.fill(inf);dp[2]=0;
    for(int r:y){
        Costs next;next.fill(inf);
        for(int i=0;i<16;i++)if(dp[i]<inf){
            for(int x=0;x<23;x++){
                int w=rankof(x,i/4,a);
                int t=(i/4+(x>=20?0:1+(b?i%4:x)))%4;
                int u=4*t+w%4;
                next[u]=min(next[u],dp[i]+(r!=w));
            }
        }
        dp=next;
    }
    return *min_element(dp.begin(),dp.end());
}
int reverse_cost(const vector<int>& y,int a,int b){
    array<array<int,83>,4> dp{};
    for(auto i=y.rbegin();i!=y.rend();i++){
        auto z=dp;
        for(int v=0;v<4;v++){
            z[v].fill(inf);
            for(int w=0;w<83;w++){
                int x=a?w%20:w/4;
                if(w<80&&(a?w/20:w%4)!=v)continue;
                for(int p=0;p<83;p++){
                    int q=w>=80?v:(v+(b?p:x)+1)%4;
                    z[v][p]=min(z[v][p],dp[q][w]+(w!=*i));
                }
            }
        }
        dp=z;
    }
    return dp[0][66];
}
int fragments(const vector<int>& y,int a,int b){
    int prev=66,last=-1,split=0;
    int dp[4]={};bool inside=false;
    for(int r:y){
        if(r>=80){inside=false;last=-1;}
        else {
            int v=a?r/20:r%4,x=a?r%20:r/4;
            if(v!=last)split++;
            last=(v+1+(b?prev:x))%4;
            int m=*min_element(dp,dp+4);
            int best=inside?min(dp[v],m+1):m+1;
            fill(dp,dp+4,inf);dp[last]=best;
            inside=true;
        }
        prev=r;
    }
    assert(split==*min_element(dp,dp+4));
    return split;
}
int rotor(const vector<int>& y,int a){
    int cost=0;
    for(int x=0;x<20;x++){
        vector<int> v;
        for(int r:y)if(r<80&&(a?r%20:r/4)==x)v.push_back(a?r/20:r%4);
        int n=v.size();
        vector<int> row(2*n+1);
        iota(row.begin(),row.end(),0);
        for(int z:v){
            vector<int> next(2*n+1);
            next[0]=row[0]+1;
            for(int i=1;i<=2*n;i++)
                next[i]=min({row[i]+1,next[i-1]+1,row[i-1]+2*(z!=(i-1)%4)});
            row=next;
        }
        int val=*min_element(row.begin(),row.end());
        int dp[4]={0,inf,inf,inf};
        for(int z:v){
            // Either delete this observed copy or advance to its phase by insertions.
            int keep=inf;
            for(int i=0;i<4;i++)keep=min(keep,dp[i]+(z+4-i)%4);
            for(int &w:dp)w++;
            dp[(z+1)%4]=min(dp[(z+1)%4],keep);
        }
        assert(val==*min_element(dp,dp+4));
        cost+=val;
    }
    return (cost+1)/2;
}
int main(){
    int n;
    while(cin>>n){
        vector<int> y(n);
        for(int &r:y)cin>>r;
        for(int a=0;a<2;a++){
            for(int b=0;b<2;b++){
                int c=forward(y,a,b);
                assert(c==reverse_cost(y,a,b));
                cout<<c<<" "<<fragments(y,a,b)<<" ";
            }
            cout<<rotor(y,a)<<" ";
        }
        cout<<"\n";
    }
}
