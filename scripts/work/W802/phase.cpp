// Move the first shuffle by one raw draw per phase. For each residue mod 81,
// neighbouring windows reuse 46 of 47 rows. Two independent traversals.
#include "core.hpp"
#include <chrono>
#include <cstring>
using Clock=chrono::steady_clock;
using Vec=array<int,8>;
constexpr int STRIDE=81,BLOCK=81*1024;
struct Profile {
    // At most nine distinct prefixes per clock. Same-clock rank coincidences
    // are invariant under a common permutation of slots at that clock.
    int n=0,same=0,den=0;
    bool ok=false;
    struct Point { uint16_t offset; Byte slot; };
    Point a[T*9]{};
    Byte k[T]{},by_clock[T][9]{};
    void init(const Rows &rows,int f,const Perm &B,const Prefix &p){
        Trace h;
        ok=homes(rows,f,B,h);
        den=p.den;
        if(!ok) return;
        // Recreate home slots independently using inverse card positions.
        Steps identity;
        identity.fill(id());
        Trace h2;
        assert(replay(rows,f,B,identity,h2) && h2==h);
        int cap=0;
        for(int t=0;t<T;t++){
            Perm bins{};
            for(int i=0;i<9;i++){
                if(p.first[i][t]){
                    Byte x=h[i][t];
                    a[n++]={uint16_t(t*N),x};
                    same+=bins[x]++;
                }
                if(p.unique[i][t]) by_clock[t][k[t]++]=h2[i][t];
            }
            cap+=*max_element(bins.begin(),bins.end());
        }
        assert(cap<256 && n==p.n);
    }
    int along(const Perm &initial,const Byte* curr) const {
        if(!ok) return -1;
        int hist[N]{};
        int total=0;
#ifdef __clang__
#pragma clang loop unroll_count(12)
#endif
        for(int i=0;i<n;i++){
            int y=curr[a[i].offset+initial[a[i].slot]];
            total+=hist[y]++;
        }
        return total-same;
    }
    int against(const Perm &end,const Perm* map) const {
        if(!ok) return -1;
        alignas(16) Byte hist[96]{};
        int within=0;
        for(int t=T-1;t>=0;t--){
            if(k[t]==9){
                for(int i=0;i<9;i++) ++hist[map[t][end[by_clock[t][i]]]];
                continue;
            }
            for(int i=0;i<k[t];i++){
                Byte home=by_clock[t][i];
                ++hist[map[t][end[home]]];
            }
        }
        for(int i=0;i<96;i++) within+=int(hist[i])*hist[i];
        return (within-n)/2-same;
    }
};
struct Plan {
    Scanner sc;
    Decks bases;
    Profile obs[4];
    explicit Plan(const Rows &r,const Decks &B):sc(r),bases(B){
        for(int j=0;j<4;j++) obs[j].init(r,1+2*(j%2),B[j/2],sc.pref[j%2]);
    }
    void physical(i64 root,const Vec &v) const {
        // Match stop 9 then use the same supplied stream for either B.
        Menu m;
        make_menu(m,root*power(P-1-9)%P);
        m[2]=m[4]=m[0];m[3]=m[5]=m[1];
        auto s=sc.score(bases,m);
        for(int i=0;i<8;i++) assert(s[i].a==v[i]);
    }
};
struct Stats {
    uint64_t sum[8]{},square[8]{},check[8]{};
    int greatest[8]{},hit[8]{},counts[8]{};
    int replayed=0;
    Stats(){fill(greatest,greatest+8,-1);}
    void add(const Plan &p,const Vec &v,int offset,i64 state,bool test,bool delay){
        for(int i=0;i<8;i++){
            if(delay && (i<4?(offset<9 || offset>65544):offset<82))continue;
            int x=v[i];
            if(x<0)continue;
            int den=p.sc.pref[i%2].den;
            assert(x<=den);
            counts[i]++;
            sum[i]+=x;
            square[i]+=x*x;
            check[i]+=x*state; // modulo 2^64
            greatest[i]=max(greatest[i],x);
            if(50*x>=den) hit[i]++,test=true;
        }
        if(test){
            p.physical(state,v);
            replayed++;
        }
    }
    void print(const Plan &p)const{
        for(auto &x:p.sc.pref)cout<<x.den<<" ";
        for(int j=0;j<8;j++)
            cout<<counts[j]<<" "<<sum[j]<<" "<<square[j]<<" "<<check[j]<<" "<<greatest[j]<<" "<<hit[j]<<" ";
        cout<<replayed<<" ";
    }
};
// Accumulate tail maps forward from a common left boundary, invert at t=0.
// The reverse traversal instead takes a common right boundary and carries
// its labels backward, using the reversed sequence of individual swaps.
using Both = array<vector<Perm>,2>;
inline void forward(const uint32_t* draws,int n,Both &idx){
    idx[0][0]=idx[1][0]=id();
    for(int t=1;t<n;t++){
        Perm q=id();
        for(int i=81;i>=1;i--){
            i64 z=i64(*++draws)*i+P/2;
            auto j=z>>31;
            j+=((z&P)+j>=P);
            swap(q[i+1],q[j+1]);
        }
        auto invq=inv(q);
        idx[0][t]=idx[0][t-1];
        idx[1][t]=idx[1][t-1];
        advance(idx[0][t],invq);
        advance(idx[1][t],q);
    }
}
inline void backward(const uint32_t *draws,int n,Both &idx){
    idx[0][n-1]=idx[1][n-1]=id();
    for(int t=n-2;t>=0;t--){
        Perm r=id();
        for(int i=1;i<=81;i++){
            i64 z=i64(*draws--)*i;
            auto j=(2*z/P+1)/2;
            swap(r[i+1],r[j+1]);
        }
        for(int i=0;i<N;i++){
            idx[0][t][i]=idx[0][t+1][r[i]];
            idx[1][t][r[i]]=idx[1][t+1][i];
        }
    }
    for(int d:{0,1}) for(int t=0;t<n;t++) idx[d][t]=inv(idx[d][t]);
}
template<bool rev>
Stats scan(const Plan &plan,int root,int length,bool delay){
    static_assert(sizeof(Perm)==N);
    Stats stats;
    vector<uint32_t> draws(BLOCK+STRIDE*(T-1));
    Both idx;
    for(auto &a:idx)a.resize(BLOCK/STRIDE+T);
    const i64 undo=power(P-2);
    for(int off=0;off<length;off+=BLOCK){
        int count=min(BLOCK,length-off);
        int last=count-1+STRIDE*(T-1);
        i64 s=i64(root)*power(off+(rev?last:0))%P;
        for(int i=0;i<=last;i++){
            draws[rev?last-i:i]=s;
            s=s*(rev?undo:G)%P;
        }
        for(int a=0;a<STRIDE && a<count;a++){
            int size=1+(count-1-a)/STRIDE;
            int n=size+T-1;
            if(rev) backward(draws.data()+a+STRIDE*(n-1),n,idx);
            else forward(draws.data()+a,n,idx);
            for(int l=0;l<size;l++){
                int k=rev?size-1-l:l;
                int at=a+STRIDE*k;
                Vec v;
                for(int d:{0,1}){
                    const auto *here=idx[d].data()+k;
                    Perm initial=inv(*here);
                    for(int i=0;i<4;i++){
                        auto &h=plan.obs[i];
                        int val=rev?h.against(initial,here):h.along(initial,reinterpret_cast<const Byte*>(idx[d].data())+k*N);
                        v[4*(i/2)+2*d+i%2]=val;
                    }
                }
                bool audit=(at==0 || at==count-1 || at==count/2);
                if(audit)assert(draws[at]==i64(root)*power(off+at)%P);
                stats.add(plan,v,off+at,draws[at],audit,delay);
            }
        }
    }
    return stats;
}
int main(int argc,char** argv){
    assert(argc==2);
    int rev=atoi(argv[1]);
    int root;
    while(fread(&root,sizeof(root),1,stdin)==1){
        int n,delay;
        get(n);get(delay);
        assert(root>0&&root<P&&n>0&&n<=(1<<25));
        assert(!delay||n==65619);
        Rows r;Decks b;get(r);get(b);
        auto tic=Clock::now();
        Plan p(r,b);
        auto s=rev?scan<true>(p,root,n,delay):scan<false>(p,root,n,delay);
        s.print(p);
        cout<<chrono::duration<double>(Clock::now()-tic).count()<<endl;
    }
}
