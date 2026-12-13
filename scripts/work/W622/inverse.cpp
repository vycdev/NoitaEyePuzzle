// Independent traversal. Index the permutation by output, recover starts,
// compare starts rather than ends. The prefix histogram must be identical.
#include <iostream>
#include <cassert>
#include <algorithm>
#include <vector>
using namespace std;
int main(){
    int arm;
    while(cin>>arm){
        vector<vector<int>> packet(9);
        for(auto &s:packet){
            int n; cin>>n;
            s.resize(n);
            for(int &x:s)cin>>x;
            if(arm>=4)s.erase(s.begin());
            if(!(arm&2))reverse(s.begin(),s.end());
        }
        int r[83];
        for(int i=0;i<83;i++){
            int t=1;
            for(int j=0;j<55;j++)t=t*i%83;
            r[i]=t;
            assert(t*t*t%83==i);
        }
        int prefix[10]={},hist[10]={};
        for(int b=0;b<83;b++)for(int a=1;a<=82;a++){
            unsigned char inv[83][83];
            for(int x=0;x<83;x++)for(int h=0;h<83;h++){
                int k=83-(x*a+b)%83;
                inv[x][h]=arm%2?r[(h+k)%83]:(r[h]+k)%83;
            }
            int initial[9][83];
            for(int j=0;j<9;j++){
                auto v=initial[j];
                for(int i=0;i<83;i++)v[i]=i;
                for(int x:packet[j])
                    for(int i=0;i<83;i++)v[i]=inv[x][v[i]];
            }
            for(int i=0;i<83;i++){
                int n=0;
                for(int j=0;j<9;j++){
                    if(initial[j][i]==initial[0][i]){
                        if(n==j)prefix[j+1]++;
                        ++n;
                    }
                }
                ++hist[n];
            }
        }
        for(int j=1;j<=9;j++)cout<<prefix[j]<<' ';
        for(int j=1;j<=9;j++)cout<<hist[j]<<' ';
        cout<<endl;
    }
}
