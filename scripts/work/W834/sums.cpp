// Three independent periodic lookups. Nonempty masks on distinct triples only.
// W804's binary search with both W816 proof interpreters handles supplied words.
#include "difference.hpp"
#include "../W816/replay.hpp"
#include "../W816/quick.hpp"
#include <iostream>
#include <deque>
#include <tuple>
using namespace std;

constexpr int max_splits=2000000;
struct Triple {
    int a[3];
    U mask;
};
struct Arc3 {int y,z; U s;};
#ifdef STRONG
#include "strong.hpp"
#endif
struct Sums {
#ifdef STRONG
    PairRules extra;
#endif
    int m,n,allowed=max_splits;
    U full;
    vector<Arc3> next[N];
    vector<uint16_t> proof;
    Domains solution;
    int score[N]{}, splits=0, g=0, h=0;
    Budget budget{};
    void setup(const vector<Triple>& edges) {
        full=(1u<<m)-1;
        for(auto e:edges)for(int j=0;j<3;j++){
            int u=e.a[j],v=e.a[(j+1)%3],w=e.a[(j+2)%3];
            score[u]+=10000/(size_of(e.mask)*size_of(e.mask));
            next[u].push_back({v,w,e.mask});
        }
        // Select an informative pair of anchors. Translation is global.
        int best=-1;
        for(auto e:edges) {
            int a=e.a[0],b=e.a[1],v=e.a[2];
            int weight=(score[a]+score[b]+score[v])/size_of(e.mask);
            if(weight>best){best=weight;g=a;h=b;}
        }
#ifdef STRONG
        extra.add(edges,m,false);
        // Prefer anchors that directly restrict many third indices.
        map<pair<int,int>,int> candidate;
        for(auto e:edges)for(int j=0;j<3;j++){
            int u=e.a[j],v=e.a[(j+1)%3],w=e.a[(j+2)%3];
            candidate[{u,v}]+=(m-size_of(e.mask))*(100+score[w]/400);
        }
        best=-1;
        for(auto& [key,weight]:candidate){
            auto [i,j]=key;
            for(int u:{i,j})for(auto arc:extra.binary[u])
                weight+=10*(m-size_of(arc.delta));
            if(weight>best){best=weight;g=i;h=j;}
        }
#endif
        for(int i=0;i<n;i++)sort(next[i].begin(),next[i].end(),[](Arc3 a,Arc3 b){
            return size_of(a.s)<size_of(b.s);
        });
    }
    U subtract(U s,U v) const {
        if(size_of(s)+size_of(v)>m)return full;
        U r=0;
        for(;v;v&=v-1){
            int k=low(v);
            r|=(s>>k)|(s<<(m-k));
            if((r&full)==full)return full;
        }
        return r&full;
    }
    bool visit(Domains d,int root=-1){
        budget.tick();
        bool pending[N]{};
        int q[2][N],top[2]{};
        auto push=[&](int i){
            if(!pending[i]){
                int k=size_of(d[i])>3;
                q[k][top[k]++]=i;pending[i]=true;
            }
        };
        if(root<0){d[g]=d[h]=1;push(g);push(h);}
        else push(root);
        while(top[0]||top[1]){
            int k=top[0]==0;
            int x=q[k][--top[k]];pending[x]=false;
#ifdef STRONG
            for(auto a:extra.binary[x]){
                if(size_of(d[x])+size_of(a.delta)>m)continue;
                U possible=0;
                for(U k=d[x];k;k&=k-1)possible|=extra.roll(a.delta,low(k),m);
                U changed=d[a.v]&possible;
                if(!changed){proof.push_back(0);return false;}
                if(changed!=d[a.v]){d[a.v]=changed;push(a.v);}
            }
#endif
            for(auto arc:next[x]){
                int y=arc.y,z=arc.z;
                if(d[y]==full && d[z]==full)continue;
                U delta=subtract(arc.s,d[x]);
                if(delta==full)continue;
                for(int l=0;l<2;l++){
                    U t=d[y]&subtract(delta,d[z]);
                    if(!t){proof.push_back(0);return false;}
                    if(d[y]!=t){d[y]=t;push(y);}
                    swap(y,z);
                }
            }
        }
        int idx=-1,width=m+1,best=-1;
        for(int i=0;i<n;i++){
            int w=size_of(d[i]);
            if(w<=1||w>width||next[i].empty())continue;
            int val=score[i];
            for(auto a:next[i])val+=20000/(size_of(d[a.y])*size_of(d[a.z]));
            if(w<width||val>best){best=val;width=w;idx=i;}
        }
        if(idx<0){solution=d;return true;}
        if(++splits>allowed)throw Cap{};
        proof.push_back(idx+1);
        for(U b=d[idx];b;b&=b-1){
            d[idx]=b&-b;
            if(visit(d,idx))return true;
        }
        return false;
    }
};

// Check each surviving target value against pairs of source values via forward lists.
// No rotations or search heuristic. Queue order and incident order differ.
struct Confirm {
#ifdef STRONG
    PairRules extra;
#endif
    struct Table { U possible[30]{}; };
    struct Link {int b,c;Table const* test;};
    vector<Link> links[N];
    unordered_map<U,Table> rows;
    int n,m;
    Budget budget{};
    const vector<uint16_t>* stream;
    size_t cursor=0;
    void init(const vector<Triple>& edges,const vector<uint16_t>& data){
        stream=&data;
#ifdef STRONG
        extra.add(edges,m,true);
#endif
        for(auto e:edges){
            auto [it,added]=rows.try_emplace(e.mask);
            if(added)for(int u=0;u<m;u++)for(int x=0;x<m;x++)
                if(e.mask&(1u<<((u+x)%m)))it->second.possible[u]|=1u<<x;
            for(int j=0;j<3;j++)links[e.a[j]].push_back({e.a[(j+2)%3],e.a[(j+1)%3],&it->second});
        }
    }
    void replay(Domains state,int changed=-1){
        budget.tick();
        assert(cursor<stream->size());
        int branch=int((*stream)[cursor++])-1;
        int q[N],i=0,j=0;
        bool dirty[N]{};
        auto enqueue=[&](int a){if(!dirty[a]){q[j++%N]=a;dirty[a]=true;}};
        if(changed>=0)enqueue(changed);
        else for(int a=n-1;a>=0;a--)if(size_of(state[a])==1)enqueue(a);
        while(i<j){
            int u=q[i++%N];dirty[u]=false;
#ifdef STRONG
            for(auto a:extra.binary[u]){
                if(size_of(state[u])+size_of(a.delta)>m)continue;
                U old=state[a.v];
                for(U y=old;y;y&=y-1){
                    bool good=false;
                    for(U x=state[u];x;x&=x-1)
                        if(a.delta&(1u<<((m+low(y)-low(x))%m))){good=true;break;}
                    if(!good)state[a.v]&=~(y&-y);
                }
                if(!state[a.v]){assert(branch<0);return;}
                if(state[a.v]!=old)enqueue(a.v);
            }
#endif
            for(auto e:links[u]){
                int b=e.b,c=e.c;
                int width=size_of(e.test->possible[0]);
                for(int k=0;k<2;k++,swap(b,c)){
                    if(max(size_of(state[u]),size_of(state[b]))+width>m)continue;
                    U before=state[c];
                    U small=state[u],large=state[b];
                    if(size_of(small)>size_of(large))swap(small,large);
                    for(U x=before;x;x&=x-1){
                        bool ok=false;
                        for(U y=small;y;y&=y-1)if(e.test->possible[(low(x)+low(y))%m]&large){
                            ok=true;break;
                        }
                        if(!ok)state[c]&=~(x&-x);
                    }
                    if(state[c]==0){assert(branch<0);return;}
                    if(state[c]!=before)enqueue(c);
                }
            }
        }
        assert(branch>=0 && branch<n && size_of(state[branch])>1);
        for(U x=state[branch];x;x&=x-1){
            state[branch]=x&-x;replay(state,branch);
        }
    }
};

int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int m,nx,ny,nz,q;
    double seconds;
    while(cin>>m>>nx>>ny>>nz>>q>>seconds){
        int n=nx+ny+nz;
        assert(2<=m&&m<=30&&n<=N&&q>0);
        int allowed=max_splits;
#if defined(STRONG) || defined(WEIGHTED)
        cin>>allowed;
#endif
        Domains d;d.fill((1u<<m)-1);
        double start=now(),end=start+seconds;
        int status=-1,splits=0;
        long long nodes=0,replay=0;
        Domains witness{};
        int routes=0;
        if(nz){
            vector<Triple> a(q),b(q);
            for(auto p:{&a,&b})for(auto &e:*p){
                cin>>e.a[0]>>e.a[1]>>e.a[2]>>e.mask;
                assert(e.mask&&!(e.mask>>m)&&0<=e.a[0]&&e.a[0]<nx&&
                       nx<=e.a[1]&&e.a[1]<nx+ny&&nx+ny<=e.a[2]&&e.a[2]<n);
            }
            Sums t{};t.m=m;t.n=n;t.budget.end=end;t.allowed=allowed;
            Confirm y{};y.n=n;y.m=m;y.budget.end=end;
            try{
                t.setup(a);
                if(t.visit(d)){status=1;witness=t.solution;}
                else{
                    auto group=[&](int i){return (i>=nx)+(i>=nx+ny);};
                    assert(group(t.g)!=group(t.h));
                    d[t.g]=d[t.h]=1;
                    y.init(b,t.proof);
#ifdef STRONG
                    assert(t.extra.masks==y.extra.masks);
#endif
                    y.replay(d);
                    assert(y.cursor==t.proof.size());
                    status=0;routes=1;
                }
            }catch(Cap&){}
            nodes=t.budget.nodes;replay=y.budget.nodes;splits=min(allowed,t.splits);
        }else{
            vector<Edge> a(q),b(q);
            for(auto p:{&a,&b})for(auto& e:*p){
                cin>>e.u>>e.v>>e.mask;
                assert(e.mask&&!(e.mask>>m)&&e.u>=0&&e.u<nx&&e.v>=nx&&e.v<n);
            }
            Search t{};t.m=m;t.n=n;t.budget.end=end;
            try{
                t.setup(a);
#ifdef WEIGHTED
                t.limit834=allowed;
                t.select_anchor();
#endif
                if(t.visit(d)){status=1;witness=t.answer;}
                else{
                    Replay y(t.proof);y.n=n;y.m=m;y.budget.end=end;
                    d.fill((1u<<m)-1); // W804 visit mutates d in place.
                    y.init(b,t.roots);
                    for(int i:t.roots)d[i]=1;
                    y.read(d);
                    assert(y.cursor==t.proof.size());replay=y.budget.nodes;routes=1;
                    if(t.roots.size()==1){
                        QuickCheck z{};z.budget.end=end;
                        z.prepare(m,n,b,t.proof);z.read(d,t.roots[0]);
                        assert(z.cursor==t.proof.size()&&replay==z.budget.nodes);
                        routes=2;
                    }
                    status=0;
                }
            }catch(Cap&){}
            nodes=t.budget.nodes;
#ifdef WEIGHTED
            splits=allowed-max(0,t.limit834);
#else
            for(auto x:t.proof)splits+=x!=0;
#endif
        }
        if(now()>end)status=-1;
        if(status==0)assert(nodes==replay);
        cout<<status<<" "<<splits<<" "<<nodes<<" "<<replay<<" "<<routes<<" "<<now()-start;
        if(status==1)for(int i=0;i<n;i++){assert(witness[i]);cout<<" "<<low(witness[i]);}
        cout<<endl;
    }
}
