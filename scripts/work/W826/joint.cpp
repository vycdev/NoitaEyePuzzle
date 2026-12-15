// Two-bit arbitrary lookup and arbitrary common digits. W826 follow-up 9.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
using namespace std;
using B=uint32_t;
struct Cap {};
struct Trial {
    int a,n,t,join,side,only[4],pin[74],f[30][30],inv[30][82],y[74][9];
    int offsets[4],path[74];
    long long budget,splits=0,visits=0;
    int deepest=0,done=0,good=0;
    double start,limit;
    double elapsed() const { return (clock()-start)/CLOCKS_PER_SEC; }
    bool read(){
        if(!(cin>>a>>n>>t>>join>>side>>limit>>budget)) return false;
        start=clock();
        assert(t<=74 && n<=9 && a<=30 && a>=2 && join>0);
        for(int i=0;i<4;i++) cin>>only[i];
        for(int i=0;i<t;i++) cin>>pin[i];
        for(int r=0;r<a;r++) for(int x=0;x<a;x++) cin>>f[r][x];
        for(int r=0;r<a;r++) for(int z=0;z<82;z++) cin>>inv[r][z];
        for(int q=0;q<t;q++) for(int p=0;p<n;p++) cin>>y[q][p];
        return true;
    }
    void visit(int q){
        deepest=max(deepest,q);
        if((++visits%2048)==1 && elapsed()>=limit) throw Cap{};
    }
    void branch(){
        if(splits>=budget) throw Cap{};
        ++splits;
    }
    bool direct(int q,int p,int r){
        return find(f[r],f[r]+a,y[q][p])!=f[r]+a;
    }
    void verify(){
        B root=15;
        for(int p=0;p<n;p++){
            B after=15;
            for(int q=t-1;q>=0;q--){
                B before=0;
                for(int h=0;h<4;h++) if(after&(3<<(2*(h%2)))){
                    if(direct(q,p,(path[q]+offsets[h])%a)) before|=1u<<h;
                }
                after=before;
            }
            assert(after);
            if(p<join) root&=after;
        }
        assert(root);
    }
};

// A. Integer masks of allowed digits; permit all reads of compatible states.
struct ByDigit {
    Trial &j;
    B shifted[74][9][30]{};
    explicit ByDigit(Trial& x):j(x){
        for(int q=0;q<j.t;q++) for(int p=0;p<j.n;p++)
            for(int r=0;r<j.a;r++){
                bool ok=j.inv[r][j.y[q][p]]>=0;
                if(q==0 && p<j.join) for(int i=0;i<j.join;i++) ok&=j.inv[r][j.y[q][i]]>=0;
                if(ok) for(int v=0;v<j.a;v++) shifted[q][p][v]|=1u<<((r+j.a-v)%j.a);
            }
    }
    bool go(int q,B can0,B can1){
        if(q==j.t) return true;
        j.visit(q);
        B choices=j.pin[q]<0 ? (1u<<j.a)-1 : (1u<<j.pin[q]);
        B even[9],odd[9];
        for(int p=0;p<j.n;p++){
            auto z=shifted[q][p];
            auto w=j.offsets;
            bool zero=can0&(1u<<p),one=can1&(1u<<p);
            even[p]=(zero?z[0]:0)|(one?z[w[2]]:0);
            odd[p]=(zero?z[w[1]]:0)|(one?z[w[3]]:0);
            choices&=even[p]|odd[p];
            if(!choices) return false;
        }
        if((choices&(choices-1)) || (!q && (even[0]&odd[0]&choices))) j.branch();
        while(choices){
            B v=choices&-choices;
            choices^=v;
            B nx=0,ny=0;
            for(int p=0;p<j.n;p++){
                if(v&even[p]) nx|=1u<<p;
                if(v&odd[p]) ny|=1u<<p;
            }
            B triple=(1u<<j.join)-1;
            if(q==0 && (nx&ny&triple)){
                if(go(1,nx,ny&~triple)){ j.path[0]=__builtin_ctz(v); return true; }
                nx&=~triple;
            }
            if(go(q+1,nx,ny)){ j.path[q]=__builtin_ctz(v); return true; }
        }
        return false;
    }
    bool run(){ return go(0,511,511); }
};

// B. Try digits directly, using current offset rows to intersect the set
// of panels that support each of the four possible incoming histories.
// Cache the exact last failure per hash slot, checking full state equality.
struct ByRow {
    Trial &j;
    B panels[74][30]{};
    uint64_t dead[74][256]{};
    explicit ByRow(Trial& x):j(x){
        for(int q=0;q<j.t;q++) for(int r=0;r<j.a;r++){
            for(int p=0;p<j.n;p++) if(j.direct(q,p,r)) panels[q][r]|=1u<<p;
            B group=(1u<<j.join)-1;
            if(q==0 && (panels[q][r]&group)!=group) panels[q][r]&=~group;
        }
    }
    bool walk(int t,B a,B b){
        if(t==j.t) return true;
        j.visit(t);
        uint64_t key=(((uint64_t(j.done)+1)<<18)|(a<<9)|b);
        auto &slot=dead[t][(a+127*b)&255];
        if(slot==key) return false;
        int n=0;
        for(int d=j.a-1;d>=0;--d){
            if(j.pin[t]>=0 && d!=j.pin[t]) continue;
            auto p=panels[t];
            B e=(a&p[d])|(b&p[(d+j.offsets[2])%j.a]);
            B o=(a&p[(d+j.offsets[1])%j.a])|(b&p[(d+j.offsets[3])%j.a]);
            if((e|o)!=(1u<<j.n)-1) continue;
            if(++n==2 || (!t && n==1 && (e&o&1))) { j.branch(); n=2; }
            B joined=(1u<<j.join)-1;
            if(!t && (e&o&joined)){
                if(walk(1,e&~joined,o)){ j.path[0]=d; return true; }
                o&=~joined;
            }
            if(walk(t+1,e,o)){ j.path[t]=d; return true; }
        }
        slot=key;
        return false;
    }
    bool run(){ return walk(0,(1u<<j.n)-1,(1u<<j.n)-1); }
};

template <typename Solver>
void solve(Trial& j){
    Solver s(j);
    int total=j.only[0]<0 ? j.a*j.a*j.a : 1;
    uint64_t mask=0;
    for(int i=0;i<total;i++){
        int k=i;
        for(int h=0;h<4;h++){
            j.offsets[h]=j.only[0]>=0 ? j.only[h] : h==0 ? 0 : k%j.a;
            if(h) k/=j.a;
        }
        if(s.run()){
            j.verify();
            ++j.good;
            if(i<64) mask|=1ULL<<i;
        }
        ++j.done;
    }
    if(j.a<=4) cout<<mask<<' ';
}

int main(){
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    for(;;){
        Trial j;
        if(!j.read()) break;
        try {
            if(!j.side) solve<ByDigit>(j);
            else solve<ByRow>(j);
        } catch(Cap&){
            if(j.a<=4) cout<<-1<<' ';
        }
        cout<<j.done<<' '<<j.good<<' '<<j.splits<<' '<<j.visits<<' '<<j.deepest<<' '<<j.elapsed()<<endl;
    }
}
