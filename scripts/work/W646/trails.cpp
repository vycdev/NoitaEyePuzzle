// Distinct directed trails from 24 to the fixed end, by nonletter cost.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
#include <map>
#include <ctime>
using namespace std;
int rankof[83][83], invs[82][82];
struct Search {
    int a,b,K;
    vector<int> w,p,x,adj[83],copies[83];
    int count[83][83]={},used[137]={},nodes=0;
    bool alternate;
    map<int,pair<int,vector<int>>> records;
    Search(vector<int> row,int aa,int bb,int k,bool alt):a(aa),b(bb),K(k),w(row),p(row),x(row.size()),alternate(alt){
        for(int i=25;i<int(w.size());i++){
            int u=w[i-1],v=w[i];
            if(!count[u][v]++)adj[u].push_back(v);
            copies[u].push_back(i);
        }
        // Visit destinations in numeric order even when a parallel edge
        // has already been consumed. This fixes the displayed witness on ties.
        for(int i=0;i<83;i++){
            sort(adj[i].begin(),adj[i].end());
            stable_sort(copies[i].begin(),copies[i].end(),[&](int j,int k){return w[j]<w[k];});
        }
    }
    int decode(int t,int u,int v){
        int ref=t-1-(x[t-1]+a)%13;
        if(!alternate)return (v-(v>u)+3280-17*t-a-b*x[max(0,ref)])%82;
        int delay=1+(a+x[t-1])%13;
        int add=(17*t+a+(delay<t?b*x[t-delay]:0))%82;
        return invs[add][rankof[u][v]];
    }
    void dfs(int t,int cost,int dist){
        if(cost>K||nodes>20000000)return;
        ++nodes;
        if(t==int(w.size())){
            assert(p.back()==w.back());
            if(!records.count(cost)||records[cost].first<dist)records[cost]={dist,p};
            return;
        }
        int u=p[t-1];
        if(!alternate){
            for(int v:adj[u])if(count[u][v]){
                count[u][v]--;
                p[t]=v;
                x[t]=decode(t,u,v);
                dfs(t+1,cost+(x[t]>=29),dist+(v!=w[t]));
                count[u][v]++;
            }
        }else{
            bool seen[83]={};
            for(int j:copies[u])if(!used[j]&&!seen[w[j]]){
                used[j]=1;
                int v=p[t]=w[j];seen[v]=true;
                x[t]=decode(t,u,v);
                dfs(t+1,cost+(x[t]>28),dist+(v!=w[t]));
                used[j]=0;
            }
        }
    }
    void run(){
        int cost=0;
        for(int t=1;t<=24;t++){
            x[t]=decode(t,w[t-1],w[t]);
            cost+=x[t]>=29;
        }
        dfs(25,cost,0);
    }
};
int main(){
    for(int u=0;u<83;u++)for(int v=0,i=0;v<83;v++)if(u!=v)rankof[u][v]=i++;
    for(int i=0;i<82;i++)for(int j=0;j<82;j++)invs[i][(i+j)%82]=j;
    int a,b,K,n;
    while(cin>>a>>b>>K>>n){
        vector<int>w(n);
        for(int&v:w)cin>>v;
        Search s(w,a,b,K,false),t(w,a,b,K,true);
        s.run();t.run();
        assert(s.nodes==t.nodes&&s.records==t.records);
        cout<<s.nodes<<" "<<s.records.size()<<" ";
        for(auto &z:s.records){
            cout<<z.first<<" "<<z.second.first<<" ";
            for(int v:z.second.second)cout<<v<<" ";
        }
        cout<<"\n";
    }
}
