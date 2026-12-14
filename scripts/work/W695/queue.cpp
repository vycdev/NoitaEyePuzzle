// Forward first-completion oracle. At a row's end, advance each pending
// start whose window has all its required sites. Do not retain ordered ranks.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <numeric>
#include <vector>

using L=unsigned long long;
using U=unsigned;
using B=unsigned char;
constexpr int MAX=83, RING=16384;
struct Row {B top,zero;};
struct Window {
    int need, left=0,occ[MAX]{};
    // [left,right) is the oldest unfinished suffix.
    inline int advance(B site, const B* tape){
        if(!site || occ[site]++ || --need) return 0;
        int begin=left;
        while(true){
            B v=tape[(left++)&(RING-1)];
            if(v && --occ[v]==0) break;
        }
        need=1;
        return left-begin;
    }
};
struct Phase {
    B tape[RING];
    int right=0;
    Window win[4];
    inline void push(B s,int *amount){
        assert(right-win[3].left<RING);
        tape[(right++)&(RING-1)]=s;
        for(int i=0;i<4;i++) amount[i]=win[i].advance(s,tape);
    }
};
struct Stats {
    L nz=0,total=0;
    U peak=0,arg=0;
    inline void observe(U x,U w){
        nz+=w>0;
        total+=w;
        if(w>peak){peak=w;arg=x;}
    }
};
static Stats stats[18];
static Phase groups[4][MAX];
static L mass[128],support[17],pattern[65536],above,weighted,second;
static std::array<U,65536> watch;
constexpr int BLOCK=8192;
template<bool real> void proposals(int n,U p,const U* states,Row* out){
    // Full chronological Fisher-Yates. The card exiled to slot i
    // will never move again. Track card zero and return the survivor.
    B d[MAX],identity[MAX];
    std::iota(identity,identity+n,0);
    for(int t=0;t<BLOCK;t++){
        memcpy(d,identity,n);
        int moved=0;
        const U* x=states+t;
        for(int i=n-1;i>0;i--){
            L u=*x++;
            U j=real ? (2*i*u+2147483647ULL)/4294967294ULL : (2*i*u+p)/(2*p);
            if(!d[j]) moved=i;
            d[j]=d[i];
        }
        out[t]={d[0],B(moved)};
    }
}
int main(int argc,char** argv){
    assert(argc==12);
    auto now=std::chrono::steady_clock::now();
    auto arg=[&](int i){return U(strtoul(argv[i],nullptr,10));};
    U p=arg(1),g=arg(2),n=arg(3),x=arg(8),len=arg(9),warm=arg(10),cut=arg(11);
    for(auto& gr:groups) for(auto& z:gr) for(int i=0;i<4;i++) z.win[i].need=arg(4+i);
    std::vector<U> wanted;
    U y;
    while(scanf("%u",&y)==1){
        watch[y>>15]=1;
        wanted.push_back(y);
    }
    std::sort(wanted.begin(),wanted.end());
    // Back up exactly warm+n-1 draws by lifting each residue to a multiple of g.
    std::vector<L> lift(g);
    for(U k=0;k<g;k++) lift[(g-L(p)*k%g)%g]=L(p)*k;
    for(U k=0;k<warm+n-1;k++) x=(x+lift[x%g])/g;
    U s[BLOCK+MAX];
    Row rows[BLOCK+1]{};
    for(U j=0;j<n-1;j++){
        s[j]=x;x=L(x)*g%p;
    }
    U short_phase=0,long_phase=0;
    for(L base=0;base<L(warm)+len;base+=BLOCK){
        for(U j=0;j<BLOCK;j++){
            s[n-1+j]=x;
            x=L(x)*g%p;
        }
        if(p==2147483647) proposals<true>(n,p,s+1,rows+1);
        else proposals<false>(n,p,s+1,rows+1);
        for(U j=0;j<BLOCK&&base+j<L(warm)+len;j++){
            int a[16];
            groups[0][short_phase].push(rows[j+1].top,a);
            groups[1][short_phase].push(rows[j+1].zero,a+4);
            groups[2][long_phase].push(rows[j].top,a+8);
            groups[3][long_phase].push(rows[j].zero,a+12);
            if(++short_phase==n-1) short_phase=0;
            if(++long_phase==n) long_phase=0;
            if(base+j+1==warm){
                for(int h=0;h<4;h++) for(U r=0;r<n-1+h/2;r++)
                    assert(groups[h][r].win[3].left>0);
            }
            if(base+j<warm) continue;
            U state=s[n-1+j];
            if(base+j==warm) assert(state==arg(8));
            U sum=0,bits=0;
            for(int i=15;i>=0;i--){
                stats[i].observe(state,a[i]);
                sum+=a[i];
                bits=2*bits+(a[i]!=0);
            }
            int available=__builtin_popcount(bits);
            stats[16].observe(state,sum);stats[17].observe(state,available);
            if(sum>=cut){++above;weighted+=sum;}
            second+=L(sum)*sum;
            ++mass[std::min(sum,127U)];
            ++pattern[bits];++support[available];
            if(watch[state>>15] && std::binary_search(wanted.begin(),wanted.end(),state)){
                printf("probe %u",state);
                for(int c:a) printf(" %d",c);
                puts("");
            }
        }
        rows[0]=rows[BLOCK];
        memcpy(s,s+BLOCK,(n-1)*sizeof(U));
    }
    for(auto& v:stats) printf("%llu %llu %u %u\n",v.nz,v.total,v.peak,v.arg);
    printf("%llu %llu %llu\n",above,weighted,second);
    for(auto a:support) printf("%llu ",a);
    puts("");
    for(auto a:mass) printf("%llu ",a);
    puts("");
    for(int i=0;i<65536;i++) if(pattern[i]) printf("%d:%llu ",i,pattern[i]);
    puts("");
    fprintf(stderr,"%.6f seconds\n",std::chrono::duration<double>(std::chrono::steady_clock::now()-now).count());
}
