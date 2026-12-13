// Count certifiably distant trails using disjoint prefixes.
// Exact determinant after removing forced one-exit vertices.
#include <iostream>
#include <vector>
#include <algorithm>
#include <cassert>
#include <ctime>
#include <cstdint>
using namespace std;
using ll=int64_t;
using wide=__int128_t;
struct Graph{
    int n,end,old[140],path[140],m[83][83]={},d[83]={},id[83],go[83];
    vector<int> out[83];
    ll total,accepted=0;
    int nodes=0,probes=0,peak=0,best[140],calls=0;
    Graph(int len):n(len){
        for(int i=0;i<n;i++){
            cin>>old[i];if(!i)continue;
            int u=old[i-1],v=old[i];
            if(!m[u][v]++)out[u].push_back(v);
            d[u]++;
        }
        end=old[n-1];path[0]=old[0];
        total=count(0);
    }
    ll count(int t){
        if(t==n-1)return path[t]==end;
        if(!d[path[t]])return 0;
        ll a[83][83];
        int k=0;
        wide order=1,denom=1,bound=1;
        id[end]=-1;
        for(int u=0;u<83;u++){
            int r=d[u];
            if(!r)continue;
            for(int j=2;j<=r-(u!=end);j++)order*=j;
            for(int v:out[u])for(int j=2;j<=m[u][v];j++)denom*=j;
            if(u==end)continue;
            if(r==1){
                id[u]=-2;
                for(int v:out[u])if(m[u][v])go[u]=v;
            }else{
                bound*=r;id[u]=k++;
            }
        }
        // Every non-root minor is bounded by the product of active degrees.
        assert(bound<(wide(1)<<62) && order<(wide(1)<<62));
        for(int u=0;u<83;u++)if(u!=end && d[u]==1){
            int v=go[u],s=0;
            while(v!=end && d[v]==1 && s++<84)v=go[v];
            if(s>=84)return 0;
            id[u]=id[v];
        }
        for(int u=0;u<83;u++)if(u!=end && d[u]>1){
            int r=id[u];
            fill(a[r],a[r]+k,0);
            a[r][r]=d[u];
            for(int v:out[u])if(m[u][v] && id[v]>=0)a[r][id[v]]-=m[u][v];
        }
        ll prev=1;
        for(int i=0;i<k;i++){
            ll pivot=a[i][i];if(!pivot)return 0;
            for(int j=i+1;j<k;j++)for(int h=i+1;h<k;h++){
                wide num=wide(a[j][h])*pivot-wide(a[i][h])*a[j][i];
                a[j][h]=num/prev;
            }
            prev=pivot;
        }
        assert(prev>=0 && prev*order%denom==0 && prev*order/denom<wide(1)<<63);
        return ll(prev*order/denom);
    }
    void prefix(int t,int dist){
        if(nodes>=100000 || wide(accepted)*10>=total)return;
        nodes++;
        if(dist>=23){
            probes++;accepted+=count(t);return;
        }
        if(dist+n-1-t<23)return;
        int u=path[t];
        // Non-matching choices first
        for(int pass=0;pass<2;pass++)for(int v:out[u])if(m[u][v] && (v==old[t+1])==pass){
            m[u][v]--;d[u]--;path[t+1]=v;
            prefix(t+1,dist+1-pass);
            d[u]++;m[u][v]++;
        }
    }
    void maximize(int t,int dist,int bound){
        if(calls>=5000000 || peak>=bound)return;
        calls++;
        if(t==n-1){
            assert(path[t]==end);
            if(dist>peak){peak=dist;copy(path,path+n,best);}
            return;
        }
        if(dist+n-2-t<=peak)return;
        int u=path[t];
        for(int pass=0;pass<2;pass++)for(int v:out[u])if(m[u][v] && (v==old[t+1])==pass){
            m[u][v]--;d[u]--;path[t+1]=v;
            if(d[v]||t==n-2)
                maximize(t+1,dist+1-pass,bound);
            d[u]++;m[u][v]++;
        }
    }
};
int main(){
    int n,bound;
    while(cin>>n>>bound){
        Graph g(n);g.prefix(0,0);
        assert(g.accepted<=g.total);
        if(bound>0)g.maximize(0,0,bound);
        cout<<g.total<<" "<<g.nodes<<" "<<g.accepted<<" "<<g.probes<<" "<<g.peak<<" "<<g.calls;
        if(g.peak)for(int i=0;i<n;i++)cout<<" "<<g.best[i];
        cout<<"\n";
    }
    cout<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
