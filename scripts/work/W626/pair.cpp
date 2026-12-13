#include <cassert>
#include <vector>
#include <algorithm>
#include <cstdint>
using namespace std;

struct Word {
    uint32_t any=0,twice=0;
    bool odd;
    vector<int> types;
    Word(const int *w,int n):odd(n%2){
        for(int i=0;i<n;++i){
            unsigned bit=1u<<w[i];
            twice|=any&bit;
            any|=bit;
            if(odd)types.push_back(1024+w[i]);
            for(int j=0;j<i;++j)
                types.push_back(min(w[i],w[j])*32+max(w[i],w[j]));
        }
        sort(types.begin(),types.end());
        types.erase(unique(types.begin(),types.end()),types.end());
    }
};

static int bound(Word **w,int n){
    uint32_t one[64],two[64];
    bool odd[64];
    one[0]=two[0]=~0u;odd[0]=true;
    int kept=1;
    for(int k=1;k<(1<<n);++k){
        int j=k&(k-1);
        auto &x=*w[__builtin_ctz(k)];
        uint32_t a=one[k]=one[j]&x.any;
        uint32_t d=two[k]=two[j]&x.twice;
        odd[k]=odd[j]&&x.odd;
        if(a && (odd[k] || d || (a&(a-1))))kept=max(kept,__builtin_popcount(k));
    }
    return n-kept;
}

static int votes(Word **w,int n){
    int counts[1056]={};
    int best=0;
    for(int j=0;j<n;j++)
        for(int t:w[j]->types)best=max(best,++counts[t]);
    return n-best;
}

extern "C" void pairscan(int m,int *y,int nw,int *lengths,int *letters,int *out){
    vector<Word> words;
    words.reserve(nw);
    vector<Word*> z;
    for(int i=0;i<nw;++i){
        words.emplace_back(letters,lengths[i]);
        letters+=lengths[i];
        for(int j=0;j<lengths[i];j+=2)z.push_back(&words.back());
    }
    vector<vector<int>> grp(83);
    for(int j=0;j<m;++j)grp[y[j]].push_back(j);
    for(auto &g:grp)if(g.size()>1){
        assert(g.size()<=6);
        for(int i=0;i+m<=(int)z.size();++i){
            Word *w[6];
            for(int j=0;j<(int)g.size();++j)w[j]=z[i+g[j]];
            int b=bound(w,g.size());
            assert(b==votes(w,g.size()));
            out[i]+=b;
        }
    }
}
