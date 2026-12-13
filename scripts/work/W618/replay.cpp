#include <iostream>
#include <vector>
#include <cassert>
using namespace std;
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    vector<vector<int>> qs(9);
    for(auto& q:qs){
        int n;cin>>n;q.resize(n);
        for(int& v:q) cin>>v;
    }
    for(int l=0;l<2;l++) for(int a=0;a<5;a++){
        int hist[9][136]={},runo[9][136]={},offset[9][136]={};
        for(int r=1;r<=50;r++){
            int n;cin>>n;vector<int>x(n);for(int& v:x)cin>>v;
            for(int p=0;p<9;p++){
                const auto& q=qs[p];int m=q.size();
                for(int s=0;s+m<=n;s++){
                    int i=0;
                    for(;i<m;i++){
                        int j=0;
                        while(j<i && (x[s+j]==x[s+i])==(q[j]==q[i])) j++;
                        if(j<i) break;
                    }
                    if(!hist[p][i]++){runo[p][i]=r;offset[p][i]=s;}
                }
            }
        }
        for(int p=0;p<9;p++){
            int k=qs[p].size();while(!hist[p][k])--k;
            cout<<runo[p][k]<<" "<<offset[p][k];
            for(int i=0;i<=int(qs[p].size());i++) cout<<" "<<hist[p][i];
            cout<<"\n";
        }
    }
    assert(cin);
}
