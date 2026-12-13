#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <ctime>
#include <vector>
#include <numeric>
using namespace std;
using Mask=unsigned __int128;
Mask bit(int i){return Mask(1)<<i;}
int low(Mask m){return (unsigned long long)m?__builtin_ctzll(m):64+__builtin_ctzll(m>>64);}
int pop(Mask m){return __builtin_popcountll(m)+__builtin_popcountll(m>>64);}
struct Gap{int count,base;Mask pool;};
struct Option{
    int loss,used;
    Mask hits;
    vector<Gap> gaps;
};
struct View{Mask must,may;int cost;};
using Vec=vector<int>;
using Lists=vector<Vec>;
struct Problem{
    int n,target,budget,route;
    vector<Option> options;
    Vec rank,price,order;
    Mask universe;
    long long nodes=0;
    clock_t start=clock();
    bool cap=false;
    Mask answer=0;
    int failures[10]{};
    bool fail(int k){failures[k]++;return false;}
    int value(Mask m){
        int cost=0;
        for(;m;m&=m-1)cost+=price[low(m)];
        return cost;
    }
    void construct(Mask mask,int loss){
        Option o{loss,pop(mask),mask,{}};
        int prev=-1,want=0;
        for(;mask;mask&=mask-1){
            int i=low(mask);
            if(rank[i]>=80)continue;
            int k=(4+rank[i]%4-want)%4;
            if(k){
                Mask pool=bit(i)-bit(prev+1);
                int base=0,num=0;
                for(int r:order)if(bit(r)&pool){base+=price[r];if(++num==k)break;}
                assert(num==k);
                o.gaps.push_back({k,base,pool});
                o.used+=k;
            }
            prev=i;want=(1+rank[i])%4;
        }
        options.push_back(o);
    }
    // Compute a superset of possible uses and a subset of mandatory uses.
    View inspect(const Option& o,Mask block,int slack){
        View z{o.hits,o.hits,o.loss};
        if(block&o.hits)return {0,0,budget+1};
        for(auto g:o.gaps){
            Mask pool=g.pool&~block;
            int sum=0,num=0,last=0;
            Mask prefix=0;
            for(int r:order)if(pool&bit(r)){
                if(num<g.count){
                    prefix|=bit(r);last=price[r];sum+=last;
                }else if(price[r]-last>slack)break;
                z.may|=bit(r);num++;
            }
            if(num<g.count)return {0,0,budget+1};
            if(num==g.count)z.must|=prefix;
            z.cost+=sum-g.base;
        }
        return z;
    }
    bool schedule(Mask hits){
        // EDF over current retained cells. Check all jobs have separate fillers.
        int last[20]={},phase[20]={};
        Mask used=hits;
        for(;hits;hits&=hits-1){
            int i=low(hits),r=rank[i],x=r/4;
            if(r>=80)continue;
            int k=(4+r-phase[x])%4;
            Mask pool=(bit(i)-bit(last[x]))&~used;
            if(pop(pool)<k)return false;
            while(k--){used|=pool&-pool;pool&=pool-1;}
            last[x]=i+1;phase[x]=(1+r)%4;
        }
        return true;
    }
    bool dfs(Lists groups){
        if(++nodes>5000000 || (nodes%128==0&&double(clock()-start)/CLOCKS_PER_SEC>=180)){cap=true;return false;}
        int m=groups.size();
        vector<View> views(options.size());
        vector<Mask> forced(m,0),possible(m,universe);
        Vec minima(m);
        int unused=0;
        while(true){
            bool changed=false;
            int base=accumulate(minima.begin(),minima.end(),unused);
            if(base>budget)return fail(0);
            Mask occupied=0,all=0,doubleUse=0;
            for(int j=0;j<m;j++){
                if(occupied&forced[j])return fail(1);
                occupied|=forced[j];
                doubleUse|=all&possible[j];all|=possible[j];
            }
            int lost=value(universe^all);
            if(lost!=unused){changed=true;unused=lost;}
            int maxhits=0,minhits=0,maxuses=0,minuses=0;
            for(int j=0;j<m;j++){
                Mask blocked=occupied&~forced[j];
                Mask only=possible[j]&~doubleUse;
                int capCost=budget-base+minima[j];
                Mask can=0,must=universe;
                int best=budget+1,lo=999,hi=0,umin=999,umax=0;
                auto &g=groups[j];
                int live=0;
                for(int id:g){
                    auto &o=options[id];
                    if(o.loss>capCost)continue;
                    View v=inspect(o,blocked,capCost-o.loss);
                    if(v.cost>capCost || (forced[j]&~v.may))continue;
                    int extra=value(only&~v.may);
                    if(v.cost+extra>capCost)continue;
                    g[live++]=id;views[id]=v;
                    can|=v.may;must&=v.must;
                    best=min(best,v.cost);
                    lo=min(lo,pop(o.hits));hi=max(hi,pop(o.hits));
                    umin=min(umin,o.used);umax=max(umax,o.used);
                }
                if(!live)return fail(2);
                if(live<int(g.size())){g.resize(live);changed=true;}
                maxhits+=hi;minhits+=lo;maxuses+=umax;minuses+=umin;
                // Update only after computing all "only" masks from the
                // previous union. Other groups still use their old masks.
                if(best!=minima[j]||can!=possible[j]||(must&~forced[j])){
                    minima[j]=best;possible[j]=can;forced[j]|=must;changed=true;
                }
            }
            if(maxhits<target||minhits>target||minuses>n)return fail(3);
            int unavoidable=0;
            for(int k=0;k<n-maxuses;k++)unavoidable+=price[order[k]];
            if(base-unused+unavoidable>budget)return fail(4);
            if(!changed)break;
        }
        Mask hits=0;
        int split=-1;
        for(int j=0;j<m;j++){
            auto &g=groups[j];
            if(g.size()==1)hits|=options[g[0]].hits;
            else if(split<0||g.size()<groups[split].size()||
                    (route&&g.size()==groups[split].size()))split=j;
        }
        if(!schedule(hits))return fail(5);
        if(split<0){
            assert(pop(hits)==target);answer=hits;return true;
        }
        auto ids=groups[split];
        if(route)reverse(ids.begin(),ids.end());
        for(int i:ids){
            groups[split]={i};
            if(dfs(groups))return true;
            if(cap)return false;
        }
        return false;
    }
    void run(){
        int m;cin>>target>>budget>>route>>m;
        rank.resize(n);price.resize(n);order.resize(n);
        for(int &r:rank)cin>>r;
        for(int &w:price)cin>>w;
        iota(order.begin(),order.end(),0);
        sort(order.begin(),order.end(),[&](int i,int j){return price[i]<price[j];});
        universe=bit(n)-1;
        Lists groups(m);
        for(auto &g:groups){
            int l;cin>>l;
            while(l--){
                int loss;string s;cin>>loss>>s;
                Mask a=0;
                for(char c:s)a=2*a+(c-'0');
                g.push_back(options.size());construct(a,loss);
            }
        }
        bool ok=dfs(groups);
        cout<<(cap?-1:int(ok))<<" "<<nodes<<" ";
        for(int i=0;i<n;i++)cout<<int((answer>>i)&1);
        for(int x:failures)cout<<" "<<x;
        cout<<" "<<double(clock()-start)/CLOCKS_PER_SEC<<endl;
    }
};
int main(){
    int n;
    while(cin>>n){Problem p;p.n=n;p.run();}
}
