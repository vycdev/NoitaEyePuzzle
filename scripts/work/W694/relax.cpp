#include "conditional.hpp"

// The graph of shared digrams is fixed on coordinates. Only equality of
// two updated digrams in different panels matters, not their numerical code.
struct Cell {int i,x;};
struct Group {
    vector<Cell> sites;
    vector<int> targets;
    int ways[83]={};
};
vector<Group> groups;
bool single[9][128]={};
mt19937_64 rnd(6945001);
int pick(int n) {return uniform_int_distribution<>(0,n-1)(rnd);}
int choose(int n,int k){assert(k==1||k==2);return k==1?n:n*(n-1)/2;}

void prepare(const Wire& w) {
    int n; cin>>n;
    groups.resize(n);
    int hist[9][83]={}, seen[9][128]={};
    for(int i=0;i<9;i++){
        assert(w[i].size()<128);
        for(int v:w[i]) ++hist[i][v];
    }
    for(auto& g:groups){
        int m; cin>>m;
        g.sites.resize(m);
        int mult[9]={};
        for(auto& cell:g.sites){
            cin>>cell.i>>cell.x;
            ++mult[cell.i];
            assert(!seen[cell.i][cell.x]++);
        }
        for(int v=0;v<83;v++){
            int d=1;
            for(int i=0;i<9;i++) if(mult[i]) d*=choose(hist[i][v],mult[i]);
            if(d) g.targets.push_back(v);
            g.ways[v]=d;
        }
    }
    for(int i=0;i<9;i++){
        for(int x=0;x<(int)w[i].size();x++) if(!seen[i][x]){
            mobile[i].push_back(x);
            single[i][x]=true;
        }
    }
    assert(cin && groups.size()==78);
}

bool slow_geometry(const Wire& w, const Wire& original) {
    // Characterize each cross-panel edge class by its original code.
    int first[K], panel[K];
    fill(panel,panel+K,-1);
    for(int i=0;i<9;i++){
        for(int x=0;x+1<(int)w[i].size();x++){
            if(w[i][x]==w[i][x+1]) return false;
            int k=code(w[i],x), old=code(original[i],x);
            if(panel[k]==-1) {panel[k]=i; first[k]=old;}
            else if(panel[k]==i && first[k]!=old) first[k]=-2;
            else if(panel[k]!=i && first[k]!=old) return false;
        }
    }
    for(const Group& g:groups){
        auto a=g.sites[0];
        for(auto b:g.sites) if(w[a.i][a.x]!=w[b.i][b.x]) return false;
    }
    return true;
}

bool change(State& s, const Group& g, bool audit, const Wire& original, bool& tried){
    const auto a=g.sites[0];
    int u=s.w[a.i][a.x], v=g.targets[pick(int(g.targets.size()))];
    if(u==v || pick(g.ways[u])>=g.ways[v]) return false;
    Cell donors[6];
    int d=0;
    for(int j=0;j<(int)g.sites.size();){
        int i=g.sites[j].i, k=1;
        while(j+k<(int)g.sites.size() && g.sites[j+k].i==i) ++k;
        int n=0, poss[4];
        const auto& row=s.w[i];
        for(int x=0;x<(int)row.size();x++) if(row[x]==v){
            assert(n<4);
            poss[n++]=x;
        }
        assert(n>=k);
        for(int t=0;t<k;t++){
            int index=pick(n), x=poss[index];
            if(!single[i][x]) return false;
            donors[d++]={i,x};
            poss[index]=poss[--n];
        }
        j+=k;
    }
    assert(d==(int)g.sites.size() && d<=5);
    tried=true;
    // Remove all affected digrams first, without counting neighbours twice.
    struct Edge {int i,x,old,now;};
    Edge edges[20];
    int count=0;
    auto collect=[&](Cell b){
        int i=b.i;
        for(int x:{b.x-1,b.x}){
            if(x<0 || x+1>=(int)s.w[i].size()) continue;
            bool present=false;
            for(int h=0;h<count;h++) if(edges[h].i==i && edges[h].x==x) present=true;
            if(!present){
                int old=code(s.w[i],x);
                edges[count++]={i,x,old,-1};
                s.update(i,old,-1);
            }
        }
    };
    for(int k=0;k<d;k++) {collect(g.sites[k]); collect(donors[k]);}
    auto assign=[&](int source,int dest){
        for(int k=0;k<d;k++){
            auto c=g.sites[k],t=donors[k];
            s.w[c.i][c.x]=dest;
            s.w[t.i][t.x]=source;
        }
    };
    assign(u,v);
    bool ok=true;
    for(int k=0;k<count && ok;k++){
        Edge& e=edges[k];
        e.now=code(s.w[e.i],e.x);
        // Any previously equal digram in another panel changed too.
        if(e.now%84==0 || (s.mask[e.now]&~(1<<e.i))) ok=false;
        for(int h=0;h<k;h++){
            const Edge& prev=edges[h];
            if(prev.i!=e.i && ((prev.old==e.old)!=(prev.now==e.now))) ok=false;
        }
    }
    if(audit) assert(slow_geometry(s.w,original)==ok);
    if(!ok) assign(v,u);
    for(int k=0;k<count;k++){
        const auto& e=edges[k];
        s.update(e.i,ok?e.now:e.old,1);
    }
    return ok;
}

struct Counts {int step=0, accepted=0, cls=0, tried=0, changed=0;};
void walk(State& s,int length,bool audit,const Wire& w,Counts& t){
    for(int k=0;k<length;k++){
        t.step++;
        if(pick(2)){
            const Group& g=groups[pick(int(groups.size()))];
            bool tried=false;
            t.cls++;
            if(change(s,g,audit,w,tried)) t.changed++;
            t.tried+=tried;
        }else{
            int i=pick(9), n=int(mobile[i].size());
            int x=mobile[i][pick(n)], y=mobile[i][pick(n)];
            bool expected=audit && s.slow(i,x,y);
            bool updated=s.attempt(i,x,y);
            if(audit) assert(expected==updated);
            t.accepted+=updated;
        }
    }
    if(audit){
        State copy(s.w);
        assert(copy.freq==s.freq && copy.mask==s.mask && slow_geometry(s.w,w));
    }
}

int main(){
    Wire w;
    for(auto& row:w){
        int n;cin>>n;row.resize(n);
        for(int& v:row) cin>>v;
    }
    prepare(w);
    State hub(w);
    Counts trace, total;
    walk(hub,8192,true,w,trace);
    for(int k=0;k<20000;k++){
        State endpoint=hub;
        if(k>0) walk(endpoint,8192,k<=3,w,k<=3?trace:total);
        for(const auto& row:endpoint.w) for(int x:row) cout<<x<<' ';
        cout<<'\n';
        if(k && k%5000==0) cerr<<k<<" endpoints\n";
    }
    for(auto t:{trace,total})
        cout<<t.step<<' '<<t.accepted<<' '<<t.cls<<' '<<t.tried<<' '<<t.changed<<'\n';
}
