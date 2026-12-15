// Enumerate repeating schedules from their first fixed start, closing a
// cycle at the same residue. Price the odd overlaps by two exact methods.
#include "project.cpp"
namespace cycle {
using namespace project;
using Mask=uint32_t;
int pop(Mask m){return __builtin_popcount(m);}
int bit(Mask m){return __builtin_ctz(m);}
struct Cover {
    Mask left[83]={},right[83]={},x[32],y[32],conflict[32];
    int n;
    // Keep an endpoint or delete it. Keeping it forces deletion of every
    // adjacent vertex. The returned bits identify the actual cover.
    Mask vertex(Mask remaining){
        for(Mask m=remaining;m;m&=m-1){
            int i=bit(m);
            Mask adjacent=conflict[i]&remaining;
            if(!adjacent)continue;
            Mask u=Mask(1)<<i,rest=remaining^u;
            Mask kept=adjacent|vertex(rest^adjacent);
            if(pop(kept)==1)return kept;
            Mask dropped=u|vertex(rest);
            return pop(kept)<=pop(dropped)?kept:dropped;
        }
        return 0;
    }
    // Process a whole left card at once. Choose any one adjacent right
    // card (receiving the corresponding multiplicity) or leave unmatched.
    int matching(Mask available){
        int score=0;
        while(available){
            int i=bit(available);
            Mask options=x[i]&available;
            if(options==(y[i]&available)){
                score+=pop(options);
                available^=options;
                continue;
            }
            Mask rest=available^options;
            int best=matching(rest);
            for(Mask choices=options;choices;){
                Mask take=y[bit(choices)];
                best=max(best,pop(take&options)+matching(rest&~take));
                choices&=~take;
            }
            return score+best;
        }
        return score;
    }
    Mask solve(const int* a,const int* b,int len){
        n=len;
        for(int i=0;i<n;i++){
            left[a[i]]|=Mask(1)<<i;
            right[b[i]]|=Mask(1)<<i;
        }
        for(int i=0;i<n;i++){
            x[i]=left[a[i]];y[i]=right[b[i]];conflict[i]=x[i]^y[i];
        }
        for(int i=0;i<n;i++){left[a[i]]=0;right[b[i]]=0;}
        Mask all=(Mask(1)<<n)-1;
        Mask chosen=vertex(all);
        assert(n-pop(chosen)==matching(all));
        for(Mask m=all^chosen;m;m&=m-1)assert(!(conflict[bit(m)]&~chosen));
        return chosen;
    }
};
struct Scan {
    Records& z;
    int h,p=0,frame;
    int path[T]={},best[T+1],a[32],b[32];
    U* witness;
    U* exceptions;
    L hits[T+1]={},mins[T+1]={},hist[86]={},tested=0;
    Cover cover;
    vector<int> cuts;
    const U* edge;
    const U* odd;
    explicit Scan(Records& r,int f):z(r),h(z.h),frame(f){fill_n(best,T+1,86);}
    void tick(){
        if((++tested&65535)==0 && clock()>z.limit)throw 1;
    }
    bool legal(int s,int e)const{return edge[s*(h+1)+e];}
    int read(int panel,int raw)const{
        int i=raw-frame;
        return z.base.z[panel][i][path[i]];
    }
    void accept(){
        ++hits[p];
        int value=0;
        Mask holes[4];
        for(int r=0;r<4;r++){
            const U* c=odd+5*r;
            for(int i=0;i<c[4];i++){
                a[i]=read(c[0],c[1]+i);
                b[i]=read(c[2],c[3]+i);
            }
            holes[r]=cover.solve(a,b,c[4]);
            value+=pop(holes[r]);
        }
        hist[value]++;
        if(value<best[p]){
            best[p]=value;mins[p]=1;
            copy_n(path,h,witness+p*h);
            int k=0;
            for(int r=0;r<4;r++)for(int j=0;j<odd[5*r+4];j++)
                exceptions[p*85+k++]=(holes[r]>>j)&1;
            assert(k==85);
        }else if(value==best[p])mins[p]++;
    }
    void close(){
        // All cuts in one period are specified. Traverse actual clocks
        // from the reset and require every edge in the independent seam DAG.
        int begin=cuts.front(),r=(p-begin%p)%p;
        auto found=lower_bound(cuts.begin(),cuts.end(),begin+r);
        if(found==cuts.end() || *found!=begin+r)return;
        size_t j=found-cuts.begin();
        for(int t=0;t<h;){
            int u=cuts[j];
            if(++j==cuts.size())j=0;
            int d=(j?cuts[j]:begin+p)-u;
            assert(d>0);
            int e=min(h,t+d);
            if(!legal(t,e))return;
            fill(path+t,path+e,t);
            t=e;
        }
        accept();
    }
    void gap(int finish){
        tick();
        int tail=cuts.back();
        if(finish-tail>=2 && finish-tail<=16)close();
        for(int j=max(z.b+1,tail+2);j<=min(finish-2,tail+16);j++){
            cuts.push_back(j);gap(finish);cuts.pop_back();
        }
    }
    void scan(int maxperiod){
        for(W raw:z.marks){
            tick();
            z.unpack(raw,cuts);
            int start=cuts.front(),len=z.b-start+1;
            // Each later start in the fixed run is a candidate period.
            // Compare successive cut lengths instead of bit rotations.
            size_t original=cuts.size();
            for(size_t j=1;j<original;j++){
                p=cuts[j]-start;
                if(p>maxperiod)break;
                bool ok=true;
                for(size_t k=j;k<original;k++)if(cuts[k]-cuts[k-j]!=p){ok=false;break;}
                if(!ok || cuts[original-j]+p<=z.b)continue;
                int wrap=start+p-cuts[j-1];
                if(wrap<2 || wrap>16)continue;
                vector<int> save(cuts.begin()+j,cuts.end());
                cuts.resize(j);
                close();
                cuts.insert(cuts.end(),save.begin(),save.end());
            }
            for(p=len;p<=maxperiod;p++)gap(start+p);
        }
    }
};
}
extern "C" int switch_cost(int frame,int maxperiod,const U* edge,const U* odd,double budget,
                           U* path,U* mask,uint64_t* out){
    using namespace cycle;
    job->limit=clock()+budget*CLOCKS_PER_SEC;
    Scan v(*job,frame);
    v.witness=path;v.exceptions=mask;v.edge=edge;v.odd=odd;
    try{v.scan(maxperiod);}catch(int){return -1;}
    for(int p=0;p<=maxperiod;p++){
        *out++=v.hits[p];*out++=v.best[p];*out++=v.mins[p];
    }
    copy_n(v.hist,86,out);
    return 0;
}
extern "C" int graph(int n,const int* a,const int* b){
    cycle::Cover c;
    return cycle::pop(c.solve(a,b,n));
}
