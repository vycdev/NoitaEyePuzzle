// Shared receipt format for the two full-period counts.
// Each event is the contiguous set of starts [lo,hi] (distances before deal).
#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <vector>
using L=uint64_t;
using U=uint32_t;
constexpr int H=1<<18, W=H, mask=W-1;
constexpr int mirror[5]={0,2,1,4,3};
constexpr int sizes[3]={27,30,37};
constexpr int cell(int k,int h,int r,int f) {return ((k*5+h)*2+1-r)*2+f;}

template<int p> U power(U a, L t) {
    U v=1;
    for(t%=p-1;t;t>>=1,a=L(a)*a%p) if(t&1) v=L(v)*a%p;
    return v;
}

struct Probe {
    int t,negative,idx;
};
struct Bucket { int count=0, flags=0; L mass=0; };
template<int w,bool backwards> struct Census {
    static constexpr int buf=backwards ? 2*H : 128;
    int first=H+1,last,peak=0;
    int alphas[3];
    L support[120]{},seeds[120]{},hist[481]{},mass[481]{},which[16]{},weighted[16]{};
    std::vector<Bucket> bins=std::vector<Bucket>(buf);
    std::vector<Probe> queries;
    std::vector<int> pages;
    clock_t start=clock();
    explicit Census(int count):last(H+count),pages((H+count)/4096+2,-1) {
        for(int i=0;i<3;i++) alphas[i]=w==82 ? sizes[i] : i+2;
        int t,sign,i;
        while(scanf("%d%d%d",&t,&sign,&i)==3){
            assert(t>=first && t<=last);
            if(pages[t>>12]<0) pages[t>>12]=int(queries.size());
            if(!queries.empty()) assert(t>=queries.back().t);
            queries.push_back({t,sign,i});
        }
    }
    void emit(int k,int h,int r,int f,int pos,int lo,int hi){
        // pos is table-end tick. lo..hi exclude the fixed shuffle.
        assert(lo>0 && hi>=lo && hi<=38*4096);
        int id=cell(k,h,r,f);
        for(int kind=0;kind<4;kind++) {
            int g=(kind<2?alphas[k/2]:w)-1+(kind&1);
            int t=backwards ? pos-g : pos+g;
            if(t<first || t>last) continue;
            auto& out=bins[t&(buf-1)];
            out.count++;
            out.mass+=hi-lo+1;
            out.flags |= 1<<kind;
            if(!kind) {support[id]++; seeds[id]+=hi-lo+1;}
            int page=pages[t>>12];
            if(page>=0){
                for(int l=page;l<int(queries.size()) && queries[l].t<=t;++l){
                    auto q=queries[l];
                    if(q.t==t){
                        int idx=cell(k,q.negative?mirror[h]:h,r,f)*4+kind;
                        printf("probe %d %d %d %d\n",q.idx,idx,lo+g,hi+g);
                    }
                }
            }
        }
    }
    void finish(int t) {
        if(t<first || t>last) return;
        auto& b=bins[t&(buf-1)];
        assert(b.count<=480);
        hist[b.count]+=2; mass[b.count]+=2*b.mass;
        which[b.flags]+=2; weighted[b.flags]+=2*b.mass;
        b=Bucket();
    }
    void budget(int t) {
        if((t&((1<<24)-1))==0){
            double s=double(clock()-start)/CLOCKS_PER_SEC;
            if(t%(1<<26)==0) fprintf(stderr,"%d %.4f\n",t,s);
            if(s>=1480) {fprintf(stderr,"CPU cap\n"); exit(2);}
        }
    }
    void print() {
        for(int i=0;i<6;i++) for(int h=0;h<5;h++) for(int r:{1,0}) for(int f:{0,1}){
            int id=cell(i,h,r,f),opp=cell(i,mirror[h],r,f);
            printf("cell %d %llu %llu\n",id,support[id]+support[opp],seeds[id]+seeds[opp]);
        }
        for(int i=0;i<=480;i++) if(hist[i]) printf("hist %d %llu %llu\n",i,hist[i],mass[i]);
        for(int i=0;i<16;i++) printf("mask %d %llu %llu\n",i,which[i],weighted[i]);
        double dt=double(clock()-start)/CLOCKS_PER_SEC;
        assert(dt<1500);
        printf("scan %d\ncpu %.6f\n",peak,dt);
    }
};
