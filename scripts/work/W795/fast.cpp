// Two-size recheck. Pair projection with precomputed masks vs explicit clock bounds.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <string>
#include <vector>
#define EXCEPTION
#define TWO
using Events=std::vector<std::array<int,3>>;
int witness[83],exceptSize,otherSize;
double now(){return double(clock())/CLOCKS_PER_SEC;}
double limit;
struct Cap{};
void checkcap(){if(now()>=limit)throw Cap{};}
#include "edge.hpp"
#include "forward.hpp"
using namespace std;
using byedge::U;
using byedge::State;
using byedge::pop;
using byedge::bit;
struct Pairs {
    using Table=byedge::Table;
    byedge::Graph graph;
    struct Arc{int v;State support;};
    vector<Arc> arcs[83];
    int nodes=0;
    Pairs(int k,const Events& ev):graph(k,ev){}
    bool search(State& d,U pending){
        if((++nodes&255)==0)checkcap();
        while(pending){
            int g=bit(pending);pending&=pending-1;
            for(const Arc& e:arcs[g]){
                U m=0,old=d[e.v];
                for(U b=d[g];b;b&=b-1){
                    m|=e.support[bit(b)];
                    if((m&old)==old)break;
                }
                if(!(m&old))return false;
                if((m&old)!=old){
                    d[e.v]&=m;
                    if(pop(d[e.v])<=4)pending|=U(1)<<e.v;
                }
            }
        }
        int g=-1,q=100;
        for(int i=0;i<graph.k;i++){
            int u=pop(d[i]);
            if(u>1 && (u<q || (u==q && arcs[i].size()>arcs[g].size()))){g=i;q=u;}
        }
        if(g<0){for(int i=0;i<graph.k;i++)witness[i]=bit(d[i]);return true;}
        // Favor options removing the fewest neighbor turns.
        pair<int,int> score[82];int used=0;
        for(U b=d[g];b;b&=b-1){
            int a=bit(b),cost=0;
            for(const Arc& e:arcs[g]){
                U prev=d[e.v],next=prev&e.support[a];
                if(!next){cost=-1;break;}
                if(prev!=next)cost+=100*pop(prev^next)/pop(prev);
            }
            if(cost!=-1)score[used++]={cost,a};
        }
        sort(score,score+used);
        for(int i=0;i<used;i++){
            State next=d;
            next[g]=U(1)<<score[i].second;
            if(search(next,U(1)<<g))return true;
        }
        return false;
    }
    int solve(const Table& tab){
        nodes=0;
        State d;d.fill(tab.all);
        for(int g:graph.order){
            for(auto [y,z]:graph.single[g]){
                U keep=0;
                for(U b=d[g];b;b&=b-1)keep|=(b&-b)&tab.ok[z][tab.id[y][bit(b)]];
                if(!(d[g]=keep))return 0;
            }
        }
        for(int i=0;i<graph.k;i++){
            auto& out=arcs[i];out.clear();
            for(auto& e:graph.adj[i]){
                out.emplace_back();
                Arc& a=out.back();a.v=e.h;
                bool active=false;
                for(U b=d[i];b;b&=b-1){
                    int j=bit(b);U ok=d[e.h];
                    for(auto [y,z]:e.links)ok&=tab.ok[z][tab.id[y][j]];
                    if(ok!=d[e.h])active=true;
                    a.support[j]=ok;
                }
                if(!active)out.pop_back();
            }
        }
        if(search(d,(U(1)<<graph.k)-1))return 3;
        return nodes==1?1:2;
    }
};

struct Intervals {
    using Table=timed::Table;
    struct Event{int row,y,t;};
    struct Interval{uint8_t l,h;};
    struct Choice{int c;Interval r;};
    using Tape=array<array<Interval,3>,160>;
    int k,nodes=0;
    vector<Event> rows[83],visits[160];
    Choice choice[82][82];
    U lower[82][3][65],upper[82][3][65];
    Intervals(int k0,const Events& ev):k(k0){
        for(auto [g,y,t]:ev){
            rows[g].push_back({g,y,t});
            visits[t].push_back({g,y,t});
        }
    }
    bool search(State& d,Tape& tape){
        if((++nodes&1023)==0)checkcap();
        int g=-1,best=100;
        for(int j=k-1;j>=0;j--)if(d[j]){
            int c=pop(d[j]);
            if(c<best || (c==best && rows[j].size()>rows[g].size())){best=c;g=j;}
        }
        if(g<0)return true;
        for(U b=d[g];b;){
            int a=b>>64?127-__builtin_clzll(b>>64):63-__builtin_clzll(b);
            b^=U(1)<<a;
            Tape next=tape;State rem=d;rem[g]=0;
            bool ok=true;
            for(auto e:rows[g]){
                auto [c,r]=choice[e.y][a];
                if(c<0)continue;
                auto& w=next[e.t][c];
                if(r.l<=w.l && r.h>=w.h)continue;
                w={max(w.l,r.l),min(w.h,r.h)};
                if(w.l>=w.h){ok=false;break;}
                for(auto v:visits[e.t])if(rem[v.row]){
                    rem[v.row]&=lower[v.y][c][w.l]&upper[v.y][c][w.h];
                    if(!rem[v.row]){ok=false;break;}
                }
                if(!ok)break;
            }
            if(ok && search(rem,next)){witness[g]=a;return true;}
        }
        return false;
    }
    int solve(const Table& tab){
        nodes=0;
        State d;d.fill((U(1)<<tab.n)-1);
        int width[3]={__builtin_popcountll(tab.full),exceptSize,otherSize};
        for(int y=0;y<tab.n;y++){
            for(int c=0;c<3;c++)for(int j=0;j<=width[c];j++)lower[y][c][j]=upper[y][c][j]=d[0];
            for(int a=0;a<tab.n;a++){
                choice[y][a]={-1,{0,0}};
                uint64_t bits[3]={tab.win[y][a],tab.special[y][a],tab.second[y][a]};
                for(int c=0;c<3;c++){
                    auto x=bits[c];
                    if(__builtin_popcountll(x)==width[c])continue;
                    assert(x && choice[y][a].c==-1);
                    uint8_t l=__builtin_ctzll(x),h=64-__builtin_clzll(x);
                    assert(__builtin_popcountll(x)==h-l);
                    choice[y][a]={c,{l,h}};
                    for(int j=h;j<=width[c];j++)lower[y][c][j]&=~(U(1)<<a);
                    for(int j=0;j<=l;j++)upper[y][c][j]&=~(U(1)<<a);
                }
            }
        }
        // At a common clock, internal turn consistency must already hold.
        for(int g=0;g<k;g++)for(auto e:rows[g])for(auto v:rows[g])if(e.t==v.t && e.y<v.y){
            for(U b=d[g];b;b&=b-1){
                int a=bit(b);auto [c,r]=choice[e.y][a];
                if(c>=0 && !(lower[v.y][c][r.l]&upper[v.y][c][r.h]&(U(1)<<a)))d[g]&=~(U(1)<<a);
            }
            if(!d[g])return 0;
        }
        Tape t;
        for(auto& at:t)for(int c=0;c<3;c++)at[c]={0,uint8_t(width[c])};
        return search(d,t)?3:2;
    }
};
template<class Job>
void run(){
    int n,k,count;
    while(cin>>n>>k>>count){
        Events ev(count);
        for(auto& e:ev)cin>>e[0]>>e[1]>>e[2];
        Job job(k,ev);
        while(cin>>exceptSize && exceptSize){
            otherSize=exceptSize%100;exceptSize/=100;
            double budget;char mode;cin>>mode>>budget;
            vector<int> b(n);for(auto& x:b)cin>>x;
            auto start=now();limit=start+budget;
            typename Job::Table t;t.build(b,mode);
            int code;
            try{code=job.solve(t);}catch(Cap&){code=4;}
            cout<<code<<" "<<job.nodes<<" "<<now()-start<<" "<<now();
            if(code==3)for(int j=0;j<k;j++)cout<<" "<<witness[j];
            cout<<endl;
        }
    }
}
int main(int argc,char** argv){
    assert(argc==2);
    ios::sync_with_stdio(false);cin.tie(nullptr);
    if(string(argv[1])=="pair")run<Pairs>();
    else run<Intervals>();
}
