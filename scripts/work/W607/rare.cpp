#include <array>
#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>
#include <numeric>
using namespace std;
using Row=array<int,9>;
using Hist=array<int,83>;
struct Group {unsigned __int128 mask; Row count;};
int main(){
    Row size,allow;
    for(int &n:size) cin>>n;
    vector<vector<int>> F;
    for(int n:size) {
        vector<int> f(n);
        for(int &x:f) cin>>x;
        F.push_back(f);
    }
    for(int &x:allow) cin>>x;
    array<Row,83> counts{};
    array<Hist,83> prev{};
    vector<vector<int>> Y;
    for(int i=0;i<9;i++){
        int n; cin>>n;
        vector<int> y(n);
        for(int j=0;j<n;j++){
            cin>>y[j];
            counts[y[j]][i]++;
            if(j) prev[y[j]][y[j-1]]++;
        }
        Y.push_back(y);
    }
    int lim=accumulate(allow.begin(),allow.end(),0);
    auto lost=[](Hist h) {
        nth_element(h.begin(),h.begin()+7,h.end(),greater<int>());
        return accumulate(h.begin()+7,h.end(),0);
    };
    int indiv=0;
    for(auto h:prev) indiv+=lost(h)<=lim;
    vector<Group> G,O;
    int opt=1000,ctx=1000,ok=0,ctxG=0;
    for(int a=0;a<83;a++)for(int b=0;b<a;b++)for(int c=0;c<b;c++)for(int d=0;d<c;d++){
        Row w;
        int e=0;
        bool o=true;
        for(int j=0;j<9;j++){
            w[j]=counts[a][j]+counts[b][j]+counts[c][j]+counts[d][j];
            e+=max(0,w[j]-size[j]+1);
            o&=w[j]<=F[j][0];
        }
        opt=min(opt,e);
        unsigned __int128 mask=0;
        for(int x:{a,b,c,d}) mask|=(unsigned __int128)1<<x;
        if(!e) G.push_back({mask,w});
        if(o) O.push_back({mask,w});
        Hist h;
        for(int i=0;i<83;i++) h[i]=prev[a][i]+prev[b][i]+prev[c][i]+prev[d][i];
        int miss=lost(h);
        ctx=min(ctx,miss);
        ok+=miss<=lim;
        ctxG+=!e&&miss<=lim;
    }
    long long pairs=0;
    for(auto &g:G)for(auto &o:O){
        if(g.mask&o.mask) continue;
        bool good=true;
        for(int j=0;j<9;j++) if(o.count[j]>F[j][g.count[j]]) {good=false;break;}
        pairs+=good;
    }
    cout<<G.size()<<" "<<O.size()<<" "<<pairs<<" "<<opt<<" "<<ctx<<" "<<indiv<<" "<<ok<<" "<<ctxG<<endl;
}
