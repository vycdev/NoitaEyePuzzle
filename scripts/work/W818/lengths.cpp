// Simultaneous length-menu counts. Route A sums over interior support
// subsets. Route B makes a fresh backwards path search per allowed set.
#include "project.cpp"
namespace lengths {
using namespace project;
constexpr int K=1<<15;
using Row=array<uint32_t,256>;
struct Tables {
    Records& z;
    vector<Row> bins;
    int h;
    uint64_t* out;
    W ways[K]={};
    explicit Tables(Records& r):z(r),bins(K),h(z.h){}
    int support(W x)const{
        int m=0;
        while(x){
            int a=Records::low(x);
            x&=x-1;
            if(x)m|=1<<(Records::low(x)-a-2);
        }
        return m;
    }
    void sum(){
        for(W bits:z.marks){
            int i=z.a-(Records::low(bits)+z.lo);
            int j=z.b-(Records::high(bits)+z.lo);
            assert(i>=0 && i<16 && j>=0 && j<16);
            ++bins[support(bits)][i*16+j];
        }
        // Each cell is now a histogram of exactly the lengths needed by
        // full interior blocks. Sum every bin into each of its supersets.
        for(int b=1;b<K;b*=2)for(int m=0;m<K;m++)if(m&b){
            auto& target=bins[m];
            const auto& from=bins[m^b];
            for(int j=0;j<256;j++)target[j]+=from[j];
        }
    }
    void count(int m,U* witness=nullptr){
        W pre[T+1]={1},post[T+1]={},tail[T+1]={};
        int prev[T+1]={},next[T+1]={},exit[T+1]={};
        int steps[16],size=0;
        for(int d=2;d<=16;d++)if(m>>(d-2)&1)steps[size++]=d;
        for(int s=0;s<z.a;s++)if(pre[s])for(int j=0;j<size;j++){
            int e=s+steps[j];
            if(e<=z.a && z.edge(s,e)){pre[e]+=pre[s];prev[e]=s;}
        }
        for(int s=h-1;s>=max(0,z.b-15);s--){
            if(h-s<=steps[size-1] && z.edge(s,h)){
                post[s]=1;next[s]=h;
                if(s<=z.b){tail[s]=1;exit[s]=h;}
            }
            for(int j=0;j<size;j++){
                int e=s+steps[j];
                if(e>z.b && e<h && post[e] && z.edge(s,e)){
                    post[s]+=post[e];next[s]=e;
                    if(s<=z.b){tail[s]+=post[e];exit[s]=e;}
                }
            }
        }
        W sum=0;
        for(int i=0;i<16 && i<=z.a;i++)if(pre[z.a-i])for(int j=0;j<16 && j<=z.b;j++){
            uint32_t n=bins[m][16*i+j];
            if(n)sum+=pre[z.a-i]*tail[z.b-j]*n;
        }
        if(!witness){ways[m]=sum;return;}
        assert(sum==ways[m]);
        for(auto raw:z.marks){
            int a=z.lo+Records::low(raw),b=z.lo+Records::high(raw);
            if(!pre[a] || !tail[b] || (support(raw)&~m))continue;
            for(int e=a;e;e=prev[e])fill(witness+prev[e],witness+e,prev[e]);
            vector<int> cuts;
            z.unpack(raw,cuts);cuts.push_back(exit[b]);
            for(size_t i=1;i<cuts.size();i++)fill(witness+cuts[i-1],witness+cuts[i],cuts[i-1]);
            for(int e=exit[b];e<h;e=next[e])fill(witness+e,witness+next[e],e);
            return;
        }
        assert(false);
    }
    int run(U* path,int cap){
        sum();
        int n=0;
        for(int m=1;m<K;m++){
            if(m%256==0 && clock()>z.limit)throw 1;
            count(m);
            bool minimal=ways[m]>0;
            for(int d=m;d;d&=d-1){
                int sub=m^(d&-d);
                assert(ways[m]>=ways[sub]);
                if(ways[sub])minimal=false;
            }
            if(minimal && cap){
                assert(n<cap);
                count(m,path+n*h);
                ++n;
            }
            out[2*m]=L(ways[m]);out[2*m+1]=L(ways[m]>>64);
        }
        assert(ways[K-1]==z.total);
        return n;
    }
};
}
extern "C" int menus(int cap,double budget,U* witness,uint64_t* out){
    using namespace lengths;
    job->limit=clock()+budget*CLOCKS_PER_SEC;
    Tables d(*job);d.out=out;
    try{return d.run(witness,cap);}catch(int){return -1;}
}
extern "C" int repeat(const U* lens,const U* data,int nr,const U* spans,int stop,int inv,int bar,
                      const U* holes,int from,int end,double seconds,uint64_t* out){
    using namespace lengths;
    rev::Path base;
    base.once=false;
    base.deadline=clock()+seconds*CLOCKS_PER_SEC;
    base.load(9,lens,data,spans,nr,83,stop,inv,16,bar,2,82);
    for(auto& tests:base.when)tests.erase(remove_if(tests.begin(),tests.end(),[&](const rev::Test& x){
        return (x.a-x.c)%2 && (holes[x.p*T+x.a] || holes[x.p*T+x.b]);
    }),tests.end());
    bool valid[T][T+1];
    memcpy(valid,base.good,sizeof valid);
    int h=base.h;
    for(int m=from;m<end;m++){
        if(clock()>base.deadline)return m;
        bool reach[T+1]={true};
        for(int s=0;s<h;s++){
            for(int e=s+1;e<=min(s+16,h);e++){
                int bits=m>>max(0,e-s-2);
                bool ok=reach[s] && valid[s][e] && (e==h?bits!=0:e>s+1 && (bits&1));
                base.good[s][e]=ok;
                reach[e]|=ok;
            }
        }
        if(!reach[h])continue;
        // Only label conflicts are reusable. All continuation counts reset.
        fill_n(base.done,h+1,false);
        W v;
        try{v=base.visit(h);}catch(int){return m;}
        out[2*m]=L(v);out[2*m+1]=L(v>>64);
    }
    return end;
}
