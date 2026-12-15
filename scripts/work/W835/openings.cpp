#include "core.hpp"
#include "../W714/punctures.hpp"

// The W714 Lookup encodes two potentially removed source symbols.
// Follow all compatible target holes through a live, growing-cost shuffle.
struct Damage {
    const Lookup &dict;
    const Model &m;
    const Text &wire;
    Budget &budget;
    Counts &counts;
    const Test &handle;
    vector<I> states=jump_table(m.seed,83,dict.n);
    Bits use[83]{};
    U act[83]{},slot[24]{};

    void finish(Part p){
        int n=dict.n,k=n-sizeOf(p.holes);
        for(int i=p.lo;i<p.hi;++i){
            auto &row=dict.rows[i];
            int cost=row.cost(p.holes,k,dict.audit);
            if(cost>2)continue;
            Candidate a{};
            int h=0,j=0;
            for(int t=0;t<n;++t){
                int r=slot[t],value=2*r+act[r];
                if((p.holes>>t)&1)a.wild.v[h++]=value;
                else {
                    int c=dict.source[row.source(j++)];
                    a.hit.key[c]=value;
                }
            }
            ++counts.ways[cost];
            handle(a,cost);
        }
    }
    template<bool inverse,class State>
    void visit(const State &d,I s,int t,const Part *rows,int n){
        if(t==dict.n){
            for(int i=0;i<n;++i)finish(rows[i]);
            return;
        }
        int r;
        if constexpr(inverse)r=d.pos[wire[t]];
        else r=find(d.begin(),d.end(),wire[t])-d.begin();
        if(!r)return;
        Part next[301];
        int size=0;
        for(int i=0;i<n;++i){
            auto p=rows[i];
            int h=sizeOf(p.holes);
            if(h<2)next[size++]={p.lo,p.hi,p.holes|(1u<<t)};
            int k=t-h,code=0;
            Bits known=use[r]&~p.holes;
            if(known){
                int j=inverse?lowbit(known):highbit(known);
                code=j+1-sizeOf(p.holes&((1u<<j)-1));
            }else if(inverse)code=k+1;
            if(dict.advance(p,k,code))next[size++]=p;
        }
        assert(size<=301);
        if(!size)return;
        slot[t]=r;
        int old=use[r];
        use[r]|=1u<<t;
        for(int e=old?act[r]:0;e<2;++e) {
            budget.visit();
            act[r]=e;
            auto copy=d;
            I z=s;
            if constexpr(inverse)copy.step(r,e,83,m.extra,states);
            else m.move(copy,z,r,e);
            visit<inverse>(copy,z,t+1,next,size);
            if(old)break;
        }
        use[r]=old;
    }
    void run(){
        Part root{0,int(dict.rows.size()),0};
        if(dict.audit)visit<true>(Inverse(m.deck),0,0,&root,1);
        else visit<false>(m.deck,m.seed,0,&root,1);
    }
};
Hit strip(Hit h){
    for(auto &c:h.key)c&=254;
    return h;
}
struct Page {
    uint64_t all=0,bad[30][83]={};
};
struct Join {
    Budget budget{};
    Counts hist[2]{};
    vector<Candidate> left;
    List bare;
    I relaxed=0,strict=0;
    void collect(const Lookup &dict,int width,const Model &m,const Text &wire,int k){
        if(!k) {
            Test append=[&](const Candidate &a,int){
                Hit h=strip(a.hit);
                h.off=left.size();
                bare.push_back(h);
                left.push_back(a);
            };
            Damage{dict,m,wire,budget,hist[k],append}.run();
            return;
        }
        Directory postings(bare);
        vector<Page> bans;
        if(dict.audit){
            bans.resize((bare.size()+63)/64);
            for(int i=0;i<int(bare.size());++i){
                auto &p=bans[i/64];
                uint64_t bit=uint64_t(1)<<(i%64);
                p.all|=bit;
                for(int l=0;l<30;++l)if(int r=bare[i].key[l]/2){
                    for(int j=0;j<30;++j)if(l!=j)p.bad[j][r]|=bit;
                    for(int u=1;u<=82;++u)if(r!=u)p.bad[l][u]|=bit;
                }
            }
        }
        Test query=[&](const Candidate &a,int){
            auto check=[&](const Hit &x){
                budget.join();
                assert(why(left[x.off].hit.key,a.hit.key)!=1);
                ++relaxed;
                auto &b=left[x.off];
                if(!mergeable(a.hit.key,b.hit.key))return false;
                if(!dict.audit){
                    int owner[83]={},distinct=0;
                    auto bind=[&](int v){
                        if(!v)return true;
                        if(owner[v/2] && owner[v/2]!=v)return false;
                        distinct+=!owner[v/2];
                        owner[v/2]=v;
                        return true;
                    };
                    for(auto p:{&a,static_cast<const Candidate*>(&b)}){
                        for(int v:p->hit.key)if(!bind(v))return false;
                        for(int v:p->wild.v)if(!bind(v))return false;
                    }
                    if(distinct<=width)++strict;
                }else{
                    set<int> codes,slots;
                    for(auto p:{&a,static_cast<const Candidate*>(&b)}){
                        for(int v:p->hit.key)if(v)codes.insert(v);
                        for(int v:p->wild.v)if(v)codes.insert(v);
                    }
                    for(int v:codes)slots.insert(v/2);
                    if(slots.size()==codes.size() && int(slots.size())<=width)++strict;
                }
                return false;
            };
            if(!dict.audit)postings.query(strip(a.hit),check);
            else for(int i=0;i<int(bans.size());++i){
                auto &p=bans[i];
                auto live=p.all;
                for(int l=29;l>=0 && live;--l)
                    if(a.hit.key[l])live&=~p.bad[l][a.hit.key[l]/2];
                while(live){
                    check(bare[64*i+__builtin_ctzll(live)]);
                    live&=live-1;
                }
            }
        };
        Damage{dict,m,wire,budget,hist[k],query}.run();
    }
};
struct Case {
    Model m{};
    string tag;
    array<Text,2> wire;
    Join j;
};
int main(int argc,char **){
    string file;
    int space,avail,n,u,v;
    bool reverse=argc>1;
    while(cin>>file>>space>>avail>>n>>u>>v){
        auto book=readtext(file);
        vector<Case> trials(n);
        for(auto &c:trials){
            c.m.n=83;
            cin>>c.tag>>c.m.seed>>c.m.extra;
            for(auto &x:c.m.deck){int j;cin>>j;x=j;}
            for(int k:{0,1}) {
                c.wire[k].resize(k?v:u);
                for(auto &x:c.wire[k]){int j;cin>>j;x=j;}
            }
            assert(cin);
        }
        for(int k:{0,1}){
            Lookup tab(book,k?v:u,space,avail,reverse);
            for(auto &c:trials){
                auto &z=c.j;
                z.collect(tab,space+1,c.m,c.wire[k],k);
                if(k){
                    cout<<c.tag<<" "<<z.budget.visits<<" "<<z.relaxed<<" "<<z.strict;
                    for(auto &h:z.hist)for(int j=0;j<3;++j)cout<<" "<<h.ways[j];
                    cout<<endl;
                }
            }
        }
    }
}
