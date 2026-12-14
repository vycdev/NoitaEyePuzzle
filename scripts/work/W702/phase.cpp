// W702-C. All origin shifts at once by intersecting bitsets of possible cuts.
// Input is a batch of inverse decks and an array of 83 partitions on slots.
#include <cstdint>
#include <vector>
#include <algorithm>
using Bits=__uint128_t;
using Byte=uint8_t;

struct Window {
    int a,b,c,p;
    Window(int i,int j,int k,int q):a(i),b(j),c(k),p(q){}
};

struct Orbit {
    Bits ok[83][83]{};
    std::vector<int> near[83];
    explicit Orbit(const Byte *layout){
        for(int i=0;i<83;i++)
            for(int j=0;j<83;j++){
                if(i==j) continue;  // require three raw differences
                for(int t=0;t<83;t++)
                    if(layout[t*83+i]==layout[t*83+j]) ok[i][j]|=Bits(1)<<t;
                if(ok[i][j]) near[i].push_back(j);
            }
    }
};

inline void add(int shift,uint64_t bits,int p,int q,int *count,int (*inc)[83]){
    while(bits){
        int k=shift+__builtin_ctzll(bits);
        count[k]++;
        inc[p][k]++;
        inc[q][k]++;
        bits &= bits-1;
    }
}

extern "C" void phase(int n,const Byte *wire,const int *length,
                     const Byte *inv,const Byte *layout,int *totals,int *trimmed){
    Orbit orbit(layout);
    std::vector<Window> v;
    for(int p=0,k=0;p<9;k+=length[p++])
        for(int i=k;i<k+length[p]-2;i++)
            v.emplace_back(wire[i],wire[i+1],wire[i+2],p);
    for(int r=0;r<n;r++){
        const Byte *pos=inv+83*r;
        int *count=totals+83*r;
        int inc[9][83]{},head[83],prev[2048],left[2048],right[2048];
        std::fill_n(head,83,-1);
        for(int j=0;j<(int)v.size();j++){
            auto &w=v[j];
            int a=left[j]=pos[w.a], b=pos[w.b], c=right[j]=pos[w.c];
            for(int d:orbit.near[b]){
                Bits middle=orbit.ok[b][d];
                for(int h=head[d];h!=-1;h=prev[h]){
                    Bits cuts=middle & orbit.ok[a][left[h]] & orbit.ok[c][right[h]];
                    if(cuts==0 || w.p==v[h].p) continue;
                    add(0,uint64_t(cuts),w.p,v[h].p,count,inc);
                    add(64,uint64_t(cuts>>64),w.p,v[h].p,count,inc);
                }
            }
            prev[j]=head[b];
            head[b]=j;
        }
        for(int i=0;i<83;i++){
            int top=0;
            for(int p=0;p<9;p++) top=std::max(top,inc[p][i]);
            trimmed[r*83+i]=count[i]-top;
        }
    }
}
