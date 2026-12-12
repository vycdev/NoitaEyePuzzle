// Independent raw pair comparison, prefix maxima and cover DP.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string mode;
    int count;
    while(cin>>mode>>count) {
        vector<vector<int>> bank(count);
        for(auto &row:bank) {
            string s;
            cin>>s;
            for(int i=1;i<int(s.size());++i)
                row.push_back(min(s[i],s[i-1])*128+max(s[i],s[i-1]));
        }
        int nt;
        cin>>nt;
        for(int z=0;z<nt;++z) {
            int n;
            cin>>n;
            vector<int> t(n),dp(n+1,n+1);
            for(auto &x:t) cin>>x;
            dp[0]=0;
            for(int i=0;i<n;++i) {
                vector<pair<int,int>> tests;
                for(int j=i;j<n;++j) for(int h=i;h<j;++h) if(t[h]==t[j]) {
                    tests.emplace_back(h-i,j-i);
                    break;
                }
                int best=0;
                for(auto &row:bank) {
                    for(int k=0;k+best<int(row.size());++k) {
                        int len=min(n-i,int(row.size())-k);
                        for(auto [a,b]:tests) {
                            if(b>=len) break;
                            if(row[k+a]!=row[k+b]) {len=b; break;}
                        }
                        best=max(best,len);
                        if(best==n-i) break;
                    }
                    if(best==n-i) break;
                }
                for(int j=1;j<=best;++j) dp[i+j]=min(dp[i+j],1+dp[i]);
                cout<<best<<" ";
            }
            cout<<dp[n]<<"\n";
        }
    }
}
