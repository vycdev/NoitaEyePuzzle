// Left-to-right path counts with a single separated stretch.
// Reuse the forward Schrage labels, independent of the reverse search.
#include "../W800/forward.cpp"
#include <unordered_map>
#include <array>
namespace split {
using namespace front;
struct Prefix {
    Wide ways=0;
    array<U,N> path{};
};
struct Span {int p,a,q,b,n;};
struct Step {int p,a,q,b,d;};
struct Join {
    Walker base;
    int pivot,last;
    int tr[N]={},witness[N]={},back[N+1]={},next[N+1]={};
    Wide pre[N+1]={},post[N+1]={},answer=0;
    bool ok[N][N+1]={};
    vector<Step> check[N];
    Span early;
    using Code=unsigned __int128;
    struct Hash {
        size_t operator()(Code v) const {return uint64_t(v)^uint64_t(v>>64);}
    };
    unordered_map<Code,Prefix,Hash> table[N];
    uint64_t visits=0,bad=0,lookups=0,misses=0,heads=0,groups=0,leaves=0;
    int h,cap,lo;
    clock_t limit;
    void tick(){
        if((++visits & 16383)==0 && clock()>limit)throw 1;
    }
    int z(int p,int t){return base.labels[p][tr[t]][t];}
    // An equality pattern as previous-occurrence distances, five bits per entry.
    Code pattern(int p,int a) {
        Code c=0;
        int idx[83]={};
        for(int j=0;j<early.n;++j){
            int &v=idx[z(p,a+j)];
            c=c*32+(v?j+1-v:0);
            v=j+1;
        }
        return c;
    }
    void prepare(int nr,const U* ranges,int bar){
        assert(nr>=2);
        cap=base.cap;lo=base.minstep;h=base.length;
        pivot=N;last=0;
        for(int l=0;l<nr;l++,ranges+=5){
            auto [p,a,q,b,n]=Span{ranges[0],ranges[1],ranges[2],ranges[3],ranges[4]};
            last=max(last,max(a,b)+n-1);
            if(!l){early={p,a,q,b,n};continue;}
            pivot=min(pivot,min(a,b));
            for(int j=1;j<n;j++)
                check[max(a,b)+j].push_back({p,a+j,q,b+j,j});
        }
        assert(early.n<=25 && early.a+early.n<=pivot && early.b>=pivot && last<h);
        pre[0]=1;
        for(int s=0;s<h;s++){
            for(int t=s;t<min(s+cap,h);t++){
                bool interior=true,seam=true;
                for(int p:base.panels[t]){
                    int x=base.labels[p][s][t];
                    if((!t && x==bar)||(t>s && x==base.labels[p][s][t-1]))interior=false;
                }
                if(!interior)break;
                int e=t+1;
                if(e<h){
                    if(e<s+lo)continue;
                    for(int p:base.panels[e]) if(base.labels[p][s][t]==base.labels[p][e][e])seam=false;
                }
                if(seam){
                    ok[s][e]=true;
                    if(pre[s])back[e]=s;
                    pre[e]+=pre[s];
                }
            }
        }
        post[h]=1;
        for(int s=h-1;s>=0;s--)for(int e=s+1;e<=min(s+cap,h);e++)if(ok[s][e]){
            if(post[e])next[s]=e;
            post[s]+=post[e];
        }
        assert(post[0]==pre[h]);
    }
    void prefix(int s,Wide mult){
        tick();
        bool covers=false;
        for(int e=s+1;e<=min(h,s+cap);++e){
            tr[e-1]=s;
            if(!ok[s][e] || !post[e] || e<=early.a)continue;
            if(e<=pivot)prefix(e,mult);
            else {covers=true;break;}
        }
        if(!covers)return;
        ++heads;
        auto& row=table[s][pattern(early.p,early.a)];
        if(!row.ways){
            ++groups;
            for(int j=0;j<s;j++)row.path[j]=tr[j];
        }
        row.ways+=mult;
    }
    bool consistent(int t){
        for(auto x:check[t]){
            int a=z(x.p,x.a),b=z(x.q,x.b);
            for(int j=1;j<=x.d;j++){
                bool l=z(x.p,x.a-j)==a, r=z(x.q,x.b-j)==b;
                if(l!=r)return false;
                if(l)break;
            }
        }
        return true;
    }
    void suffix(int origin,int s,Prefix* selected){
        tick();
        for(int t=s;t<min(h,s+cap);t++){
            tr[t]=s;
            if(t<pivot)continue;
            if(t<=last && !consistent(t)){++bad;break;}
            if(t==early.b+early.n-1){
                ++lookups;
                auto it=table[origin].find(pattern(early.q,early.b));
                if(it==table[origin].end()){++misses;break;}
                selected=&it->second;
            }
            int e=t+1;
            if(!ok[s][e] || !post[e])continue;
            if(t<last){suffix(origin,e,selected);continue;}
            assert(selected);
            if(!answer){
                copy_n(selected->path.begin(),origin,witness);
                copy(tr+origin,tr+e,witness+origin);
                for(int j=e;j<h;j=next[j])fill(witness+j,witness+next[j],j);
            }
            ++leaves;
            answer+=selected->ways*post[e];
        }
    }
    void run(){
        for(int s=0;s<=early.a;s++)if(pre[s] && post[s] && s+cap>early.a){
            for(int e=s;e>0;e=back[e])fill(tr+back[e],tr+e,back[e]);
            prefix(s,pre[s]);
        }
        for(int s=0;s<=pivot;s++)if(!table[s].empty())suffix(s,s,nullptr);
    }
};
}
using front::U;
extern "C" int countsplit(int n,const U* lens,const U* g,int nr,const U* spans,int alphabet,int stop,
                            int inv,int width,int bar,int lo,double seconds,U* path,uint64_t* out){
    split::Join a;
    a.limit=clock()+seconds*CLOCKS_PER_SEC;
    a.base.prepare(n,lens,g,spans,0,alphabet,stop,inv,width,bar,lo,alphabet-1);
    a.prepare(nr,spans,bar);
    int status=0;
    try{a.run();status=bool(a.answer);}catch(int){status=-1;}
    if(status==1)for(int t=0;t<a.h;t++)path[t]=a.witness[t];
    using L=uint64_t;
    L result[]={L(a.answer),L(a.answer>>64),L(a.post[0]),L(a.post[0]>>64),
                a.visits,a.bad,a.lookups,a.misses,a.heads,a.groups,a.leaves};
    copy_n(result,11,out);
    return status;
}
