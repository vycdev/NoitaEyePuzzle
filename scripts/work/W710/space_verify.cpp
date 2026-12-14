#include "replay.cpp"
#include <array>
// Independent scan by schedule. Only use the earliest three full triples
// of one letter to accelerate the physical test of an unspaced start.
using T=uint16_t;
extern "C" int audit_spaces(const Byte* deck,int prev,const Byte* wire,const Byte* text,
                           int n,int sep,const uint64_t* variants,int m,
                           int cap,uint64_t* out,int64_t* stats){
    Test test(deck,wire,prev);
    vector<array<T,3>> triples(n);
    for(int off=0;off<n;off++){
        int stamps[30][2]={};
        int found=0;
        for(int i=0;i<32 && off+i<n && found<3;i++){
            int* a=stamps[text[off+i]];
            if(a[0]) triples[off][found++]=1024*(a[0]-1)+32*(a[1]-1)+i;
            a[0]=a[1]; a[1]=i+1;
        }
    }
    int hits=0;
    for(int v=0;v<m;v++){
        int tgt[32],k=0;
        uint64_t pattern=variants[v];
        Byte phrase[32];
        fill(phrase,phrase+32,sep);
        for(int j=0;j<32;j++) if(!(pattern>>j&1)) tgt[k++]=j;
        bool legal[32768];
        fill(legal,legal+32768,true);
        for(int a=0;a<k;a++) for(int b=a+1;b<k;b++) for(int c=b+1;c<k;c++){
            auto paths=test.after[tgt[a]][tgt[b]];
            paths.advance(test.prev[tgt[c]],wire[tgt[c]]);
            legal[1024*a+32*b+c]=paths.count!=0;
        }
        stats[0]+=n-k+1;
        for(int off=0;off<=n-k;off++){
            auto& tri=triples[off];
            if(!(legal[tri[0]] && legal[tri[1]] && legal[tri[2]])) continue;
            for(int j=0;j<k;j++) phrase[tgt[j]]=text[off+j];
            ++stats[1];
            if(test.classify(phrase)==64){
                if(hits>=cap) return -1;
                out[hits++]=(uint64_t(off)<<32)|pattern;
            }
        }
    }
    sort(out,out+hits);
    return hits;
}
