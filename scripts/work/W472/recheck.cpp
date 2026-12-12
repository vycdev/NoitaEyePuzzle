#include <random>
#include <cassert>
#include <algorithm>
#include <cstdint>
#include <vector>

using byte_t=unsigned char;
constexpr int sizeOf[]={98,102,117,101,136,123,118,119,113};
struct Dice {
    std::mt19937_64 g;
    explicit Dice(uint64_t seed):g(seed){}
    int choose(int n){
        assert(n>0);
        const uint64_t cap=uint64_t(1)<<32;
        while(true){
            uint64_t x=(g()%cap)*n;
            if(x%cap>=uint64_t(n) || x%cap>=cap%n) return x/cap;
        }
    }
};

extern "C" int audit_deal(uint64_t seed,const byte_t *base,const byte_t *parents,
                           const int *factor,int panel,byte_t *result){
    Dice rng(seed);
    int retries=0;
    for(int q=0;q<(panel?9:1);q++){
        for(int trial=0;;trial++){
            if(trial==256) return -1;
            std::vector<int> bag[83];
            for(int i=0;i<(panel?sizeOf[q]:1027);i++)
                bag[parents[base[i]]].push_back(base[i]);
            if(!panel) for(auto &b:bag) std::sort(b.begin(),b.end());
            bool dead=false;
            int pos=0;
            for(int k=q;k<(panel?q+1:9) && !dead;++k){
                int last[83];
                std::fill(last,last+83,-99);
                last[66]=-1;
                for(int t=0;t<sizeOf[k];t++){
                    auto &choices=bag[parents[base[pos]]];
                    std::vector<int> tickets;
                    for(int i=0;i<int(choices.size());i++){
                        int d=t-last[choices[i]];
                        if(d>1) tickets.insert(tickets.end(),d>6?20:factor[d-2],i);
                    }
                    if(tickets.empty()){dead=true;break;}
                    int selected=tickets[rng.choose(tickets.size())];
                    int x=choices[selected];
                    result[pos++]=x;
                    last[x]=t;
                    choices.erase(choices.begin()+selected);
                }
            }
            if(!dead) break;
            retries++;
        }
        base+=sizeOf[q];
        result+=sizeOf[q];
    }
    return retries;
}

// Reconstruct draws and count all equal pairs via lists of earlier positions.
extern "C" int audit_N(uint64_t seed,const byte_t *raw,int first,int *out){
    Dice rng(seed);
    int peak=0;
    for(int rep=0;rep<100;rep++){
        int offset=0;
        for(int p=0;p<9;p++){
            int n=sizeOf[p];
            int x[136];
            std::copy(raw+offset,raw+offset+n,x);
            offset+=n;
            if(rep){
                int tries=0;
                do {
                    if(++tries>100000) return -1;
                    for(int len=n-first;len>=2;--len){
                        int slot=first+rng.choose(len);
                        int tmp=x[slot];
                        x[slot]=x[first+len-1];
                        x[first+len-1]=tmp;
                    }
                } while(x[0]==66 || std::adjacent_find(x,x+n)!=x+n);
                peak=std::max(peak,tries);
            }
            assert(x[0]!=66 && std::adjacent_find(x,x+n)==x+n);
            int prev[83],link[136];
            std::fill(prev,prev+83,-20);
            for(int j=24;j<n;j++){
                link[j]=prev[x[j]];
                prev[x[j]]=j;
                for(int last=link[j];j-last<=6;last=link[last]){
                    int index=j-last-2+(p<4?0:5);
                    out[index+10]++;
                    if(last==link[j]) out[index]++;
                }
            }
        }
        out+=20;
    }
    return peak;
}
