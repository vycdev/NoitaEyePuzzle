#include <algorithm>
#include <cstdint>
#include <vector>
#include <cassert>
#include <ctime>
using namespace std;
using B=unsigned char;
using U=uint64_t;
struct Record{int at;B slot[24];};
extern "C" int rigid(const B* src,const int* l,int nl,const int* r,int nr,int A,
                     const B *k,const B *yl,const B *yr,int alt,int cap,int *out,double budget){
    vector<Record> L,R;
    for(int h=0;h<2;h++){
        const int* offsets=h?r:l;
        const B* y=h?yr:yl;
        for(int j=0;j<(h?nr:nl);j++){
            Record a;a.at=offsets[j];auto s=src+a.at;
            for(int i=0;i<(h?20:24);i++)a.slot[i]=(k[i]+y[i]+(i?s[i-1]:0))%82;
            (h?R:L).push_back(a);
        }
    }
    if(!nl||!nr)return 0;
    int ct=0;
    auto& pool=alt?L:R;
    auto& query=alt?R:L;
    int w=(pool.size()+63)/64;
    vector<U> any(82*w),same(82*A*w);
    for(size_t j=0;j<pool.size();j++){
        auto &rec=pool[j];
        U mask=U(1)<<(j%64);
        for(int t=0;t<(alt?24:20);t++){
            int b=rec.slot[t],x=src[rec.at+t];
            any[w*b+j/64]|=mask;
            same[w*(A*b+x)+j/64]|=mask;
        }
    }
    auto before=clock();
    for(int d=0;d<82;d++){
        if((clock()-before)>budget*CLOCKS_PER_SEC)return -1;
        for(auto &rec:query){
            for(int c=0;c<w;c++){
                U live=~U(0);
                if(c==w-1&&pool.size()%64)live=(U(1)<<(pool.size()%64))-1;
                for(int t=0;t<(alt?20:24)&&live;t++){
                    int b=alt?(rec.slot[t]+d)%82:(rec.slot[t]+82-d)%82;
                    int x=src[rec.at+t];
                    U all=any[w*b+c],ok=same[w*(A*b+x)+c];
                    live&=alt?~(all-ok):(~all|ok);
                }
                while(live){
                    int j=pool[c*64+__builtin_ctzll(live)].at;
                    if(ct==cap)return -2;
                    out[3*ct]=d;out[3*ct+1]=alt?j:rec.at;out[3*ct+2]=alt?rec.at:j;
                    ct++;
                    live&=live-1;
                }
            }
        }
    }
    return ct;
}
