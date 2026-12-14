// Terminal-indexed count. Generate PM history in chronological order.
// One 82-draw block serves stride 82 at tick t and stride 83 at t+1.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>
using u32=uint32_t;
using u64=uint64_t;
constexpr int K=4, M=83, W=32;
using Counts=std::array<int,16>;
struct Totals {
    u64 active=0, mass=0;
    int peak=0;
    u32 witness=0;
    void add(int amount, u32 x){
        active+=amount!=0;
        mass+=amount;
        if(amount>peak){peak=amount;witness=x;}
    }
};
struct Tally {
    Totals cells[16],all,occupied;
    std::array<u64,17> active{};
    std::array<u64,65536> masks{};
    u64 above=0,weighted=0,sd=0;
    std::array<u64,128> hist{};
    void record(u32 x,const Counts& a,int cut){
        int sum=0,support=0,mask=0;
        for(int i=0;i<16;++i){
            cells[i].add(a[i],x);
            sum+=a[i];
            support+=a[i]>0;
            mask|=(a[i]>0)<<i;
        }
        active[support]++;
        masks[mask]++;
        all.add(sum,x);
        occupied.add(support,x);
        if(sum>=cut){++above;weighted+=sum;}
        ++hist[std::min(sum,127)];
        sd+=u64(sum)*sum;
    }
    void report(){
        auto dump=[](Totals a){printf("%llu %llu %d %u\n",a.active,a.mass,a.peak,a.witness);};
        for(auto a:cells) dump(a);
        dump(all);dump(occupied);
        printf("%llu %llu %llu\n",above,weighted,sd);
        for(auto a:active) printf("%llu ",a);
        puts("");
        for(auto a:hist) printf("%llu ",a);
        puts("");
        for(int i=0;i<65536;i++) if(masks[i]) printf("%d:%llu ",i,masks[i]);
        puts("");
    }
};
// List from oldest to newest nonzero site. For size A, edge[A] points
// to the A-th newest site. A change to this timestamp advances the last
// allowable start. Differences count first completions, including zero gaps.
struct Recency {
    int date[M]{},prev[M]{},next[M]{},edge[K]{};
    void init(int n,const int* a){
        for(int i=1;i<n;i++){
            next[i]=i+1<n?i+1:0;
            prev[i]=i-1;
            date[i]=i-n;
        }
        next[0]=1;prev[0]=n-1;
        for(int j=0;j<K;j++) edge[j]=n-a[j];
    }
    inline void push(int tick,int site,int* out){
        if(!site){std::fill_n(out,K,0);return;}
        int old=date[site];
        for(int j=0;j<K;j++){
            int b=edge[j];
            if(old<=date[b]){
                int e=next[b];
                edge[j]=e;
                assert(e!=0);
                out[j]=date[e]-date[b];
            }else out[j]=0;
        }
        date[site]=tick;
        int l=prev[site],r=next[site];
        next[l]=r;prev[r]=l;
        int tail=prev[0];
        next[tail]=site;prev[site]=tail;next[site]=0;prev[0]=site;
    }
    bool ready()const{return date[next[0]]>=0;}
};

u32 power(u32 b,u64 k,u32 p){
    u32 v=1;
    for(;k;k>>=1,b=u64(b)*b%p) if(k&1) v=u64(v)*b%p;
    return v;
}

int main(int argc,char**argv){
    // period p g n a1 a2 a3 a4 first_state count warm_ticks cut
    assert(argc==12);
    auto arg=[&](int i){return u32(strtoul(argv[i],nullptr,10));};
    u32 p=arg(1),g=arg(2),n=arg(3),x0=arg(8),count=arg(9),warm=arg(10);
    int sizes[K],cut=arg(11);
    for(int i=0;i<K;i++){
        sizes[i]=arg(4+i);
        assert(sizes[i]>1&&sizes[i]<int(n));
    }
    assert(n<=M && n>=5 && count>0 && warm>n);
    std::vector<std::pair<u32,Counts>> probes;
    u32 query;
    while(scanf("%u",&query)==1) probes.push_back({query,{}});
    std::sort(probes.begin(),probes.end());
    // Cheap gate on the rare state probes.
    static unsigned char filter[65536]{};
    for(auto& q:probes) filter[q.first&65535]=1;
    static Recency family[2][M][2];
    for(auto& group:family) for(auto& phase:group) for(auto& r:phase) r.init(n,sizes);
    static Tally totals;
    auto start=std::chrono::steady_clock::now();
    u32 x=u64(x0)*power(power(g,p-2,p),warm+n,p)%p;
    u32 states[M+W],q[W],inv[W];
    int prior[8]{},clock[2]{},phase[2]{};
    for(u32 j=0;j<n-1;j++){
        x=u64(x)*g%p;
        states[j]=x;
    }
    for(u64 block=0;block<u64(warm)+count;block+=W){
        for(int j=0;j<W;j++){
            x=u64(x)*g%p;
            states[n-1+j]=x;
            q[j]=inv[j]=0;
        }
        // Unwind swaps. q is the original label of final slot zero.
        // inv is the greatest i that swapped with zero, or zero if none.
        if(p==2147483647) {
            for(u32 i=1;i<n;i++){
#pragma clang loop vectorize(enable)
                for(int j=0;j<W;j++){
                    u32 s=states[n-i+j];
                    u64 m=u64(s)*i+1073741823;
                    u32 hi=m>>31;
                    u32 lo=u32(m)&2147483647;
                    u32 v=hi+((lo+hi+1)>>31);
                    q[j]=q[j]==v?i:q[j];
                    inv[j]=v==0?i:inv[j];
                }
            }
        } else for(u32 i=1;i<n;i++){
            for(int j=0;j<W;j++){
                u32 s=states[n-i+j];
                u32 v=(u64(s)*i+p/2)/p;
                q[j]=q[j]==v?i:q[j];
                inv[j]=v==0?i:inv[j];
            }
        }
        for(int j=0;j<W&&block+j<u64(warm)+count;j++){
            u64 tick=block+j;
            Counts a;
            std::copy_n(prior,8,a.begin()+8);
            for(int h=0;h<2;h++){
                auto& z=family[h][phase[h]];
                int* out=h?prior:a.data();
                z[0].push(clock[h],q[j],out);
                z[1].push(clock[h],inv[j],out+4);
                if(++phase[h]==int(n)-1+h){phase[h]=0;++clock[h];}
            }
            if(tick+1==warm){
                for(int h=0;h<2;h++)
                    for(int i=0;i<int(n)-1+h;i++)
                        for(auto& z:family[h][i]) assert(z.ready());
            }
            if(tick>=warm){
                u32 st=states[n-1+j];
                if(tick==warm) assert(st==x0);
                totals.record(st,a,cut);
                if(filter[st&65535]){
                    auto it=std::lower_bound(probes.begin(),probes.end(),std::make_pair(st,Counts{}));
                    if(it!=probes.end()&&it->first==st){
                        printf("probe %u",st);
                        for(int v:a) printf(" %d",v);
                        puts("");
                    }
                }
            }
        }
        std::copy_n(states+W,n-1,states);
    }
    totals.report();
    fprintf(stderr,"%.6f seconds\n",std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count());
}
