#pragma once
#define main unused_w700_main
#include "../W700/history.cpp"
#undef main
#include <ctime>
#include <deque>
#include <fstream>
#include <functional>
#include <unordered_set>

using Runs=vector<Interval>;
using Domains=array<Wide,83>;
inline double cpu(){return double(clock())/CLOCKS_PER_SEC;}
inline int bitcount(Wide x){return __builtin_popcountll(Word(x))+__builtin_popcountll(Word(x>>64));}
inline int lowbit(Wide x){assert(x);return Word(x)?__builtin_ctzll(Word(x)):64+__builtin_ctzll(Word(x>>64));}
inline Wide span(int a,int b){assert(0<=a && a<=b && b<=82);return (Wide(2)<<b)-(Wide(1)<<a);}
inline bool member(const Mask& m,int i){return (m[i/64]>>(i%64))&1;}
inline void add(Runs& a,int l,int h){
    if(l>h) return;
    if(!a.empty() && l<=a.back().second+1 && l>=a.back().first)
        a.back().second=max(a.back().second,h);
    else a.emplace_back(l,h);
}
inline void normalize(Runs& a){
    sort(a.begin(),a.end());
    int n=0;
    for(auto [l,h]:a){
        if(!n || a[n-1].second+1<l) a[n++]={l,h};
        else a[n-1].second=max(a[n-1].second,h);
    }
    a.resize(n);
}
inline void insertMask(Runs& a,Wide m,int base){
    while(m){
        int l=lowbit(m), h=l+lowbit(~(m>>l))-1;
        add(a,base+l,base+h);
        m&=~span(l,h);
    }
}

// Slot of an original coordinate before the next instruction.
// The toy version uses the same algorithms with a shorter periodic tape.
struct Orbit{
    int P,K;
    vector<vector<Byte>> slot;
    Orbit(const vector<Interval>& tape,int period,int maxCount=0):P(period),K(maxCount?maxCount:int(tape.size())),
            slot(K+1,vector<Byte>(P)){
        Wire d(K+1);
        iota(d.begin(),d.end(),0);
        for(int t=0;t<P;t++){
            for(int i=0;i<=K;i++) slot[d[i]][t]=i;
            auto [a,b]=tape[t%tape.size()];
            if(b) swap(d[a],d[b]);
        }
        for(int i=0;i<=K;i++) assert(d[i]==i);
    }
    int rank(int x,int t)const{return slot[x][t%P];}
    Domains fresh()const{Domains d; d.fill(span(0,K)); return d;}
};
inline vector<Interval> tapeOf(const Record& rec,int dr){
    vector<Interval> tape;
    for(int k=0;k<82;k++) tape.emplace_back(82-k,rec.j[k]);
    if(dr<0) reverse(tape.begin(),tape.end());
    return tape;
}
inline Packet requests(const Record& rec,int id,const vector<Wire>& lines){
    Packet packet;
    for(int m=0;m<9;m++) packet[m]=coordinates(rec,lines[m],1+2*(id/2),id%2,false);
    return packet;
}

constexpr int reducedTicks=turns*79, reducedWords=(reducedTicks+63)/64;
// W700's 0..82 dilation with a shorter periodic bit string.
inline bool compressedReduce(Mask& m,const Mask& bank){
    constexpr int n=reducedWords, k=reducedTicks%64;
    static_assert(k==60);
    m[n-1]=(m[n-1]&((Word(1)<<k)-1))|(m[0]<<k);
    m[n]=(m[0]>>(64-k))|(m[1]<<k);
    m[n+1]=(m[1]>>(64-k))|(m[2]<<k);
    Word found=0;
    for(int j=0;j<n;j++){
        Word u=m[j],v=m[j+1],w=m[j+2];
        Word prefix=u?ones>>__builtin_clzll(u):0;
        int from=v?__builtin_ctzll(v)-18:(w?46+__builtin_ctzll(w):64);
        Word suffix=from<=0?ones:from<64?ones<<from:0;
        m[j]=(prefix|suffix)&bank[j];
        found|=m[j];
    }
    return found;
}

// Time variable 0 is before the first requests. Variable v is just
// AFTER the count of request v, hence shared by all of v's children.
// An edge to a leaf is already checked by membership at its parent.
struct Problem{
    const Orbit& a;
    Tree tree;
    Wire parent,x,edges;
    vector<Mask> good;
    int N;
    Problem(const Orbit& o,const Packet& p,const Blocks& b):
        a(o),tree(p,false),N(tree.nodes.size()){
        parent.resize(N); x.resize(N); good.resize(N);
        for(int v=0;v<N;v++){
            for(int i:tree.nodes[v].children) parent[i]=v;
            if(v) x[v]=tree.nodes[v].ask[0];
            if(v && !tree.nodes[v].children.empty()) edges.push_back(v);
        }
        for(int v=N-1;v>=0;v--){
            for(int i:tree.nodes[v].children){
                Mask m;
                if(good[i].empty()) m=b[x[i]];
                else if(a.P==ticks && a.K==82){
                    m=good[i];
                    reduce(m,b[x[i]]);
                }else if(a.P==reducedTicks && a.K==82){
                    m=good[i];
                    compressedReduce(m,b[x[i]]);
                }else{
                    m=b[x[i]];
                    for(int t=0;t<a.P;t++){
                        bool yes=false;
                        for(int k=0;k<=a.K;k++) yes|=member(good[i],(t+k)%a.P);
                        if(!yes) m[t/64]&=~(Word(1)<<(t%64));
                    }
                }
                if(good[v].empty()) good[v]=std::move(m);
                else for(size_t j=0;j<m.size();j++) good[v][j]&=m[j];
            }
        }
    }

    // Legal advance mask from one exact earlier tick.
    Wide allowed(int v,int t)const{
        int u=t%a.P;
        if(a.K!=82 || u+82>=a.P){
            Wide d=0;
            for(int k=0;k<=a.K;k++) d|=Wide(member(good[v],(u+k)%a.P))<<k;
            return d;
        }
        auto p=good[v].data()+u/64;
        int off=u%64;
        Wide d=((Wide(p[1])<<64)|p[0])>>off;
        if(off>45) d|=Wide(p[2])<<(128-off);
        return d&span(0,82);
    }
    // Reach child via arbitrary [0,K] advances. Keep unrolled ticks so
    // subtraction is exact even across a cycle boundary.
    Runs expand(const Runs& prev,int v)const{
        Runs out;
        int next=0;
        for(auto [l,h]:prev){
            l=max(l,next); h+=a.K;
            for(int t=l;t<=h;){
                int n=min(a.K,h-t);
                insertMask(out,allowed(v,t)&span(0,n),t);
                t+=n+1;
            }
            next=h+1;
        }
        return out;
    }
};

// Union of shifts by 0..k (up for values, down for possible offsets).
template<bool up> inline Wide spread(Wide x,int k){
    int done=0;
    while(done<k){
        int n=min(k-done,done+1);
        x|=up?x<<n:x>>n;
        done+=n;
    }
    return x;
}

struct Bound{
    const Problem& q;
    vector<Runs> times;
    Domains domain;
    int fail=0,steps=0,changed=0,rounds=0;
    Wide active=~Wide(0);
    int slack;
    Bound(const Problem& problem,int l,int h,int k=0):q(problem),times(q.N),domain(q.a.fresh()),slack(k){
        if(k) domain.fill(span(0,q.a.K-k));
        times[0]={{l,h}};
        for(int v:q.edges){
            int p=q.parent[v];
            times[v]=q.expand(times[p],v);
            assert(!times[v].empty());
        }
    }
    // Project one relation (t,r(t),s,f(r)=s-t). Changes to f(r)
    // from this edge are sound only if all surviving pairs require r.
    int previous(int p)const{
        if(!p) return 0;
        int r=0;
        for(auto [l,h]:times[q.parent[p]]) for(int t=l;t<=h;t++){
            int y=q.a.rank(q.x[p],t);
            if(r && r!=y) return -1;
            r=y;
        }
        return r;
    }
    bool revise(int v,vector<Domains>* pairs=nullptr){
        steps++;
        int p=q.parent[v], reader=0;
        int prev=pairs?previous(p):0;
        auto& row=pairs && prev>=0?pairs->at(prev):domain;
        auto& A=times[p]; auto& B=times[v];
        Runs pa,pb;
        Wide support=0;
        size_t j=0;
        for(auto [l,h]:A) while(l<=h){
            int r=q.a.rank(q.x[v],l), u=l;
            while(u<h && q.a.rank(q.x[v],u+1)==r) ++u;
            while(j<B.size() && B[j].second<l) ++j;
            for(size_t k=j;k<B.size() && B[k].first<=u+q.a.K;k++){
                auto [b,c]=B[k];
                Wide m=spread<true>(row[r],slack)&span(max(0,b-u),min(q.a.K,c-l));
                if(!m) continue;
                if(!reader) reader=r;
                else if(reader!=r) reader=-1;
                support|=m;
                while(m){
                    int f=lowbit(m),g=f+lowbit(~(m>>f))-1;
                    add(pa,max(l,b-g),min(u,c-f));
                    add(pb,max(b,l+f),min(c,u+g));
                    m&=~span(f,g);
                }
            }
            l=u+1;
        }
        if(!reader){fail=v;return false;}
        if(reader>0 && (prev<0 || !(active>>reader&1))) reader=-1;
        if(reader>0 && slack) support=row[reader]&spread<false>(support,slack);
        if(reader>0 && row[reader]!=support){row[reader]=support;changed++;}
        normalize(pa); normalize(pb);
        if(pa!=A){A.swap(pa);changed++;}
        if(pb!=B){B.swap(pb);changed++;}
        return true;
    }
    bool prune(vector<Domains>* pairs=nullptr){
        do{
            changed=0; rounds++;
            for(int v:q.edges) if(!revise(v,pairs)) return false;
            for(auto i=q.edges.rbegin();i!=q.edges.rend();i++) if(!revise(*i,pairs)) return false;
        }while(changed);
        return true;
    }
    bool has(int t)const{
        for(auto [a,b]:times[0]) if(a<=t && t<=b) return true;
        return false;
    }
};

struct Block{int dr,step,lo,id; Wire phases;};
inline vector<Block> loadBlocks(){
    ifstream f("generated/work_W724/phases");
    int n; f>>n; assert(f && n==198);
    vector<Block> list(n);
    int total=0;
    for(auto &b:list){
        int len;
        f>>b.dr>>b.step>>b.lo>>b.id>>len;
        b.phases.resize(len);
        for(int &t:b.phases) f>>t;
        total+=len; assert(f);
    }
    assert(total==95382);
    return list;
}
inline Runs clusters(const Wire& w){
    Runs c;
    for(int t:w) add(c,t,t);
    return c;
}
inline void checkStarts(const Problem& q,const Wire& w){
    Wire u;
    for(int i=0;i<q.a.P;i++) if(member(q.good[0],i)) u.push_back(i);
    assert(u==w);
}
