// Anonymous capacities. Arbitrary common initial lengths and enqueue choices.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <map>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using Pair=array<int,2>;
using Cell=array<int,9>;
using Chain=vector<Cell>;
const int INF=100000;
bool punct[83];
Pair add(Pair a,Pair b){return {a[0]+b[0],a[1]+b[1]};}
void take(Pair &a,Pair b){a[0]=min(a[0],b[0]);a[1]=min(a[1],b[1]);}
// For each possible initial P segment and every subsequent reset,
// accumulate its exact cost and append the best remaining segmentation.
Pair suffix(const Chain& w){
    int n=w.size();
    vector<Pair> dp(n+1,{INF,INF});
    dp[n]={};
    for(int i=n-1;i>=0;i--){
        for(int s=0;s<(i?1:83);s++){
            Cell x;
            if(i)x=w[i-1];else x.fill(s);
            Pair val={};
            for(int t=i;t<n;t++){
                for(int j=0;j<9;j++)if(w[t][j]>=0){
                    x[j]=(w[t][j]+83-x[j])%83;
                    val[0]+=x[j]>=30;
                    val[1]+=!punct[x[j]];
                }
                take(dp[i],add(val,dp[t+1]));
            }
        }
    }
    return dp[0];
}
// Independent cost propagation by vector states, no segment boundaries.
Pair advance(const Chain& w){
    vector<pair<Cell,Pair>> states;
    for(int s=0;s<83;s++){Cell x;x.fill(s);states.push_back({x,{}});}
    Pair best={INF,INF};
    string abc="!\"'(),-.:;?";
    for(auto &c:w){
        best={INF,INF};
        for(auto &node:states){
            Cell &z=node.first;
            Pair &price=node.second;
            for(int j=0;j<9;j++){
                if(c[j]==-1)continue;
                int v=c[j]-z[j];
                if(v<0)v+=83;
                z[j]=v;
                if(v>=30){
                    price[0]++;
                    price[1]+=abc.find(char(v+3))==string::npos;
                }
            }
            take(best,price);
        }
        // Every P transition was performed in place. All C transitions
        // lead to this same additional state for this clock.
        states.push_back({c,best});
    }
    return best;
}
Pair brute(const Chain& w){
    Pair ans={INF,INF};
    for(int seed=0;seed<83;seed++)for(int mask=0;mask<(1<<(w.size()-1));mask++){
        Pair v={};
        for(int j=0;j<9;j++){
            int y=seed;
            for(int t=0;t<int(w.size()) && w[t][j]!=-1;t++){
                int x=(w[t][j]+83-y)%83;
                v[0]+=x>=30;v[1]+=!punct[x];
                y=(mask>>t&1)?w[t][j]:x;
            }
        }
        take(ans,v);
    }
    return ans;
}
long long tested=0;
Pair bestLane(const Chain &lane){
    int n=lane.size();
    Pair best={INF,INF};
    if(!n)return {};
    for(int k=1;k<=n;k++){
        Pair sum={};
        for(int a=0;a<k;a++){
            Chain chain;
            for(int i=a;i<n;i+=k)chain.push_back(lane[i]);
            auto val=suffix(chain);
            assert(val==advance(chain));
            tested++;
            sum=add(sum,val);
        }
        take(best,sum);
    }
    return best;
}
int main(){
    auto start=chrono::steady_clock::now();
    for(int i=0;i<83;i++)punct[i]=i<32 || (36<=i && i<=38) ||
        (41<=i && i<=43) || i==55 || i==56 || i==60;
    for(int n=1;n<=9;n++){
        Chain w(n);
        for(int t=0;t<n;t++)for(int j=0;j<9;j++)w[t][j]=(13*t*t+17*j+t*j+8)%83;
        assert(brute(w)==suffix(w) && brute(w)==advance(w));
    }
    string tag,d,f;
    int r,h;
    while(cin>>tag>>r>>h>>d>>f){
        Chain wire(135);
        for(auto &x:wire)x.fill(-1);
        int n=0,total=0;
        for(int j=0;j<r;j++){
            int m;cin>>m;
            n=max(n,m);total+=m;
            for(int t=0;t<m;t++)cin>>wire[t][j];
        }
        if(r==1)continue;
        cout<<tag<<" "<<total;
        for(string driver:{"book_s_a","tripping_extreme"})
            for(int rev=0;rev<2;rev++){
                if(h || d==driver){
                    Chain a[5];
                    for(int t=0;t<n;t++)a[driver[t%driver.size()]%5].push_back(wire[t]);
                    Pair sum={};
                    for(auto &v:a)sum=add(sum,bestLane(v));
                    if(!h)assert(sum[0]==0 && sum[1]==0);
                    cout<<" "<<sum[0]<<" "<<sum[1];
                }
                reverse(driver.begin(),driver.end());
            }
        cout<<endl;
    }
    cerr<<tested<<" "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
