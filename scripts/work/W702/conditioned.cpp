// Fixed 9 panels. Preserve shared path tokens, with either fixed coordinates
// or fixed incoming and outgoing bigrams and uniformly randomized Euler trails.
#include <cstdint>
#include <vector>
#include <array>
#include <random>
#include <algorithm>
using Label=uint8_t;
using U=uint64_t;
struct Path {int first,last;};
struct Panel {
    std::array<std::vector<Path>,83> lists;
    std::vector<int> free_sites;
    int start,end;
};

static int draw(std::mt19937_64 &rng, U n){
    U low=(-n)%n,x=rng();
    while(x<low) x=rng();
    return int(x%n);
}

extern "C" int sample(int mode, int n, const Label *orig, const int *bound,
                      const Label *glue, int shared, U seed, Label *out, int64_t *stats){
    std::mt19937_64 rng(seed);
    Panel panels[9];
    const int size=bound[9];
    for(int p=0;p<9;p++){
        Panel &v=panels[p];
        v.start=bound[p];
        v.end=bound[p+1];
        for(int k=v.start;k<v.end;k++)
            if(!(glue[k] || (k>v.start && glue[k-1]) || (k+1<v.end && glue[k+1])))
                v.free_sites.push_back(k);
        for(int i=v.start;i<v.end-1;){
            int j=i+1;
            while(j<v.end-1 && glue[j]) ++j;
            v.lists[orig[i]].push_back({i,j});
            i=j;
        }
    }
    std::vector<int> frequency(83*83*83,0), codes(size,-1);
    int completed=0;
    for(int a=0;a<1000000 && completed<n;a++){
        Label *x=out+completed*size;
        stats[0]++;
        int matches=0;
        for(int p=0;p<9;p++){
            auto &panel=panels[p];
            int b=panel.start,e=panel.end;
            int tries=0;
            while(true){
                if(++tries>100000) return -1;
                if(mode==0){
                    std::copy(orig+b,orig+e,x+b);
                    auto &s=panel.free_sites;
                    for(int i=int(s.size())-1;i>0;i--)
                        std::swap(x[s[i]],x[s[draw(rng,i+1)]]);
                    if(std::adjacent_find(x+b,x+e)==x+e) break;
                } else {
                    int left[83];
                    for(int k=0;k<83;k++) left[k]=int(panel.lists[k].size());
                    x[b]=orig[b];
                    int z=b+1;
                    while(z<e){
                        int k=x[z-1];
                        if(!left[k]) break;
                        auto &choices=panel.lists[k];
                        int j=left[k]>1?draw(rng,left[k]):0;
                        Path h=choices[j];
                        std::swap(choices[j],choices[--left[k]]);
                        for(int i=h.first+1;i<=h.last;i++) x[z++]=orig[i];
                    }
                    if(z==e) break;
                }
            }
            stats[p+1]+=tries;
            for(int i=b;i<e-2;i++){
                int code=(x[i]*83+x[i+1])*83+x[i+2];
                matches+=frequency[code];
                codes[i]=code;
            }
            for(int i=b;i<e-2;i++) ++frequency[codes[i]];
        }
        for(int code:codes) if(code>=0) frequency[code]=0;
        if(matches<shared) return -2;
        if(matches==shared) ++completed;
    }
    return completed;
}

// Recount by running frequencies of ordered triples. No raw cases or buckets.
extern "C" void inclusive(int n, int moving_wire, const Label *wire, const int *bound,
                          const Label *maps, int *out){
    std::vector<int> counts(27000,0), codes(bound[9],-1);
    for(int r=0;r<n;r++){
        const Label *x=wire+(moving_wire?r*bound[9]:0);
        const Label *g=maps+(moving_wire?0:r*83);
        int score=0;
        for(int p=0;p<9;p++){
            int b=bound[p],e=bound[p+1]-2;
            for(int i=b;i<e;i++){
                codes[i]=g[x[i]]+30*(g[x[i+1]]+30*g[x[i+2]]);
                score+=counts[codes[i]];
            }
            for(int i=b;i<e;i++) ++counts[codes[i]];
        }
        for(int c:codes) if(c>=0) counts[c]=0;
        out[r]=score;
    }
}
