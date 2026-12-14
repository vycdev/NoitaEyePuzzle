#pragma once
#include "delay.hpp"
#include <tuple>

// Follow-up 5. Endpoints only. No path, plaintext or shifts output.
namespace span {
using Matrix=std::vector<std::vector<int>>;
using Orders=std::array<std::array<Matrix,9>,9>;
using Costs=std::array<std::array<int,9>,9>;
using Counts=std::array<int,9>;
constexpr int INF=10000;
Data data;
Difference cfg;
Timer timer;

int circular(const Costs &c,bool alt){
    if(alt){
        std::array<int,8> p{1,2,3,4,5,6,7,8};
        int best=INF;
        do{
            int s=c[0][p[0]]+c[p[7]][0];
            for(int i=1;i<8;++i)s+=c[p[i-1]][p[i]];
            best=std::min(best,s);
        }while(std::next_permutation(p.begin(),p.end()));
        return best;
    }
    int d[512][9];
    for(auto &r:d)std::fill_n(r,9,INF);
    for(int j=1;j<9;++j)d[1<<j][j]=c[0][j];
    for(int m=2;m<512;m+=2)for(int j=1;j<9;++j)if(m>>j&1)
        for(int k=1;k<9;++k)if(!(m>>k&1))
            d[m|1<<k][k]=std::min(d[m|1<<k][k],d[m][j]+c[j][k]);
    int best=INF;
    for(int j=1;j<9;++j)best=std::min(best,d[510][j]+c[j][0]);
    return best;
}

// Primary optimization over a subset, last panel and its tail class.
int subset(const Orders &w,const Counts &sizes,int n){
    std::vector<std::vector<int>> d((1<<n)*n);
    for(int i=0;i<n;++i)d[(1<<i)*n+i].assign(sizes[i],0);
    int best=INF;
    for(int m=1;m<(1<<n);++m)for(int i=0;i<n;++i)if(m>>i&1){
        const auto &v=d[m*n+i];
        if(m+1==(1<<n))best=std::min(best,*std::min_element(v.begin(),v.end()));
        for(int j=0;j<n;++j)if(!(m>>j&1)){
            auto &u=d[(m|1<<j)*n+j];
            if(u.empty())u.assign(sizes[j],INF);
            for(int p=0;p<sizes[i];++p)for(int q=0;q<sizes[j];++q)
                u[q]=std::min(u[q],v[p]+w[i][j][p][q]);
        }
    }
    return best;
}

// Replay by enumerating every panel permutation. Skip an order only
// when even the endpoint-independent sum cannot beat the incumbent.
int orders(const Orders &w,const Counts &sizes,int n,int incumbent){
    int best=incumbent;
    std::array<int,9> p{0,1,2,3,4,5,6,7,8};
    Costs low{};
    for(int i=0;i<n;++i)for(int j=0;j<n;++j)if(i!=j){
        low[i][j]=INF;
        for(auto &row:w[i][j])low[i][j]=std::min(low[i][j],*std::min_element(row.begin(),row.end()));
    }
    do{
        int simple=0;
        for(int t=1;t<n;++t)simple+=low[p[t-1]][p[t]];
        if(simple>=best)continue;
        std::vector<int> cost(sizes[p[n-1]],0);
        for(int t=n-2;t>=0;--t){
            int a=p[t],b=p[t+1];
            std::vector<int> x(sizes[a],INF);
            for(int i=0;i<sizes[a];++i)for(int j=0;j<sizes[b];++j)
                x[i]=std::min(x[i],w[a][b][i][j]+cost[j]);
            cost.swap(x);
        }
        best=std::min(best,*std::min_element(cost.begin(),cost.end()));
    }while(std::next_permutation(p.begin(),p.begin()+n));
    return best;
}

struct Group {
    std::vector<Panel> paths;
};
using Bank=std::array<std::vector<Group>,9>;

bool compatible(const Panel &a,const Panel &b,int d,int n,int s,bool alt) {
    if(!alt){
        Bits salt=bit(82)-1;
        for(int j=n-1;j>=0;--j){
            int diff=int(a[j+d])-b[j];
            if(diff<0)diff+=82;
            salt&=cfg.delta[diff].set[s];
            if(!salt)return false;
        }
        return true;
    }
    Bits seen=0;
    for(int t=0;t<n;++t){
        int diff=int(a[t+d])-b[t];
        if(diff<0)diff+=82;
        seen|=cfg.points[diff].set[s];
        if(t%12==11&&!gaps::gap(seen,cfg.form[s]))return false;
    }
    return gaps::gap(seen,cfg.form[s]);
}

// Direct existential check of pair feasibility via the forward column
// images. The first panel's salt is zero by gauge choice on this edge.
// For one letter code c in A, k = a-c. Test b-k-offset against A.
struct Columns {
    Bits K[82]{};
    Columns(const std::vector<int> &code){
        for(int k=0;k<82;++k)for(int c:code)K[(c+k)%82]|=bit(k);
    }
    bool fits(const Panel &a,const Panel &b,int d,int n) const {
        for(int salt=0;salt<82;++salt){
            int t=0;
            while(t<n&&(K[a[t+d]]&K[(b[t]+82-salt)%82]))++t;
            if(t==n)return true;
        }
        return false;
    }
};

// For an earlier tail class all traces behave identically at every
// admissible gap. For a later class keep every possible incoming trace.
int edge(const Group &earlier,const Group &later,int i,int j,int lo,int s,
         bool alt,const Columns &check){
    const Panel &a=earlier.paths.front();
    for(int d=lo;d<=data.lens[i]-3;++d){
        int n=std::min(data.lens[i]-3-d,data.lens[j]-3);
        for(const Panel &b:later.paths){
            timer.step();
            if(compatible(a,b,d,n,s,alt)){
                assert(check.fits(a,b,d,n));
                return d;
            }
        }
    }
    std::abort();
}

template<class Select> std::pair<int,int> refine(int cell,int s,const Costs &lower,bool alt,Select select){
    Table q,b;data.tables(cell/2,q,b);
    int f=1+2*(cell%2);
    Bank bank;
    Counts sizes{};
    for(int i=0;i<9;++i){
        int start=137;
        for(int j=0;j<9;++j)if(i!=j)start=std::min(start,lower[i][j]);
        // Use a finer, independent tail partition in the replay.
        if(alt)start=std::max(0,start-7);
        std::map<Panel,int> index;
        for(int u=0;u<164;++u){
            Panel path{};
            int r=u%82;
            for(int c=3;c<data.lens[i];++c){
                int y=data.paths[f][i][c];
                int z=alt?std::find(q[r].begin(),q[r].end(),y)-q[r].begin():b[r][y];
                path[c-3]=z;
                r=u<82?y:z;
            }
            Panel sig=path;
            std::fill_n(sig.begin(),start,0);
            auto it=index.emplace(sig,index.size());
            if(it.second)bank[i].emplace_back();
            auto &tr=bank[i][it.first->second].paths;
            if(std::find(tr.begin(),tr.end(),path)==tr.end())tr.push_back(path);
        }
        sizes[i]=bank[i].size();
    }
    Columns check(cfg.form[s].C);
    Orders w;
    int increment=0;
    std::pair<int,int> result;
    for(int pass=0;pass<2;++pass){
        for(int i=0;i<9;++i)for(int j=0;j<9;++j)if(i!=j){
            int lo=lower[i][j];
            if(pass){
                for(int l=0;l<9;++l)if(l!=i&&l!=j)
                    lo=std::max(lo,data.lens[i]-3-lower[j][l]);
                if(lo==lower[i][j])continue;
                increment++;
            }
            auto &m=w[i][j];
            m.assign(sizes[i],std::vector<int>(sizes[j]));
            for(int p=0;p<sizes[i];++p)for(int t=0;t<sizes[j];++t)
                m[p][t]=edge(bank[i][p],bank[j][t],i,j,lo,s,alt,check);
        }
        int v=pass&&!increment?result.first:select(w,sizes,bank,pass);
        if(pass)result.second=v;
        else result.first=v;
    }
    return result;
}

}
