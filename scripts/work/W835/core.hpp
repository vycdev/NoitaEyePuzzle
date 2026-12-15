#pragma once
#include "../W714/join.hpp"
#include <ctime>
#include <tuple>

constexpr I P=2147483647, G=16807, S=234899046;
I jump(I seed,int n) {
    I a=G;
    for(;n;n/=2,a=a*a%P) if(n&1) seed=seed*a%P;
    return seed;
}

struct Model {
    Deck deck;
    int n, extra;
    I seed;
    // Directly shuffle the live cards, advancing the generator on each draw.
    void move(Deck &d, I &s, int r,int end) const {
        swap(d[0],d[r]);
        int lo=end?r:1,hi=end?n-1:r;
        for(int i=hi;i>=lo+1-extra;--i) {
            s=s*G%P;
            int j=lo+((i-lo)*s+P/2)/P;
            swap(d[i],d[j]);
        }
    }
};

// Independent method: jump to each draw from cumulative cost. Keep a position
// per card, with an auxiliary list for the two cards affected by a swap.
struct Inverse {
    Deck pos,at;
    int spent=0;
    Inverse(const Deck &d):at(d){
        for(int i=0;i<83;++i)pos[d[i]]=i;
    }
    void exchange(int i,int j) {
        pos[at[i]]=j;
        pos[at[j]]=i;
        swap(at[i],at[j]);
    }
    void step(int r,int end,int n,int extra,const vector<I> &states) {
        exchange(0,r);
        int size=end?n-r:r;
        int base=end?r:1;
        for(int k=1;k<size;++k) {
            int u=size-k;
            I product=u*states[spent+k];
            int v=product/P+(2*(product%P)>P);
            exchange(base+u,base+v);
        }
        spent+=size-1+extra;
    }
};
vector<I> jump_table(I state,int n,int len) {
    vector<I> v(1+len*(n-1));
    for(int i=0;i<(int)v.size();++i)v[i]=jump(state,i);
    return v;
}

// Separate index for the position method. Each symbol is coded by the
// 1-based position of its FIRST appearance. Offsets break all ties.
struct Row {
    array<U,64> code{};
    int off;
    bool operator<(const Row &b)const{
        return code==b.code?off<b.off:code<b.code;
    }
};
struct Library {
    Text book;
    Trie gaps;
    vector<Row> first;
    Library(const Text &text,const vector<int>&starts,int depth):
        book(text),gaps(Text{},0,depth) {
        gaps.link.resize(text.size(),-1);
        gaps.nodes.reserve(starts.size()*depth+1);
        first.reserve(starts.size());
        for(int i:starts) {
            assert(i>=0 && i+depth<=int(text.size()));
            gaps.add(text,i);
            Row row{}; row.off=i;
            int seen[30]={};
            for(int t=0;t<depth;++t) {
                int &x=seen[text[i+t]];
                if(!x)x=t+1;
                row.code[t]=x;
            }
            first.push_back(row);
        }
        sort(first.begin(),first.end());
        assert(gaps.nodes[0].count==(int)first.size());
    }
    pair<int,int> narrow(int i,int j,int t,int wanted)const {
        auto a=first.begin();
        auto l=lower_bound(a+i,a+j,wanted,[t](const Row &r,int x){return r.code[t]<x;});
        auto h=upper_bound(l,a+j,wanted,[t](int x,const Row &r){return x<r.code[t];});
        return {l-a,h-a};
    }
};

struct Log {
    Tally tally{};
    array<I,3> fails{}; // barred, repeat missing, new missing
    array<int,4> earliest={100,0,0,0};
    uint64_t digest=14695981039346656037ULL;
    void put(uint64_t x){digest=(digest^x)*1099511628211ULL;}
    void enter(int t,int count,I state,int r,int end){
        ++tally.paths[t];
        tally.mass[t]+=count;
        tally.last=max(tally.last,t);
        put(t); put(count); put(state); put(2*r+end);
    }
    void reject(int t,int r,int why,int c){
        ++fails[why];
        put(100+why); put(r);
        earliest=min(earliest,array<int,4>{t,c,r,why});
    }
    bool operator==(const Log &b)const{
        return tally.paths==b.tally.paths && tally.mass==b.tally.mass &&
            fails==b.fails && earliest==b.earliest && digest==b.digest;
    }
};

struct Forward {
    const Model &m;
    const Library &lib;
    const Text &wire;
    Budget &budget;
    Log log{};
    U last[83]={},bits[83]={},slot[64]={};
    template<class Emit>
    void dfs(const Deck &d,I state,int v,int t,int length,Emit &emit) {
        const auto &trie=lib.gaps;
        log.enter(t,trie.nodes[v].count,state,t?slot[t-1]:0,t?bits[slot[t-1]]:0);
        if(t==length) {emit(v,*this);return;}
        int c=wire[t],r=find(d.begin(),d.end(),c)-d.begin();
        assert(r<m.n);
        if(!r){log.reject(t,r,0,c);return;}
        int before=last[r];
        int w=trie.edge(v,before?t+1-before:0);
        if(!w){log.reject(t,r,before?1:2,c);return;}
        slot[t]=r;
        last[r]=t+1;
        for(int e=before?bits[r]:0;e<2;++e) {
            budget.visit();
            bits[r]=e;
            Deck copy=d;
            I s=state;
            m.move(copy,s,r,e);
            dfs(copy,s,w,t+1,length,emit);
            if(before)break;
        }
        last[r]=before;
    }
    List collect(int n) {
        List hits;
        auto emit=[&](int v,const Forward &a){
            lib.gaps.each(v,[&](int i){
                Hit h{}; h.off=i;
                for(int t=0;t<n;++t) {
                    int r=a.slot[t];
                    h.key[lib.book[i+t]]=2*r+a.bits[r];
                }
                hits.push_back(h);
            });
        };
        dfs(m.deck,m.seed,0,0,n,emit);
        return hits;
    }
};

struct Backward {
    const Model &m;
    const Library &lib;
    const Text &wire;
    Budget &budget;
    const vector<I> &states;
    Log log{};
    // 0 = free. Otherwise first clock + 1 and the permanent end.
    int first[83]={},end[83]={};
    template<class Emit>
    void dfs(const Inverse &p,int i,int j,int t,int n,int prev,Emit &emit){
        log.enter(t,j-i,states[p.spent],prev,end[prev]);
        if(t==n){emit(i,j,*this);return;}
        int r=p.pos[wire[t]];
        if(!r){log.reject(t,0,0,wire[t]);return;}
        bool fresh=!first[r];
        if(fresh)first[r]=1+t;
        auto [lo,hi]=lib.narrow(i,j,t,first[r]);
        if(lo==hi)log.reject(t,r,fresh?2:1,wire[t]);
        else for(int choice=0;choice<=fresh;++choice){
            if(fresh)end[r]=choice;
            budget.visit();
            Inverse q=p;
            q.step(r,end[r],m.n,m.extra,states);
            dfs(q,lo,hi,t+1,n,r,emit);
        }
        if(fresh)first[r]=0;
    }
    List collect(int n){
        List out;
        auto emit=[&](int i,int j,const Backward &a){
            for(;i<j;++i) {
                Hit h{}; h.off=lib.first[i].off;
                for(int r=1;r<m.n;++r)if(a.first[r]){
                    auto l=lib.book[h.off+a.first[r]-1];
                    assert(!h.key[l]);
                    h.key[l]=2*r+a.end[r];
                }
                out.push_back(h);
            }
        };
        dfs(Inverse(m.deck),0,lib.first.size(),0,n,0,emit);
        return out;
    }
};

// Cross-check W714 mergeable using a two-way dictionary. Distinguish
// conflicts involving ONLY an end bit from all reader conflicts.
int why(const Key &a,const Key &b) {
    int reader[30]={},owner[83]={};
    bool diff=false;
    for(auto *x:{&a,&b}) for(int l=0;l<30;++l)if(int code=(*x)[l]){
        int r=code>>1;
        if((owner[r] && owner[r]!=l+1)||(reader[l] && reader[l]!=r))return 1;
        owner[r]=l+1;
        reader[l]=r;
        if(a[l] && a[l]!=code)diff=true;
    }
    return diff?2:0;
}
void replay_pair(const Model &m,const Text &book,const Hit &left,const Hit &right,
                 const array<Text,2>&wire,int u,int v,const vector<I>&states){
    for(int side=0;side<2;++side){
        Deck d=m.deck;
        Inverse q(d);
        I state=m.seed;
        for(int t=0;t<(side?v:u);++t) {
            int l=book[(side?right:left).off+t];
            int code=left.key[l]|right.key[l];
            assert(code && d[code/2]==wire[side][t]);
            m.move(d,state,code/2,code&1);
            q.step(code/2,code&1,m.n,m.extra,states);
            assert(state==states[q.spent] && d==q.at);
            for(int i=0;i<m.n;++i)assert(q.pos[d[i]]==i);
        }
    }
}
using PairSet=set<pair<int,int>>;
struct Level {
    Log log[2];
    List hits[2];
    I joins[3]={};
    PairSet pairs;
};
struct Times {
    double a=0,b=0;
    clock_t start=clock();
    void add(double &total){clock_t now=clock();total+=double(now-start)/CLOCKS_PER_SEC;start=now;}
};
bool same_hit(const Hit &x,const Hit &y){return x.off==y.off && x.key==y.key;}
void sort_hits(List &v){
    sort(v.begin(),v.end(),[](auto &a,auto &b){return tie(a.off,a.key)<tie(b.off,b.key);});
    assert(adjacent_find(v.begin(),v.end(),same_hit)==v.end());
}
Level test(const Library &lib,const Model &m,const array<Text,2> &wire,int u,int v,
           Budget &a,Budget &b,const vector<I>&states,Times &timing){
    Level z;
    List alt[2];
    for(int k=0;k<2;++k){
        timing.start=clock();
        Forward f{m,lib,wire[k],a};
        z.hits[k]=f.collect(k?v:u);
        z.log[k]=f.log;
        sort_hits(z.hits[k]);
        timing.add(timing.a);
        Backward g{m,lib,wire[k],b,states};
        alt[k]=g.collect(k?v:u);
        sort_hits(alt[k]);
        timing.add(timing.b);
        assert(a.visits==b.visits && g.log==f.log);
        assert(equal(alt[k].begin(),alt[k].end(),z.hits[k].begin(),z.hits[k].end(),same_hit));
    }
    PairSet independent;
    timing.start=clock();
    for(auto &x:z.hits[0])for(auto &y:z.hits[1]){
        a.join();
        if(mergeable(x.key,y.key))z.pairs.emplace(x.off,y.off);
    }
    timing.add(timing.a);
    for(auto &y:alt[1])for(auto &x:alt[0]){
        b.join();
        int conflict=why(x.key,y.key);
        assert(mergeable(x.key,y.key)==(!conflict));
        ++z.joins[conflict];
        if(!conflict){
            independent.emplace(x.off,y.off);
            replay_pair(m,lib.book,x,y,wire,u,v,states);
        }
    }
    timing.add(timing.b);
    assert(independent==z.pairs && a.joins==b.joins);
    return z;
}
