// Fixed panel splits. Assign panels only to blocks with no internal edge.
// Build per-split candidate sets in memory and output aggregate counts or
// all masks of candidates in one requested split.
#define main unused_origins_main
#include "origins.cpp"
#undef main
#include <sstream>
using Mask=uint64_t;
Mask edge(int i,int j) {
    if(i<j) swap(i,j);
    return Mask(1)<<(i*(i-1)/2+j);
}

struct Fixed: Multi {
    int wanted;
    long kept=0;
    struct Menu {vector<Group> sets;};
    map<Mask,Menu> menus;
    Mask query=0;
    int lo;
    array<int,9> parts{};
    void emit(int i,int used,Mask req,Group g,Graph& adj) {
        if(used+m-i<lo) return;
        if(i==m) {
            if(!query || req==query) menus[req].sets.push_back(g);
            else if(query==~Mask(0)) menus[req];
            return;
        }
        if(used<wanted) {
            parts[used]=1<<i;
            emit(i+1,used+1,req,g,adj);
        }
        for(int j=0;j<used;j++) if(!(parts[j]&adj[i])) {
            Mask added=Mask(parts[j])<<(i*(i-1)/2);
            if(query && query!=~Mask(0) && (query&added)!=added) continue;
            parts[j]|=1<<i;
            emit(i+1,used,req|added,g,adj);
            parts[j]^=1<<i;
        }
    }
    Graph disagreements;
    pair<Mask,Mask> graphs(Group g) {
        Mask exact=0,weak=0;
        disagreements.fill(0);
        for(int i=0;i<m;i++) {
            Trace& v=a[i];
            v.count=0;v.last=-1;
            if(has(g,p)) v.put(p,true);
            int prior=-1;
            int words=(int(rows[i].size())+63)/64;
            for(int w=0;w<words;w++) {
                uint64_t bits=0;
                for(Group t=g;t;t&=t-1) bits|=at[least(t)][i][w];
                while(bits) {
                    int j=w*64+__builtin_ctzll(bits);
                    bits&=bits-1;
                    int y=rows[i][j];
                    assert(y!=(j?rows[i][j-1]:p));
                    v.put(y,j==prior+1);
                    prior=j;
                }
            }
            for(int j=0;j<i;j++) {
                int k=v.compare(a[j]);
                if(k) {
                    disagreements[i]|=1<<j;
                    exact|=edge(i,j);
                }
                if(k==2) weak|=edge(i,j);
            }
        }
        return {exact,weak};
    }
    bool process_new(Group g) {
        if(nodes>=limit) {limited=true;return false;}
        ++nodes;
        auto [exact,weak]=graphs(g);
        if(query) {
            if(!(query&exact)) menus[query].sets.push_back(g);
            return pop(g)<high && !(query&weak);
        }
        emit(0,0,0,g,disagreements);
        if(pop(g)>=high) return false;
        // Need only count the maximal distinct projected prefixes.
        int width=0;
        for(int i=0;i<m;i++) {
            bool top=true;
            for(int j=0;j<m;j++) if(i!=j && !(weak&edge(i,j)) &&
                        (a[j].count>a[i].count || (a[j].count==a[i].count && j<i))) {
                top=false;
                break;
            }
            width+=top;
        }
        return width<=wanted;
    }
    void dfs(Group g,Group avail) {
        while(avail && !limited) {
            Group x=bit(least(avail));
            avail^=x;
            Group next=0;
            for(Group t=avail;t && !limited;t&=t-1) {
                Group y=bit(least(t));
                if(process_new(g|x|y)) next|=y;
            }
            if(next) dfs(g|x,next);
        }
    }
    void read() {
        rows.resize(m);
        for(auto& row:rows) {
            int k;cin>>k;
            row.resize(k);
            for(int& x:row) cin>>x;
        }
        init();
    }
    void output_data(int detail) {
        cout<<limited<<" "<<nodes<<" "<<menus.size()<<"\n";
        for(auto& [key,menu]:menus) {
            cout<<key;
            if(detail) {
                for(Group g:menu.sets) cout<<" "<<decimal(g);
            } else {
                array<long,84> nums{};
                Group pairs=0,larger=0;
                for(Group g:menu.sets) {
                    int k=pop(g);
                    ++nums[k];
                    if(k>1) pairs|=g;
                    if(k>2) larger|=g;
                }
                cout<<" "<<pop(pairs)<<" "<<pop(larger);
                for(int i=1;i<=high;i++) cout<<" "<<nums[i];
            }
            cout<<"\n";
        }
        cout.flush();
    }
};
#ifndef GLOBAL_LIB
int main() {
    ios::sync_with_stdio(false);
    while(1) {
        Fixed g;
        int detail;
        if(!(cin>>g.n>>g.m>>g.p>>g.lo>>g.wanted>>g.high>>g.limit>>g.query>>detail)) return 0;
        g.read();
        Group v=0;
        for(int i=0;i<g.n;i++) if(g.process_new(bit(i))) v|=bit(i);
        if(g.high>1) g.dfs(0,v);
        g.output_data(detail);
    }
}
#endif
