#define AS_LIBRARY
#include "bound.cpp"
#include "audit.cpp"
#include <bitset>
using Set=bitset<N>;

struct Packing {
    Graph base, work;
    Audit verify;
    int sign;
    // Ignore any clause with at least one vertex outside this set.
    bool conflict(int lo,int hi,const Set& active){
        for(int i=lo;i<=hi;i++){
            Edge e=base.edges[i];
            work.edges[i].lo=(e.lo>=lo && active[i] && active[e.p] && active[e.q])?e.lo:-1;
        }
        Solver solver(work,sign);
        return solver.reach(lo,hi+1)<hi+1-lo;
    }
    void certify(const Set& chosen,int hi){
        fill(verify.cnt,verify.cnt+verify.n,0);
        for(int t=0;t<verify.n;t++){
            auto [p,q,z]=verify.eq[t];
            if(p<0 || q<0 || !chosen[t] || !chosen[p] || !chosen[q])continue;
            for(int j:{t,p,q})verify.events[j][verify.cnt[j]++]=t;
        }
        assert(verify.length(hi,true)<=hi);
    }
    pair<int,int> run(const Graph& input,Rule r,Row delays1,Row delays2){
        base=input;
        base.make(r);
        sign=r.sign;
        work=base;
        verify.n=base.n;verify.s=sign;
        int outside=0,other=0;
        for(int t=0;t<base.n;t++){
            Edge e=base.edges[t];
            if(e.lo>=0 && (base.y[t]+166-base.y[e.p]-sign*base.y[e.q])%83>=30)
                ++outside;
        }
        for(int i=base.n-1;i>=0;i--){
            int p=i-delays1[i%5], q=i-delays2[i%5];
            verify.eq[i]={p,q,input.y[i]};
            if(p<0 || q<0)continue;
            bool exists=false;
            for(int v=0;v<=29;v++){
                if((v+input.y[p]+sign*input.y[q]+83)%83==input.y[i]){exists=true;break;}
            }
            if(!exists)++other;
        }
        assert(outside==other);
        Set available,spent;
        int charges=0;
        for(int end=0;end<base.n;end++){
            available.set(end);
            int start=max(0,end-47);
            if(!conflict(start,end,available))continue;
            Set core=available;
            for(int j=0;j<start;++j)core.reset(j);
            // Deleting an early vertex is preferred so later windows can reuse it.
            for(int j=start;j<=end;++j){
                if(!core[j])continue;
                core.reset(j);
                if(!conflict(start,end,core))core.set(j);
            }
            assert((core&spent).none() && core.any());
            certify(core,end);
            spent|=core;
            available&=~core;
            ++charges;
        }
        return {charges,outside};
    }
};
int main(int argc,char** argv){
    auto start=chrono::steady_clock::now();
    Packing pk{};
    if(argc>1){
        Graph g{};
        Rule r;
        while(cin>>g.n>>r.sign){
            Row d,e;
            for(int& v:r.a)cin>>v;
            for(int& v:r.b)cin>>v;
            for(int i=0;i<5;i++){d[i]=r.a[i]+1;e[i]=r.b[i]+1;}
            for(int i=0;i<g.n;i++)cin>>g.y[i];
            auto [x,y]=pk.run(g,r,d,e);
            cout<<x<<" "<<y<<"\n";
        }
        return 0;
    }
    Graph gs[9]{};
    for(auto& g:gs){
        cin>>g.n;
        for(int i=0;i<g.n;i++)cin>>g.y[i];
    }
    assert(cin);
    Row d={8,8,8,8,8};
    for(auto a:variants({7,3,7,4,9})){
        if(d[0]==8 && d[1]==8 && d[2]==8 && d[3]==8 && d[4]==8 && a[0]==3)
            d={4,5,8,8,10};
        Row e={6,6,6,6,6};
        for(auto b:variants({4,0,11,8,5})){
            if(e==Row{6,6,6,6,6} && b[0]==0)e={1,5,6,9,12};
            for(auto r:{Rule{a,b,1},Rule{a,b,-1},Rule{b,a,-1}}){
                for(auto& g:gs){
                    auto [x,y]=pk.run(g,r,r.a==a?d:e,r.a==a?e:d);
                    cout<<x<<" "<<y<<" ";
                }
                cout<<"\n";
            }
            next_permutation(e.begin(),e.end());
        }
        next_permutation(d.begin(),d.end());
    }
    cerr<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<" seconds\n";
}
