// Typed list coloring, batch records: n s q cpu_seconds then n rows of edge masks.
#include <cstdint>
#include <cstdio>
#include <ctime>
#include <algorithm>
using U=uint64_t;
using V=__uint128_t;
inline int count(U x){return __builtin_popcountll(x);}
inline int count(V x){return count(U(x))+count(U(x>>64));}
inline int low(U x){return __builtin_ctzll(x);}
inline int low(V x){return U(x)?low(U(x)):64+low(U(x>>64));}
constexpr int N=96;
V adj[2][N],occupants[N];
#include <vector>
std::vector<V> windows[N];
int depthLimit;
// With --switch two named choices for the exceptional rank create
// additional binary implications on ordinary sign domains.
U opt[2];
V excludes[2][N];

U domain[N],stackbits;
int degree_[N],chosen[N];
long long nodes;
clock_t start_;
double budget;
double elapsed(){return double(clock()-start_)/CLOCKS_PER_SEC;}

bool dfs(V todo,U unused){
    if(!todo)return true;
    if((++nodes&65535)==0 && elapsed()>budget)throw 1;
    int v=-1,best=1<<30;
    for(V pool=todo;pool;pool&=pool-1){
        int i=low(pool);
        int score=count(domain[i])*1024-degree_[i];
        if(score<best){best=score;v=i;}
    }
    todo ^= V(1)<<v;
    U a=unused&stackbits,b=unused&~stackbits;
    U choices=domain[v]&(~unused|(a&-a)|(b&-b));
    while(choices){
        U d=choices&-choices;choices-=d;
        chosen[v]=low(d);
        V changed=0;
        bool ok=true;
        V forbidden=adj[!(d&stackbits)][v];
        V& lane=occupants[low(d)];
        lane|=V(1)<<v;
        if(depthLimit && count(lane)>=depthLimit)
            for(V cut:windows[v])
                if(count(lane&cut)==depthLimit)forbidden|=cut;
        for(V m=todo&forbidden;m;m&=m-1){
            int i=low(m);
            if(domain[i]&d){
                changed|=V(1)<<i;
                domain[i]^=d;
                if(!domain[i]){ok=false;break;}
            }
        }
        V extra=0;
        U other=0;
        if(ok && (d==opt[0] || d==opt[1])){
            int j=d==opt[1];
            other=opt[1-j];
            for(V m=todo&excludes[j][v];m;m&=m-1){
                int i=low(m);
                if(domain[i]&other){
                    extra|=V(1)<<i;
                    domain[i]^=other;
                    if(!domain[i]){ok=false;break;}
                }
            }
        }
        if(ok && dfs(todo,unused&~d))return true;
        for(;extra;extra&=extra-1)domain[low(extra)]|=other;
        lane^=V(1)<<v;
        for(;changed;changed&=changed-1)domain[low(changed)]|=d;
    }
    return false;
}
int main(int argc,char** argv){
    int n,s,q;
    char row[N+1];
    while(scanf("%d%d%d%lf",&n,&s,&q,&budget)==4){
        if(n>N || s+q>=64)return 1;
        start_=clock();nodes=0;
        stackbits=(U(1)<<s)-1;
        U full=(U(1)<<(s+q))-1;
        for(int i=0;i<n;++i){
            if(scanf("%96s",row)!=1)return 1;
            adj[0][i]=adj[1][i]=0;
            for(int j=0;j<n;++j)
                for(int t=0;t<2;++t)if((row[j]-48)&(1<<t))adj[t][i]|=V(1)<<j;
            degree_[i]=count(adj[0][i])+count(adj[1][i])+2*count(adj[0][i]&adj[1][i]);
            domain[i]=full;
        }
        std::fill(occupants,occupants+N,0);
        if(argc>1 && argv[1][0]=='s'){
            int a,b;
            if(scanf("%d%d",&a,&b)!=2)return 1;
            opt[0]=1ull<<a;opt[1]=1ull<<b;
            for(int i=0;i<n;++i)excludes[0][i]=excludes[1][i]=0;
            for(int i=0;i<n;++i){
                if(scanf("%96s",row)!=1)return 1;
                for(int j=0;j<n;++j)if(row[j]=='1'){
                    excludes[0][i]|=V(1)<<j;
                    excludes[1][j]|=V(1)<<i;
                }
            }
        }else if(argc>1){
            int cuts;
            if(scanf("%d%d",&depthLimit,&cuts)!=2)return 1;
            for(int i=0;i<n;++i)windows[i].clear();
            while(cuts--){
                if(scanf("%96s",row)!=1)return 1;
                V cut=0;
                for(int i=0;i<n;++i)if(row[i]=='1')cut|=V(1)<<i;
                for(V m=cut;m;m&=m-1)windows[low(m)].push_back(cut);
            }
        }
        int r=-1;
        try{r=dfs((V(1)<<n)-1,full&~(opt[0]|opt[1]));}catch(int){}
        printf("%d %lld %.6f",r,nodes,elapsed());
        if(r==1)for(int i=0;i<n;i++)printf(" %d",chosen[i]);
        puts("");fflush(stdout);
    }
}
