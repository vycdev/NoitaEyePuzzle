// Universal row-change certificate for B. Missing visits are arbitrarily deleted,
// and each row's unit mass is split across its distinct visits, rounded down.
#include <algorithm>
#include <array>
#include <vector>
#include <cstdio>
#include <ctime>
#include <cmath>
#include <cassert>
#include <cstdint>
using namespace std;
constexpr int U=1000000, P=2147483647;
struct Visit {
    int g,y,s,w;
    array<int,57> ord,comp;
};
struct Cell{int y,o,w;};
int n,N,R,limit,slot[83],degree[83],costs[82][57],pen[65][57];
vector<Visit> dataV;
long long matched=0;
long long checks=0;

// Max weight kept on a nondecreasing chain in (ordinal, y - ordinal).
int primary(const vector<int>& ids,int m,int total){
    Cell active[1200];
    int count=0,keep=0;
    for(int id:ids){
        auto &v=dataV[id];int o=v.ord[m];
        if(o>v.y || v.y-o>n-m)continue;
        int last=0;
        for(int j=0;j<count;j++){
            auto z=active[j];
            if(z.o<=o && z.y-z.o<=v.y-o)last=max(last,z.w);
        }
        active[count++]={v.y,o,last+v.w};
        keep=max(keep,last+v.w);
    }
    return total-keep;
}
// Complementary prefix of length n-y from the endpoint. Shortest path
// pays for every skipped visit between two selected prefix observations.
int secondary(const vector<int>& ids,int m){
    Cell chain[1201];
    chain[0]={1,1,0};
    int used=1,paid=0,best=0;
    for(auto it=ids.rbegin();it!=ids.rend();++it){
        const auto &v=dataV[*it];
        int x=n-v.y,c=v.comp[m];
        int score=0;
        if(c<=x && m-c<=n-x){
            for(int j=0;j<used;j++){
                auto z=chain[j];
                if(z.o<=c && c-z.o<=x-z.y)score=min(score,z.w);
            }
            // cost through this visit minus total mass through this visit
            chain[used++]={x,c,score-v.w};
            best=min(best,score-v.w);
        }
        paid+=v.w;
    }
    return paid+best;
}
int brute(const vector<int>& ids,int m){
    int ans=100*U;
    for(int mask=0;mask<(1<<(n-1));mask++)if(__builtin_popcount(mask)==m-1){
        int score=0;
        for(int id:ids){
            const auto &v=dataV[id];
            int o=__builtin_popcount(mask&((1<<v.y)-1));
            if(o!=v.ord[m])score+=v.w;
        }
        ans=min(ans,score);
    }
    return ans;
}
// Optional subgradient step. Keep one maximum weight path, then shift
// some of the unit row budget toward observations deleted on that path.
bool adapt,certificate;
void retained(const vector<int>& ids,int m,bool kept[]){
    int dp[1200],parent[1200],best=-1,total=0;
    for(int id:ids){
        auto &v=dataV[id];int o=v.ord[m];total+=v.w;
        dp[id]=-1;
        if(o>v.y || v.y-o>n-m)continue;
        parent[id]=-1;dp[id]=v.w;
        for(int j:ids){
            if(j==id)break;
            if(dp[j]<0)continue;
            int diff=o-dataV[j].ord[m];
            if(0<=diff && diff<=v.y-dataV[j].y && dp[j]+v.w>dp[id]){
                dp[id]=dp[j]+v.w;parent[id]=j;
            }
        }
        if(best<0 || dp[id]>dp[best])best=id;
    }
    assert(total-(best<0?0:dp[best])==primary(ids,m,total));
    for(int x=best;x>=0;x=parent[x])kept[x]=true;
}
array<int,3> bound(int d,bool glyph){
    vector<int> at[82];
    for(int i=0;i<N;i++){
        const auto &v=dataV[i];
        at[(v.y+d*(glyph?v.g:slot[v.g]))%n].push_back(i);
    }
    int rounds=adapt?(d==1 && !glyph?48:12):0;
    for(auto &v:dataV)v.w=U/degree[v.g];
    array<int,3> out{};
    int prices[3]={};
    vector<int> proof[3];
    for(int round=0;round<=rounds;round++){
        int spent[83]={};
        for(auto &v:dataV){spent[v.g]+=v.w;assert(v.w>=0 && spent[v.g]<=U);}
        int sums[65]={};
        for(int b=0;b<n;b++){
            auto &ids=at[b];
            int total=0;
            for(int id:ids)total+=dataV[id].w;
            for(int m=1;m<=limit;m++){
                int c=primary(ids,m,total);
                assert(c==secondary(ids,m));
                if(n<=8){assert(c==brute(ids,m));checks++;}
                matched++;costs[b][m]=c;
            }
            for(int i=0;i<=64;i++){
                int best=pen[i][1];
                for(int m=2;m<=limit;m++)best=min(best,costs[b][m]+pen[i][m]);
                sums[i]+=best;
            }
        }
        for(int i=0;i<=64;i++)for(int j=0;j<3;j++){
            int A=(j==0?27:j==1?30:37);
            int lb=sums[i]-A*(U/8)*i;
            if(lb>out[j]*U){
                out[j]=(lb+U-1)/U;
                if(certificate){
                    prices[j]=i;
                    proof[j].clear();
                    for(auto &v:dataV)proof[j].push_back(v.w);
                }
            }
        }
        if(round==rounds)break;
        int price=0;
        for(int i=1;i<=64;i++)if(sums[i]-37*pen[i][1]>sums[price]-37*pen[price][1])price=i;
        bool kept[1200]={};
        for(int b=0;b<n;b++){
            int m=1;
            for(int j=2;j<=limit;j++)if(costs[b][j]+pen[price][j]<costs[b][m]+pen[price][m])m=j;
            retained(at[b],m,kept);
        }
        double raw[1200],sumsG[83]={};
        for(int i=0;i<N;i++){
            auto &v=dataV[i];
            raw[i]=v.w*(kept[i]?1.:1.+1./sqrt(round+1.));
            sumsG[v.g]+=raw[i];
        }
        for(int i=0;i<N;i++){
            auto &v=dataV[i];
            assert(sumsG[v.g]>0);
            v.w=int(U*raw[i]/sumsG[v.g]);
        }
    }
    if(certificate){
        for(int i=0;i<3;i++)printf("%d ",prices[i]);
        puts("");
        for(int i=0;i<N;i++){
            auto &v=dataV[i];
            printf("%d %d %d",v.g,v.y,v.s);
            for(auto &w:proof)printf(" %d",w.empty()?0:w[i]);
            puts("");
        }
    }
    return out;
}
int main(int argc,char**){
    adapt=argc>1;certificate=argc==3;
    for(int i=0;i<=64;i++)for(int j=1;j<=56;j++)pen[i][j]=(U/8)*i/j;
    int count;
    while(scanf("%d%d%d%d",&n,&N,&R,&count)==4){
        double start=double(clock())/CLOCKS_PER_SEC;
        assert(2<=n && n<=82 && N<1200);
        limit=min(n,56);checks=matched=0;
        for(int j=0;j<=n;j++){int ok=scanf("%d",&slot[j]);assert(ok==1);degree[j]=0;}
        dataV.resize(N);
        for(auto &v:dataV){
            int ok=scanf("%d%d%d",&v.g,&v.y,&v.s);assert(ok==3);
            degree[v.g]++;
            for(int m=1;m<=limit;m++){
                v.ord[m]=(R?(m-1LL)*v.s+P/2:1LL*m*v.s)/P;
                // Compute the count from the far side by draw reflection.
                int w=P-v.s;
                v.comp[m]=1+(R?((2LL*(m-1)*w+P)/(2LL*P)):(1LL*m*w/P));
                assert(v.comp[m]==m-v.ord[m]);
            }
        }
        for(auto &v:dataV)v.w=U/degree[v.g];
        sort(dataV.begin(),dataV.end(),[](auto &a,auto &b){return a.y<b.y;});
        for(int j=certificate?count-1:0;j<count;j++){
            auto r=bound(j<n?j:j-n+1,j>=n);
            printf("%d %d %d\n",r[0],r[1],r[2]);
        }
        printf("%lld %lld %.6f\n",matched,checks,double(clock())/CLOCKS_PER_SEC-start);
        fflush(stdout);
    }
}
