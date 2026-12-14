// Necessary grouping test in the kernel of the L=8 late system.
// All eliminations homogeneous. No candidate plaintext or tag vectors.
#include <cstdint>
#include <algorithm>
#include <vector>
#include <ctime>
#include <cassert>
using namespace std;
using U=uint64_t;
using Mask=unsigned __int128;
static Mask flag(int i){return Mask(1)<<i;}
struct Timeout{};

template<int Q>struct V {
    U x=0,y=0;
    U nz() const {return Q==2?x:x|y;}
    V minus()const{return Q==2?*this:V{y,x};}
    V operator+(V b)const{
        if constexpr(Q==2)return {x^b.x,0};
        U a=~(x|y),c=~(b.x|b.y);
        return {(x&c)|(b.x&a)|(y&b.y),(y&c)|(b.y&a)|(x&b.x)};
    }
    V operator-(V b)const{return *this+b.minus();}
    int dot(V b)const{
        if constexpr(Q==2)return __builtin_parityll(x&b.x);
        return (66+__builtin_popcountll((x&b.x)|(y&b.y))
            -__builtin_popcountll((x&b.y)|(y&b.x)))%3;
    }
};
template<int Q>struct Space{
    using F=V<Q>;
    F p[64];
    int seq[64],n=0;
    U live,domain;
    Space(U d):live(d),domain(d){}
    F reduce(F x)const{
        U b;
        while((b=x.nz()&~live)){
            int i=__builtin_ctzll(b);
            if(Q==2 || ((x.x>>i)&1))x=x-p[i];
            else x=x+p[i];
        }
        return x;
    }
    void add(F x){
        x=reduce(x);
        if(!x.nz())return;
        int i=__builtin_ctzll(x.nz());
        p[i]=((x.x>>i)&1)?x:x.minus();
        live^=U(1)<<i;
        seq[n++]=i;
    }
    void revert(int k){
        while(n>k)live|=U(1)<<seq[--n];
    }
    F direction()const{
        // Sole direction if dimension one. Only the induced equality
        // classes of history functions are needed.
        F a{live,0};
        for(int i=n-1;i>=0;i--){
            int j=seq[i],v=p[j].dot(a);
            if(v==Q-1)a.x|=U(1)<<j;
            else if(v)a.y|=U(1)<<j;
        }
        return a;
    }
};

template<int Q>struct Groups{
    using F=V<Q>;
    using E=Space<Q>;
    int m,L,d;
    F row[82][9],sum[9];
    int spare[4]{};
    double deadline;
    U ticks=0,spaces=0,lines=0;
    Groups(int m0,int l,int d0,const uint8_t* src,double sec):
        m(m0),L(l),d(d0),deadline(double(clock())/CLOCKS_PER_SEC+sec){
        assert(m<=82 && L<=8 && d>0 && d<64);
        for(int i=0;i<m;i++)for(int j=0;j<=L;j++){
            F &v=row[i][j];
            for(int k=0;k<d;k++){
                int a=*src++;
                if(a==1)v.x|=U(1)<<k;
                if(a==2)v.y|=U(1)<<k;
            }
            sum[j]=sum[j]+v;
        }
        if(Q==3)for(int i=0;i<m;i++)for(int j=0;j<=L;j++)row[i][j]=row[i][j]-sum[j];
    }
    void timecheck(){
        if(!(++ticks%32768) && double(clock())/CLOCKS_PER_SEC>deadline)throw Timeout();
    }
    // A one-dimensional residual space has a unique equality pattern
    // under nonzero scaling. History buckets must split into q-tuples.
    bool single(const E& e,Mask deleted){
        lines++;
        F a=e.direction();
        if(Q==2 && !sum[0].dot(a))return false;
        if(Q==3){
            int zeros=0;
            for(int i:spare)zeros+=row[i][0].dot(a)==0;
            if(zeros!=2)return false;
        }
        int digits[82]={},codes[82]={},count=1;
        for(int j=1;j<=L;j++){
            int hist[246]={},map[246];
            for(int i=0;i<m;i++){
                if(Q==3 && (deleted&flag(i)))continue;
                digits[i]=codes[i]*Q+row[i][j].dot(a);
                hist[digits[i]]++;
            }
            int next=0;
            for(int k=0;k<count*Q;k++)if(hist[k]){
                if(hist[k]%Q)return false;
                map[k]=next++;
            }
            count=next;
            for(int i=0;i<m;i++)if(Q==2 || !(deleted&flag(i)))codes[i]=map[digits[i]];
        }
        // Every history bucket needs matching tag multiplicities. A
        // forced same-tag pair is insufficient if a bucket is larger.
        // Leave any surviving line open without selecting T.
        return true;
    }
    bool tag_possible(const E& e)const{
        if(Q==2)return e.reduce(sum[0]).nz();
        int can=0;
        for(int i:spare)can+=!!e.reduce(row[i][0]).nz();
        return can>=2;
    }
    // Keep an extra set of already-reduced forms for repeated tests of
    // partners at the most expensive level.
    bool partners(E &e,Mask excluded,int anchor,F (*r)[9],F total,int stop){
        timecheck();
        if(!e.live)return false;
        if(!(e.live&(e.live-1)))return single(e,excluded);
        if(!tag_possible(e))return false;
        while(anchor<m && (excluded&flag(anchor)))anchor++;
        if(anchor>=m || !stop)return true;
        int mark=e.n;
        // GF(3): the other two ranks in a triple are unknown. Only
        // require one of them. Do not remove that pair from later tests.
        for(int i=Q==2?anchor+1:0;i<m;i++)if(i!=anchor && !(excluded&flag(i))){
            if(Q==2)e.add(r[anchor][0]+r[i][0]+total);
            for(int j=1;j<=L && e.live;j++)e.add(r[anchor][j]-r[i][j]);
            if(e.live && (Q==2 || e.reduce(r[anchor][0]-r[i][0]).nz())){
                Mask next=Q==2?excluded|flag(i)|flag(anchor):excluded;
                if(partners(e,next,anchor+1,r,total,stop-1))return true;
            }
            e.revert(mark);
        }
        return false;
    }
    bool compress(E &e,Mask excluded){
        if(!e.live)return false;
        if(!(e.live&(e.live-1)))return single(e,excluded);
        if(!tag_possible(e))return false;
        spaces++;
        // Reduced rows still have coordinates in the original basis.
        F reduced[82][9];
        for(int i=0;i<m;i++)if(!(excluded&flag(i)))
            for(int j=0;j<=L;j++)reduced[i][j]=e.reduce(row[i][j]);
        return partners(e,excluded,0,reduced,e.reduce(sum[0]),8);
    }
    bool match(E& e,Mask excluded,int depth){
        timecheck();
        if(!e.live)return false;
        if(depth==3 || 2*depth>=m)return compress(e,excluded);
        int a=0;
        while(excluded&flag(a))a++;
        int mark=e.n;
        for(int i=a+1;i<m;i++)if(!(excluded&flag(i))){
            e.add(row[a][0]+row[i][0]+sum[0]);
            for(int j=1;j<=L;j++)e.add(row[a][j]+row[i][j]);
            if(e.reduce(sum[0]).nz() && match(e,excluded|flag(a)|flag(i),depth+1))return true;
            e.revert(mark);
        }
        return false;
    }
    bool quartet(E &e,int i,Mask excluded,int depth){
        timecheck();
        if(!e.live)return false;
        if(depth==4){
            F a;
            for(int k:spare)a=a+row[k][0];
            e.add(a);
            return compress(e,excluded);
        }
        int mark=e.n;
        for(int r=i;r<=m-4+depth;r++){
            spare[depth]=r;
            for(int j=1;j<=L;j++)e.add(row[r][j]);
            if(quartet(e,r+1,excluded|flag(r),depth+1))return true;
            e.revert(mark);
        }
        return false;
    }
    int solve(){
        E e((U(1)<<d)-1);
        try{
            if(Q==2){
                for(int j=1;j<=L;j++)e.add(sum[j]);
                return match(e,0,0);
            }
            return quartet(e,0,0,0);
        }catch(Timeout&){return -1;}
    }
};
template<int Q>static int check(int m,int l,int d,const uint8_t* x,double sec,U *out){
    Groups<Q> g(m,l,d,x,sec);
    int z=g.solve();
    out[0]=g.ticks;out[1]=g.spaces;out[2]=g.lines;
    return z;
}
extern "C" int partition_test(int q,int m,int l,int d,const uint8_t* x,double sec,U *out){
    return q==2?check<2>(m,l,d,x,sec,out):check<3>(m,l,d,x,sec,out);
}
