#include <algorithm>
#include <array>
#include <cassert>
#include <numeric>
#include <iostream>
#include <vector>
using namespace std;
using Row=array<int,83>;
using Mask=unsigned __int128;
using Loss=array<int,5>;
int main(){
    vector<vector<int>> y(9);
    for(auto &t:y){int n;cin>>n;t.resize(n);for(int &x:t)cin>>x;}
    for(int dir=0;dir<2;dir++){
        vector<pair<int,int>> occ[83];
        Row e[83]{};
        for(int j=0;j<9;j++){
            auto &t=y[j];
            if(dir)reverse(t.begin(),t.end());
            for(int i=1;i<int(t.size());i++) {
                occ[t[i]].push_back({j,i});
                e[t[i]][t[i-1]]++;
            }
        }
        Loss low;low.fill(9999);
        array<Row,5> personal;
        for(auto &r:personal)r.fill(9999);
        for(int a=0;a<80;a++)for(int b=a+1;b<81;b++)for(int c=b+1;c<82;c++)for(int d=c+1;d<83;d++){
            Row h{};
            for(int i=0;i<83;i++)h[i]=e[a][i]+e[b][i]+e[c][i]+e[d][i];
            sort(h.rbegin(),h.rend());
            Loss u{};
            u[0]=count_if(h.begin(),h.end(),[](int v){return v!=0;});
            for(int k=1;k<=4;k++)u[k]=accumulate(h.begin()+4*k+3,h.end(),0);
            // Independently form sets for each frequency level.
            Row count{};
            array<Mask,32> layers{};
            for(int x:{a,b,c,d})for(auto [j,i]:occ[x]){
                int p=y[j][i-1];
                assert(count[p]<32);
                layers[count[p]++]|=Mask(1)<<p;
            }
            Loss check{};
            for(auto mask:layers){
                if(!mask)break;
                int m=__builtin_popcountll(mask)+__builtin_popcountll(mask>>64);
                check[0]=max(check[0],m);
                for(int k=1;k<=4;k++)check[k]+=max(0,m-4*k-3);
            }
            assert(check==u);
            for(int k=0;k<5;k++){
                low[k]=min(low[k],u[k]);
                for(int x:{a,b,c,d}) personal[k][x]=min(personal[k][x],u[k]);
            }
        }
        for(int k=0;k<5;k++){
            auto row=personal[k];sort(row.begin(),row.end());
            cout<<low[k]<<" "<<(accumulate(row.begin(),row.begin()+80,0)+3)/4<<" ";
            for(int v:row)cout<<v<<" ";
            cout<<endl;
        }
    }
}
