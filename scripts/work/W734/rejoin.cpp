// Alternate global proof. The frame, card order, projection route,
// panel grouping and decision primitives differ from global.cpp.
#include "tapes.hpp"
using Words=vector<uint64_t>;

struct Second {
    int m,n,p,high;
    long limit,nodes=0;
    bool limited=false;
    vector<vector<pair<int,int>>> positions;
    vector<Words> forbid;
    vector<uint64_t> names;
    vector<vector<Group>> menus;
    Packet wires;
    array<Row,9> ids;
    array<vector<Event>,9> obs;
    Words live;
    Product product;
    Row order;
    void read() {
        int count;
        cin>>count;
        for(int i=0;i<count;i++) {
            uint64_t name;cin>>name;
            names.push_back(name);
        }
        menus.resize(count);
        int blocks=(count+63)/64;
        live.resize(blocks);
        forbid.assign(36,Words(blocks));
        for(int i=0;i<count;i++)
            for(int j=0;j<36;j++) if(names[i]>>j&1)
                forbid[j][i/64]|=uint64_t(1)<<(i%64);
        wires.resize(m);positions.resize(n);
        for(int i=0;i<m;i++) {
            int k;cin>>k;
            for(int j=0;j<k;j++) {
                int x;cin>>x;
                wires[i].push_back(x);
                positions[x].emplace_back(i,j);
            }
        }
        for(int x=n-1;x>=0;--x) order.push_back(x);
        stable_sort(order.begin(),order.end(),[&](int a,int b){
            return positions[a].size()>positions[b].size();
        });
        product.m=2;
    }
    bool check(Group g) {
        if(nodes==limit) {limited=true;return false;}
        nodes++;
        for(int i=0;i<m;i++) ids[i].clear();
        for(Group r=g;r;r&=r-1)
            for(auto [i,j]:positions[least(r)]) ids[i].push_back(j);
        uint64_t conflicts=0;
        int tops=0;
        array<Row,9> compressed;
        for(int i=0;i<m;i++) {
            auto& seq=compressed[i];
            if(has(g,p)) seq.push_back(p);
            auto& events=obs[i];
            events.clear();
            sort(ids[i].begin(),ids[i].end());
            for(int j:ids[i]) {
                int x=wires[i][j],bar=j?wires[i][j-1]:p;
                if(seq.empty() || seq.back()!=x) seq.push_back(x);
                events.push_back({x,has(g,bar)?bar:-1});
            }
            bool keep=true;
            for(int j=0;j<i;j++) {
                auto& w=compressed[j];
                if(mismatch(seq.begin(),seq.end(),w.begin(),w.end()).first!=seq.end()
                    && seq.size()<=w.size()) {
                    conflicts|=uint64_t(1)<<(i*(i-1)/2+j);
                } else if(seq.size()>w.size() && !equal(w.begin(),w.end(),seq.begin())) {
                    conflicts|=uint64_t(1)<<(i*(i-1)/2+j);
                } else if(tops>>j&1) {
                    if(seq.size()>w.size()) tops^=1<<j;
                    else keep=false;
                }
            }
            if(keep) tops|=1<<i;
            if(__builtin_popcount(tops)>high) return false;
        }
        // Every compressed conflict persists, regardless of inserted cards.
        // For each other pair compute direct proposal intersection.
        for(int i=1;i<m;i++) {
            product.events[0].swap(obs[i]);
            for(int j=0;j<i;j++) {
                auto e=uint64_t(1)<<(i*(i-1)/2+j);
                if(conflicts&e) continue;
                product.events[1].swap(obs[j]);
                if(!product.check()) conflicts|=e;
                product.events[1].swap(obs[j]);
            }
            product.events[0].swap(obs[i]);
        }
        fill(live.begin(),live.end(),~uint64_t(0));
        for(uint64_t c=conflicts;c;c&=c-1) {
            auto& f=forbid[__builtin_ctzll(c)];
            for(int t=0;t<int(live.size());++t) live[t]&=~f[t];
        }
        for(int t=0;t<int(live.size());t++)
            for(auto b=live[t];b;b&=b-1) {
                size_t id=64*t+__builtin_ctzll(b);
                if(id<names.size()) menus[id].push_back(g);
            }
        return true;
    }
    // A row of child candidates can also be intersected with the
    // projections of the other children when recursing one level down.
    void go(Group g,Row& ext) {
        if(pop(g)>=56 || limited) return;
        vector<Row> legal(ext.size());
        for(int j=1;j<int(ext.size()) && !limited;++j)
            for(int i=0;i<j && !limited;++i)
                if(check(g|bit(ext[j])|bit(ext[i]))) legal[j].push_back(ext[i]);
        for(int j=0;j<int(ext.size()) && !limited;j++)
            if(legal[j].size()>1) go(g|bit(ext[j]),legal[j]);
    }
    void run() {
        read();
        for(int x:order) check(bit(x));
        go(0,order);
        cout<<limited<<" "<<nodes<<"\n";
        if(!limited) for(size_t i=0;i<names.size();i++) {
            cout<<names[i];
            for(Group g:menus[i]) cout<<" "<<decimal(g);
            cout<<"\n";
        }
    }
};

int main() {
    ios::sync_with_stdio(false);
    Second s;
    cin>>s.n>>s.m>>s.p>>s.high>>s.limit;
    s.run();
}
