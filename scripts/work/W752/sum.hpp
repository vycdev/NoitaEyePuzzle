#pragma once
#include "forward.hpp"
#include <climits>
namespace sum752 {
using namespace joint;
constexpr int N=2*B;

// The active vertices are previous slots (including reset) and negated
// current slots. Store one orientation per unordered pair, reusing W745
// cell numbers for cross edges so domain updates wake the trie queue.
struct Add : Solver {
    Wire vertices;
    vector<pair<int,int>> ends;
    vector<Wire> label;
    long long sums=0, tightened=0, conflicts=0;
    int byPair=0, byGraph=0;
    int mod;
    Add(const Problem& g,int l,int h,double end,int n=200000):
        Solver(g,l,h,end,n),ends(pairs),label(N),mod(side+1){
        bool active[N]={};
        for(int k=0;k<pairs;k++)if(!watch[k].empty())
            active[k/B]=active[B+k%B]=true;
        for(int i=0;i<N;i++)if(active[i]){
            vertices.push_back(i); label[i].resize(N);
        }
        for(int i:vertices)for(int j:vertices)if(i<j){
            int k;
            if(i<B && j>=B){
                k=i*B+j-B; ends[k]={i,j};
            }else{
                k=ends.size(); ends.push_back({i,j});
            }
            label[i][j]=label[j][i]=k;
        }
        watch.resize(ends.size());
        domain.resize(ends.size(),all);
    }
    Wide neg(Wide x)const{
        Wide r=(Wide(__builtin_bitreverse64(Word(x)))<<64)|__builtin_bitreverse64(Word(x>>64));
        return ((r>>(127-mod))&all)|(x&1);
    }
    Wide diff(int i,int j)const{
        Wide d=domain[label[i][j]];
        return i<j?d:neg(d);
    }
    Wide plus(Wide a,Wide b){
        sums++;
        if(bitcount(a)>bitcount(b))swap(a,b);
        Wide c=0;
        for(;a && c!=all;a&=a-1){
            int n=lowbit(a);
            c|=((b<<n)&all)|(b>>(mod-n));
        }
        return c;
    }
    #include "fastsum.hpp"
    // X_i-X_j plus X_j-X_k gives a superset for X_i-X_k.
    bool extend(int i,int j,int k,Wide d){
        Wide e=diff(j,k);
        // Any target has a representation by pigeonhole if the two
        // summand sets have total cardinality greater than the modulus.
        if(e==all || bitcount(d)+bitcount(e)>mod)return true;
        int idx=label[i][k];
        Wide s=fast?covered(d,e,diff(i,k)):plus(d,e);
        Wide next=domain[idx]&(i<k?s:neg(s));
        if(!next)return false;
        if(next!=domain[idx]){
            restrictTo(idx,next);
            tightened++;
        }
        return true;
    }
    // 'start' is the trail mark just BEFORE the new restrictions.
    bool close(size_t start=0){
        if(fast)return closure(start);
        do {
            if(!Solver::propagate()){byPair++;return false;}
            while(start<trail.size()){
                int code=trail[start++].code;
                if(code>=0)continue;
                int key=-1-code;
                auto [i,j]=ends[key];
                Wide d=domain[key],r=neg(d);
                for(int k:vertices)if(k!=i && k!=j){
                    if(!extend(i,j,k,d) || !extend(j,i,k,r)){
                        byGraph++;return false;
                    }
                }
            }
        }while(!queue.empty());
        return true;
    }
    // Construct a path through supported states. Each component of
    // the forest has a common offset. A closing edge must take the
    // existing difference. If it cannot, one edge of this cycle can
    // be split. A proposed path never proves a negative.
    Cut propose(){
        checks++;
        int component[N],val[N]={};
        iota(component,component+N,0);
        vector<vector<pair<int,int>>> adj(N);
        auto root=states[0][states[0].size()/2];
        path[0]=(root.l+root.h)/2;
        int key=-1,small=10000;
        auto inspect=[&](int k){
            int n=bitcount(domain[k]);
            if(n>1 && n<small){key=k;small=n;}
        };
        for(int v:q.edges){
            int p=q.parent[v],t=path[p],i=last[p];
            int b=last[v]=q.a.rank(q.x[v],t),j=B+b,k=i*B+b;
            Wide opt=domain[k]&choices(v,t,b);
            assert(opt);
            int d=(val[i]+mod-val[j])%mod;
            if(component[i]!=component[j]){
                d=middle(opt);
                int shift=(val[i]-val[j]-d+2*mod)%mod,old=component[j];
                for(int r:vertices)if(component[r]==old){
                    val[r]=(val[r]+shift)%mod;
                    component[r]=component[i];
                }
                adj[i].push_back({j,k});adj[j].push_back({i,k});
            }else if(!(opt>>d&1)){
                conflicts++;
                inspect(k);
                auto walk=[&](auto&& self,int a,int from)->bool{
                    if(a==j)return true;
                    for(auto [to,k]:adj[a])if(to!=from && self(self,to,a)){
                        inspect(k);return true;
                    }
                    return false;
                };
                assert(walk(walk,i,-1) && key>=0);
                if(small<=2)break;
                d=middle(opt);
            }
            path[v]=t+d;
        }
        if(key<0)return {-1,0};
        Wide part=0,m=domain[key];
        for(int i=0;i<small/2;i++){part|=m&-m;m&=m-1;}
        assert(part && m);
        return {key,part};
    }
    #include "timecut.hpp"
    #include "readers.hpp"
    Result runChecked(){
        if(!timeFirst || limit<=512)return decide();
        int cap=limit;
        limit=512;
        auto ans=decide();
        if(ans!=capped)return ans;
        // Restore the initial, still unpropagated problem.
        rollback(0);
        for(int v:q.edges)enqueue(v);
        proof.clear();abandoned=splits;depth=0;limit=cap;timeFirst=false;
        return decide();
    }
    Result decide(size_t start=0){
        if(cpu()>=deadline)return timeout;
        if(!close(start)){
            proof.push_back({-1,0});
            return impossible;
        }
        Cut c=propose();
        if(c.key<0)return exists;
        if(splits>=limit)return capped;
        if(timeFirst && depth<timeDepth)c=fast?readerCut(c):timeline(c);
        proof.push_back(c); splits++;
        auto mark=trail.size();
        depth++;peak=max(peak,depth);
        for(bool first:{true,false}){
            branch(c,first);
            Result r=decide(mark);
            if(r!=impossible)return r;
            rollback(mark);
        }
        depth--;
        return impossible;
    }
};

// Independently assign graph potentials by BFS, traversing every
// occurrence, including parallel edges. Only return the cycle rank.
int potentials(const Problem& q,const Wire& path){
    vector<vector<pair<int,int>>> graph(N);
    Wire last(q.N);
    int m=q.a.K+1;
    for(int v:q.edges){
        int p=q.parent[v],a=last[p],b=B+(last[v]=q.a.rank(q.x[v],path[p]));
        int d=path[v]-path[p];
        assert(d>=0 && d<m);
        graph[a].push_back({b,m-d});
        graph[b].push_back({a,d});
    }
    Wire x(N,-1);
    int rank=q.edges.size();
    for(int i=0;i<N;i++)if(x[i]<0 && !graph[i].empty()){
        x[i]=0;Wire todo{i};
        for(size_t s=0;s<todo.size();s++){
            int u=todo[s];
            for(auto [v,d]:graph[u]){
                int t=(x[u]+d)%m;
                if(x[v]<0){x[v]=t;todo.push_back(v);rank--;}
                assert(x[v]==t);
            }
        }
    }
    return rank;
}
}
