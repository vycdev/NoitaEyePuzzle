// Necessary conditions only. No ranking or reconstruction.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
#include <chrono>
using namespace std;
using Row=array<int,5>;
using U=uint32_t;
using Wide=uint64_t;
constexpr U all=(1u<<30)-1;
constexpr int N=136;
int width=30;
U domain=all;
struct Rule { Row a,b; int sign; };
struct Edge {int p,q,lo;};
struct Graph {
    int y[N], n;
    Edge edges[N];
    int degree[N], near[N][14];
    void make(const Rule& r){
        fill(degree,degree+n,0);
        for(int i=0;i<n;++i){
            int p=i-1-r.a[i%5], q=i-1-r.b[i%5];
            edges[i]={p,q,min(p,q)};
            if(min(p,q)<0) continue;
            for(int j:{i,p,q}){
                assert(degree[j]<14);
                near[j][degree[j]++]=i;
            }
        }
    }
};
// Binary Minkowski sum, positions at most 58.
inline Wide sums(U a,U b){
    if(__builtin_popcount(a)>__builtin_popcount(b)) swap(a,b);
    Wide out=0;
    while(a){ out|=Wide(b)<<__builtin_ctz(a); a&=a-1; }
    return out;
}
inline U reflect(U m){ return __builtin_bitreverse32(m)>>(32-width); }
// For x + b + c = z mod 83, find supported x.
inline U supported(int z,U b,U c){
    Wide w=__builtin_bitreverse64(sums(b,c));
    U m=(z<=63 ? w>>(63-z) : w<<(z-63));
    if(z<=3*width-86) m|=w<<(z+20);
    return m&domain;
}
struct Solver {
    U d[N];
    bool queued[N];
    int stack[N],size,first,last;
    const Graph& g;
    int sign;
    Solver(const Graph& graph,int s):g(graph),sign(s){}
    void push(int i){
        if(!queued[i]) {queued[i]=true;stack[size++]=i;}
    }
    bool narrow(int j,U mask,int from){
        U next=d[j]&mask;
        if(!next) return false;
        if(next!=d[j]){
            d[j]=next;
            for(int k=0;k<g.degree[j];++k){
                int t=g.near[j][k];
                if(t!=from && t<=last && g.edges[t].lo>=first) push(t);
            }
        }
        return true;
    }
    bool revise(int i){
        const auto [p,q,lo]=g.edges[i];
        int z=g.y[i];
        if(p==q){
            if(sign<0) return z<width && narrow(i,1u<<z,i);
            U a=0,b=0;
            for(U m=d[p];m;m&=m-1){
                int w=__builtin_ctz(m);
                int v=(z+83-2*w)%83;
                if(v<width && (d[i]>>v&1)){a|=1u<<v;b|=1u<<w;}
            }
            return narrow(i,a,i) && narrow(p,b,i);
        }
        U a=d[i], b=d[p], c=d[q];
        if(sign<0){ c=reflect(c); z=(z+width-1)%83; }
        U ma=supported(z,b,c);
        if(!narrow(i,ma,i))return false;
        U mb=b==a ? ma : supported(z,a,c);
        if(!narrow(p,mb,i))return false;
        U mc=c==a ? ma : c==b ? mb : supported(z,a,b);
        return narrow(q,sign<0?reflect(mc):mc,i);
    }
    int reach(int start,int stop){
        first=start; size=0;
        fill(queued+start,queued+stop,false);
        for(last=start;last<stop;last++){
            d[last]=domain;
            if(g.edges[last].lo<first)continue;
            push(last);
            while(size){
                int t=stack[--size]; queued[t]=false;
                if(!revise(t))return last-start;
            }
        }
        return stop-start;
    }
};
vector<Row> variants(Row r){
    sort(r.begin(),r.end());
    Row c; c.fill(r[2]);
    vector<Row> v{c};
    do {v.push_back(r);}while(next_permutation(r.begin(),r.end()));
    return v;
}
pair<int,int> screen(Graph& g,int s,bool plain){
    int next=0,count=0,maximum=0;
    Solver solver(g,s);
    for(int i=0;i<g.n;i++){
        if(i!=next && (maximum>=60 || g.n-i<=maximum))continue;
        int stop=i==next ? g.n : min(i+60,g.n);
        int n=0;
        if(plain)n=solver.reach(i,stop);
        else{
            for(int j=i;j<stop;++j){
                auto [p,q,lo]=g.edges[j];
                if(lo>=i && (g.y[j]+166-g.y[p]-s*g.y[q])%83>=width)break;
                ++n;
            }
        }
        maximum=max(maximum,min(n,60));
        if(i==next){
            next=i+n+1;
            count+=next<=g.n;
        }
    }
    return {count,maximum};
}
#ifndef AS_LIBRARY
int main(int argc,char** argv){
    auto start=chrono::steady_clock::now();
    if(argc>1){
        int n,s;
        while(cin>>width>>n>>s){
            domain=(1u<<width)-1;
            Rule r; r.sign=s;
            for(int& v:r.a)cin>>v;
            for(int& v:r.b)cin>>v;
            Graph g; g.n=n;
            for(int j=0;j<n;j++)cin>>g.y[j];
            g.make(r);
            auto [c,m]=screen(g,s,true);
            auto [d,l]=screen(g,s,false);
            cout<<c<<" "<<m<<" "<<d<<" "<<l<<"\n";
        }
        return 0;
    }
    Graph graphs[9];
    for(auto& g:graphs){
        cin>>g.n;
        assert(g.n>0 && g.n<=N);
        for(int j=0;j<g.n;j++)cin>>g.y[j];
    }
    assert(cin);
    for(auto a:variants({7,3,7,4,9}))
    for(auto b:variants({4,0,11,8,5}))
    for(auto r:{Rule{a,b,1},Rule{a,b,-1},Rule{b,a,-1}}){
        for(auto& g:graphs){
            g.make(r);
            for(bool plain:{true,false}){
                auto [c,m]=screen(g,r.sign,plain);
                cout<<c<<" "<<m<<" ";
            }
        }
        cout<<"\n";
    }
    cerr<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<" seconds\n";
}
#endif
