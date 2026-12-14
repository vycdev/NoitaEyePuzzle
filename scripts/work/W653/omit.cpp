// Maximum clique on compatible sign/device choices. Use a coloring of
// each residual graph to prove an upper bound on the remaining clique.
#include <bitset>
#include <vector>
#include <algorithm>
#include <ctime>
#include <cstdio>
#include <numeric>
using namespace std;
constexpr int N=336;
using B=bitset<N>;
B adj[N];
int n,m,idx[N],choice[N],best[N],lower;
long long visits;
clock_t epoch;
double seconds(){return double(clock()-epoch)/CLOCKS_PER_SEC;}
double cap;
int first(const B& v){
    // Number of bits up to and including the lowest set bit.
    for(int i=0;i<N;i+=64){
        unsigned long long t=((v>>i)&B(~0ull)).to_ullong();
        if(t)return i+__builtin_ctzll(t);
    }
    return N;
}

void search(B todo,int k){
    if((++visits&8191)==0 && seconds()>cap)throw 1;
    if(k>lower){
        lower=k;
        copy(choice,choice+k,best);
    }
    if(int(todo.count())+k<=lower)return;
    int order[N],bounds[N],z=0,c=0;
    B left=todo;
    while(left.any()){
        c++;
        B free=left;
        while(free.any()){
            int u=first(free);
            free.reset(u);
            left.reset(u);
            free&=~adj[u];
            if(k+c>lower){order[z]=u;bounds[z++]=c;}
        }
    }
    while(z>0){
        --z;
        if(k+bounds[z]<=lower)return;
        int u=order[z];
        choice[k]=idx[u];
        search(todo&adj[u],k+1);
        todo.reset(u);
    }
}

int main(){
    while(scanf("%d%lf",&n,&cap)==2){
        B raw[N];
        m=n*4;
        if(m>N)return 1;
        for(int i=0;i<n;++i){
            char row[85];
            if(scanf("%84s",row)!=1)return 1;
            for(int j=0;j<n;++j)if(i!=j){
                for(int d=0;d<4;++d)for(int e=0;e<4;++e){
                    if(d!=e || !((row[j]-48)&(1<<(d/2))))raw[d*n+i].set(e*n+j);
                }
            }
        }
        epoch=clock();
        visits=0;lower=0;
        iota(idx,idx+m,0);
        stable_sort(idx,idx+m,[&](int i,int j){return raw[i].count()>raw[j].count();});
        B all;
        for(int i=0;i<m;++i){
            adj[i].reset();
            all.set(i);
            for(int j=0;j<m;++j)if(raw[idx[i]][idx[j]])adj[i].set(j);
        }
        int complete=1;
        try{search(all,0);}catch(int){complete=0;}
        printf("%d %lld %.6f",complete,visits,seconds());
        for(int i=0;i<lower;++i)printf(" %d",best[i]);
        puts("");fflush(stdout);
    }
}
