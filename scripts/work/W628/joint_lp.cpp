// Phase I column generation. A schedule column names the fixed signs, charged
// assignments in E3/W3 and any compatible independent set for each extra group.
#include <vector>
#include <iostream>
#include <algorithm>
#include <cmath>
#include <random>
#include <map>
#include <iomanip>
using namespace std;
using mask=__uint128_t;
inline int first(mask m){return (uint64_t)m?__builtin_ctzll((uint64_t)m):64+__builtin_ctzll((uint64_t)(m>>64));}
inline mask bit(int i){return mask(1)<<i;}
constexpr int M=700;
int n,k,ng,rows;
double inv[M][M],vals[M],y[M],dirn[M],cost[M],wt[M];
struct Node{int i,a,b;double score=0;bool take=false;};
vector<Node> dp(1);
struct Group{
    int kind,idx[83];
    mask adj[83],available;
    map<mask,int> ids;
    int node(mask m){
        if(!m)return 0;
        auto found=ids.find(m);
        if(found!=ids.end())return found->second;
        int v=first(m);
        int a=node(m^bit(v)),b=node((m^bit(v))&~adj[v]);
        int id=dp.size();
        dp.push_back({idx[v],a,b});
        return ids[m]=id;
    }
};
struct Pattern{
    vector<int> mandatory,optional;
    double score(){
        double a=0;
        for(int i:mandatory)a+=wt[i];
        for(int u:optional)a+=dp[u].score;
        return a;
    }
    void trace(vector<int>& col){
        col=mandatory;
        for(int u:optional)while(u){
            if(dp[u].take){col.push_back(dp[u].i);u=dp[u].b;}
            else u=dp[u].a;
        }
    }
};
mask readmask(){
    mask m=0;int b;cin>>b;
    while(b--){int v;cin>>v;m|=bit(v);}
    return m;
}
int main(){
    cin>>k>>rows>>ng;
    mask req[3]={readmask(),readmask(),readmask()};
    int index[3][83]={};
    for(int j=0;j<3;j++)for(mask z=j?req[j]:bit(83)-1;z;z&=z-1){
        int v=first(z);
        index[j][v]=++n;
        cost[n]=(req[j]&bit(v))?-1:0;
    }
    vector<Group> groups(ng);
    for(auto& g:groups){
        cin>>g.kind;
        g.available=readmask();
        for(mask z=g.available;z;z&=z-1){
            int v=first(z);g.idx[v]=++n;cost[n]=-1;g.adj[v]=readmask();
        }
    }
    if(n>=M)return 2;
    vector<Pattern> patterns;
    for(int j=0;j<rows;j++){
        mask m[3]={readmask(),readmask(),readmask()};
        Pattern a;
        a.mandatory.push_back(0);
        for(int t=0;t<3;t++)for(mask z=m[t];z;z&=z-1)a.mandatory.push_back(index[t][first(z)]);
        for(auto& g:groups){
            mask blocked=m[0]|m[g.kind],freev=0;
            for(mask z=g.available;z;z&=z-1){
                int v=first(z);
                if(blocked&bit(v))a.mandatory.push_back(g.idx[v]);
                else if(!(g.adj[v]&blocked))freev|=bit(v);
            }
            a.optional.push_back(g.node(freev));
        }
        patterns.push_back(std::move(a));
    }
    mt19937 gen(628);
    for(int i=0;i<=n;i++){
        inv[i][i]=1;vals[i]=(i?1:k)+1e-6*(gen()%1000)/1000.;y[i]=cost[i];
    }
    for(int t=0;t<(ng==5?350000:100000);t++){
        int pick=-1,slack=-1;
        double rc=0,sum=0;
        for(int i=0;i<=n;i++){
            wt[i]=-y[i];if(i)sum+=wt[i];
            if(wt[i]+cost[i]>rc){rc=wt[i]+cost[i];slack=i;}
        }
        if(rc<1e-7){
            for(size_t h=1;h<dp.size();h++){
                auto& z=dp[h];
                double a=dp[z.a].score,b=dp[z.b].score+wt[z.i];
                z.take=b>a;z.score=max(a,b);
            }
            for(size_t h=0;h<patterns.size();h++){
                double z=patterns[h].score();
                if(z>rc+1e-8){rc=z;pick=h;}
            }
            if(sum>k*(rc-wt[0])+1e-4 || rc<1e-7){
                cerr<<t<<" "<<sum-k*(rc-wt[0])<<" "<<dp.size()<<endl;
                cout<<setprecision(14);
                for(int i=1;i<=n;i++)cout<<wt[i]<<" ";
                return 0;
            }
        }
        vector<int> col;
        if(pick>=0)patterns[pick].trace(col);else col={slack};
        int r=-1;double ratio=1e100;
        for(int i=0;i<=n;i++){
            double z=0;
            for(int j:col)z+=inv[i][j];
            dirn[i]=z;
            if(z>1e-7 && vals[i]/z<ratio){r=i;ratio=vals[i]/z;}
        }
        if(t%5000==0)cerr<<t<<" rc "<<rc<<" ratio "<<ratio<<" y "<<y[0]<<endl;
        if(r<0)break;
        vals[r]=ratio;
        for(int j=0;j<=n;j++){inv[r][j]/=dirn[r];y[j]+=rc*inv[r][j];}
        for(int i=0;i<=n;i++)if(i!=r && abs(dirn[i])>1e-11){
            vals[i]-=dirn[i]*ratio;
            for(int j=0;j<=n;j++)inv[i][j]-=dirn[i]*inv[r][j];
        }
    }
    cerr<<"cap"<<endl;
}
