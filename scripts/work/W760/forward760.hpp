#pragma once
#include "joint760.hpp"
#include "physical.hpp"

namespace joint760 {
struct Counts {
    int events=0,advances=0,unique=0,visits=0,wraps=0,zero=0,full=0;
    int distinct=0,changed=0,cross=0,overlap=0;
    vector<Wire> positions; // W760: reader slots per panel (memory only)
};

// Two checks. First recover each edge independently from the physical
// glyph lookup on each actual panel, checking times and equal counts.
// Then replay from the supplied deal using only reader slots and the
// induced function in memory, stepping the raw swaps one by one.
Counts forward(const Problem& q,const Wire& path,const physical::Machine& m,
               int id,const physical::Rows& lines,const physical::Deck& bank){
    Counts count;
    map<pair<int,int>,int> use,owner;
    map<int,set<int>> values;
    vector<Wire> positions;
    set<int> seen;
    int f=1+2*(id/2);
    int start=path[0];
    assert(start>=0 && start<ticks);
    for(int j=0;j<int(lines.size());j++){
        auto& row=lines[j];
        assert(row[0]==m.deal[74+j]);
        if(f==3) assert(row[1]==66 && row[2]==5);
        auto d=physical::moveCards(m.start(id,row),m.warm[start]);
        int p=0,t=start,a=0;
        Wire ranks;
        for(int i=f;i<int(row.size());i++){
            int b=physical::where(d,row[i]);
            assert(bank[b] && b>0 && path[p]==t);
            ranks.push_back(b);
            count.events++;
            int v=0;
            for(int x:q.tree.nodes[p].children)
                if(m.warm[t%ticks][q.x[x]]==b){assert(!v);v=x;}
            assert(v);
            swap(d[0],d[b]);
            if(i+1<int(row.size())){
                int k=path[v]-t;
                assert(k>=0 && k<=82);
                auto key=make_pair(a,b);
                auto inserted=use.emplace(key,k);
                assert(inserted.second || inserted.first->second==k);
                if(!inserted.second && owner[key]!=j) count.cross++;
                owner[key]=j;
                values[b].insert(k);
                seen.insert(v);
                count.zero+=k==0;
                count.full+=k==82;
                count.wraps+=t/ticks!=(t+k)/ticks;
                count.advances++;
                d=physical::moveCards(d,m.image[t%82][k]);
                t+=k;
            }
            p=v;a=b;
        }
        positions.push_back(std::move(ranks));
    }
    assert(seen.size()==q.edges.size());
    count.unique=use.size();
    count.visits=seen.size();
    count.distinct=values.size();
    for(auto& z:values) count.changed+=z.second.size()>1;
    count.overlap=count.advances-count.visits;
    for(int j=0;j<int(lines.size());j++){
        auto& row=lines[j];
        auto deck=m.deal;
        Wire output={deck[74+j]};
        if(f==3){output.push_back(66);output.push_back(5);}
        if(id%2) swap(deck[0],deck[physical::where(deck,output.back())]);
        int t=0,a=0;
        auto move=[&](int n){
            while(n--){
                int i=m.dr==1?82-t%82:1+t%82;
                if(m.draw[i]) swap(deck[i],deck[m.draw[i]]);
                t++;
            }
        };
        move(start);
        for(int i=0;i<int(positions[j].size());i++){
            int b=positions[j][i];
            assert(bank[b]);
            output.push_back(deck[b]);
            swap(deck[b],deck[0]);
            if(i+1<int(positions[j].size())) move(use.at({a,b}));
            a=b;
        }
        assert(output==row);
    }
    count.positions=positions;
    return count;
}
}
