// W826 follow-up 2. Two independent finite searches for common digits.
// Only anonymous window feasibility. A failed layer has no permitted successor.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <string>
#include <unordered_set>
#include <vector>
using namespace std;

using Bits = uint32_t;
using State = array<unsigned char,9>;
constexpr int T=80, P=9, A=30;
struct Hash {
    size_t operator()(const State& x) const {
        uint64_t k=0;
        for (int i=0;i<8;i++) k=(k<<8)|x[i];
        return (k^(0x9e3779b97f4a7c15ULL*x[8]))*0xd6e8feb86659fd93ULL;
    }
};
struct Stop {};
struct Job {
    int a,n,t,m,u,join,route;
    int y[T][P],f[A][A],inv[A][82];
    int budget,pin[T];
    long long splits=0,visited=0,edges=0,reused=0;
    int deepest=-1;
    array<int,T> digit{};
    double start=0,limit;
    double elapsed() const { return double(clock())/CLOCKS_PER_SEC-start; }
    void visit(int q){
        deepest=max(deepest,q);
        if ((++visited%4096)==1 && elapsed()>=limit) throw Stop{};
    }
    void count(bool fork){
        if (fork && splits>=budget) throw Stop{};
        splits+=fork;
    }
    bool read(){
        if (!(cin>>route>>a>>n>>t>>m>>u>>join>>budget>>limit)) return false;
        assert(2<=a && a<=A && 1<=n && n<=P && t>0 && t<=T && 2<=m && m<=4);
        for (int r=0;r<a;r++) for (int j=0;j<a;j++) cin>>f[r][j];
        for (int r=0;r<a;r++) for (int j=0;j<82;j++) cin>>inv[r][j];
        for (int q=0;q<t;q++) for(int p=0;p<n;p++) cin>>y[q][p];
        for(int q=0;q<t;q++) cin>>pin[q];
        return true;
    }
};

// A. Low m-1 bits after each read. Allow both possible next appendages.
// ready[p][s] is a set of digits, built by unions on the bits of s.
class Low {
    Job& j;
    struct Layer {
        Bits ready[P][256], fit[P][A];
        unordered_set<State,Hash> seen;
    };
    vector<Layer> layer;
    Bits expand[256],mask;
    int half;
    bool dfs(int q,State prev){
        if (q==j.t) return true;
        j.visit(q);
        Layer &l=layer[q];
        if (!l.seen.insert(prev).second){ ++j.reused; return false; }
        Bits choices=j.pin[q]<0 ? (1u<<j.a)-1 : (1u<<j.pin[q]);
        for(int p=0;p<j.n && choices;p++) choices&=l.ready[p][prev[p]];
        bool counted=(choices&(choices-1))!=0;
        j.count(counted);
        while(choices){
            int d=__builtin_ctz(choices);
            choices&=choices-1;
            State z{};
            for(int p=0;p<j.n;p++){
                Bits b=expand[prev[p]]&l.fit[p][d];
                z[p]=mask&(b|(b>>half));
                assert(z[p]);
            }
#ifdef STRICT
            if(!q){
                if(!counted && (z[0]&(z[0]-1))) j.count(true);
                for(Bits states=z[0];states;states&=states-1){
                    fill_n(z.begin(),j.join,states&-states);
                    ++j.edges;
                    if(dfs(1,z)){ j.digit[0]=d; return true; }
                }
                continue;
            }
#endif
            ++j.edges;
            if(dfs(q+1,z)){ j.digit[q]=d; return true; }
        }
        return false;
    }
public:
    explicit Low(Job& job):j(job),layer(job.t),half(1<<(job.m-1)){
        mask=(1u<<half)-1;
        expand[0]=0;
        for(Bits x=1;x<=mask;x++) expand[x]=expand[x&(x-1)]|(3u<<(2*__builtin_ctz(x)));
        for(int q=0;q<j.t;q++){
            auto &l=layer[q];
            for(int d=0;d<j.a;d++){
                for(int p=0;p<j.n;p++){
                    Bits fit=0;
                    for(int h=0;h<2*half;h++)
                        if(j.inv[(d+j.u*h)%j.a][j.y[q][p]]>=0) fit|=1u<<h;
                    l.fit[p][d]=fit;
                }
                if(q==0){
                    Bits shared=expand[mask];
                    for(int p=0;p<j.join;p++) shared&=l.fit[p][d];
                    for(int p=0;p<j.join;p++) l.fit[p][d]=shared;
                }
            }
            for(int p=0;p<j.n;p++){
                auto r=l.ready[p];
                r[0]=0;
                for(Bits i=1;i<=mask;i<<=1){
                    r[i]=0;
                    for(int d=0;d<j.a;d++) if(l.fit[p][d]&expand[i]) r[i]|=1u<<d;
                }
                for(Bits i=1;i<=mask;i++){
                    Bits a=i&(i-1);
                    r[i]=r[a]|r[i^a];
                }
            }
        }
    }
    bool run(){
        State root{};
        fill_n(root.begin(),j.n,mask);
        return dfs(0,root);
    }
};

// B. Store full incoming registers. List permitted histories by checking
// physical forward rows. Move masks using a separate transition table.
// Iterate digits in reverse order. Cache only proven dead states.
class Full {
    using Hist=array<uint16_t,P>;
    struct HashFull {
        size_t operator()(const Hist& z) const {
            size_t k=0;
            for(auto x:z) k=(k+x)*1000003;
            return k;
        }
    };
    struct Layer {
        uint16_t legal[P][A]{};
        unordered_set<Hist,HashFull> dead;
    };
    Job &j;
    vector<Layer> layers;
    int H;
    vector<uint16_t> step;
    bool search(int t,const Hist& available){
        if(t==j.t) return true;
        j.visit(t);
        auto &l=layers[t];
        if(l.dead.count(available)){ ++j.reused; return false; }
        int branches=0;
        for(int d=j.a-1;d>=0;--d){
            if(j.pin[t]>=0 && j.pin[t]!=d) continue;
            Hist z{};
            int p=j.n;
            while(p>0){
                --p;
                z[p]=step[l.legal[p][d]&available[p]];
                if(!z[p]) break;
            }
            if(p || !z[0]) continue;
#ifdef STRICT
            if(!t){
                Bits options=z[0];
                for(int s=H-2;s>=0;s-=2){
                    if(!(options&(3u<<s))) continue;
                    if(++branches==2) j.count(true);
                    ++j.edges;
                    for(int i=0;i<j.join;i++) z[i]=3u<<s;
                    if(search(1,z)){ j.digit[0]=d; return true; }
                }
                continue;
            }
#endif
            if(++branches==2) j.count(true);
            ++j.edges;
            if(search(t+1,z)){ j.digit[t]=d; return true; }
        }
        l.dead.insert(available);
        return false;
    }
public:
    explicit Full(Job& job):j(job),layers(job.t),H(1<<j.m),step(1u<<H){
        for(int h=0;h<H;h++){
            uint16_t pair=uint16_t(3<<((h*2)%H));
            for(int x=0;x<(1<<h);x++) step[x+(1<<h)]=step[x]|pair;
        }
        for(int t=0;t<j.t;t++){
            auto &l=layers[t];
            for(int p=0;p<j.n;p++){
                for(int row=0;row<j.a;row++){
                    if(find(j.f[row],j.f[row]+j.a,j.y[t][p])==j.f[row]+j.a) continue;
                    for(int h=0;h<H;h++){
                        int d=(row+j.a-(j.u*h)%j.a)%j.a;
                        l.legal[p][d]|=1u<<h;
                    }
                }
            }
            if(!t) for(int d=0;d<j.a;d++){
                for(int p=1;p<j.join;p++) l.legal[0][d]&=l.legal[p][d];
                for(int p=1;p<j.join;p++) l.legal[p][d]=l.legal[0][d];
            }
        }
    }
    bool run(){
        Hist root{};
        fill_n(root.begin(),j.n,uint16_t((1<<H)-1));
        return search(0,root);
    }
};

int main(){
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    for(;;){
        Job j;
        if(!j.read()) break;
        j.start=double(clock())/CLOCKS_PER_SEC;
        int ret;
        try { ret=j.route ? Full(j).run() : Low(j).run(); }
        catch(Stop&) { ret=-1; }
        cout<<ret<<' '<<j.splits<<' '<<j.visited<<' '<<j.edges<<' '<<j.reused<<' '<<j.deepest<<' '<<j.elapsed();
        if(ret==1) for(int t=0;t<j.t;t++) cout<<' '<<j.digit[t];
        cout<<endl;
    }
}
