// Synthetic tables only. Minimum row count for covering 83 or 82 outputs.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdio>
#include <map>
#include <unordered_map>
#include <vector>
#include <cstdint>
using namespace std;
using Mask=__uint128_t;
constexpr Mask all=(Mask(1)<<83)-1;
constexpr Mask missed=Mask(1)<<83;
using Graph=array<Mask,83>;
int pop(Mask m){return __builtin_popcountll(m)+__builtin_popcountll(m>>64);}
struct Hash {
    size_t operator()(Mask m) const{
        uint64_t a=uint64_t(m)^uint64_t(m>>64)*0x9e3779b97f4a7c15ULL;
        a^=a>>30; a*=0xbf58476d1ce4e5b9ULL;
        a^=a>>27; a*=0x94d049bb133111ebULL;
        return a^(a>>31);
    }
};
struct Best {int full,almost,peak;};
Best solve(const vector<Mask>& rows,int n){
    vector<Mask> future(rows.size()+1);
    for(int i=int(rows.size())-1;i>=0;i--) future[i]=future[i+1]|rows[i];
    assert(future[0]==(Mask(1)<<n)-1);
    unordered_map<Mask,int,Hash> q,r;
    q[0]=0;
    int peak=1;
    for(int i=0;i<int(rows.size());i++){
        r.clear();
        Mask leaving=rows[i]&~future[i+1];
        for(auto kv:q){
            Mask had=kv.first;
            for(int use=0;use<=1;use++){
                Mask now=use ? had|rows[i] : had;
                Mask holes=leaving&~now;
                if(holes && ((holes&(holes-1)) || (had&missed))) continue;
                Mask state=(now&(future[i+1]|missed))|(holes?missed:0);
                int cost=kv.second+use;
                auto it=r.emplace(state,cost);
                if(!it.second && cost<it.first->second) it.first->second=cost;
                if(r.size()>100000) return {-1,-1,100001};
            }
        }
        q.swap(r);
        peak=max(peak,int(q.size()));
    }
    assert(q.count(0));
    return {q.at(0),q.count(missed)?min(q.at(0),q.at(missed)):q.at(0),peak};
}
// Independent recursion works on uncovered constraints: branch on which
// incident row satisfies one of them, optionally skip one constraint.
struct Replay {
    Graph g;
    array<vector<int>,83> options;
    unordered_map<Mask,int,Hash> memo;
    bool capped=false;
    int need(Mask left,bool skip){
        if(!left || capped) return 0;
        Mask id=left|(skip?missed:0);
        auto it=memo.find(id);
        if(it!=memo.end())return it->second;
        if(memo.size()>=100000){capped=true;return 0;}
        int pivot=0,len=100;
        for(int i=0;i<83;i++) if((left>>i)&1){
            if(int(options[i].size())<len){
                len=options[i].size();pivot=i;
                if(len==1)break;
            }
        }
        int best=skip?need(left^(Mask(1)<<pivot),false):100;
        for(int i:options[pivot]) best=min(best,1+need(left&~g[i],skip));
        memo.emplace(id,best);
        return best;
    }
    Best check(const Graph &graph){
        g=graph;
        for(int i=0;i<83;i++)for(int j=0;j<83;j++)
            if((g[i]>>j)&1) options[j].push_back(i);
        int a=need(all,false),b=need(all,true);
        return capped ? Best{-1,-1,100001}:Best{a,b,int(memo.size())};
    }
};
int tiny(){
    int count=0;
    for(int n=1;n<=4;n++)for(int bits=0;bits<(1<<(n*n));bits++){
        vector<Mask> g(n);
        Mask both=0;
        for(int i=0;i<n;i++) both|=(g[i]=(bits>>(n*i))&((1<<n)-1));
        if(pop(both)!=n) continue;
        int a=n,b=n;
        for(int mask=0;mask<1<<n;mask++){
            Mask v=0;
            for(int i=0;i<n;i++)if(mask>>i&1)v|=g[i];
            if(pop(v)==n)a=min(a,pop(mask));
            if(pop(v)>=n-1)b=min(b,pop(mask));
        }
        auto t=solve(g,n);
        assert(a==t.full && b==t.almost);
        count++;
    }
    return count;
}
struct Record {Best main;int replay;int id;};
int main(){
    printf("%d\n",tiny());
    map<Graph,Record> memo;
    for(bool digit:{true,false}) for(int k=0;k<10000;k++){
        array<int,10000> step,undo;
        for(int x=0;x<10000;x++){
            step[x]=(x+k)%10000;
            undo[x]=(x-k+10000)%10000;
            if(digit){
                int y=0,z=0;
                for(int d:{1000,100,10,1}){
                    int a=x/d%10,b=k/d%10;
                    y+=d*((a+b)%10); z+=d*((a-b+10)%10);
                }
                step[x]=y;undo[x]=z;
            }
        }
        Graph g{},check{};
        int pieces=0,last=-1,interior=0;
        for(int x=0;x<6889;x++){
            int y=step[x];
            while(y>=6889)y=step[y];
            g[x/83]|=Mask(1)<<(y/83);
            if(!x || y!=last+1){
                pieces++;
                if(x%83) interior++;
            }
            last=y;
            int z=undo[x];
            while(z>=6889)z=undo[z];
            check[z/83]|=Mask(1)<<(x/83);
        }
        assert(g==check);
        auto it=memo.find(g);
        if(it==memo.end()){
            vector<Mask> rows(g.begin(),g.end());
            auto t=solve(rows,83);
            reverse(rows.begin(),rows.end());
            auto u=solve(rows,83);
            int kind=0;
            if(u.full<0 && t.full>=0){
                Replay replay;
                u=replay.check(g);kind=1;
            }
            if(t.full>=0 && u.full>=0)
                assert(t.full==u.full && t.almost==u.almost);
            else kind=2;
            it=memo.emplace(g,Record{t,kind,int(memo.size())}).first;
        }
        auto r=it->second;
        auto t=r.main;
        if(t.full>=0){
            assert(83<=2*(t.full+interior) && 82<=2*(t.almost+interior));
            assert(t.almost<=t.full && t.full<=t.almost+1);
        }
        printf("%d %d %d %d %d %d %d\n",r.id,t.full,t.almost,t.peak,r.replay,pieces,interior);
        if(k%100==99) fflush(stdout);
    }
}
