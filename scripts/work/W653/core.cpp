// Enumerate possible minimal obstructions by cardinality. Two solvers:
// ordinary 4-way recursion and a split into two induced bipartite graphs.
#include <cstdio>
#include <ctime>
#include <cstdint>
#include <algorithm>
using U=uint64_t;
U g[2][63],used[4];
int n;
inline int pc(U x){return __builtin_popcountll(x);}
inline int id(U x){return __builtin_ctzll(x);}
bool color(U m){
    if(!m)return true;
    int v=id(m);
    for(int i=0;i<4;i++){
        if(g[i/2][v]&used[i])continue;
        used[i]|=m&-m;
        bool ok=color(m&(m-1));
        used[i]^=m&-m;
        if(ok)return true;
    }
    return false;
}
bool bip(U m,U *a){
    U side[2]={},todo=m;
    while(todo){
        U fringe=todo&-todo;
        int t=0;
        while(fringe){
            side[t]|=fringe;
            todo&=~fringe;
            U neighbors=0;
            for(U r=fringe;r;r&=r-1)neighbors|=a[id(r)];
            if(neighbors&side[t])return false;
            fringe=neighbors&todo;
            t^=1;
        }
    }
    return true;
}
bool split(U m){
    for(U sub=m;sub;sub=(sub-1)&m)
        if(bip(sub,g[0])&&bip(m^sub,g[1]))return true;
    return bip(m,g[1]);
}
int mode;
long long checked,fail;
clock_t epoch;
double seconds(){return double(clock()-epoch)/CLOCKS_PER_SEC;}
inline bool needed(U m,int i){
    return pc(m&(g[0][i]|g[1][i]))>=4 && pc(m&g[0][i])>=2 && pc(m&g[1][i])>=2;
}
long long visits;
void enumerate(U m,U pool,int left){
    if((++visits&1048575)==0 && seconds()>599)throw 1;
    if(!left){
        for(U r=m;r;r&=r-1)if(!needed(m,id(r)))return;
        ++checked;
        if(!(mode?split(m):color(m))){
            if(++fail<=10)printf("w %llu\n",(unsigned long long)m);
        }
        return;
    }
    while(pc(pool)>=left){
        U b=pool&-pool;
        if(needed(m|pool,id(pool)))enumerate(m|b,pool^b,left-1);
        pool^=b;
    }
}
int main(){
    if(scanf("%d%d",&mode,&n)!=2||n>63)return 1;
    for(int i=0;i<n;++i){
        char row[64];
        if(scanf("%63s",row)!=1)return 1;
        for(int j=0;j<n;++j)
            for(int t=0;t<2;++t)if((row[j]-48)&(1<<t))g[t][i]|=1ull<<j;
    }
    for(int k=5;k<=9;k++){
        epoch=clock();
        checked=visits=fail=0;
        try{enumerate(0,(U(1)<<n)-1,k);}catch(int){puts("cap");break;}
        printf("%d %lld %lld %lld %.6f\n",k,visits,checked,fail,seconds());
        fflush(stdout);
        if(fail)break;
    }
}
