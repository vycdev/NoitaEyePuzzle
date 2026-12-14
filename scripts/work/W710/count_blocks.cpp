#include <algorithm>
#include <cstdint>
#include <vector>
#include <cassert>
#include <array>
using namespace std;
using B=uint8_t;
using M=uint64_t;
struct Post {
    vector<M> mask;
    int count=0;
};
extern "C" int64_t supported(int width,const B* left,int nl,const B* right,int nr,
                            const B* limits,int nlaws,int cap,uint64_t* out){
    if(nl==0||nr==0) return 0;
    Post cache[30][8];
    int words=(nr+63)/64;
    for(int c=0;c<width;c++) for(int v=0;v<nlaws;v++){
        auto& row=cache[c][v];
        row.mask.resize(words);
        for(int j=0;j<nr;j++) if(right[j*width+c]<=limits[v]){
            row.mask[j/64]|=M(1)<<(j%64);
            row.count++;
        }
    }
    int64_t n=0;
    for(int i=0;i<nl;i++){
        Post* rows[30]; int h=0;
        for(int c=0;c<width;c++){
            Post& p=cache[c][left[i*width+c]];
            if(p.count<nr) rows[h++]=&p;
        }
        sort(rows,rows+h,[](Post* a,Post* b){return a->count<b->count;});
        for(int j=0;j<words;j++){
            M b=~M(0);
            if(j==words-1 && nr%64) b=(M(1)<<(nr%64))-1;
            for(int q=0;q<h && b;q++) b&=rows[q]->mask[j];
            if(b){
                int amount=__builtin_popcountll(b);
                if(n+amount<=cap){
                    int64_t cur=n;
                    while(b){
                        out[cur++]=(M(i)<<32)|(64*j+__builtin_ctzll(b));
                        b&=b-1;
                    }
                }
                n+=amount;
            }
        }
    }
    return n;
}
