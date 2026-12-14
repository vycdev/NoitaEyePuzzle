// Minimize total capacity with fixed numbers of stacks and queues.
// All lanes cost at least one: in these instances any unused lane would
// contradict the already established minimum device count.
#include <cstdint>
#include <cstdio>
#include <ctime>
#include <algorithm>
#include <vector>
using namespace std;
using U=uint64_t;
using V=__uint128_t;
inline int pc(U x){return __builtin_popcountll(x);}
inline int pc(V x){return pc(U(x))+pc(U(x>>64));}
inline int lo(U x){return __builtin_ctzll(x);}
inline int lo(V x){return U(x)?lo(U(x)):64+lo(U(x>>64));}
constexpr int N=84;
int n,s,q,k,limit_,initial,answer[N],cur[N],load_[N],score[N],audit;
V adj[2][N],lane[N],raises_[N];
vector<V> windows[N];
U dom[N],stacks;
long long visits;
clock_t epoch;
double cap;
double seconds(){return double(clock()-epoch)/CLOCKS_PER_SEC;}

V saturation(int d,int h){
    // Union of maximal live sets already at the current charge.
    V z=0;
    for(V p=lane[d];p;p&=p-1){
        int i=lo(p);
        for(V m:windows[i]){
            if(lo(m&lane[d])==i && pc(m&lane[d])==h)z|=m;
        }
    }
    return z;
}
void branch(V todo,U unused,int cost){
    if(cost>=limit_)return;
    if(!todo){
        limit_=cost;
        copy(cur,cur+n,answer);
        return;
    }
    if((++visits&8191)==0 && seconds()>cap)throw 1;
    int v=-1,least=1<<30;
    U choices=0;
    for(V p=todo;p;p&=p-1){
        int i=lo(p);
        U opts=dom[i];
        if(audit){
            opts=0;
            for(int d=0;d<k;d++)
                if(!(adj[d>=s][i]&lane[d]))opts|=U(1)<<d;
        }
        if(cost+1==limit_){
            for(U m=opts;m;m&=m-1)
                if(raises_[lo(m)]>>i&1)opts^=m&-m;
        }
        if(!opts)return;
        int merit=pc(opts)*1024-score[i];
        if(merit<least){least=merit;v=i;choices=opts;}
    }
    U a=unused&stacks,b=unused&~stacks;
    choices&=(~unused|(a&-a)|(b&-b));
    todo^=V(1)<<v;
    // Explore free insertions before increasing a peak.
    for(int inc=0;inc<=1 && cost+inc<limit_;inc++){
        for(U opts=choices;opts;opts&=opts-1){
            int d=lo(opts);
            if(int(raises_[d]>>v&1)!=inc)continue;
            U bit=U(1)<<d;
            bool ok=true;
            V changed=0;
            if(!audit){
                for(V m=todo&adj[d>=s][v];m;m&=m-1){
                    int j=lo(m);
                    if(dom[j]&bit){
                        changed|=V(1)<<j;
                        dom[j]^=bit;
                        if(!dom[j]){ok=false;break;}
                    }
                }
            }
            if(ok){
                V saved=raises_[d];
                lane[d]|=V(1)<<v;
                cur[v]=d;
                load_[d]+=inc;
                if(audit){
                    raises_[d]=saturation(d,load_[d]);
                }else{
                    if(inc)raises_[d]=0;
                    for(V cut:windows[v])
                        if(pc(cut&lane[d])==load_[d])raises_[d]|=cut;
                }
                branch(todo,unused&~bit,cost+inc);
                load_[d]-=inc;
                lane[d]^=V(1)<<v;
                raises_[d]=saved;
            }
            for(;changed;changed&=changed-1)dom[lo(changed)]|=bit;
            if(cost+inc>=limit_)return;
        }
    }
}
int main(){
    int nc;
    while(scanf("%d%d%d%lf",&n,&s,&q,&cap)==4){
        visits=0;epoch=clock();k=s+q;
        if(n>N || k>=64)return 1;
        char r[N+1];
        stacks=(U(1)<<s)-1;
        for(int i=0;i<n;++i){
            if(scanf("%84s",r)!=1)return 1;
            adj[0][i]=adj[1][i]=0;
            for(int j=0;j<n;++j)
                for(int t=0;t<2;t++)if((r[j]-48)&(1<<t))adj[t][i]|=V(1)<<j;
            dom[i]=(U(1)<<k)-1;
            windows[i].clear();
        }
        if(scanf("%d%d%d",&limit_,&audit,&nc)!=3)return 1;
        initial=limit_;
        for(int i=0;i<n;++i)
            score[i]=audit ? (s*pc(adj[0][i])+q*pc(adj[1][i]))/k
                   : pc(adj[0][i])+pc(adj[1][i])+2*pc(adj[0][i]&adj[1][i]);
        for(int c=0;c<nc;++c){
            if(scanf("%84s",r)!=1)return 1;
            V m=0;
            for(int i=0;i<n;++i)if(r[i]=='1')m|=V(1)<<i;
            for(V p=m;p;p&=p-1)windows[lo(p)].push_back(m);
        }
        fill(load_,load_+k,1);
        fill(lane,lane+k,0);
        fill(raises_,raises_+k,0);
        int status=0;
        try{branch((V(1)<<n)-1,(U(1)<<k)-1,k);status=limit_<initial;}catch(int){status=-1;}
        printf("%d %lld %.6f",status,visits,seconds());
        if(status==1)for(int i=0;i<n;++i)printf(" %d",answer[i]);
        puts("");fflush(stdout);
    }
}
