// Greedy embedding bounds on a projection to k of the repeated groups.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
struct Limit{};
struct Search {
    int m,n,k;
    vector<int> t,v,forced;
    vector<array<int,83>> after;
    vector<vector<int>> idx;
    int branches=0;
    bool possible(){
        int p=0;
        for(int i=0;i<m;i++){
            if(p>n-m+i)return false;
            if(t[i]==-1 || forced[t[i]]==-1)++p;
            else p=1+after[p][forced[t[i]]];
        }
        return p<=n;
    }
    bool visit(int h){
        if(++branches>10000000)throw Limit();
        if(!possible())return false;
        if(h==k)return true;
        for(int i=0;i<83;i++)if(idx[i].size()>=size_t(count(t.begin(),t.end(),h))){
            forced[h]=i;
            if(visit(h+1))return true;
        }
        forced[h]=-1;
        return false;
    }
    void run(){
        t.resize(m);v.resize(n);forced.resize(k,-1);idx.resize(83);
        for(int &x:t)cin>>x;
        for(int i=0;i<n;++i){cin>>v[i];idx[v[i]].push_back(i);}
        after.resize(n+1);after[n].fill(n);
        for(int i=n-1;i>=0;i--){after[i]=after[i+1];after[i][v[i]]=i;}
        int ans=-1;
        try{ans=visit(0);}catch(Limit&){}
        cout<<ans<<" "<<branches<<endl;
    }
};
int main(){
    while(true){
        Search s;
        if(!(cin>>s.m>>s.n>>s.k))break;
        s.run();
    }
}
