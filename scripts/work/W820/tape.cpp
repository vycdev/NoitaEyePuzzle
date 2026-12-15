#include "graphs.hpp"
#include <map>
#include <set>
#include <queue>

struct Stop {};
struct Point { int r,j,x,t; };
struct Query {
    int T,q,R,n;
    List name,size;
    vector<Point> events;
    bool read(){
        int k;
        if(!(cin>>T>>q>>R>>n>>k))return false;
        name.resize(n);
        size.assign(n,0);
        for(int& v:name){cin>>v;++size[v];}
        events.clear();
        for(int i=0;i<k;i++){
            int y,x,t;cin>>y>>x>>t;
            events.push_back({y,name[y],x,t});
        }
        assert(cin && *max_element(size.begin(),size.end())<=10);
        return true;
    }
};

// Direct constraints on scalar cells. Equality to one representative
// per rank, distinct demand between all representatives.
struct Direct {
    using Edge=tuple<int,int,int,bool>;
    const Query& a;
    int D=1;
    List left;
    U bins[11][10]{},all;
    struct Arc {int x,y;U allow[64]{};};
    vector<Arc> arcs;
    vector<List> index;
    List result;
    int ticks=0,cap;
    bool failed=false;
    explicit Direct(const Query &v,int limit):a(v),index(v.T),cap(limit){
        for(int m:a.size)if(m>1)D=lcm(D,2*(m-a.R));
        set<int> cuts{0};
        for(int m:a.size)if(m>1)for(int j=1;j<m;j++)cuts.insert((2*j-a.R)*D/(2*(m-a.R)));
        left.assign(cuts.begin(),cuts.end());
        assert(left.size()<64);
        all=(U(1)<<left.size())-1;
        for(int m:a.size)if(m)for(int i=0;i<int(left.size());i++)
            bins[m][bin(left[i],m,D,a.R)]|=U(1)<<i;
        map<pair<int,int>,map<int,int>> first;
        set<Edge> rules;
        for(auto e:a.events){
            int m=a.size[e.j];if(m==1)continue;
            auto &seen=first[{e.x%a.q,e.j}];
            if(seen.count(e.r))rules.emplace(e.t,seen[e.r],m,true);
            else{
                for(auto kv:seen)rules.emplace(e.t,kv.second,m,false);
                seen[e.r]=e.t;
            }
        }
        map<pair<int,int>,int> lookup;
        for(auto [x,y,m,same]:rules){
            if(x==y){
                failed|=!same;continue;
            }
            for(int j=0;j<2;j++,swap(x,y)){
                auto id=make_pair(x,y);
                if(!lookup.count(id)){
                    int k=arcs.size();
                    lookup[id]=k;
                    arcs.push_back({x,y});
                    index[x].push_back(k);
                    fill_n(arcs.back().allow,left.size(),all);
                }
                auto& edge=arcs[lookup[id]];
                for(int t=0;t<int(left.size());t++){
                    U set=bins[m][bin(left[t],m,D,a.R)];
                    edge.allow[t]&=same?set:~set;
                }
            }
        }
    }
    bool search(vector<U> dom,int seed){
        if(++ticks>cap)throw Stop();
        queue<int> pending;
        if(seed<0)for(int t=0;t<a.T;t++)pending.push(t);
        else pending.push(seed);
        while(!pending.empty()){
            int x=pending.front();pending.pop();
            for(int idx:index[x]){
                const auto &arc=arcs[idx];
                U allow=0;
                for(U f=dom[x];f && allow!=all;f&=f-1)allow|=arc.allow[__builtin_ctzll(f)];
                U after=dom[arc.y]&allow;
                if(!after)return false;
                if(after!=dom[arc.y]){dom[arc.y]=after;pending.push(arc.y);}
            }
        }
        int best=-1,score=0;
        for(int t=0;t<a.T;t++)if(dom[t]&(dom[t]-1)){
            int open=0;
            for(int i:index[t]){
                const auto &e=arcs[i];
                for(U f=dom[t];f;f&=f-1)if(dom[e.y]&~e.allow[__builtin_ctzll(f)]){++open;break;}
            }
            int v=open*100/__builtin_popcountll(dom[t]);
            if(v>score){best=t;score=v;}
        }
        if(best<0){
            for(auto x:dom)result.push_back(left[__builtin_ctzll(x)]);
            return true;
        }
        for(U f=dom[best];f;f&=f-1){
            dom[best]=f&-f;
            if(search(dom,best))return true;
        }
        return false;
    }
    int solve(){
        try{return !failed && search(vector<U>(a.T,all),-1);}catch(Stop&){return -1;}
    }
};

// Independent variables for connected components of equal ordinals
// at one size. Only the common-tape test links sizes, via overlap of
// the corresponding half-open intervals at each clock.
struct Components {
    const Query &a;
    int cap,ticks=0;
    List parent;
    struct Variable {int size;List times,adj;};
    vector<Variable> vars;
    bool failed=false;
    int root(int i){return parent[i]==i?i:parent[i]=root(parent[i]);}
    Components(const Query& z,int limit):a(z),cap(limit),parent(11*z.T){
        iota(parent.begin(),parent.end(),0);
        vector<vector<Point>> classes(a.q);
        for(auto e:a.events)classes[e.x%a.q].push_back(e);
        vector<pair<int,int>> different;
        for(const auto& row:classes)for(auto e:row)for(auto f:row){
            if(e.j!=f.j || e.t>f.t || a.size[e.j]==1)continue;
            int k=a.size[e.j]*a.T;
            if(e.r==f.r)parent[root(e.t+k)]=root(f.t+k);
            else different.emplace_back(e.t+k,f.t+k);
        }
        map<int,int> ids;
        for(auto [i,j]:different){
            i=root(i);j=root(j);
            if(i==j){failed=true;continue;}
            for(int k:{i,j})if(!ids.count(k)){
                int m=k/a.T;
                Variable var{m,{},{}};
                for(int t=0;t<a.T;t++)if(root(t+m*a.T)==k)var.times.push_back(t);
                ids[k]=vars.size();
                vars.push_back(var);
            }
            vars[ids[i]].adj.push_back(ids[j]);vars[ids[j]].adj.push_back(ids[i]);
        }
        // Equality-only components may be needed to link two other sizes.
        for(int m=2;m<=10;m++){
            map<int,List> members;
            for(int t=0;t<a.T;t++)members[root(m*a.T+t)].push_back(t);
            for(auto &[k,L]:members)if(L.size()>1 && !ids.count(k))vars.push_back({m,L,{}});
        }
        for(auto &var:vars){
            sort(var.adj.begin(),var.adj.end());
            var.adj.erase(unique(var.adj.begin(),var.adj.end()),var.adj.end());
        }
    }
    // D=5040, a common multiple of twice every size through 10.
    static constexpr int D=5040;
    List answer;
    bool search(List allowed,bool coupled){
        if(++ticks>cap)throw Stop();
        int best=-1,score=0;
        for(;;){
            bool changed=false;
            for(int i=0;i<int(vars.size());i++)if(__builtin_popcount(allowed[i])==1){
                for(int j:vars[i].adj)if(allowed[j]&allowed[i]){
                    allowed[j]&=~allowed[i];changed=true;
                    if(!allowed[j])return false;
                }
            }
            if(coupled){
                List possible(a.T, D),lower(a.T,0);
                for(int i=0;i<int(vars.size());i++){
                    int m=vars[i].size;
                    int factor=D/(2*(m-a.R));
                    int lo=(2*__builtin_ctz(allowed[i])-a.R)*factor;
                    int hi=(2*(32-__builtin_clz(allowed[i]))-a.R)*factor;
                    for(int t:vars[i].times){
                        lower[t]=max(lower[t],lo);
                        possible[t]=min(possible[t],hi);
                        if(lower[t]>=possible[t])return false;
                    }
                }
                for(int i=0;i<int(vars.size());i++){
                    auto &v=vars[i];
                    int factor=D/(2*(v.size-a.R));
                    int lo=0,hi=D;
                    // Need the same digit on all clocks of this component.
                    // Each bin must overlap every clock interval separately.
                    for(int t:v.times){lo=max(lo,lower[t]);hi=min(hi,possible[t]);}
                    int keep=allowed[i];
                    for(int f=allowed[i];f;f&=f-1){
                        int j=__builtin_ctz(f);
                        if((2*j-a.R)*factor>=hi || (2*j+2-a.R)*factor<=lo)keep&=~(1<<j);
                    }
                    if(!keep)return false;
                    if(allowed[i]!=keep){changed=true;allowed[i]=keep;}
                }
            }
            if(!changed)break;
        }
        for(int i=0;i<int(vars.size());i++){
            int n=__builtin_popcount(allowed[i]);
            if(n<=1)continue;
            int weight=100*(1+int(vars[i].times.size()+vars[i].adj.size()))/(n-1);
            if(weight>score){best=i;score=weight;}
        }
        if(best<0){
            answer=allowed;return true;
        }
        for(int f=allowed[best];f;f&=f-1){
            allowed[best]=f&-f;
            if(search(allowed,coupled))return true;
        }
        return false;
    }
    int solve(bool coupled){
        if(failed)return 0;
        List allowed;
        for(auto& v:vars)allowed.push_back((1<<v.size)-1);
        try{
            if(!search(allowed,coupled))return 0;
            for(int i=0;i<int(vars.size());i++)for(int j:vars[i].adj)assert(answer[i]!=answer[j]);
            List digits(11*a.T);
            for(int i=0;i<int(vars.size());i++)
                for(int t:vars[i].times)digits[vars[i].size*a.T+t]=__builtin_ctz(answer[i]);
            map<tuple<int,int,int>,int> named,reverse;
            for(auto e:a.events){
                int y=e.r,h=e.x%a.q,o=digits[a.size[e.j]*a.T+e.t];
                auto key=make_tuple(h,e.j,y), rev=make_tuple(h,e.j,o);
                assert(!named.count(key) || named[key]==o);
                assert(!reverse.count(rev) || reverse[rev]==y);
                named[key]=o;reverse[rev]=y;
            }
            return 1;
        }catch(Stop&){return -1;}
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int cap;
    Query a;
    while(cin>>cap && a.read()){
        Direct x(a,cap);
        Components y(a,cap);
        int free=y.solve(false);
        int initial=y.ticks;
        y.ticks=0;
        int b=free==0?0:y.solve(true);
        int d=x.solve();
        assert(d==b || min(d,b)<0);
        cout<<free<<' '<<d<<' '<<b<<' '<<x.ticks<<' '<<initial<<' '<<y.ticks<<' '<<x.D;
        for(int v:x.result)cout<<' '<<v;
        cout<<'\n';
    }
}
