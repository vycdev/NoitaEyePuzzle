// Fixed-text decisions only. Neither paths nor assignments are returned.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <numeric>
#include <vector>
using namespace std;
using U = unsigned char;
using Mask = __uint128_t;
inline Mask bit(int i) { return Mask(1) << i; }
constexpr int A=32, N=83, L=64, K=32;

struct Choices {
    int b[2]={-1,-1};
    Mask d[2]={0,0};
    Mask slots() const {
        Mask m=0;
        for(int i=0;i<2;i++) if(d[i]) m|=bit(b[i]);
        return m;
    }
    void require(Mask stride) { d[0]&=stride; d[1]&=stride; }
    void intersect(const Choices& y) {
        for(int i=0;i<2;i++){
            Mask m=0;
            for(int j=0;j<2;j++) if(b[i]==y.b[j]) m|=y.d[j];
            d[i]&=m;
        }
    }
};
struct Wire {
    Choices first[L];
    Mask later[L][L];
    int x[L];
    Wire(int n,const U* deck,const U* wire,int prev,int length) {
        int inv[N];
        for(int k=0;k<n;k++) inv[deck[k]]=k;
        int p=prev<0?-1:inv[prev];
        for(int t=0;t<length;t++){
            int z=x[t]=inv[wire[t]];
            if(z!=p){
                first[t].b[0]=z;
                first[t].d[0]=bit(n)-2;
                if(p>=0){
                    first[t].b[1]=p;
                    first[t].d[1]=bit((z+n-p)%n);
                }
            }
            for(int j=0;j<t;j++){
                Mask m=0;
                if(z!=p){
                    m=bit((z+n-x[j])%n);
                    if((2*p+n-x[j])%n==z) m|=bit((p+n-x[j])%n);
                }
                later[t][j]=m&~Mask(1);
            }
            p=z;
        }
    }
};
struct State {
    Choices q[A];
    int last[A];
    State(){ fill(last,last+A,-1); }
    // Degree at most two on the left. Augmenting paths check injectivity.
    bool augment(int a, int* owner, Mask& seen) const {
        for(int j=0;j<2;j++) if(q[a].d[j]){
            int b=q[a].b[j];
            if(seen&bit(b)) continue;
            seen|=bit(b);
            if(owner[b]<0 || augment(owner[b],owner,seen)){
                owner[b]=a; return true;
            }
        }
        return false;
    }
    bool match() const {
        int owner[N]; fill(owner,owner+N,-1);
        for(int a=0;a<A;a++) if(last[a]>=0){
            Mask seen=0;
            if(!augment(a,owner,seen)) return false;
        }
        return true;
    }
    // If slot choices do not shrink, the old matching still suffices.
    int step(int a,int t,const Wire& w) {
        int j=last[a];
        Mask old=q[a].slots();
        if(j==-1) q[a]=w.first[t];
        else q[a].require(w.later[t][j]);
        last[a]=t;
        Mask now=q[a].slots();
        if(!now) return 1;
        if(old!=now && !match()) return 2;
        return 0;
    }
    int merge(const State& other) {
        for(int a=0;a<A;a++) if(other.last[a]>=0){
            if(last[a]<0) q[a]=other.q[a];
            else q[a].intersect(other.q[a]);
            if(!q[a].slots()) return 1;
            last[a]=other.last[a];
        }
        return match()?0:2;
    }
};
// Check prefixes in order. For two panels interleave equal-length prefixes.
int prefix(const Wire& u,const Wire& v,const U* a,const U* b,int len,int& why) {
    State left,right;
    for(int t=0;t<len;t++){
        if((why=left.step(a[t],t,u))) return t;
        if(b){
            if((why=right.step(b[t],t,v))) return t;
            State both=left;
            if((why=both.merge(right))) {why+=2; return t;}
        }
    }
    why=0;
    return len;
}
extern "C" int check(int n,const U* deck,int prev,int len,const U* w,const U* z,
                     const U* a,const U* b,int* why){
    Wire u(n,deck,w,prev,len),v(n,deck,z,prev,len);
    return prefix(u,v,a,b,len,*why);
}
struct Row {
    array<U,K> canon;
    int offset;
};
struct Index {
    vector<U> text;
    vector<Row> rows;
    // At depth t, jump[lo][t] is exclusive end of the range sharing t+1 letters.
    vector<array<int,K>> jump;
    Index(const U* s,int n):text(s,s+n),rows(n-L+1),jump(rows.size()) {
        for(int i=0;i<(int)rows.size();i++){
            int ids[A]; fill(ids,ids+A,-1);
            int next=0;
            rows[i].offset=i;
            for(int j=0;j<K;j++){
                int& k=ids[s[i+j]];
                if(k<0) k=next++;
                rows[i].canon[j]=k;
            }
        }
        sort(rows.begin(),rows.end(),[](const Row& x,const Row& y){return x.canon<y.canon;});
        for(int i=(int)rows.size()-1;i>=0;i--){
            bool shared=(i+1<(int)rows.size());
            for(int t=0;t<K;t++){
                shared=shared && rows[i].canon[t]==rows[i+1].canon[t];
                jump[i][t]=shared?jump[i+1][t]:i+1;
            }
        }
    }
    void visit(const Wire& w,State& state,int lo,int hi,int t,
               vector<int>& kept,int64_t* stats) const {
        for(int i=lo;i<hi;){
            int end=jump[i][t], a=rows[i].canon[t];
            auto old=state.q[a];
            int oldt=state.last[a];
            stats[2*K+1]++;
            int fail=state.step(a,t,w);
            if(fail) stats[(fail-1)*K+t]+=end-i;
            else if(t+1==K){
                stats[2*K]+=end-i;
                for(int j=i;j<end;j++) kept.push_back(rows[j].offset);
            } else visit(w,state,i,end,t+1,kept,stats);
            state.last[a]=oldt;
            state.q[a]=old;
            i=end;
        }
    }
    vector<int> local(const Wire& w,int64_t* stats) const {
        State state;
        vector<int> kept;
        visit(w,state,0,(int)rows.size(),0,kept,stats);
        sort(kept.begin(),kept.end());
        return kept;
    }
};
extern "C" Index* build(const U* s,int n){return new Index(s,n);}
extern "C" void release(Index* index){delete index;}
extern "C" void scan(Index* idx,const U* deck,int prev,const U* w,const U* z,
                     int64_t cap,int64_t* stats) {
    Wire u(N,deck,w,prev,L),v(N,deck,z,prev,L);
    auto left=idx->local(u,stats);
    auto right=idx->local(v,stats+2*K+2);
    stats+=4*K+4;
    stats[0]=int64_t(left.size())*right.size();
    for(int i:left) for(int j:right){
        if(stats[1]==cap) return;
        ++stats[1];
        // Recreate named letter domains at the original offsets after sharing.
        int why;
        int t=prefix(u,v,idx->text.data()+i,idx->text.data()+j,L,why);
        for(int h=0;h<3;h++) stats[2+h]+=t>=32+16*h;
        if(t<L) ++stats[5+(why-1)*L+t];
    }
}
