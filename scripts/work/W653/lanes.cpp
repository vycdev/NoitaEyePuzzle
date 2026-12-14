// Independent decision on the positive-price sign projection. No symmetry
// assumptions: each sign belongs to precisely one selected group.
#include <cstdint>
#include <cstdio>
#include <ctime>
#include <algorithm>
#include <vector>
using namespace std;
using B=__uint128_t;
inline int lo(B x){return uint64_t(x)?__builtin_ctzll(x):64+__builtin_ctzll(x>>64);}
inline int sz(B x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
constexpr int N=84;
int n,k,unit,lambda_,weights[N];
B blocked[2][N],support;
vector<B> cuts;
struct Group{B mask;int cost,gap,type;};
vector<Group> rows;
vector<int> by[N],chosen;
int slack;
long long visits,enumerated;
clock_t start_;
double elapsed(){return double(clock()-start_)/CLOCKS_PER_SEC;}

void emit(B m,int t,int w){
    ++enumerated;
    int depth=0;
    for(B cut:cuts)depth=max(depth,sz(cut&m));
    int delta=unit+lambda_*depth-w;
    if(delta<0)throw 2;
    if(delta<=slack)rows.push_back({m,depth,delta,t});
}

void extend(int t,B p,B m,int w){
    while(p){
        int i=lo(p);p^=B(1)<<i;
        B y=m|(B(1)<<i);
        if(t==0 || (blocked[0][i]&m))emit(y,t,w+weights[i]);
        else {
            // Omit queue groups also supported as stacks.
            for(B r=m;r;r&=r-1)if(blocked[0][lo(r)]&m){emit(y,t,w+weights[i]);break;}
        }
        extend(t,p&~blocked[t][i],y,w+weights[i]);
    }
}

bool dfs(B m,int left,int cells,int gap){
    if(!m)return true;
    if(left<=0 || cells<=0 || gap<0)return false;
    if((++visits&32767)==0 && elapsed()>598)throw 1;
    int pivot=-1,least=1000000,maxneed=-1;
    for(B p=m;p;p&=p-1){
        int i=lo(p),z=0,need=-1;
        for(int j:by[i]){
            const Group& u=rows[j];
            if(u.gap>gap)break;
            if((m&u.mask)==u.mask && u.cost<=cells){
                if(!z)need=u.gap;
                if(++z>least)break;
            }
        }
        if(!z)return false;
        if(z<least || (z==least && need>maxneed)){
            pivot=i;least=z;maxneed=need;
        }
    }
    for(int j:by[pivot]){
        const Group& u=rows[j];
        if(u.gap>gap)break;
        if((m&u.mask)!=u.mask || u.cost>cells)continue;
        if(dfs(m^u.mask,left-1,cells-u.cost,gap-u.gap)){
            chosen.push_back(j);return true;
        }
    }
    return false;
}
int main(){
    int nc;
    if(scanf("%d%d%d%d%d",&n,&nc,&unit,&lambda_,&k)!=5 || n>N)return 1;
    start_=clock();
    slack=k*unit+30*lambda_;
    for(int i=0;i<n;++i){
        if(scanf("%d",&weights[i])!=1||weights[i]<0)return 1;
        slack-=weights[i];
        if(weights[i])support|=B(1)<<i;
    }
    for(int i=0;i<n+nc;i++){
        char r[N+1];
        if(scanf("%84s",r)!=1)return 1;
        B mask=0;
        for(int j=0;j<n;j++)
            if(i>=n){if(r[j]=='1')mask|=B(1)<<j;}
            else for(int t=0;t<2;t++)if((r[j]-48)&(1<<t))blocked[t][i]|=B(1)<<j;
        if(i>=n)cuts.push_back(mask);
    }
    for(int t=0;t<2;t++)extend(t,support,0,0);
    sort(rows.begin(),rows.end(),[](Group a,Group b){
        return a.gap!=b.gap?a.gap<b.gap:sz(a.mask)>sz(b.mask);
    });
    for(int j=0;j<int(rows.size());j++)
        for(B p=rows[j].mask;p;p&=p-1)by[lo(p)].push_back(j);
    int status;
    try{status=dfs(support,k,30,slack);}catch(int){status=-1;}
    printf("%d %lld %zu %lld %.6f\n",status,enumerated,rows.size(),visits,elapsed());
    for(int j:chosen){
        printf("%d %d",rows[j].type,rows[j].cost);
        for(B p=rows[j].mask;p;p&=p-1)printf(" %d",lo(p));
        puts("");
    }
}
