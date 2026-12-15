#include "core.hpp"

struct Summary {
    int longest=0;
    Budget b{};
    I dead=0;
    uint64_t hash=0;
    array<I,33> mass{},paths{};
    void add(int t,I num,int groups,I state,int r) {
        ++paths[t];mass[t]+=num;longest=max(longest,t);
        hash=hash*1000000007+state*1315423911ULL+num*83+r+1000003*groups;
    }
    void check(const Summary &o)const{
        assert(b.visits==o.b.visits && dead==o.dead && hash==o.hash && mass==o.mass && paths==o.paths);
    }
};
using Intervals=vector<pair<int,int>>;
struct Relax {
    const Library &lib;
    const Model &m;
    const Text &wire;
    const vector<I> &jumps;
    int n;
    Summary result{};
    int rank[32]={};
    unsigned uses[83]={};
    void direct(Deck deck,I s,int t,const vector<int> &nodes,I count){
        int r=t==n?0:int(find(deck.begin(),deck.end(),wire[t])-deck.begin());
        result.add(t,count,nodes.size(),s,r);
        if(t==n)return;
        if(!r){++result.dead;return;}
        vector<int> next;
        const auto &tree=lib.gaps.nodes;
        I total=0;
        for(int v:nodes)for(int w=tree[v].child;w;w=tree[w].sibling) {
            if(tree[w].gap && rank[t-tree[w].gap]!=r)continue;
            next.push_back(w);
            total+=tree[w].count;
        }
        if(!total){++result.dead;return;}
        rank[t]=r;
        for(int e:{0,1}){
            result.b.visit();
            auto x=deck;
            auto z=s;
            m.move(x,z,r,e);
            direct(x,z,t+1,next,total);
        }
    }
    void inverse(Inverse p,int t,const Intervals &ranges,I count){
        int r=t==n?0:p.pos[wire[t]];
        result.add(t,count,ranges.size(),jumps[p.spent],r);
        if(t==n)return;
        if(!r){++result.dead;return;}
        unsigned old=uses[r];
        uses[r]|=1u<<t;
        Intervals next;
        I total=0;
        for(unsigned bits=uses[r];bits;bits&=bits-1){
            int f=1+__builtin_ctz(bits);
            for(auto [i,j]:ranges){
                auto [a,b]=lib.narrow(i,j,t,f);
                if(a<b){
                    total+=b-a;
                    next.emplace_back(a,b);
                }
            }
        }
        if(total)for(int e:{0,1}){
            result.b.visit();
            auto x=p;
            x.step(r,e,83,m.extra,jumps);
            inverse(x,t+1,next,total);
        }else ++result.dead;
        uses[r]=old;
    }
};
int main(){
    int n,count,tasks;
    string file,tag;
    double ta=0,tb=0;
    while(cin>>file>>n>>count>>tasks){
        auto book=readtext(file);
        vector<int> starts(count);
        for(auto &i:starts)cin>>i;
        Library lib(book,starts,n);
        while(tasks--){
            Model m{};m.n=83;
            cin>>tag>>m.seed>>m.extra;
            for(auto &c:m.deck){int j;cin>>j;c=j;}
            Text wire(n);
            for(auto &c:wire){int j;cin>>j;c=j;}
            assert(cin);
            auto states=jump_table(m.seed,83,n);
            Relax a{lib,m,wire,states,n},b{lib,m,wire,states,n};
            Times t;
            a.direct(m.deck,m.seed,0,{0},count);
            t.add(t.a);
            b.inverse(Inverse(m.deck),0,{{0,count}},count);
            t.add(t.b);
            a.result.check(b.result);
            auto &z=a.result;
            cout<<tag<<" "<<z.longest<<" "<<z.b.visits<<" "<<z.dead<<" "<<z.hash<<" "<<t.a<<" "<<t.b;
            for(int j=0;j<=n;++j)cout<<" "<<z.mass[j];
            cout<<endl;
            ta+=t.a;tb+=t.b;
            if(max(ta,tb)>350)return 0;
        }
    }
}
