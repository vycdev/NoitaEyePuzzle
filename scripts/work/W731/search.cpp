// W731. State/digit decisions only. No path is exported.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <string>
#include <unordered_set>
#include <vector>
using namespace std;

using Bits = unsigned __int128;
using Set = uint32_t;
using State = uint64_t;
using Domains = array<Set,9>;
constexpr int LIMIT = 5000000;
inline Bits digit(int k) {return Bits(1)<<k;}
inline Set rankbit(int p) {return Set(1)<<p;}
inline int low(Bits m) {
    return uint64_t(m)?__builtin_ctzll(uint64_t(m)):64+__builtin_ctzll(uint64_t(m>>64));
}
struct Eq {int u,v,l,h;};
struct Result {
    int depth=0, edges=0, peak=0;
    bool cap=false, success=false;
    vector<int> widths;
    char status() const {return cap?'?':success?'+':'-';}
};
struct Case {
    int id, A, N, out, m;
    vector<vector<int>> Q,Y;
    vector<Eq> eq;
    int length() const {int n=0; for(auto &y:Y)n=max(n,int(y.size())); return n;}
    bool read() {
        int z;
        if(!(cin>>id>>A>>N>>out>>m>>z))return false;
        assert(2<=A && A<=30 && A<=N && N<=82 && m<=9);
        Q.assign(A+1,vector<int>(A));
        for(auto &r:Q)for(int &x:r)cin>>x;
        Y.resize(m);
        for(auto &y:Y){int l;cin>>l; y.resize(l); for(int &x:y)cin>>x;}
        eq.resize(z);
        for(auto &e:eq)cin>>e.u>>e.v>>e.l>>e.h;
        assert(cin);
        return true;
    }
    int forward(int p,int k,int x) const {
        if(out) return (Q[p][x]+k)%N;
        return Q[p==A ? A : (p+k)%A][x];
    }
};

// For (observed rank, incoming letter), each digit has at most one successor.
// In the reverse direction a target letter may have many predecessors.
struct Entry {Bits mask=0; Set image[82]={};};
struct Tables {
    int A,N,K;
    Bits all;
    vector<Entry> fw, bw;
    vector<signed char> direct;
    int index(int y,int p)const{return y*(A+1)+p;}
    Tables(const Case &c): A(c.A),N(c.N),K(c.out?N:A),all(digit(K)-1),
        fw(N*(A+1)),bw(fw.size()),direct(fw.size()*K,-1) {
        vector<vector<int>> inverse(A+1,vector<int>(N,-1));
        for(int p=0;p<=A;p++)for(int x=0;x<A;x++) {
            int y=c.Q[p][x];
            assert(inverse[p][y]<0);
            inverse[p][y]=x;
        }
        for(int y=0;y<N;y++)for(int p=0;p<=A;p++)for(int k=0;k<K;k++) {
            int x=inverse[(!c.out && p<A)?(p+k)%A:p][c.out?(y+N-k)%N:y];
            if(x<0)continue;
            auto &u=fw[index(y,p)];
            u.mask|=digit(k); u.image[k]=rankbit(x);
        }
        // Independent, by enumerating every forward letter, without inverse rows.
        for(int x=0;x<A;x++)for(int p=0;p<=A;p++)for(int k=0;k<K;k++) {
            int y=c.forward(p,k,x);
            auto &u=bw[index(y,x)];
            u.mask|=digit(k); u.image[k]|=rankbit(p);
            auto &d=direct[index(y,p)*K+k];
            assert(d<0); d=x;
        }
        for(int i=0;i<int(fw.size());i++)for(int k=0;k<K;k++){
            int d=direct[i*K+k];
            assert(fw[i].image[k]==(d<0?0:rankbit(d)));
        }
    }
};

// Unconditional blocks pass only if a fixed digit path works for every panel.
// For a copy check, test entire histories of each constrained pair on that path.
// The two pairs are disjoint. Joining coordinates separately would be unsound.
struct Blocks {
    const Case &c;
    const Tables &a;
    int start, end, budget;
    bool conditional;
    array<int,16> tape{};
    bool affected() const {
        for(auto e:c.eq) if(e.l<end && start<e.h)return true;
        return false;
    }
    bool paired(bool via_forward) const {
        bool seen[9]={};
        for(auto e:c.eq) {
            if(seen[e.u] || e.l>=end || start>=e.h)continue;
            assert(!seen[e.v]);
            seen[e.u]=seen[e.v]=true;
            unsigned test=0;
            for(auto q:c.eq) if(q.u==e.u) {
                assert(q.v==e.v);
                for(int t=max(q.l,start);t<min(q.h,end);t++)test|=1u<<(t-start);
            }
            if(via_forward){
                // Record the joint equality signature of each possible input.
                vector<State> allowed;
                bool ok=false;
                for(int b:{e.u,e.v})for(int p=0;p<a.A;p++) {
                    int r=p;
                    State sig=0;
                    for(int t=start;t<end && t<int(c.Y[b].size());t++) {
                        r=a.direct[a.index(c.Y[b][t],r)*a.K+tape[t-start]];
                        if(r<0)break;
                        if(test&(1u<<(t-start)))sig=sig*32+r;
                    }
                    if(r<0)continue;
                    if(b==e.u)allowed.push_back(sig);
                    else if(find(allowed.begin(),allowed.end(),sig)!=allowed.end())ok=true;
                }
                if(!ok)return false;
            }else{
                // Track the full binary relation, enforcing diagonal at equalities.
                array<Set,31> rel{};
                fill_n(rel.begin(),a.A,rankbit(a.A)-1);
                for(int t=start;t<end;t++){
                    int k=tape[t-start];
                    array<Set,31> after{};
                    auto step=[&](int b,int p){
                        return t<int(c.Y[b].size())?a.fw[a.index(c.Y[b][t],p)].image[k]:rankbit(p);
                    };
                    bool any=false;
                    for(int p=0;p<a.A;p++)if(rel[p]) {
                        Set x=step(e.u,p);
                        if(!x)continue;
                        Set z=0;
                        for(Set b=rel[p];b;b&=b-1)z|=step(e.v,__builtin_ctz(b));
                        if(test&(1u<<(t-start)))z&=x;
                        if(z){after[__builtin_ctz(x)]|=z; any=true;}
                    }
                    if(!any)return false;
                    rel=after;
                }
            }
        }
        return true;
    }
    // Count depth for independent ranks; conditional decision checks all copies at leaf.
    template<bool reverse> bool explore(int d,const Domains &s,Result &r) {
        r.depth=max(r.depth,d);
        if(d==end-start)return !conditional || paired(reverse);
        int t=reverse?end-1-d:start+d;
        Bits mask=a.all;
        auto &table=reverse?a.bw:a.fw;
        const Entry *rows[9]{};
        int order[9],n=0;
        for(int b=0;b<c.m;b++) if(t<int(c.Y[b].size())) {
            order[n++]=b;
            auto row=&table[a.index(c.Y[b][t],0)];
            rows[b]=row;
            Bits opts=0;
            for(Set m=s[b];m;m&=m-1) {
                opts|=row[__builtin_ctz(m)].mask;
                if((opts&mask)==mask)break;
            }
            mask&=opts;
            if(!mask)return false;
        }
        // All row shifts give the same image on a rectangular full entry.
        if(!reverse && !d && !c.out)mask&=1;
        while(mask) {
            int k=low(mask);
            mask&=mask-1;
            if(r.edges==budget){r.cap=true;return false;}
            r.edges++;
            tape[t-start]=k;
            Domains next=s;
            for(int j=0;j<n;j++){
                int b=order[j];
                Set z=0;
                for(Set m=s[b];m;m&=m-1)z|=rows[b][__builtin_ctz(m)].image[k];
                // Exclude the sentinel in a free-entry block, even at its first step.
                next[b]=z&(rankbit(a.A)-1);
                if(!next[b])goto skip;
            }
            if(explore<reverse>(d+1,next,r))return true;
            if(r.cap)return false;
            skip:;
        }
        return false;
    }
    Result run(bool reverse=false){
        assert(0<end-start && end-start<=12);
        Domains s;
        s.fill(rankbit(a.A)-1);
        Result r;
        r.success=reverse?explore<true>(0,s,r):explore<false>(0,s,r);
        return r;
    }
};

inline int get(State s,int b){return int(s>>(5*b))&31;}
inline State put(int p,int b){return State(p)<<(5*b);}
bool copies(const Case &c,State now,int t){
    for(auto e:c.eq) if(e.l<=t && t<e.h && get(now,e.u)!=get(now,e.v))return false;
    return true;
}
Result reset(const Case &c,const Tables &a,bool cond,int budget=LIMIT){
    vector<State> src{0},dst;
    Result r;
    for(int t=0;t<c.length();t++){
        dst.clear();
        int bidx[9],m=0;
        State keep=0;
        for(int b=0;b<c.m;b++)if(t<int(c.Y[b].size())){
            bidx[m++]=b;
            if(t+1<int(c.Y[b].size()))keep|=put(31,b);
        }
        for(auto state:src){
            Bits possible=a.all;
            const Entry *cells[9];
            for(int j=0;j<m && possible;j++){
                int b=bidx[j];
                auto &e=a.fw[a.index(c.Y[b][t],t?get(state,b):c.A)];
                cells[j]=&e;
                possible&=e.mask;
            }
            for(;possible;possible&=possible-1) {
                if(r.edges==budget){r.cap=true;return r;}
                r.edges++;
                int k=low(possible);
                State q=0;
                for(int j=0;j<m;j++)q|=put(__builtin_ctz(cells[j]->image[k]),bidx[j]);
                if(!cond || copies(c,q,t))dst.push_back(q&keep);
            }
        }
        sort(dst.begin(),dst.end());
        dst.erase(unique(dst.begin(),dst.end()),dst.end());
        r.peak=max(r.peak,int(dst.size()));
        r.widths.push_back(int(dst.size()));
        if(dst.empty())return r;
        src.swap(dst);
        r.depth++;
    }
    r.success=true;
    return r;
}

// Alternate traversal: all forward trials compiled to a sparse inverse;
// try digits explicitly, reverse panel order, hash merged states in base A.
Result replay_reset(const Case &c,const Tables &a,bool cond,int budget=LIMIT){
    unordered_set<State> prev{0};
    Result r;
    for(int t=0;t<c.length();t++){
        unordered_set<State> next;
        for(State w:prev){
            int idx[9];
            for(int b=0;b<c.m;++b)if(t<int(c.Y[b].size())) {
                idx[b]=a.index(c.Y[b][t],t?int(w%a.A):a.A)*a.K;
                w/=a.A;
            }
            for(int k=a.K-1;k>=0;k--){
                int x[9];
                bool ok=true;
                State u=0;
                for(int b=c.m-1;b>=0;b--)if(t<int(c.Y[b].size())){
                    x[b]=a.direct[idx[b]+k];
                    if(x[b]<0){ok=false;break;}
                    if(t+1<int(c.Y[b].size()))u=u*a.A+x[b];
                }
                if(!ok)continue;
                if(r.edges==budget){r.cap=true;return r;}
                r.edges++;
                if(cond)for(auto e:c.eq) if(e.l<=t && t<e.h && x[e.u]!=x[e.v])ok=false;
                if(ok)next.insert(u);
            }
        }
        r.widths.push_back(int(next.size()));
        if(next.empty())return r;
        prev=std::move(next);
        r.depth++;
    }
    r.success=true;
    return r;
}
void agree(const Result &p,const Result &q){
    assert(p.status()==q.status() && p.depth==q.depth && p.widths==q.widths && p.edges==q.edges);
}

// Exhaust all 2-letter / 3-index row permutations, all observations on two
// panels to length 2 (second length 1 or 2), and all aligned equality subsets.
void tiny(){
    vector<vector<int>> perms;
    vector<int> p={0,1,2};
    do{perms.push_back({p[0],p[1]});}while(next_permutation(p.begin(),p.end()));
    int cases=0,passed=0,solo=0;
    for(auto u:perms)for(auto v:perms)for(auto w:perms)for(int mode=0;mode<2;mode++) {
        Case c{0,2,3,mode,2,{u,v,w},{},{}};
        Tables a(c);
        for(int n:{1,2})for(int e=0;e<(1<<n);e++)for(int free=0;free<2;free++){
            c.eq.clear();
            for(int t=0;t<n;t++)if(e>>t&1)c.eq.push_back({0,1,t,t+1});
            bool gold[81]={};
            for(int prev=0;prev<(free?4:1);prev++)for(int k=0;k<a.K;k++)for(int l=0;l<a.K;l++)
            for(int letters=0;letters<(1<<(2+n));letters++) {
                int i=letters&1,j=(letters>>1)&1,h=(letters>>2)&1,g=(letters>>3)&1;
                if((e&1 && i!=h) || (e&2 && j!=g))continue;
                int z=c.forward(free?prev&1:2,k,i)+3*c.forward(i,l,j)+9*c.forward(free?prev>>1:2,k,h);
                if(n==2)z+=27*c.forward(h,l,g);
                gold[z]=true;
            }
            for(int z=0;z<(n==1?27:81);z++){
                c.Y={{z%3,z/3%3},{z/9%3}};
                if(n==2)c.Y[1].push_back(z/27);
                Result r;
                if(free){
                    Blocks b{c,a,0,2,LIMIT,true};
                    r=b.run(); assert(r.status()==b.run(true).status());
                }else {
                    r=reset(c,a,true);
                    agree(r,replay_reset(c,a,true));
                }
                assert(!r.cap && gold[z]==r.success);
                cases++; passed+=r.success;
                if(r.success && !e && !free){
                    assert(reset(c,a,false,0).cap);
                    Blocks b{c,a,0,2,0,false};
                    auto pr=b.run();
                    if(pr.cap)solo++;
                }
            }
        }
    }
    assert(solo);
    cerr<<"tiny decisions "<<cases<<" feasible "<<passed<<" zero-budget cap examples "<<solo<<"\n";
}

void compare_block(const Case &c,const Tables &a,int t,int w,bool control){
    Blocks b{c,a,t,t+w,LIMIT,false};
    Result r=b.run();
    // Recheck the shortest rejected prefix, or all w for positive / unknown.
    if(!r.cap && !r.success)b.end=t+r.depth+1;
    auto q=b.run(true);
    b.end=t+w;
    if(!r.cap && !q.cap)assert(q.success==r.success);
    Result s=r,h=q;
    if(b.affected() && (r.cap || r.success)) {
        b.conditional=true;
        s=b.run();
        h=b.run(true);
        if(!s.cap && !h.cap)assert(s.success==h.success);
    }
    if(control)assert(r.success && q.success && s.success && h.success);
    cout<<c.id<<' '<<t<<' '<<r.status()<<' '<<r.depth<<' '<<r.edges<<' '<<q.status()<<' '<<q.edges
        <<' '<<s.status()<<' '<<h.status()<<' '<<(b.conditional?s.edges:0)<<' '<<(b.conditional?h.edges:0)<<'\n';
}
void compare_reset(const Case &c,const Tables &a,string kind){
    Result r=reset(c,a,false),q=replay_reset(c,a,false);
    agree(r,q);
    auto s=r;
    if(!c.eq.empty() && (r.success || r.cap || any_of(c.eq.begin(),c.eq.end(),[&](Eq e){return e.l<r.depth;}))){
        s=reset(c,a,true); agree(s,replay_reset(c,a,true));
    }
    if(kind=="plant")assert(r.success && s.success);
    if(kind=="conflict")assert(!r.success && !r.cap);
    cout<<c.id<<' '<<r.status()<<' '<<r.depth<<' '<<r.edges<<' '<<r.peak<<' '<<s.status()<<' '<<s.depth<<' '<<s.edges;
    for(auto x:r.widths)cout<<' '<<x;
    cout<<'\n';
}

#ifndef W731_LIB
int main(int argc,char **argv){
    ios::sync_with_stdio(false);
    assert(argc>=2);
    string kind=argv[1];
    auto start=chrono::steady_clock::now();
    if(kind=="tiny")tiny();
    Case c;
    int count=0;
    while(kind!="tiny" && c.read()){
        if(argc>2 && c.id%2!=stoi(argv[2]))continue;
        count++;
        Tables a(c);
        if(kind=="blocks"){
            for(int t=24;t+8<=c.length();t++)compare_block(c,a,t,8,false);
        }else{
            if(kind=="plant")for(int t:{24,28,31,37,c.length()-8})compare_block(c,a,t,8,true);
            compare_reset(c,a,kind);
        }
        cout.flush();
        if(count%8==0)cerr<<"cells "<<count<<" seconds "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"\n";
    }
    cerr<<kind<<" total cells "<<count<<" seconds "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"\n";
}
#endif
