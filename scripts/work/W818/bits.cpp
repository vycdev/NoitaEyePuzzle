// Right-to-left count. Each occurrence dictionary holds all later columns
// for one card. XOR locates all discrepancies when prepending a column.
#include "../W800/reverse.cpp"
namespace bits {
using Wide=rev::Count;
struct Test {
    int p,i,q,j,id,col,offset;
    int scope; // 0 shared, 1 all one-location exceptions, 2 W800 separate maps
};
struct Work {
    rev::Path base;
    int L=T,H=-1,k;
    int before[T+1]={},after[T+1]={};
    Wide pre[T+1]={},post[T+1]={},ways[128]={};
    uint32_t seen[32][2][83]={};
    vector<Test> when[T];
    struct Change {uint32_t* loc;uint32_t val;};
    Change trail[4096];
    int depth=0;
    uint64_t visits=0,probes=0,bad=0;
    U* witness;
    const U* group;
    clock_t limit;
    void prepare(int nr,const U* ranges,int shared,int extra){
        int off=0;
        for(int id=0;id<nr;id++,ranges+=5){
            int p=ranges[0],a=ranges[1],q=ranges[2],b=ranges[3],n=ranges[4];
            assert(n<=32 && id<32);
            L=min(L,min(a,b));H=max(H,max(a,b)+n-1);
            for(int j=0;j<n;j++)
                when[min(a,b)+j].push_back({p,a+j,q,b+j,id,j,off,id<shared?0:id<extra?1:2});
            off+=n;
        }
        int h=base.h,w=base.limit;
        pre[0]=1;post[h]=1;
        for(int s=0;s<h;s++)for(int e=s+1;e<=min(s+w,h);e++){
            if(!base.good[s][e] || (e<h && e-s<base.lo))continue;
            if(pre[s])before[e]=s;
            pre[e]+=pre[s];
        }
        for(int e=h;e>0;e--)for(int s=max(0,e-w);s<=e-(e==h?1:base.lo);s++){
            if(!base.good[s][e])continue;
            if(post[e])after[s]=e;
            post[s]+=post[e];
        }
        assert(pre[h]==post[0]);
    }
    void add(uint32_t& x,uint32_t bit){
        assert(depth<4096);
        trail[depth++]={&x,x};
        x|=bit;
    }
    bool check(int t,Wide& alive){
        for(const auto& x:when[t]){
            if(x.scope==1 && alive==(Wide(1)<<k))continue;
            if(x.scope==2 && !(alive>>k))continue;
            int a=base.z[x.p][x.i][base.begin[x.i]];
            int b=base.z[x.q][x.j][base.begin[x.j]];
            auto& m=seen[x.id][0][a];
            auto& n=seen[x.id][1][b];
            uint32_t diff=m^n;
            ++probes;
            if(diff){
                if(!x.scope)return false;
                if(x.scope==2)alive&=(Wide(1)<<k)-1;
                else{
                    Wide keep=(Wide(1)<<k)|(Wide(1)<<group[x.offset+x.col]);
                    if(!(diff&(diff-1)))keep|=Wide(1)<<group[x.offset+__builtin_ctz(diff)];
                    alive&=keep;
                }
                if(!alive)return false;
            }
            add(m,1u<<x.col);add(n,1u<<x.col);
        }
        return true;
    }
    void visit(int e,Wide alive,Wide mult){
        if((++visits & 4095)==0 && clock()>limit)throw 1;
        int d=depth;
        for(int s=max(0,e-base.limit);s<=e-(e==base.h?1:base.lo);s++){
            if(!pre[s] || !base.good[s][e] || s>H)continue;
            fill(base.begin+s,base.begin+e,s);
            auto remain=alive;
            bool ok=true;
            for(int t=min(H,e-1);t>=max(L,s);--t)if(!check(t,remain)){
                ok=false;++bad;break;
            }
            if(ok){
                if(s>L)visit(s,remain,mult);
                else for(Wide m=remain;m;m&=m-1){
                    int bit=uint64_t(m)?__builtin_ctzll(uint64_t(m)):64+__builtin_ctzll(uint64_t(m>>64));
                    if(!ways[bit]){
                        U* path=witness+bit*base.h;
                        for(int j=s;j>0;j=before[j])fill(path+before[j],path+j,before[j]);
                        copy(base.begin+s,base.begin+base.h,path+s);
                    }
                    ways[bit]+=mult*pre[s];
                }
            }
            while(depth>d){auto r=trail[--depth];*r.loc=r.val;}
        }
    }
    void run(bool also){
        for(int e=H+1;e<=min(base.h,H+base.limit);e++)if(post[e]){
            for(int j=e;j<base.h;j=after[j])fill(base.begin+j,base.begin+after[j],j);
            visit(e,(Wide(1)<<(k+int(also)))-1,post[e]);
        }
    }
};
}
extern "C" int batch(int n,const U* lens,const U* data,int nr,const U* spans,int alphabet,int stop,
                     int inv,int width,int bar,int k,const U* groups,int shared,int extra,
                     double seconds,U* paths,uint64_t* out){
    bits::Work a;
    a.limit=clock()+seconds*CLOCKS_PER_SEC;
    a.witness=paths;a.k=k;a.group=groups;
    a.base.load(n,lens,data,spans,0,alphabet,stop,inv,width,bar,2,alphabet-1);
    a.prepare(nr,spans,shared,extra);
    try{a.run(extra<nr);}catch(int){return -1;}
    using L=uint64_t;
    for(int i=0;i<k+(extra<nr);i++){*out++=L(a.ways[i]);*out++=L(a.ways[i]>>64);}
    L stats[]={a.visits,a.probes,a.bad};
    copy_n(stats,3,out);
    return 0;
}
