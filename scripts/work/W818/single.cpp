// Simultaneously count all one-group exceptions. For an odd comparison,
// either endpoint may be the exception. Both equalities are still required
// for every pair of columns that does not contain it.
#include "../W800/forward.cpp"
namespace single {
using namespace front;
struct Probe {
    int p,i,q,j,d; // column and number of earlier columns
    int first;     // index in group[] or -1 for even
};
struct Trials {
    Walker base;
    int h,cap,lo,begin=N,end=-1;
    int tr[N]={},prev[N+1]={},next[N+1]={};
    Wide pre[N+1]={},post[N+1]={},count[128]={};
    bool good[N][N+1]={};
    vector<Probe> when[N];
    const U* group;
    U* witness;
    clock_t limit;
    uint64_t visits=0,bars=0,even=0,odd=0,compares=0,leaves=0;
    int z(int p,int t)const{return base.labels[p][tr[t]][t];}
    void prepare(int nr,const U* ranges,int bar){
        int pos=0;
        for(int i=0;i<nr;i++,ranges+=5){
            int p=ranges[0],a=ranges[1],q=ranges[2],b=ranges[3],n=ranges[4];
            begin=min(begin,min(a,b));end=max(end,max(a,b)+n-1);
            for(int j=1;j<n;j++)
                when[max(a,b)+j].push_back({p,a+j,q,b+j,j,((a-b)%2)?pos:-1});
            pos+=n;
        }
        cap=base.cap; lo=base.minstep; h=base.length;
        pre[0]=1;
        for(int s=0;s<h;s++)for(int t=s;t<min(h,s+cap);t++){
            bool ok=true;
            for(int p:base.panels[t]){
                int x=base.labels[p][s][t];
                if((t==0 && bar==x)||(t>s && x==base.labels[p][s][t-1]))ok=false;
            }
            if(!ok)break;
            int e=t+1;
            if(e<h){
                if(e<s+lo)continue;
                for(int p:base.panels[e]) if(base.labels[p][s][t]==base.labels[p][e][e])ok=false;
            }
            if(ok){
                good[s][e]=true;
                if(pre[s])prev[e]=s;
                pre[e]+=pre[s];
            }
        }
        post[h]=1;
        for(int s=h-1;s>=0;s--)for(int e=s+1;e<=min(h,s+cap);e++)if(good[s][e]){
            if(post[e])next[s]=e;
            post[s]+=post[e];
        }
        assert(post[0]==pre[h]);
    }
    bool check(int t,Wide& alive){
        for(const auto& x:when[t]){
            int a=z(x.p,x.i),b=z(x.q,x.j);
            for(int k=1;k<=x.d;k++){
                ++compares;
                bool l=z(x.p,x.i-k)==a,r=z(x.q,x.j-k)==b;
                if(l==r)continue;
                if(x.first<0){++even;return false;}
                int u=group[x.first+x.d],v=group[x.first+x.d-k];
                assert(u<128 && v<128);
                alive&=(Wide(1)<<u)|(Wide(1)<<v);
                if(!alive){++odd;return false;}
            }
        }
        return true;
    }
    void visit(int s,Wide alive,Wide weight){
        if((++visits & 4095)==0 && clock()>limit)throw 1;
        for(int t=s;t<min(s+cap,h);t++){
            tr[t]=s;
            if(t<begin)continue;
            if(t<=end && !check(t,alive))break;
            int e=t+1;
            if(!good[s][e] || !post[e]){++bars;continue;}
            if(t<end){visit(e,alive,weight);continue;}
            leaves++;
            for(Wide m=alive;m;m&=m-1){
                int bit=uint64_t(m)?__builtin_ctzll(uint64_t(m)):64+__builtin_ctzll(uint64_t(m>>64));
                if(!count[bit]){
                    U* path=witness+bit*h;
                    for(int i=0;i<e;i++)path[i]=tr[i];
                    for(int i=e;i<h;i=next[i])fill(path+i,path+next[i],i);
                }
                count[bit]+=weight*post[e];
            }
        }
    }
    void run(int k){
        assert(k>0 && k<128);
        for(int s=max(0,begin-cap+1);s<=begin;s++)if(pre[s] && post[s]){
            for(int e=s;e>0;e=prev[e])fill(tr+prev[e],tr+e,prev[e]);
            visit(s,(Wide(1)<<k)-1,pre[s]);
        }
    }
};
}
using front::U;
extern "C" int singletons(int n,const U* lens,const U* g,int nr,const U* spans,int alphabet,int stop,
                           int inv,int width,int bar,int k,const U* groups,double seconds,U* paths,uint64_t* out){
    single::Trials a;
    a.limit=clock()+seconds*CLOCKS_PER_SEC;
    a.group=groups;a.witness=paths;
    a.base.prepare(n,lens,g,spans,0,alphabet,stop,inv,width,bar,2,alphabet-1);
    a.prepare(nr,spans,bar);
    try{a.run(k);}catch(int){return -1;}
    using L=uint64_t;
    for(int i=0;i<k;i++){*out++=L(a.count[i]);*out++=L(a.count[i]>>64);}
    L stats[]={a.visits,a.bars,a.even,a.odd,a.compares,a.leaves};
    copy_n(stats,6,out);
    return 0;
}
