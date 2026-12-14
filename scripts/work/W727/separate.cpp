// Count compatibility with independent unnamed pools. Never emit a key,
// phase, color assignment, or decisions indexed by delay.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;
using B=__uint128_t;
using U=uint64_t;
using Word=vector<int>;
using Graph=array<B,83>;
int n;
B bit(int i){return B(1)<<i;}
int pop(B x){return __builtin_popcountll(U(x))+__builtin_popcountll(U(x>>64));}
int low(B x){return U(x)?__builtin_ctzll(U(x)):64+__builtin_ctzll(U(x>>64));}
constexpr int WAIT=4096, CAP=2000000;
enum Verdict {unset,yes,no,unknown};
struct Stats {
    U clique=0,cover=0,witness=0,caps=0,reuse=0,branches=0,peak=0,intervals=0,nesting=0;
};
Stats stats;
struct Hash {
    size_t operator()(const Graph& g)const{
        U v=0;
        for(auto x:g) v=(v^U(x))*0x100000001b3ULL+U(x>>64);
        return v;
    }
};
struct Record {
    int nodes=0;
    array<Verdict,84> state{};
};
unordered_map<Graph,Record,Hash> cache;

struct Tape {
    Word v;
    Word hits[83];
    vector<vector<B>> table;
    void index(){
        vector<B> a;
        for(int i=0;i<int(v.size());++i){
            hits[v[i]].push_back(i);
            a.push_back(bit(v[i]));
        }
        table.push_back(std::move(a));
        for(int k=1;2*k<=min(WAIT,int(v.size()));k*=2){
            auto& prev=table.back();
            vector<B> next(prev.size()-k);
            for(size_t i=0;i<next.size();++i) next[i]=prev[i]|prev[i+k];
            table.push_back(std::move(next));
        }
    }
    int hit(int i,int x)const{
        auto& p=hits[x];
        auto b=lower_bound(p.begin(),p.end(),i);
        if(b==p.end() || *b-i>=WAIT) {cerr<<"UNKNOWN wait"<<endl;exit(4);}
        return *b;
    }
    B interval(int a,int b,int prev)const{
        if(b==a) return 0;
        int k=31-__builtin_clz(b-a);
        return (table[k][a]|table[k][b-(1<<k)]) & ~(prev>=0?bit(prev):0);
    }
};

struct Search {
    const Graph& g;
    int k,budget;
    B seed=0,ban[83]{};
    int painted[83]{};
    vector<uint8_t> log;
    Search(const Graph& g,int k,int budget):g(g),k(k),budget(budget){}
    B clique()const{
        B left=bit(n)-1, q=0;
        while(left){
            int best=-1,x=-1;
            for(B m=left;m;m&=m-1){
                int y=low(m);
                int d=pop(left&g[y]);
                if(d>best){best=d;x=y;}
            }
            q|=bit(x);
            left&=g[x];
        }
        return q;
    }
    Verdict visit(B left,int used){
        if(!left) return yes;
        if(int(log.size())==budget) return unknown;
        int x=-1,best=-1;
        for(B m=left;m;m&=m-1){
            int y=low(m);
            int rank=128*pop(ban[y])+pop(g[y]&left);
            if(rank>best){best=rank;x=y;}
        }
        log.push_back(x);
        B available=(bit(min(k,used+1))-1)&~ban[x];
        left ^= bit(x);
        for(B m=available;m;m&=m-1){
            int c=low(m);
            B affected=0;
            painted[x]=c;
            for(B s=g[x]&left;s;s&=s-1){
                int y=low(s);
                if(!(ban[y]&bit(c))){
                    ban[y]|=bit(c);
                    affected|=bit(y);
                }
            }
            auto r=visit(left,max(used,c+1));
            if(r!=no) return r;
            for(B s=affected;s;s&=s-1) ban[low(s)]^=bit(c);
        }
        return no;
    }
    Verdict solve(){
        seed=clique();
        if(pop(seed)>k) return no;
        int used=0;
        for(B m=seed;m;m&=m-1){
            int x=low(m);
            painted[x]=used;
            for(B z=g[x];z;z&=z-1) ban[low(z)]|=bit(used);
            ++used;
        }
        return visit((bit(n)-1)^seed,used);
    }
};

// Replay each exhausted branch on the independently stepped graph, with
// explicit classes instead of incremental domains. No implicit dead leaves.
struct Checker {
    const Graph& g;
    const vector<uint8_t>& log;
    int k;
    B classes[83]{};
    size_t cursor=0;
    void walk(B filled,int used){
        if(cursor>=log.size()) throw 1;
        int v=log[cursor++];
        if(v>=n || (filled&bit(v))) throw 2;
        for(int i=0;i<used;++i) if(!(classes[i]&g[v])){
            classes[i]|=bit(v);
            walk(filled|bit(v),used);
            classes[i]^=bit(v);
        }
        if(used<k){
            classes[used]=bit(v);
            walk(filled|bit(v),used+1);
            classes[used]=0;
        }
    }
    void check(B seed){
        int used=0;
        for(B m=seed;m;m&=m-1){
            int y=low(m);
            assert((g[y]&seed)==(seed^bit(y)));
            classes[used++]=bit(y);
        }
        if(used<=k) walk(seed,used);
        if(cursor!=log.size()) throw 3;
    }
};

#ifndef W727_CORE_ONLY
struct Panel {
    int bar;
    Word word;
    const Tape& tape;
    Graph suffix{},physical{};
    int hit;
    vector<B> gap;
    Panel(int b,Word w,const Tape& t):bar(b),word(std::move(w)),tape(t){}
    void build(int left,int end){
        suffix.fill(0); physical.fill(0);
        // Positions of every later output are fixed by the first hit.
        int i=hit+1;
        for(int u=1;u<int(word.size());++u){
            int x=word[u], prev=word[u-1];
            int h=tape.hit(i,x);
            B m=tape.interval(i,h,prev);
            suffix[x]|=m;
            for(B z=m;z;z&=z-1) suffix[low(z)]|=bit(x);
            i=h+1;
        }
        // Direct chronological tape replay, edges inserted on the fly.
        int j=left;
        while(tape.v[j]!=word[0]) ++j;
        assert(j==hit && end<=hit+1);
        ++j;
        for(size_t u=1;u<word.size();++u){
            int start=j,x=word[u];
            while(tape.v[j]!=x){
                int z=tape.v[j++];
                if(z!=word[u-1]){
                    physical[x]|=bit(z);
                    physical[z]|=bit(x);
                }
            }
            ++j;
            assert(j-start<=WAIT);
        }
        assert(i==j && suffix==physical);
        // Check the whole interval, even if decisions at just the
        // endpoints are sufficient.
        gap.resize(hit-left+1);
        B live=0;
        for(int a=hit;a>=left;--a){
            if(a<hit && tape.v[a]!=bar) live|=bit(tape.v[a]);
            gap[hit-a]=live;
            assert(live==tape.interval(a,hit,bar));
            assert(!(live&bit(word[0])));
            if(a<end) ++stats.nesting;
        }
        ++stats.intervals;
    }
    Verdict test(int d,int k)const{
        int x=word[0];
        B m=tape.interval(d,hit,bar);
        Graph g=suffix;
        g[x]|=m;
        for(B t=m;t;t&=t-1) g[low(t)]|=bit(x);
        auto& rec=cache[g];
        Verdict& r=rec.state[k];
        if(r!=unset){++stats.reuse;return r;}
        Graph check=physical;
        for(int j=0;j<n;++j) if(gap[hit-d]&bit(j)){
            check[j]|=bit(x);
            check[x]|=bit(j);
        }
        assert(check==g);
        Search search(g,k,CAP-rec.nodes);
        r=search.solve();
        rec.nodes+=search.log.size();
        stats.peak=max(stats.peak,U(rec.nodes));
        stats.branches+=search.log.size();
        if(r==no){
            Checker{check,search.log,k}.check(search.seed);
            if(search.log.empty()) ++stats.clique; else ++stats.cover;
        }else if(r==yes){
            // Consume only an ephemeral witness. Never serialize it.
            auto c=search.painted;
            for(int y=0;y<n;++y){
                assert(0<=c[y] && c[y]<k);
                for(B z=check[y];z;z&=z-1) assert(c[y]!=c[low(z)]);
            }
            int i=d,prev=bar;
            for(int y:word){
                int s=i;
                while(tape.v[i]==prev || c[tape.v[i]]!=c[y]) ++i;
                assert(i-s<WAIT && tape.v[i]==y);
                ++i;
                prev=y;
            }
            ++stats.witness;
        }else ++stats.caps;
        return r;
    }
    void paint(vector<Verdict>& row,int a,int b,int k)const{
        // [a,b). Tightest graph at a, loosest at b-1.
        if(a>=b) return;
        auto left=test(a,k);
        if(left==yes || a+1==b){fill(row.begin()+a,row.begin()+b,left);return;}
        auto right=test(b-1,k);
        if(right==no){fill(row.begin()+a,row.begin()+b,no);return;}
        row[a]=left;row[b-1]=right;
        ++a;--b;
        while(a<b){
            int middle=(a+b)/2;
            auto v=test(middle,k);
            if(v==yes){
                fill(row.begin()+middle,row.begin()+b,yes); b=middle;
            }else if(v==no){
                fill(row.begin()+a,row.begin()+middle+1,no);a=middle+1;
            }else{
                // Bounds stay unknown rather than retrying a capped graph.
                fill(row.begin()+a,row.begin()+b,unknown);break;
            }
        }
    }
};

void counts(const vector<Verdict>& v){
    assert(v[0]!=unset);
    cout<<" "<<v[0];
    for(auto decision:{yes,no,unknown}) cout<<" "<<count(v.begin()+1,v.end(),decision);
}
int main(){
    ios::sync_with_stdio(false);
    // Odd cycle, not 2-colorable despite its 2-clique. Reject an
    // incomplete, extended or illegal traversal before processing input.
    n=5;
    Graph cycle{};
    for(int i=0;i<5;++i) cycle[i]=bit((i+1)%5)|bit((i+4)%5);
    Search fault(cycle,2,CAP);
    assert(fault.solve()==no && !fault.log.empty());
    Checker{cycle,fault.log,2}.check(fault.seed);
    for(int test=0;test<3;++test){
        auto bad=fault.log;
        if(!test) bad.pop_back();
        else if(test==1) bad.push_back(1);
        else bad[0]=255;
        bool rejected=false;
        try{Checker{cycle,bad,2}.check(fault.seed);}catch(int){rejected=true;}
        assert(rejected);
    }
    int size,num,limit,width;
    while(cin>>n>>size>>num>>limit>>width){
        assert(1<=n && n<=83 && num>=1 && limit>=1 && width>=1);
        stats={};
        if(n<83) cache.clear();
        Tape tape;
        for(int i=0;i<size;++i){
            int x;cin>>x;
            assert(x>=0 && x<n);
            tape.v.push_back(x);
        }
        tape.index();
        Word widths(width);
        for(auto& k:widths) cin>>k;
        vector<vector<Verdict>> joint(width,vector<Verdict>(limit,yes));
        for(int j=0;j<num;++j){
            int bar,len;cin>>bar>>len;
            Word word(len);
            for(auto& x:word) cin>>x;
            assert(word[0]!=bar && adjacent_find(word.begin(),word.end())==word.end());
            Panel panel(bar,word,tape);
            vector<vector<Verdict>> matrix(width,vector<Verdict>(limit));
            for(int i=0;i<limit;){
                if(double(clock())/CLOCKS_PER_SEC>=1150){
                    cerr<<"UNKNOWN CPU"<<endl;return 3;
                }
                panel.hit=tape.hit(i,word[0]);
                int end=min(limit,panel.hit+1);
                panel.build(i,end);
                for(int l=0;l<width;++l) panel.paint(matrix[l],i,end,widths[l]);
                i=end;
            }
            for(int l=0;l<width;++l){
                counts(matrix[l]);
                for(int i=0;i<limit;++i){
                    auto& z=joint[l][i];
                    if(matrix[l][i]==no) z=no;
                    else if(z==yes) z=matrix[l][i];
                }
            }
        }
        for(auto& row:joint) counts(row);
        cout<<" "<<stats.clique<<" "<<stats.cover<<" "<<stats.witness<<" "<<stats.caps
            <<" "<<stats.reuse<<" "<<stats.branches<<" "<<stats.peak<<" "<<stats.intervals
            <<" "<<stats.nesting<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
    }
}

#endif
