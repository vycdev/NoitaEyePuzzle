// Project the surviving paths onto the interval of active comparisons.
// Each trace is fixed from the first covering block through the right end.
// Multiplicity is the product of two independently counted tails.
#include "../W800/reverse.cpp"
#include <set>
#include <map>
#include <tuple>
namespace project {
using W=rev::Count;
using L=uint64_t;
struct Records {
    rev::Path base;
    int a,b,h,lo;
    W pre[T+1]={},post[T+1]={},tail[T]={},total=0;
    int previous[T+1]={},next[T+1]={};
    vector<W> marks;
    W always=~W(0),ever=0;
    clock_t limit;
    L nodes=0;
    bool edge(int s,int e)const{
        return e<=h && e>s && e-s<=16 && (e==h || e-s>=2) && base.good[s][e];
    }
    void setup(const U* holes){
        for(auto& tests:base.when)tests.erase(remove_if(tests.begin(),tests.end(),[&](const rev::Test& x){
            return (x.a-x.c)%2 && (holes[x.p*T+x.a] || holes[x.p*T+x.b]);
        }),tests.end());
        a=base.low;b=base.high;h=base.h;lo=max(0,a-15);
        assert(b-lo<127);
        pre[0]=1;post[h]=1;
        for(int s=0;s<h;s++)for(int e=s+1;e<=min(s+16,h);e++)if(edge(s,e)){
            if(pre[s])previous[e]=s;
            pre[e]+=pre[s];
        }
        for(int s=h-1;s>=0;s--)for(int e=s+1;e<=min(s+16,h);e++)if(edge(s,e)){
            if(post[e])next[s]=e;
            post[s]+=post[e];
            if(e>b)tail[s]+=post[e];
        }
        assert(pre[h]==post[0]);
    }
    void tick(){
        if((++nodes&8191)==0 && clock()>limit)throw 1;
    }
    void take(int s,int e,W bits,W weight){
        if(!base.check(s,e))return;
        bits|=W(1)<<(s-lo);
        if(s<=a){
            total+=weight*pre[s];
            always&=bits;ever|=bits;
            if(marks.size()>=16000000)throw 2;
            marks.push_back(bits);
            return;
        }
        tick();
        for(int j=max(s-16,lo);j<=s-2;j++)if(pre[j] && edge(j,s))take(j,s,bits,weight);
    }
    void run(){
        for(int s=max(0,b-15);s<=b;s++)if(tail[s] && pre[s])take(s,b+1,0,tail[s]);
    }
    static int low(W x){return L(x)?__builtin_ctzll(L(x)):64+__builtin_ctzll(L(x>>64));}
    static int high(W x){return (x>>64)?127-__builtin_clzll(L(x>>64)):63-__builtin_clzll(L(x));}
    void unpack(W bits,vector<int>& cuts)const{
        cuts.clear();
        while(bits){cuts.push_back(lo+low(bits));bits&=bits-1;}
    }
};
static Records* job;
}
extern "C" int traces(int n,const U* lens,const U* g,int nr,const U* spans,int alphabet,int stop,int inv,
                      int bar,const U* holes,double seconds,uint64_t* out){
    using namespace project;
    delete job;
    job=new Records;
    auto& z=*job;
    z.limit=clock()+seconds*CLOCKS_PER_SEC;
    z.base.load(n,lens,g,spans,nr,alphabet,stop,inv,16,bar,2,alphabet-1);
    z.setup(holes);
    try{z.run();}catch(int status){return -status;}
    L r[]={L(z.total),L(z.total>>64),z.marks.size(),L(z.always),L(z.always>>64),L(z.ever),L(z.ever>>64),
           L(z.lo),L(z.a),L(z.b),z.nodes};
    copy_n(r,11,out);
    return 0;
}
extern "C" void export_marks(uint64_t* out){
    for(auto x:project::job->marks){*out++=uint64_t(x);*out++=uint64_t(x>>64);}
}

namespace project {
struct Shape {
    int first,last;
    W sample;
    L number=0;
};
struct Timing {
    Records& z;
    int h;
    W period_count=0,menu_count=0;
    int best_p=0,best_m=0;
    L projections=0,menus=0;
    U* cycle;
    U* variety;
    int phase[T+1][17]={};
    vector<int> cuts;
    explicit Timing(Records& r,U* paths):z(r),h(z.h),cycle(paths),variety(paths+h){}
    void record(int p,W ways,const int* from){
        if(!period_count){
            bool start[T]={};
            for(int t=p;t;t=from[t])start[from[t]]=true;
            for(int t=0;t<h;t++)cycle[t]=start[t%p]?t:cycle[t-1];
        }
        period_count+=ways;
        ++projections;
        best_p=p;
    }
    void periods(){
        // For each possible step on the cycle, check every physical
        // occurrence including its last clipped appearance.
        for(int p=2;p<h && !period_count;p++){
            for(int s=0;s<p;s++)for(int d=2;d<=16 && s+d<=p;d++){
                bool good=true;
                for(int t=s;t<h;t+=p)if(!z.edge(t,min(h,t+d))){good=false;break;}
                phase[s][d]=good?p:0;
            }
            for(W raw:z.marks){
                int f=Records::low(raw),s=f+z.lo,w=z.b-s+1;
                W bits=raw>>f;
                int from[T+1];
                if(w>=p){
                    // The entire cycle is determined. Test the overlap
                    // and rotate the bit word to put phase zero first.
                    if(((bits^(bits>>p)) & ((W(1)<<(w-p))-1)))continue;
                    W mask=(W(1)<<p)-1;
                    W v=bits&mask;
                    int r=s%p;
                    W roll=((v<<r)|(v>>(p-r)))&mask;
                    if(!(roll&1))continue;
                    int last=0;
                    bool good=true;
                    for(W m=(roll&~W(1))|(W(1)<<p);m;m&=m-1){
                        int e=Records::low(m);
                        if(e-last>16 || phase[last][e-last]!=p){good=false;break;}
                        from[e]=last;
                        last=e;
                    }
                    if(good)record(p,1,from);
                }else{
                    // Less than a cycle is fixed. Count paths through all
                    // forced cuts avoiding every known non-cut.
                    int mark[T+1]={};
                    for(int i=0;i<w;i++)mark[(s+i)%p]=((bits>>i)&1)?1:-1;
                    if(mark[0]<0)continue;
                    W dp[T+1]={1};
                    for(int x=0;x<p;x++)if(dp[x]){
                        for(int d=1;d<=16 && x+d<=p;d++){
                            if(mark[x+d]>=0 && phase[x][d]==p){
                                dp[x+d]+=dp[x];from[x+d]=x;
                            }
                            if(mark[x+d]>0)break;
                        }
                    }
                    if(dp[p])record(p,dp[p],from);
                }
            }
            if(clock()>z.limit)throw 1;
        }
    }
    void lengths(){
        // Group by first/last block and exact set of interior lengths.
        vector<map<int,Shape>> groups(1<<15);
        int startsize=16;
        for(auto raw:z.marks){
            z.unpack(raw,cuts);
            int need=0;
            for(size_t i=1;i<cuts.size();i++)need|=1<<(cuts[i]-cuts[i-1]-2);
            startsize=min(startsize,__builtin_popcount(need));
            int a=cuts.front(),b=cuts.back();
            auto& shape=groups[need][a*T+b];
            if(!shape.number)shape={a,b,raw,0};
            ++shape.number;
        }
        for(int k=max(1,startsize);k<=15 && !menus;k++)for(int m=1;m<(1<<15);m++){
            if(__builtin_popcount(m)!=k)continue;
            int sub=m;
            while(sub && groups[sub].empty())sub=(sub-1)&m;
            if(!sub && groups[0].empty())continue;
            W pre[T+1]={1},post[T+1]={},tail[T+1]={};
            int prev[T+1]={},next[T+1]={},exit[T+1]={};
            post[h]=1;
            for(int s=0;s<=z.a;s++)if(pre[s]){
                for(int d=2;d<=16 && s+d<=z.a;d++)if((m>>(d-2)&1) && z.edge(s,s+d)){
                    pre[s+d]+=pre[s];prev[s+d]=s;
                }
            }
            for(int s=h-1;s>=max(0,z.b-15);s--)for(int e=max(s+1,z.b+1);e<=min(s+16,h);e++){
                if(!post[e] || !z.edge(s,e))continue;
                int b=max(0,e-s-2);
                if(e==h?!(m>>b):!(m>>b&1))continue;
                post[s]+=post[e];next[s]=e;
                if(s<=z.b){tail[s]+=post[e];exit[s]=e;}
            }
            W ways=0;
            for(;;sub=(sub-1)&m){
                for(auto& q:groups[sub]){
                    auto& x=q.second;
                    if(!pre[x.first] || !tail[x.last])continue;
                    if(!menus && !ways){
                        for(int j=x.first;j;j=prev[j])fill(variety+prev[j],variety+j,prev[j]);
                        z.unpack(x.sample,cuts);cuts.push_back(exit[x.last]);
                        for(size_t i=1;i<cuts.size();i++)fill(variety+cuts[i-1],variety+cuts[i],cuts[i-1]);
                        for(int j=cuts.back();j<h;j=next[j])fill(variety+j,variety+next[j],j);
                    }
                    ways+=x.number*pre[x.first]*tail[x.last];
                }
                if(!sub)break;
            }
            if(ways){best_m=k;++menus;menu_count+=ways;}
            if((m&255)==0 && clock()>z.limit)throw 1;
        }
        assert(menus);
    }
};
}
extern "C" int timing(double budget,U* witness,uint64_t* out){
    using namespace project;
    Timing t(*job,witness);
    job->limit=clock()+budget*CLOCKS_PER_SEC;
    try{t.periods();t.lengths();}catch(int){return -1;}
    L r[]={L(t.best_p),L(t.period_count),L(t.period_count>>64),t.projections,L(t.best_m),t.menus,L(t.menu_count),L(t.menu_count>>64)};
    copy_n(r,8,out);
    return 0;
}
extern "C" int with_lengths(int mask,double budget,U* witness,uint64_t* out){
    using namespace project;
    auto& z=*job;
    z.limit=clock()+budget*CLOCKS_PER_SEC;
    for(int s=0;s<z.h;s++)for(int e=s+1;e<=min(s+16,z.h);e++){
        int available=mask>>max(0,e-s-2);
        if(e<z.h?!(available&1):!available)z.base.good[s][e]=false;
    }
    Timing t(z,witness);
    try{t.periods();}catch(int){return -1;}
    out[0]=t.best_p;out[1]=L(t.period_count);out[2]=L(t.period_count>>64);out[3]=t.projections;
    return 0;
}
