// Consecutive launches. Order necessary condition by directed paths.
// No assertions of sufficiency for paths based only on adjacent pairs.
#include "tapes.hpp"
using Graph=array<int,9>;

struct Path {
    int m;
    Graph adj;
    int seen[9][512]{};
    int stamp=0;
    bool possible(int i,int rem) {
        if(rem==0) return true;
        if(seen[i][rem]==stamp) return false;
        int next=adj[i]&rem;
        for(;next;next&=next-1) {
            int v=__builtin_ctz(next);
            if(possible(v,rem^(1<<v))) return true;
        }
        seen[i][rem]=stamp;
        return false;
    }
    bool check() {
        int all=(1<<m)-1;
        int ends=0,incoming=0;
        for(int i=0;i<m;i++) {
            incoming|=adj[i];
            ends+=adj[i]==0;
        }
        if(ends>1 || __builtin_popcount(incoming)<m-1) return false;
        ++stamp;
        for(int i=0;i<m;i++) if(possible(i,all^(1<<i))) return true;
        return false;
    }
    bool reverse_check() {
        // DP by adding one vertex to the front of a suffix. Bit i in
        // live[s] witnesses a suffix on exactly those vertices headed by i.
        int all=(1<<m)-1;
        int live[512]{};
        int heads=0;
        for(int i=0;i<m;i++) heads+=(adj[i]==0);
        if(heads>1) return false;
        for(int i=0;i<m;i++) live[1<<i]=1<<i;
        for(int s=1;s<all;s++) if(live[s])
            for(int r=all^s;r;r&=r-1) {
                int i=__builtin_ctz(r);
                if(adj[i]&live[s]) live[s|(1<<i)]|=1<<i;
            }
        return live[all];
    }
};

struct Consecutive {
    int mode,n,m,p,hi;
    long limit,nodes=0,weak=0;
    bool limited=false;
    Packet panel;
    Path path;
    Product two,proj;
    array<Row,9> labels,augmented;
    array<vector<pair<int,int>>,83> occ;
    vector<pair<Group,Graph>> keep;
    array<Row,9> locations;
    long count[84]{};
    // Either zero or one compressed proposal separates consecutive starts.
    bool compatible(const Row& u,const Row& v) const {
        int a=int(u.size()),b=int(v.size());
        for(int skip=0;skip<=1 && skip<=a;skip++) {
            int h=min(a-skip,b);
            if(mode) {
                int j=h-1;
                while(j>=0 && u[skip+j]==v[j]) --j;
                if(j<0) return true;
            } else if(equal(v.begin(),v.begin()+h,u.begin()+skip)) return true;
        }
        return false;
    }
    bool weak_edge(int i,int j) const {
        if(compatible(labels[i],labels[j])) return true;
        if(!augmented[i].empty()) {
            if(compatible(augmented[i],labels[j])) return true;
            if(!augmented[j].empty() && compatible(augmented[i],augmented[j])) return true;
        }
        return !augmented[j].empty() && compatible(labels[i],augmented[j]);
    }
    bool edge(int i,int j) {
        const auto& u=proj.events[i];
        if(u.empty() || proj.events[j].empty()) return true;
        two.events[0]=u;two.events[1]=proj.events[j];
        two.m=2;
        two.dead.clear();
        Pos after{};after[0]=1;
        if(two.dfs(after)) return true;
        return u[0].bar>=0 && two.dfs({});
    }
    // With different initial bars the two regular languages may have
    // different optional first runs. All subsequent b* attach to the
    // preceding emitted run. Intersect all initial alternatives explicitly.
    bool regex_suffix(int i,int j,int skip) {
        Languages joint;
        auto consume=[&](int a,int skip,bool leading)->bool {
            auto& v=proj.events[a];
            int x=-1,len=0,index=0;
            if(leading) {
                if(skip>=int(v.size()) || v[skip].bar<0) return false;
                x=v[skip].bar;len=1;
            }
            for(int b=skip;b<int(v.size());b++) {
                auto [y,ban]=v[b];
                if(y!=x) {
                    if(len && !joint.add(index++,x,len,ban==x)) return false;
                    x=y;len=0;
                }
                ++len;
            }
            return !len || joint.add(index,x,len,true);
        };
        for(int mask=0;mask<4;mask++) {
            joint.joint.clear();
            if(consume(i,skip,mask&1) && consume(j,0,mask&2)) return true;
        }
        return false;
    }
    bool regex_edge(int i,int j) {
        auto& u=proj.events[i];
        return u.empty() || regex_suffix(i,j,1) || (u.front().bar>=0 && regex_suffix(i,j,0));
    }
    bool classify(Group g) {
        if(nodes==limit) {limited=true;return false;}
        nodes++;
        if(!mode) {
            for(int i=0;i<m;i++) locations[i].clear();
            for(Group a=g;a;a&=a-1)
                for(auto [i,j]:occ[least(a)]) locations[i].push_back(j);
            for(int i=0;i<m;i++) {
                sort(locations[i].begin(),locations[i].end());
                auto& v=proj.events[i];v.clear();
                for(int j:locations[i]) {
                    int prev=j?panel[i][j-1]:p;
                    v.push_back({panel[i][j],has(g,prev)?prev:-1});
                }
            }
        } else proj.project(panel,p,g);
        for(int i=0;i<m;i++) {
            Row& v=labels[i];v.clear();
            for(auto e:proj.events[i]) if(v.empty()||v.back()!=e.card) v.push_back(e.card);
            Row& a=augmented[i];a.clear();
            if(has(g,p) && !v.empty() && v.front()!=p) {
                a.push_back(p);
                a.insert(a.end(),v.begin(),v.end());
            }
        }
        path.adj.fill(0);
        for(int i=0;i<m;i++) for(int j=0;j<m;j++)
            if(i!=j && weak_edge(i,j)) path.adj[i]|=1<<j;
        if(!(mode?path.reverse_check():path.check())) return false;
        ++weak;
        for(int i=0;i<m;i++) {
            for(int next=path.adj[i];next;next&=next-1) {
                int j=__builtin_ctz(next);
                if(!(mode?regex_edge(i,j):edge(i,j))) path.adj[i]^=1<<j;
            }
        }
        if(mode?path.reverse_check():path.check()) {
            ++count[pop(g)];
            keep.emplace_back(g,path.adj);
        }
        return true;
    }
    void descend(Group base,Group allowed) {
        if(pop(base)+2>hi) return;
        while(allowed && !limited) {
            Group x=bit(least(allowed));
            allowed-=x;
            Group next=0;
            for(Group r=allowed;r && !limited;r&=r-1) {
                Group y=bit(least(r));
                if(classify(base|x|y)) next|=y;
            }
            descend(base|x,next);
        }
    }
    void walk(Group g,int next) {
        for(int i=next-1;i>=0 && !limited;i--) {
            Group h=g|bit(i);
            if(classify(h) && pop(h)<hi) walk(h,i);
        }
    }
    void run() {
        path.m=m;
        panel.resize(m);
        for(int i=0;i<m;i++) {
            int len;cin>>len;
            panel[i].resize(len);
            int b=p;
            for(int j=0;j<len;j++) {
                int& x=panel[i][j];cin>>x;
                assert(x!=b);
                b=x;
                occ[x].emplace_back(i,j);
            }
        }
        if(mode) walk(0,n);
        else {
            for(int i=0;i<n;i++) classify(bit(i));
            descend(0,bit(n)-1);
        }
        cout<<limited<<" "<<nodes<<" "<<weak<<" "<<keep.size()<<"\n";
        for(auto& [g,a]:keep) {
            cout<<decimal(g);
            for(int i=0;i<m;i++) cout<<" "<<a[i];
            cout<<"\n";
        }
        cout.flush();
    }
};

int main() {
    ios::sync_with_stdio(false);
    while(1) {
        Consecutive d;
        if(!(cin>>d.mode>>d.n>>d.m>>d.p>>d.hi>>d.limit)) break;
        assert(d.n<=83 && d.m<=9);
        d.run();
    }
    return 0;
}
