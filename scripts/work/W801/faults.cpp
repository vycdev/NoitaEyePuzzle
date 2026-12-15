// Integral lower bound on per-print exceptions under arbitrary grouping.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using U=__uint128_t;
constexpr U one=1;
int low(U m){return uint64_t(m)?__builtin_ctzll(uint64_t(m)):64+__builtin_ctzll(uint64_t(m>>64));}
using Row=vector<int>;
using Matrix=vector<Row>;
struct Occ { U above,seen; int p,t; };
struct Inequality {U g;int c;};
struct Prices {Row w;int L,bound;};
struct Check {
    int n,m,h,prior,limit;
    Matrix z,pos;
    vector<vector<Occ>> events;
    vector<Matrix> prev;
    Row upper,targets;
    vector<Inequality> constraints;
    vector<Row> which;
    vector<Prices> proof;
    vector<U> allowed;
    int nodes=0;
    Check(int N,int M,int T,int pre,int u):n(N),m(M),h(T),prior(pre),limit(u),z(m),pos(h,Row(n)),
        events(n),prev(m),upper(n),which(n),allowed(n){
        int na;cin>>na;targets.resize(na);
        for(int& x:targets)cin>>x;
        for(auto& q:pos)for(int& x:q)cin>>x;
        for(int p=0;p<m;p++){
            int len;cin>>len;
            z[p].resize(len);
            Row last(n,-1);
            U used=0;
            for(int t=0;t<len;t++){
                int y;cin>>y;
                z[p][t]=y;
                U before=0;
                for(int x=0;x<n;x++)if(pos[t][x]<pos[t][y])before|=one<<x;
                events[y].push_back({before,used,p,t});
                prev[p].push_back(last);
                last[y]=t;used|=one<<y;
            }
        }
        for(int y=0;y<n;y++)upper[y]=min(limit,int(events[y].size()+1)/2);
        for(size_t a=0;a<targets.size();a++)proof.push_back({Row(n),0,0});
        assert(cin && n<=82);
    }
    int cost(int y,U g){
        int c=0;
        for(auto e:events[y]){
            U high=g&e.above;
            if(!high)continue;
            if(high&(high-1)){c++;continue;}
            if(prior && !(e.seen&g))continue;
            const auto& last=prev[e.p][e.t];
            int t=last[low(high)];
            if(t<0){c++;continue;}
            for(U v=g^high;v;v&=v-1)if(last[low(v)]>t){c++;break;}
        }
        return c;
    }
    int projected(int y,U g){
        // Independently find previous projected print by walking back.
        int c=0;
        for(auto e:events[y]){
            const Row& row=z[e.p];
            int i=e.t-1;
            while(i>=0 && !(g>>row[i]&1))--i;
            int better=0;
            const Row& q=pos[e.t];
            for(U v=g;v;v&=v-1){
                int x=low(v);
                if(i>=0 && row[i]==x)continue;
                better+=(q[x]<q[y]);
            }
            c+=better>(i<0 && prior?1:0);
        }
        return c;
    }
    template<bool check>
    void enumerate(U g,U options){
        while(options){
            U bit=options&(-options);
            options^=bit;
            int y=low(bit);
            U group=g|bit;
            if(++nodes>2000000)throw 1;
            int sum=0;
            bool live=true;
            for(U u=group;u;u&=u-1){
                int v=low(u);
                int c=check?projected(v,group):cost(v,group);
                if(c>=upper[v]){live=false;break;}
                sum+=c;
            }
            if(!live)continue;
            if constexpr(check){
                for(auto& pr:proof){
                    int w=0;
                    for(U u=group;u;u&=u-1)w+=pr.w[low(u)];
                    assert(w<=sum+pr.L);
                }
            }else{
                for(U u=group;u;u&=u-1)which[low(u)].push_back(constraints.size());
                constraints.push_back({group,sum});
            }
            enumerate<check>(group,options&allowed[y]);
        }
    }
    template<bool check>
    void start(){
        nodes=0;
        U live=0;
        fill(allowed.begin(),allowed.end(),0);
        for(int x=0;x<n;x++)if(upper[x]){
            live|=one<<x;
            for(int y=0;y<n;y++)if(x!=y && upper[y]){
                U g=(one<<x)|(one<<y);
                if((check?projected(x,g):cost(x,g))<upper[x] &&
                   (check?projected(y,g):cost(y,g))<upper[y])allowed[x]|=one<<y;
            }
        }
        if constexpr(check){
            // Opposite least/greatest direction at the root.
            for(int x=n-1;x>=0;x--)if(live>>x&1){
                live^=one<<x;
                for(auto& pr:proof)assert(pr.w[x]<=pr.L);
                enumerate<true>(one<<x,live&allowed[x]);
            }
        }else enumerate<false>(0,live);
    }
    void optimize(){
        Row order(n);
        iota(order.begin(),order.end(),0);
        for(int variant=0;variant<2;variant++){
            stable_sort(order.begin(),order.end(),[&](int a,int b){
                if(variant)return which[a].size()<which[b].size();
                return events[a].size()>events[b].size();
            });
            for(int L=1;L<=limit;L++){
                Row room;
                room.reserve(constraints.size());
                for(auto e:constraints)room.push_back(e.c+L);
                Row w(n);
                int total=0;
                for(int v:order){
                    int a=min(upper[v],L);
                    for(int j:which[v])a=min(a,room[j]);
                    for(int j:which[v])room[j]-=a;
                    total+=a;w[v]=a;
                }
                for(size_t j=0;j<proof.size();j++)if(total-targets[j]*L>proof[j].bound)
                    proof[j]={w,L,total-targets[j]*L};
            }
        }
    }
    void run(){
        try{
            start<false>();
            int visited=nodes;
            optimize();
            for(int x=0;x<n;x++){
                upper[x]=0;
                for(auto& pr:proof)upper[x]=max(upper[x],pr.w[x]);
            }
            start<true>();
            cout<<"OK "<<visited<<" "<<constraints.size()<<" "<<nodes;
            for(auto& pr:proof){
                cout<<" "<<pr.L<<" "<<pr.bound<<" ";
                for(int w:pr.w)cout<<w;
            }
            cout<<endl;
        }catch(int){cout<<"CAP"<<endl;}
    }
};
int main(){
    int n,m,h,prior,limit;
    while(cin>>n>>m>>h>>prior>>limit)Check(n,m,h,prior,limit).run();
}
