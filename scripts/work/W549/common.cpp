// Count common-repertoire candidates on synthetic domains only.
// No candidate alphabet, recovered chart or matching is returned.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdio>
#include <map>
#include <tuple>
#include <vector>
#include <cstdint>
using namespace std;
using M=__uint128_t;
using I=uint64_t;
using Lines=array<M,83>;
int pop(M x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
int first(M x){return uint64_t(x)?__builtin_ctzll(x):64+__builtin_ctzll(x>>64);}
M one(int i){return M(1)<<i;}
struct Graph {
    Lines out{},in{};
    void add(int i,int j){if(i!=j){out[i]|=one(j);in[j]|=one(i);}}
};
struct Degrees {
    array<int,83> a{},b{},c{},d{};
    Degrees(const Graph&g,int n){
        for(int i=0;i<n;i++){
            a[i]=pop(g.out[i]);b[i]=pop(g.in[i]);
            c[i]=pop(g.out[i]&g.in[i]);d[i]=pop(g.out[i]|g.in[i]);
        }
        for(auto p:{&a,&b,&c,&d}) sort(p->begin(),p->begin()+n);
    }
    bool fits(const Degrees &v,int n,bool rev)const{
        for(int i=0;i<n;i++){
            if(a[i]>(rev?v.b[i]:v.a[i]) || b[i]>(rev?v.a[i]:v.b[i]) ||
                    c[i]>v.c[i] || d[i]>v.d[i])return false;
        }
        return true;
    }
};
struct Node {
    I count=0;
    M possible=0,forced=0;
    Node *lo=nullptr,*hi=nullptr;
};
struct Totals {
    I visited=0,pruned=0,grouped=0,passed=0,checks=0;
};
struct Search {
    int n,q;
    bool backwards;
    M all;
    Degrees need;
    Lines reach{},future{};
    array<int,6889> dest{},source{};
    array<vector<pair<int,M>>,83> incoming;
    map<tuple<int,int,M,int>,Node> nodes;
    Node good{1,0,0,nullptr,nullptr};
    I limit=50000000;
    int order(int i)const{return backwards?n-1-i:i;}
    Search(int n,int q,bool back,const Graph&d,const vector<int>&p):n(n),q(q),backwards(back),
        all(one(n)-1),need(d,n){
        assert(int(p.size())==n*n);
        array<Lines,83> bits{};
        for(int i=0;i<n*n;i++){
            int y=p[i];
            dest[i]=y;source[y]=i;
            reach[i/n]|=one(y/n);
            if(y/n!=y%n) bits[y/n][i/n]|=one(i%n);
        }
        for(int i=0;i<n;i++)for(int j=0;j<n;j++)
            if(bits[i][j])incoming[i].push_back({j,bits[i][j]});
        M left=0;
        for(int i=n-1;i>=0;i--){
            future[i]=left;
            left|=reach[order(i)];
        }
        assert(left==all);
    }
    Node *build(int i,int rem,M seen,int holes){
        if(rem<0 || rem>n-i || holes<0)return nullptr;
        if(i==n)return holes==0?&good:nullptr;
        auto inserted=nodes.emplace(make_tuple(i,rem,seen,holes),Node{});
        Node &v=inserted.first->second;
        if(inserted.second){
            int a=order(i);
            M forgotten=reach[a]&~future[i];
            v.lo=build(i+1,rem,seen&future[i],holes-pop(forgotten&~seen));
            v.hi=build(i+1,rem-1,(seen|reach[a])&future[i],holes);
            v.forced=all;
            if(v.lo){
                v.possible|=v.lo->possible;v.forced&=v.lo->forced;
                v.count+=v.lo->count;
            }
            if(v.hi){
                v.possible|=one(a)|v.hi->possible;v.forced&=one(a)|v.hi->forced;
                v.count+=v.hi->count;
            }
        }
        return v.count?&v:nullptr;
    }
    Graph graph(M chosen) const{
        Graph g;
        for(M a=chosen;a;a&=a-1){
            int offset=first(a)*n;
            for(M b=chosen;b;b&=b-1){
                int y=dest[offset+first(b)];
                g.add(y/n,y%n);
            }
        }
        return g;
    }
    bool possible(M s,bool rev) const{
        // Cumulative observed degree counts bound how many legal rows
        // may have capacity < 1, < 2, ... . Stop at the first deficit.
        const auto &target=rev?need.b:need.a;
        int hist[84]={};
        for(int i=0;i<n;i++){
            int value=0;
            for(auto &entry:incoming[i])
                if(s&one(entry.first))value+=pop(s&entry.second);
            ++hist[value];
            if(value<target[0] || (value==0 && hist[0]<n+1 && target[hist[0]-1]>0))return false;
            if(value<=2){
                int small=hist[0]+hist[1]+(value==2?hist[2]:0);
                if(target[small-1]>max(value,1))return false;
            }
        }
        int j=0;
        for(int i=0;i<n;i++)if(hist[i]){
            j+=hist[i];if(target[j-1]>i)return false;
        }
        return true;
    }
    bool fits(M s,bool rev,bool verify=false)const{
        Graph g=graph(s);
        if(verify){
            Graph h;
            for(int y=0;y<n*n;y++){
                int x=source[y];
                if((s&one(x/n)) && (s&one(x%n)))h.add(y/n,y%n);
            }
            assert(g.out==h.out && g.in==h.in);
        }
        return need.fits(Degrees(g,n),n,rev);
    }
    void visit(int i,Node *v,M selected,bool rev,Totals &t){
        if(!v || !limit)return;
        M hi=selected|v->possible;
        M lo=selected|v->forced;
        if(v->count==1){
            assert(hi==lo && pop(hi)==q);
            t.visited++;limit--;
            if(!possible(hi,rev))return;
            bool check=(t.checks++%10000==0);
            t.passed+=fits(hi,rev,check);
            return;
        }
        if(!possible(hi,rev)){
            t.pruned+=v->count;return;
        }
        if(v->count>500 && pop(lo)>=q-2 && fits(lo,rev)){
            t.passed+=v->count;t.grouped+=v->count;return;
        }
        visit(i+1,v->lo,selected,rev,t);
        visit(i+1,v->hi,selected|one(order(i)),rev,t);
    }
};

int tiny(){
    int tests=0;
    for(int n=2;n<=7;n++)for(int k=0;k<n*n;k++){
        vector<int> p;
        for(int i=0;i<n*n;i++)p.push_back((k+n*n-i)%(n*n));
        Graph target;
        for(int i=0;i<n;i++)if((i+k)%3)target.add(i,(i+1)%n);
        for(int q=1;q<=n;q++){
            Search a(n,q,k%2,target,p);
            for(int holes:{0,1})for(bool rev:{true,false}){
                int count=0,pass=0;
                for(int s=0;s<(1<<n);s++)if(pop(s)==q){
                    M seen=0;
                    for(int i=0;i<n;i++)if(s>>i&1)seen|=a.reach[i];
                    if(n-pop(seen)==holes){
                        count++;pass+=a.fits(s,rev,true);
                    }
                }
                Node *root=a.build(0,q,0,holes);
                assert((root?root->count:0)==I(count));
                Totals t;
                a.visit(0,root,0,rev,t);
                assert(t.passed==I(pass) && t.visited+t.pruned+t.grouped==I(count));
                tests++;
            }
        }
    }
    return tests;
}
int main(int argc,char**argv){
    assert(argc==2);
    bool reverse=argv[1][0]=='1';
    Graph demand;
    int size;
    if(scanf("%d",&size)!=1)return 1;
    for(int i=0;i<size;i++){
        int a,b;
        if(scanf("%d%d",&a,&b)!=2)return 1;
        demand.add(a,b);
    }
    printf("%d\n",tiny());
    for(int k:{-4649,9194,-9194}){
        vector<int> p(6889);
        for(int &x:p)if(scanf("%d",&x)!=1)return 1;
        Search a(83,30,reverse,demand,p);
        // Positive supplied-repertoire subgraph under an affine chart.
        M subset=(one(30)-1);
        Graph planted=a.graph(subset),renamed;
        for(int i=0;i<83;i++)for(int j=0;j<83;j++)
            if(planted.out[i]&one(j))renamed.add((9*i+4)%83,(9*j+4)%83);
        assert(Degrees(renamed,83).fits(Degrees(planted,83),83,false));
        assert(a.fits(subset,false,true)==a.need.fits(Degrees(planted,83),83,false));
        for(auto opt:{pair<int,bool>(0,true),{0,false},{1,false}}){
            int h=opt.first;
            bool rev=opt.second;
            Node *node=a.build(0,30,0,h);
            Totals t;
            a.visit(0,node,0,rev,t);
            auto count=node?node->count:0;
            assert(!a.limit || t.visited+t.pruned+t.grouped==count);
            printf("%d %d %d %llu %llu %llu %llu %llu %llu\n",k,h,int(rev),count,t.visited,t.pruned,t.grouped,t.passed,t.checks);
            fflush(stdout);
        }
    }
}
