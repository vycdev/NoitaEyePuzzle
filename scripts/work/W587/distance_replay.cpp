// Independent replay of equality-pattern distances. Group the wire by rank
// first. Evaluate the union of groups touched by each source class, then
// solve the surviving dense square problems by row insertion.
#include <algorithm>
#include <cassert>
#include <vector>
#include <array>
#include <cstdint>
using B=unsigned char;

static int dense(const B *x,const B *y,int width){
    int r[256]={},c[256]={},rows=0,cols=0;
    int a[84][84]={};
    for(int j=0;j<width;++j){
        if(!r[x[j]])r[x[j]]=++rows;
        if(!c[y[j]])c[y[j]]=++cols;
        --a[r[x[j]]][c[y[j]]];
    }
    int dim=std::max(rows,cols);
    int u[84]={},v[84]={},p[84]={},way[84]={};
    for(int i=1;i<=rows;++i){
        p[0]=i;
        int j=0;
        bool seen[84]={};
        int dist[84];
        std::fill_n(dist,84,10000);
        do{
            seen[j]=true;
            int k=p[j],change=10000,l=0;
            for(int t=1;t<=dim;++t)if(!seen[t]){
                int cost=a[k][t]-u[k]-v[t];
                if(cost<dist[t]){dist[t]=cost;way[t]=j;}
                if(dist[t]<change){change=dist[t];l=t;}
            }
            for(int t=0;t<=dim;++t){
                if(seen[t]){u[p[t]]+=change;v[t]-=change;}
                else dist[t]-=change;
            }
            j=l;
        }while(p[j]);
        while(j){
            int k=way[j];p[j]=p[k];j=k;
        }
    }
    int total=0;
    for(int j=1;j<=dim;++j)total-=a[p[j]][j];
    assert(total==v[0]);
    return total;
}

extern "C" uint64_t replay_cost(const B *x,int n,const B *y,int m,int run,int *targets,int *result){
    std::vector<std::vector<int>> groups;
    for(int v=0;v<83;++v){
        std::vector<int> g;
        for(int j=0;j<m;++j)if(y[j]==v)g.push_back(j);
        if(!g.empty())groups.push_back(g);
    }
    uint64_t solved=0;
    for(int s=0;s<=n-m;++s){
        B best[256]={};
        int col=0,row=0;
        for(const auto& g:groups){
            int h=1;
            for(int k=0;k<int(g.size());++k){
                B a=x[s+g[k]];
                int b=1;
                for(int l=0;l<k;++l)b+=a==x[s+g[l]];
                if(best[a]<b){
                    row+=b-best[a];best[a]=b;
                }
                h=std::max(h,b);
            }
            col+=h;
        }
        int loss[]={m+1,m-row,m-col};
        if(std::max(loss[1],loss[2])<=targets[0]){
            loss[0]=m-dense(x+s,y,m);
            ++solved;
        }
        for(int k=0;k<3;++k){
            assert(loss[k]>=targets[k]);
            if(loss[k]==targets[k] && result[3*k]++==0){
                result[3*k+1]=run;
                result[3*k+2]=s;
            }
        }
    }
    return solved;
}
