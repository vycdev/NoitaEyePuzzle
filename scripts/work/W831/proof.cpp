// Reconstruct every projection independently of the right-to-left traversal.
// Retain distinct covering starts even when the early W1 patterns coincide.
#include "../W818/split.cpp"
namespace proof {
using namespace split;
using L=uint64_t;
struct Part { Wide marks; Wide count; };
struct Rebuild: Join {
    using Parts=vector<Part>;
    unordered_map<Code,Parts,Hash> groups_by_start[N];
    int lo;
    Parts records;
    void head(int s,Wide mult,Wide marks){
        tick();
        marks|=Wide(1)<<(s-lo);
        for(int e=s+1;e<=min(h,s+cap);++e){
            tr[e-1]=s;
            if(!ok[s][e] || !post[e] || e<=early.a)continue;
            if(e<=pivot)head(e,mult,marks);
            else {
                groups_by_start[s][pattern(early.p,early.a)].push_back({marks,mult});
                return;
            }
        }
    }
    void rest(int origin,int s,Wide marks,Parts *selected){
        tick();
        marks|=Wide(1)<<(s-lo);
        for(int t=s;t<min(h,s+cap);t++){
            tr[t]=s;
            if(t<pivot)continue;
            if(!consistent(t))return;
            if(t==early.b+early.n-1){
                auto &dict=groups_by_start[origin];
                auto it=dict.find(pattern(early.q,early.b));
                if(it==dict.end())return;
                selected=&it->second;
            }
            if(t==last){
                Wide ways=0;
                for(int e=t+1;e<=min(h,s+cap);++e)if(ok[s][e])ways+=post[e];
                if(ways){
                    assert(selected);
                    for(auto p:*selected){
                        records.push_back({marks|p.marks,ways*p.count});
                        answer+=ways*p.count;
                        if(records.size()>=16000000)throw 2;
                    }
                }
                return;
            }
            if(ok[s][t+1] && post[t+1])rest(origin,t+1,marks,selected);
        }
    }
    void enumerate(){
        lo=max(0,early.a-cap+1);
        assert(last-lo<127);
        for(int s=lo;s<=early.a;s++)if(pre[s] && post[s])head(s,pre[s],0);
        for(int s=0;s<=pivot;s++)if(!groups_by_start[s].empty())rest(s,s,0,nullptr);
    }
};
static vector<Part> records;
static int baseclock;
struct Certificate {
    L hist[N]={};
    L first[N]={};
    L failed[N]={};
    int worst[N]={};
    int low,high,possible=0;
    int cut[N];
    int unpack(Wide bits){
        int n=0;
        while(bits){
            int k=L(bits)?__builtin_ctzll(L(bits)):64+__builtin_ctzll(L(bits>>64));
            cut[n++]=k+baseclock;
            bits&=bits-1;
        }
        return n;
    }
    void scan(const U* bins){
        // For each possible lower endpoint the earliest conflict is the
        // next start with a different duration in a previously used bin.
        low=N;high=0;
        for(auto part:records){
            int n=unpack(part.marks);
            int next[256]={},value[256]={};
            int bound=N;
            for(int j=n-2;j>=0;j--){
                int t=cut[j],k=bins[t],len=cut[j+1]-t;
                if(value[k] && len!=value[k])bound=min(bound,next[k]);
                next[k]=t;value[k]=len;
                low=min(low,t);high=max(high,t);
                // Between two consecutive starts the bound stays the same.
                for(int a=(j?cut[j-1]+1:0);a<=t;++a)worst[a]=max(worst[a],bound);
            }
            for(int a=cut[n-2]+1;a<N;a++)worst[a]=N;
            if(bound<N)++hist[bound];else ++possible;
        }
        int best=N;
        for(int a=low;a<=high;a++)if(worst[a]<N && worst[a]-a<best){
            best=worst[a]-a;
            first[0]=a;
            first[1]=worst[a];
        }
        assert((best<N)==(possible==0));
        // Second route. Enumerate all pairs explicitly, marking the latest
        // possible left endpoint through each right endpoint.
        int common[N];fill_n(common,N,N);
        L matches[N]={},pass=0;
        for(auto part:records){
            int n=unpack(part.marks),maxleft=-1,right=N;
            int by_end[N];fill_n(by_end,N,-1);
            for(int j=1;j+1<n;j++)for(int i=0;i<j;i++)
                if(bins[cut[i]]==bins[cut[j]] && cut[i+1]-cut[i]!=cut[j+1]-cut[j]){
                    by_end[cut[j]]=max(by_end[cut[j]],cut[i]);
                    right=min(right,cut[j]);
                }
            if(right==N)++pass;else ++matches[right];
            for(int v=low;v<=high;v++){
                maxleft=max(maxleft,by_end[v]);
                common[v]=min(common[v],maxleft);
            }
        }
        assert(pass==L(possible) && equal(hist,hist+N,matches));
        int size=N;
        for(int v=low;v<=high;v++)if(common[v]>=0)size=min(size,v-common[v]);
        assert(size==best);
        if(best<N)assert(common[first[1]]>=int(first[0]));
    }
};
}
extern "C" int rebuild(int n,const U* lens,const U* g,int nr,const U* spans,int alphabet,
                       int stop,int inv,int bar,double seconds,uint64_t* out){
    using namespace proof;
    Rebuild z;
    z.limit=clock()+seconds*CLOCKS_PER_SEC;
    z.base.prepare(n,lens,g,spans,0,alphabet,stop,inv,16,bar,2,alphabet-1);
    z.prepare(nr,spans,bar);
    try{z.enumerate();}catch(int i){return -i;}
    records.swap(z.records);
    baseclock=z.lo;
    L result[]={L(z.answer),L(z.answer>>64),L(records.size()),L(z.lo),L(z.visits)};
    copy_n(result,5,out);
    return 0;
}
extern "C" void export_parts(uint64_t* out){
    using namespace proof;
    for(auto p:records){
        *out++=L(p.marks);*out++=L(p.marks>>64);*out++=L(p.count);*out++=L(p.count>>64);
    }
}
extern "C" void certificate(const U* bins,uint64_t* out){
    proof::Certificate a;
    a.scan(bins);
    out[0]=a.possible;out[1]=a.first[0];out[2]=a.first[1];
    copy_n(a.hist,front::N,out+3);
}
