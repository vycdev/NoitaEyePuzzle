// Wide offset experiment. Read binary controls from delay.py.
#define main initial_screen
#include "screen.cpp"
#undef main
#include <chrono>
#include <unordered_set>
using Clock=chrono::steady_clock;
constexpr int LO=-65617,HI=65618;
struct Draws {
    vector<i64> d;
    explicit Draws(i64 root):d(HI-LO+83){
        i64 s=root*power(P-1+LO)%P;
        for(auto& u:d){u=s;s=s*M%P;}
        assert(d[-LO]==root);
    }
    Perm move(int start) const {
        Perm a=identity();
        const i64* p=d.data()+(start-LO);
        for(int i=82;i>0;i--) swap(a[i],a[(i*(*++p)+P/2)/P]);
        return a;
    }
};
// Audit direction: recover the PM stream from the last draw backwards, then undo swaps.
struct Backwards {
    vector<i64> rev;
    explicit Backwards(i64 root):rev(HI-LO+83){
        i64 s=root*power(HI+82)%P,back=power(P-2);
        for(auto& v:rev){v=s;s=s*back%P;}
        assert(rev[HI+82]==root);
    }
    Perm move(int start) const {
        Perm r=identity();
        for(int i=1;i<=82;i++){
            i64 v=rev[HI-start+i-1]*i;
            int k=int(v/P)+(2*(v%P)>P);
            swap(r[i],r[k]);
        }
        return inverse(r);
    }
};

struct Trace {
    int count[50]{};
    u8 slot[50][9]{};
    int subtract[2]{},den[2]{};
    Trace(const Rows& rows,const Perm& B,const Perm& label){
        const Perm pos=inverse(B);
        for(int c=1;c<=50;c++){
            set<vector<u8>> paths;
            for(const auto& row:rows) paths.emplace(row.begin()+1,row.begin()+c+1);
            for(const auto& p:paths) slot[c-1][count[c-1]++]=pos[label[p.back()]];
            for(int f:{0,1}) if(c>2*f&&c<=48+2*f){
                for(int j=2*f;j<c-1;j++) den[f]+=count[c-1]*count[j];
                for(int j=0;j<count[c-1];j++) for(int k=0;k<j;k++)
                    subtract[f]+=slot[c-1][j]==slot[c-1][k];
            }
        }
        assert(count[0]==1&&count[1]==1);
    }
};
struct Cyclic {
    // All t=0..49 lookup addresses, indexed into repeated portions of each cycle.
    u8 repeated[N*99];
    int at[N];
    explicit Cyclic(const Perm& S){
        bool seen[N]{};
        int w=0;
        for(int x=0;x<N;x++) if(!seen[x]){
            int k=x,start=w+49;
            w=start;
            do{
                seen[k]=true;
                at[k]=w;
                repeated[w++]=k;
                k=S[k];
            }while(k!=x);
            int l=w-start;
            for(int j=0;j<49;j++){
                repeated[w+j]=repeated[w+j-l];
                repeated[start-1-j]=repeated[start-1-j+l];
            }
            w+=49;
        }
    }
    template<int D> array<int,2> count(const Trace& tr) const {
        int n=0,h[N]{};
        for(int t=0;t<48;t++){
            const u8* a=repeated+49+D*t;
            for(int j=0;j<tr.count[t];j++)
                n+=h[a[at[tr.slot[t][j]]-49]]++;
        }
        int first=n-tr.subtract[0];
        n-=--h[tr.slot[0][0]];
        n-=--h[repeated[at[tr.slot[1][0]]+D]];
        for(int t=48;t<50;t++) for(int j=0;j<tr.count[t];j++)
            n+=h[repeated[at[tr.slot[t][j]]+D*t]]++;
        return {first,n-tr.subtract[1]};
    }
};
// Replay uses the original 48-clock physical decks, with no cycle or frame shortcuts.
struct Verify {
    array<Archive,2> arcs;
    array<Perm,2> B;
    Perm undo;
    Verify(const Rows& r,const array<Perm,2>& bases,const Perm& pi):
        arcs{Archive(r,1),Archive(r,3)},B(bases),undo(inverse(pi)) {}
    void check(const Perm& S,int b,const array<int,2>& totals,const Trace& t) const {
        Tables table;
        table.deck[0]=B[b];
        for(int a=1;a<T;a++) for(int k=0;k<N;k++)
            table.deck[a][k]=table.deck[a-1][S[k]];
        for(int f:{0,1}){
            assert(arcs[f].den==t.den[f]);
            assert(table.physical(arcs[f],undo)==totals[f]);
        }
    }
};
struct Summary {
    Frac top;
    int cells=0,over=0;
    array<int,4> count{};
    array<Frac,4> region{};
    void add(int k,Frac v){
        ++cells;
        if(top<v) top=v;
        if(region[k]<v) region[k]=v;
        ++count[k];
        if(v.a*50>=v.b) ++over;
    }
};
struct HashPerm {
    size_t operator()(const Perm& v) const {
        size_t h=0;
        for(int x:v) h=257*h+x;
        return h;
    }
};

Summary sweep(const Rows& rows,const array<Perm,2>& B,const Perm& pi,i64 seed,
              bool full_replay, bool check_alias, const Frac* bound=nullptr){
    Draws draws(seed);
    Backwards rev(seed);
    const Trace tr[2]={Trace(rows,B[0],pi),Trace(rows,B[1],pi)};
    Verify v(rows,B,pi);
    unordered_set<Perm,HashPerm> seen[2];
    Summary out;
    int peakOffset=0,peakBase=0,peakDir=0;
    array<int,2> peak{};
    for(int k=LO;k<=HI;k++){
        if(k>-82&&k<9) continue;
        Perm S=draws.move(k);
        if(full_replay) assert(S==rev.move(k));
        Cyclic cycle(S);
        for(int b:{0,1}){
            if(k>=9 && (b?(k<82):(k>65544))) continue;
            const auto& t=tr[b];
            for(int inv=0;inv<2;inv++){
                auto nums=inv?cycle.count<1>(t):cycle.count<-1>(t);
                if(check_alias){
                    assert(seen[b].insert(inv?inverse(S):S).second);
                }
                bool verify=full_replay;
                for(int f:{0,1}){
                    Frac val{nums[f],t.den[f]};
                    if(out.top<val || !out.cells){
                        peakOffset=k;peakBase=b;peakDir=inv;peak=nums;
                    }
                    out.add(2*(k>=9)+b,val);
                    if(bound && !(val<*bound)) verify=true;
                }
                if(verify){
                    Perm replay=rev.move(k);
                    assert(S==replay);
                    v.check(inv?inverse(replay):replay,b,nums,t);
                }
                if(bound && !(out.top<*bound) && !full_replay) return out;
            }
        }
    }
    Perm winner=rev.move(peakOffset);
    v.check(peakDir?inverse(winner):winner,peakBase,peak,tr[peakBase]);
    assert(out.cells==1048580);
    return out;
}
int main(){
    uint32_t n=0,goal=0,alias=0;
    read_exact(n);read_exact(goal);read_exact(alias);
    Rows r;array<Perm,2> B;
    read_exact(r);read_exact(B);
    auto tic=Clock::now();
    auto seconds=[&](){return chrono::duration<double>(Clock::now()-tic).count();};
    auto base=sweep(r,B,identity(),START,true,alias);
    cout<<"main "<<base.cells<<" "<<base.top.a<<" "<<base.top.b<<" "<<base.over;
    for(int i=0;i<4;i++) cout<<" "<<base.count[i]<<" "<<base.region[i].a<<" "<<base.region[i].b;
    cout<<" "<<seconds()<<endl;
    for(int null:{0,1}){
        int hits=0,done=0,full=0;
        i64 visited=0;
        for(unsigned i=0;i<n;i++){
            Perm pi=identity(); uint32_t seed=START;
            if(null) read_exact(seed);else read_exact(pi);
            if(hits>=int(goal)) continue;
            bool audit=(i==0&&alias);
            auto res=sweep(r,B,pi,seed,audit,false,goal>n?nullptr:&base.top);
            if(goal>n && !audit){
                // Validate all cell values of the maximum sweep by a separate check on the first draw.
                assert(res.cells==1048580);
            }
            done++; hits+=!(res.top<base.top); full+=res.cells==1048580;visited+=res.cells;
            if(goal>n) cout<<"draw "<<null<<" "<<i<<" "<<res.top.a<<" "<<res.top.b<<endl;
        }
        cout<<"null "<<null<<" "<<hits<<" "<<done<<" "<<full<<" "<<visited<<" "<<seconds()<<endl;
    }
    return 0;
}
