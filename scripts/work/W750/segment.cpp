// Complete symmetric parameter segment by order statistics of nearest occurrences.
// Index i marks the state i draws before the deal. Increasing i goes back in time.
#include <algorithm>
#include <cassert>
#include <cstdio>
#include <cstdint>
#include <cstdlib>
#include <ctime>
#include <vector>
#include <numeric>
#include <array>
using L=int64_t;
constexpr L p=2147483647;
constexpr int gaps[]={26,27,29,30,36,37,81,82};
constexpr int sizes[]={27,28,30,31,37,38};

struct Ratio {
    L u,v;
    bool operator<(Ratio b)const{return u*b.v<b.u*v;}
    bool operator==(Ratio b)const{return u*b.v==b.u*v;}
};
struct Event { Ratio t; int index,after; };
struct Dates {
    // Decreasing first-hit lags for the three latest first arrivals.
    int first,second,third,bin1,bin2;
    int pos(int f,int h)const {
        if(h==83) return f==1 ? third : f==0 ? second : first;
        if(f) return h==bin1 || h==bin2 ? third : second;
        return h==bin1 ? second : first;
    }
};
struct Range {
    int u,v; // half open
    bool ok() const { return u<v; }
};
struct Record {
    int begin=-1,deepest=0,count=0;
    void put(int id,int k,int depth,int tick){
        if(depth>deepest) deepest=depth;
        if(k==depth) {
            count++;
            if(begin<0) begin=tick;
        } else if(begin>=0) {
            printf("run %d %d %d\n",id,begin,tick-1);
            begin=-1;
        }
    }
};
struct Solver {
    std::vector<int> labels;
    std::vector<Dates> dates;
    int peak=0,last=0;
    std::array<Record,264> results{};
    Solver(int length):labels(length),dates(length){}
    void build(){
        // List in decreasing order of first occurrence going backward from i.
        int next[83],prev[83],when[83],head=0;
        int n=int(labels.size());
        for(int i=0;i<83;i++){next[i]=(i+1)%83;prev[i]=(i+82)%83;when[i]=n+1;}
        for(int i=n-1;i>=0;--i){
            int j=labels[i];
            int a=prev[j],b=next[j];
            next[a]=b; prev[b]=a;
            if(head==j) head=b;
            int tail=prev[head];
            next[tail]=j; prev[j]=tail;
            next[j]=head; prev[head]=j;
            when[j]=i+1;
            int y=next[head],z=next[y];
            dates[i]={when[head],when[y],when[z],head,y};
            if(i<=n-4096) {
                peak=std::max(peak,when[head]-i);
                assert(peak<=4096);
            }
        }
    }
    inline Range step(Range r,int f,int h){
        assert(r.ok() && r.v+4096<=int(labels.size()));
        last=std::max(last,r.v);
        return {dates[r.u].pos(f,h),dates[r.v].pos(f,h)};
    }
    void evaluate(int tick){
        build();
        for(int ai=0;ai<6;ai++){
            int k=sizes[ai];
            for(int kind=0;kind<4;kind++){
                int gap=gaps[kind<2 ? (ai/2)*2+kind : 6+kind-2];
                for(int pol=1;pol<=4;pol++) for(int f:{0,1}){
                    int id=((ai*5+pol)*2+f)*4+kind;
                    int d=0;
                    Range r={gap,gap+1};
                    for(;d<k;d++){
                        int j=k-d-1;
                        int h=pol==1?0:pol==2?82:pol==3?j:82-j;
                        r=step(r,f,h);
                        if(!r.ok()) break;
                    }
                    results[id].put(id,k,d,tick);
                    if(k==d) printf("w %d %d %d %d\n",id,tick,r.u,r.v);
                }
                // Free holds admit the raw ranks 81 and 82.
                int d=0,id=240+4*ai+kind;
                Range r={gap,gap+1};
                for(;d<k;d++){
#ifdef MIXED
                    Range previous=r;
#endif
                    auto a=step(r,1,83),b=step(r,0,83);
                    if(!a.ok()) r=b;
                    else if(!b.ok()) r=a;
                    else {assert(a.v>=b.u); r={a.u,b.v};}
#ifdef MIXED
                    // A drawn last label can be raw arrival 83.
                    auto c=step(previous,-1,83);
                    if(c.ok()) {assert(r.ok() && r.v>=c.u); r.v=c.v;}
#endif
                    if(!r.ok()) break;
                }
                results[id].put(id,k,d,tick);
            }
        }
    }
};

#ifndef W750_EMBED
int main(int argc,char** argv){
    assert(argc==2);
    int n=atoi(argv[1]);
    clock_t start=clock();
    Solver solver(n);
    std::vector<Event> changes;
    L x=234899046;
    for(int i=0;i<n;++i){
        int q=(82*x+p/2)/p,r=83*x/p;
        solver.labels[i]=q;
        if(q!=r){
            L u=p-2*(82*x%p),v=2*x-p;
            if(v<0) u=-u,v=-v;
            assert(u>0 && u<v);
            changes.push_back({{u,v},i,r});
        }
        x=x*1407677000%p;
    }
    std::sort(changes.begin(),changes.end(),[](auto a,auto b){return a.t<b.t;});
    int tick=0;
    solver.evaluate(tick++);
    for(size_t i=0;i<changes.size();){
        assert(double(clock()-start)/CLOCKS_PER_SEC<1500);
        solver.evaluate(tick++); // open cell
        size_t j=i;
        for(;j<changes.size() && changes[i].t==changes[j].t;++j) {
            int& v=solver.labels[changes[j].index];
            v=std::max(v,changes[j].after);
        }
        solver.evaluate(tick++); // tie
        for(;i<j;++i) solver.labels[changes[i].index]=changes[i].after;
    }
    solver.evaluate(tick++); solver.evaluate(tick++);
    for(int id=0;id<264;id++){
        Record& r=solver.results[id];
        int depth=r.deepest;
        r.put(id,1,0,tick);
        printf("summary %d %d %d\n",id,depth,r.count);
    }
    printf("stats %d %d %d %.6f\n",tick,solver.peak,solver.last,double(clock()-start)/CLOCKS_PER_SEC);
}
#endif
