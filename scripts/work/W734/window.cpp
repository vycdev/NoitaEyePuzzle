// Fixed span, ties and gaps allowed. Filter by the prefix relation of
// compressed projections, with the initial bar treated separately.
#define OVERLAP_LIB
#include "overlap.cpp"
using Domains=array<unsigned,9>;

struct Solver {
    int m,h;
    unsigned allowed[9][9][9]{};
    bool possible(int rem,Domains choices) const {
        if(!rem) return true;
        int i=-1,small=32;
        for(int r=rem;r;r&=r-1) {
            int j=__builtin_ctz(r);
            int k=__builtin_popcount(choices[j]);
            if(!k) return false;
            if(k<small) {small=k;i=j;}
        }
        rem^=1<<i;
        for(int t=choices[i];t;t&=t-1) {
            Domains next=choices;
            for(int j=rem;j;j&=j-1) {
                int k=__builtin_ctz(j);
                next[k]&=allowed[i][k][__builtin_ctz(t)];
            }
            if(possible(rem,next)) return true;
        }
        return false;
    }
    void install(int i,int j,int directions) {
        for(int a=0;a<=h;a++) allowed[i][j][a]=(directions>>(h-a))&((2<<h)-1);
    }
    bool check() const {
        Domains v;
        v.fill((2<<h)-1);
        return possible((1<<m)-1,v);
    }
};

struct Window {
    int n,m,p,h,high,mode;
    Packet rows;
    Consecutive c;
    long limit,nodes=0,weak=0;
    bool limited=false;
    Row rank;
    array<Row,9> projections;
    vector<Group> kept;
    Solver test;
    int fixed[300];

    Shift sh;
    // Merge strings at any positions in the window, longest first.
    // The first
    // occupied run of a restricted tape may be shared by two starts.
    bool insert(int d) {
        if(d==int(rank.size())) return true;
        auto& v=projections[rank[d]];
        for(int t=0;t<=h;t++) {
            int j=0;
            int changed[256];
            int k=0;
            while(j<int(v.size())) {
                int a=t+j;
                if(fixed[a]==-1) {
                    fixed[a]=v[j];changed[k++]=a;
                } else if(fixed[a]!=v[j]) break;
                ++j;
            }
            if(j==int(v.size()) && insert(d+1)) return true;
            while(k) fixed[changed[--k]]=-1;
        }
        return false;
    }
    bool relaxed(Group g) {
        for(int i=0;i<m;i++) {
            Row& v=projections[i];v.clear();
            if(mode) {
                for(int x:rows[i])
                    if(has(g,x) && (v.empty() || v.back()!=x)) v.push_back(x);
            } else {
                Row& ids=c.locations[i];ids.clear();
                for(Group t=g;t;t&=t-1) {
                    auto& events=c.occ[least(t)];
                    for(auto [k,j]:events) if(i==k) ids.push_back(j);
                }
                sort(ids.begin(),ids.end());
                for(int j:ids) if(v.empty()||rows[i][j]!=v.back()) v.push_back(rows[i][j]);
            }
        }
        if(!mode) {
            rank.clear();
            for(int i=0;i<m;i++) if(!projections[i].empty()) rank.push_back(i);
            sort(rank.begin(),rank.end(),[&](int a,int b){
                return projections[a].size()>projections[b].size();});
            fill_n(fixed,300,-1);
            return insert(0);
        }
        for(int i=0;i<m;i++) for(int j=i+1;j<m;j++) {
            auto& a=projections[i];auto& b=projections[j];
            int ab=0,ba=0;
            for(int diff=-h;diff<=h;diff++) {
                int u=max(0,diff),v=max(0,-diff);
                bool ok=true;
                while(u<int(a.size()) && v<int(b.size())) {
                    if(a[u++]!=b[v++]) {ok=false;break;}
                }
                if(ok) {ab|=1<<(h+diff);ba|=1<<(h-diff);}
            }
            if(!ab) return false;
            test.install(i,j,ab);
            test.install(j,i,ba);
        }
        return test.check();
    }
    // Necessary simultaneous placement test using exact pair differences
    // of the uncompressed observations. Bar initializations are now literal.
    bool pairs(Group g) {
        if(mode) c.proj.project(rows,p,g);
        else sh.prod.project(rows,p,g);
        for(int i=0;i<m;i++) for(int j=0;j<m;j++) if(i!=j) {
            int directions=0;
            if(mode) {
                // Reachable cursors after each step of the earlier
                // language alone, including unproductive loops.
                const auto& early=c.proj.events[i];
                int cursors=1,good=0;
                for(int pos=0;pos<=min(h,int(early.size()));pos++)
                    if(c.regex_suffix(i,j,pos)) good|=1<<pos;
                for(int t=0;t<=h;t++) {
                    if(cursors&good) directions|=1<<(h+t);
                    int next=0;
                    for(int bits=cursors;bits;bits&=bits-1) {
                        int k=__builtin_ctz(bits);
                        if(k==int(early.size())) next|=1<<k;
                        else {
                            next|=2<<k;
                            if(early[k].bar>=0) next|=1<<k;
                        }
                    }
                    cursors=next;
                }
                rel[i][j]=directions;
                continue;
            }
            const auto& u=sh.prod.events[i];
            Product& two=sh.pairProduct;
            two.events[0]=u;two.events[1]=sh.prod.events[j];
            two.m=2;two.dead.clear();
            bool canWait=false;
            for(int t=0;t<=h;t++) {
                bool ended=t>=int(u.size());
                canWait|=ended || u[t].bar>=0;
                Pos a{};a[0]=t;
                if(ended || two.dfs(a)) {
                    directions|=1<<(h+t);
                    if(canWait) {
                        for(int k=t+1;k<=h;k++) directions|=1<<(h+k);
                        break;
                    }
                }
            }
            rel[i][j]=directions;
        }
        for(int i=0;i<m;i++) for(int j=0;j<m;j++) if(i!=j) {
            int bits=rel[i][j];
            for(int t=1;t<=h;t++) if(rel[j][i]&(1<<(h+t))) bits|=1<<(h-t);
            if(!bits) return false;
            test.install(i,j,bits);
        }
        return test.check();
    }
    int rel[9][9];
    bool classify(Group g) {
        if(nodes>=limit) {limited=true;return false;}
        nodes++;
        if(!relaxed(g)) return false;
        ++weak;
        if(pop(g)>=3 && pairs(g)) kept.push_back(g);
        if(p>=0 && pop(g)>=2 && pop(g)<high) {
            if(nodes>=limit) {limited=true;return false;}
            nodes++;
            if(pairs(g|bit(p))) kept.push_back(g|bit(p));
        }
        return true;
    }
    void grow(Group g,Row& ext) {
        if(pop(g)+2>high) return;
        for(int j=0;j<int(ext.size()) && !limited;j++) {
            Row next;
            for(int i=0;i<j && !limited;i++)
                if(classify(g|bit(ext[j])|bit(ext[i]))) next.push_back(ext[i]);
            if(next.size()>1) grow(g|bit(ext[j]),next);
        }
    }
    void run() {
        rows.resize(m);
        for(int i=0;i<m;i++) {
            int len;cin>>len;
            assert(len<250);
            rows[i].resize(len);
            for(int j=0;j<len;j++) {
                int& x=rows[i][j];cin>>x;
                c.occ[x].push_back({i,j});
            }
        }
        test.h=h;test.m=m;
        assert(h<=8);
        Row ext;
        for(int i=0;i<n;i++) if(i!=p) ext.push_back(i);
        if(mode) reverse(ext.begin(),ext.end());
        grow(0,ext);
        cout<<limited<<" "<<nodes<<" "<<weak<<" "<<kept.size()<<"\n";
        for(Group g:kept) cout<<decimal(g)<<" ";
        cout<<endl;
    }
};

#ifndef WINDOW_LIB
int main() {
    ios::sync_with_stdio(false);
    while(1) {
        Window w;
        if(!(cin>>w.mode>>w.n>>w.m>>w.p>>w.h>>w.high>>w.limit)) break;
        w.run();
    }
}
#endif
