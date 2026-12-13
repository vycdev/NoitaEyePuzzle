// Second check by gathering preceding ranks at actual positions.
#include <iostream>
#include <array>
#include <vector>
#include <algorithm>
#include <numeric>
using namespace std;
using P=array<int,83>;
int main(){
    vector<vector<int>> y(9);
    array<vector<pair<int,int>>,83> occ;
    array<int,9> cap;
    int lim;
    cin>>lim;
    for(int j=0;j<9;j++){
        int n; cin>>cap[j]>>n;
        y[j].resize(n);
        for(int i=0;i<n;i++){
            cin>>y[j][i]; occ[y[j][i]].push_back({j,i});
        }
    }
    int single=0,all=0,both=0,best=999,ctx=999;
    auto eval=[&](vector<int> g){
        P h{};
        auto rem=cap;
        int total=0;
        for(int x:g) for(auto [j,i]:occ[x]) {
            --rem[j];
            if(i){++h[y[j][i-1]]; total++;}
        }
        // Sum the seven largest using level sets.
        int residual=total;
        for(int z=1;;z++){
            int u=count_if(h.begin(),h.end(),[&](int a){return a>=z;});
            if(!u) break;
            residual-=min(7,u);
        }
        if(g.size()==1){single+=residual<=lim; return;}
        int cost=0;
        for(int v:rem) if(v<0) cost-=v;
        best=min(best,cost);
        ctx=min(ctx,residual);
        all+=residual<=lim;
        both+=residual<=lim&&cost==0;
    };
    for(int i=0;i<83;i++) eval({i});
    for(int r=0;r<80;r++)for(int s=r+1;s<81;s++)for(int t=s+1;t<82;t++)
        for(int u=t+1;u<83;u++) eval({r,s,t,u});
    cout<<best<<" "<<ctx<<" "<<single<<" "<<all<<" "<<both<<endl;
}
