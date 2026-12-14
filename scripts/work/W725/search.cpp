// Primary traversal. One event per distinct wire prefix, both arms decision-only.
// Input: width, slot count, panel count, capacity, budget, copy offsets, rows, wires.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <map>
#include <tuple>
#include <vector>
#include <cassert>
using namespace std;

using I = int64_t;
struct Edge { int parent, slot, mate, panel, pos; };
struct Walk {
    int width, n, panels, limit, full;
    I budget;
    vector<vector<int>> tab;
    vector<Edge> edges;
    vector<int> h, rank, bit;
    I nodes=0, events=0, overflow=0, unequal=0;
    int earliest=-1, farthest=-1;
    array<int,3> first{{-1,-1,-1}};

    void setup(const vector<vector<int>>& seq, const vector<bool>& copy) {
        map<pair<int,int>,int> trie;
        vector<vector<int>> ids(panels);
        edges.push_back({-1,-1,-1,-1,-1});
        auto append=[&](int i,int t) {
            int parent=t?ids[i][t-1]:0, y=seq[i][t];
            auto p=trie.emplace(make_pair(parent,y),int(edges.size()));
            int id=p.first->second;
            if (p.second) edges.push_back({parent,y,-1,i,t});
            if (i==1 && t<int(copy.size()) && copy[t] && id!=ids[0][t])
                edges[id].mate=ids[0][t];
            ids[i].push_back(id);
        };
        // Clock order within the pair, sharing their prefix. Then natural panel order.
        if (!copy.empty()) {
            for(int t=0;t<int(copy.size());++t) for(int i:{0,1}) append(i,t);
        }
        for(int i=0;i<panels;++i)
            for(int t=ids[i].size();t<int(seq[i].size());++t) append(i,t);
        h.resize(edges.size()); h[0]=1;
        rank.resize(edges.size()); bit.assign(n,-1);
        for(int i=1;i<int(edges.size());++i) assert(edges[i].mate<i);
    }

    int fail(int j,int reason) {
        if(first[0]<0) first={edges[j].panel,edges[j].pos,reason};
        if(earliest<0 || j<earliest) earliest=j;
        farthest=max(farthest,j);
        return 0;
    }
    int visit(int j,int used) {
        if(nodes==budget) return -1;
        ++nodes;
        for(;j<int(edges.size());++j) {
            ++events;
            const auto &e=edges[j];
            int x=h[e.parent], r=rank[j]=tab[x][e.slot];
            if(e.mate>=0 && r!=rank[e.mate]) {
                ++unequal;
                return fail(j,1);
            }
            int base=x<full?2*x:full|((2*x)&(full-1));
            if(bit[r]<0) {
                if(used==limit) {
                    ++overflow;
                    return fail(j,2);
                }
                for(int b:{0,1}) {
                    h[j]=base+b; bit[r]=b;
                    int rc=visit(j+1,used+1);
                    bit[r]=-1;
                    if(rc) return rc;
                }
                return 0;
            }
            h[j]=base+bit[r];
        }
        return 1;
    }

    void evaluate() {
        full=1<<width;
        int k; cin>>k;
        vector<bool> copy;
        while(k--) {
            int x; cin>>x;
            if(x>=int(copy.size())) copy.resize(x+1);
            copy[x]=true;
        }
        tab.assign(2*full,vector<int>(n));
        for(int i=1;i<2*full;++i) for(int &v:tab[i]) cin>>v;
        vector<vector<int>> ys(panels);
        for(auto &s:ys) {
            int len;cin>>len;s.resize(len);
            for(int &v:s) cin>>v;
        }
        assert(cin);
        setup(ys,copy);
        int rc=visit(1,0);
        cout<<rc<<' '<<nodes<<' '<<events<<' '<<overflow<<' '<<unequal<<' '
            <<earliest<<' '<<farthest<<' '<<edges.size()-1;
        for(int v:first) cout<<' '<<v;
        cout<<'\n';
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    for(;;) {
        Walk w;
        if(!(cin>>w.width>>w.n>>w.panels>>w.limit>>w.budget))break;
        w.evaluate();
    }
}
