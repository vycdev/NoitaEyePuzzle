#include "core.hpp"

// All finite suffixes. At a node only membership matters. A uses last-use
// distance. B builds a separate sorted index of first-use coordinates.
constexpr int L=32;
struct Edge { int first=0,next=0,id=0; };
struct Index {
    vector<Edge> nodes;
    using Sig=array<U,L>;
    vector<Sig> rows;
    Index(const Text &book,int n):nodes(1){
        nodes.reserve(1+n*book.size());
        for(int i=0;i<int(book.size());++i){
            int v=0,last[30]={};
            for(int t=1;t<=n && i+t<=int(book.size());++t) {
                int &u=last[book[i+t-1]],g=u?t-u:0;
                u=t;
                int a=nodes[v].first;
                while(a && nodes[a].id!=g)a=nodes[a].next;
                if(!a) {
                    a=nodes.size();
                    nodes.push_back({0,nodes[v].first,g});
                    nodes[v].first=a;
                }
                v=a;
            }
        }
        for(int i=0;i<int(book.size());++i){
            Sig s{};
            for(int j=i;j<min(i+n,int(book.size()));++j){
                int f=find(book.begin()+i,book.begin()+j,book[j])-book.begin()-i;
                s[j-i]=f+1;
            }
            rows.push_back(s);
        }
        sort(rows.begin(),rows.end());
        rows.erase(unique(rows.begin(),rows.end()),rows.end());
    }
    int advance(int v,int code)const{
        int u=nodes[v].first;
        while(u && nodes[u].id!=code)u=nodes[u].next;
        return u;
    }
    pair<int,int> filter(int lo,int hi,int t,int wanted)const{
        auto a=rows.begin();
        auto l=lower_bound(a+lo,a+hi,wanted,[t](const Sig &r,int x){return r[t]<x;});
        auto h=upper_bound(l,a+hi,wanted,[t](int x,const Sig &r){return x<r[t];});
        return {l-a,h-a};
    }
};
struct Score {
    I mass[2][L+1]={};
    I dead=0;
    int best[2]={};
    uint64_t hash=0;
    void put(int t,int n,int r,I s,bool strict){
        mass[0][t]+=n;
        best[0]=max(best[0],t);
        if(strict){mass[1][t]+=n;best[1]=max(best[1],t);}
        hash=hash*1999999973u+(((uint64_t(s)*83+r)*33+t)*34+n)*2+strict;
    }
    void compare(const Score &other,int n)const{
        for(int j:{0,1})for(int i=0;i<=n;++i)assert(mass[j][i]==other.mass[j][i]);
        assert(dead==other.dead && hash==other.hash);
    }
};
struct Across {
    const Index &idx;
    const Model &m;
    const Text &wire;
    int n;
    Budget &budget;
    int last[83]={},bits[83]={};
    Score stats{};
    struct Skip {int node,r;unsigned mask;};
    void walk(Deck d,I state,int t,const Skip *skips,int count,bool strict) {
        int r=t==n?0:int(find(d.begin(),d.end(),wire[t])-d.begin());
        stats.put(t,count,r,state,strict);
        if(t==n)return;
        if(!r){++stats.dead;return;}
        Skip next[L+1];
        int old=last[r],u=0;
        for(int k=0;k<count;++k){
            auto a=skips[k];
            if(!old && !a.r)next[u++]={a.node,r,1u<<t};
            if(a.r==r)a.mask|=1u<<t;
            else{
                int gap=old?t+1-old-__builtin_popcount(a.mask>>old):0;
                a.node=idx.advance(a.node,gap);
                if(!a.node)continue;
            }
            next[u++]=a;
        }
        if(!u){++stats.dead;return;}
        last[r]=t+1;
        for(int e:{0,1}){
            budget.visit();
            if(!old)bits[r]=e;
            auto copy=d;
            auto s=state;
            m.move(copy,s,r,e);
            walk(copy,s,t+1,next,u,strict && bits[r]==e);
        }
        last[r]=old;
    }
    void run(){
        Skip initial{};
        walk(m.deck,m.seed,0,&initial,1,true);
    }
};
struct Back {
    const Index &idx;
    const Model &m;
    const Text &wire;
    const vector<I> &jumps;
    int n;
    Budget &budget;
    Score stats{};
    // Each option keeps the number of characters taken and the compressed
    // first position of each rank. No space masks or gap arithmetic here.
    struct Range {int i,j,sep,t; array<U,83> found;};
    int chosen[83]={};
    void walk(Inverse d,int t,const Range *options,int count,bool strict){
        int r=t==n?0:d.pos[wire[t]];
        stats.put(t,count,r,jumps[d.spent],strict);
        if(t==n)return;
        if(!r){++stats.dead;return;}
        Range next[L+1];
        int h=0;
        for(int u=0;u<count;++u){
            const auto &a=options[u];
            if(!a.sep && !a.found[r]){
                next[h]=a;
                next[h++].sep=r;
            }
            if(r==a.sep)next[h++]=a;
            else {
                int first=a.found[r]?a.found[r]:a.t+1;
                auto [i,j]=idx.filter(a.i,a.j,a.t,first);
                if(i==j)continue;
                next[h]={i,j,a.sep,a.t+1,a.found};
                next[h++].found[r]=first;
            }
        }
        if(!h){++stats.dead;return;}
        int old=chosen[r];
        for(int e:{0,1}){
            budget.visit();
            chosen[r]=old?old:1+e;
            Inverse q=d;
            q.step(r,e,m.n,m.extra,jumps);
            walk(q,t+1,next,h,strict && chosen[r]==1+e);
        }
        chosen[r]=old;
    }
    void run(){
        Range initial{0,(int)idx.rows.size(),0,0,{}};
        walk(Inverse(m.deck),0,&initial,1,true);
    }
};
void verify_tiny(const Model &m,const Text &wire,int n,const Text &book,const Score &s){
    // All possible inserted-space masks and all end histories, very short.
    for(int t=1;t<=n;++t) {
        I a=0,b=0;
        for(int seq=0;seq<(1<<t);++seq) {
            Deck d=m.deck;
            I state=m.seed;
            int bits[83]={},path[L]={};
            bool valid=true,strict=true;
            for(int j=0;j<t;++j){
                int e=(seq>>j)&1;
                int r=path[j]=find(d.begin(),d.end(),wire[j])-d.begin();
                if(!r){valid=false;break;}
                if(bits[r] && bits[r]!=1+e)strict=false;
                bits[r]=e+1;
                m.move(d,state,r,e);
            }
            if(!valid)continue;
            for(int mask=0;mask<(1<<t);++mask){
                bool ok=false;
                for(int offset=0;offset+t-__builtin_popcount(mask)<=int(book.size());++offset){
                    int p=offset;
                    int symbols[L]={};
                    bool eq=true;
                    for(int i=0;i<t;++i){
                        symbols[i]=mask>>i&1?29:book[p++];
                        for(int j=0;j<i;++j)eq&=(symbols[i]==symbols[j])==(path[i]==path[j]);
                    }
                    if(eq){ok=true;break;}
                }
                a+=ok;b+=ok&&strict;
            }
        }
        assert(s.mass[0][t]==a && s.mass[1][t]==b);
    }
}
int main(){
    string file,tag;
    int rev,n,tasks;
    while(cin>>file>>rev>>n>>tasks){
        auto book=readtext(file);
        if(rev)reverse(book.begin(),book.end());
        Index idx(book,n);
        while(tasks--){
            Model m{};
            m.n=83;
            int want;
            cin>>tag>>m.seed>>m.extra>>want;
            for(auto &c:m.deck){int j;cin>>j;c=j;}
            Text wire(n);
            for(auto &c:wire){int j;cin>>j;c=j;}
            assert(cin);
            auto states=jump_table(m.seed,83,n);
            Budget a,b;
            Across x{idx,m,wire,n,a};
            Back y{idx,m,wire,states,n,b};
            Times t;
            x.run();
            t.add(t.a);
            y.run();
            t.add(t.b);
            assert(a.visits==b.visits);
            auto &s=x.stats;
            s.compare(y.stats,n);
            if(n<=7)verify_tiny(m,wire,n,book,s);
            if(want>=0)assert(s.best[want]==n);
            cout<<tag<<" "<<s.best[1]<<" "<<s.best[0]<<" "<<a.visits<<" "<<s.dead<<" "<<s.hash<<" "<<t.a<<" "<<t.b;
            if(n==L)for(int k:{1,0})for(int i:{20,24,28,32})cout<<" "<<s.mass[k][i];
            cout<<endl;
        }
    }
}
